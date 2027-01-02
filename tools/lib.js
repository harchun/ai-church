// 檢查工具共用的東西：本機伺服器、瀏覽器、假的禱告資料、伸進島裡的接點
// 用的是電腦上裝好的 Chrome。裝在別的地方就設環境變數 CHROME=執行檔的路徑；SHOW=1 會把視窗打開來看
const fs = require('fs'), path = require('path'), { chromium } = require('playwright-core'), serve = require('../scripts/serve.js');
const SITE = path.join(__dirname, '..', 'site');

/* 島的程式全部關在自己的範圍裡，外面摸不到。這裡在記憶體裡加幾個接點，另外當成 /test.html 送出去，不會動到 site/ */
const hooked = () => {
  let s = fs.readFileSync(path.join(SITE, 'world.html'), 'utf8');
  const put = (a, b) => { if (s.split(a).length != 2) throw Error('島的程式改過了，tools/lib.js 要接的地方找不到：' + a); s = s.replace(a, () => b); };
  put('const near=()=>{', 'window.__ev=c=>eval(c);const near=()=>{');                                         // __ev('pos') 可以讀寫島裡的任何變數
  put('let pr=Math.min(2,Math.max(1.5,devicePixelRatio))', 'let pr=window.__pr||1');                          // 解析度
  put("const q=SET.q=='auto'?(UI.aq||'high'):SET.q;", "const q='high';");                                     // 固定用高畫質，不自動降
  put('{const p=cam.position,ci=camIn(p)', 'if(window.__cam){const [P,Q,F]=window.__cam;cam.position.set(...P);cam.lookAt(...Q);cam.fov=F;cam.updateProjectionMatrix();cam.updateMatrixWorld()}{const p=cam.position,ci=camIn(p)');
  put('return FNQ.length>1}', 'return false}');                                                               // 自己一格一格走，不等顯示卡
  return s;
};

const start = async () => {
  let test = '';
  const site = await serve(SITE, 0, (p, res) => p == '/test.html' && !!res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(test));
  const where = process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' };
  const browser = await chromium.launch({ ...where, headless: !process.env.SHOW, args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] })
    .catch(e => { site.close(); console.error('打不開 Chrome。請先安裝，或用環境變數 CHROME 指定執行檔的路徑。\n' + e.message.split('\n')[0]); process.exit(1); });
  return { url: site.url, browser, hook: () => { test = hooked(); }, close: async () => { await browser.close(); site.close(); } };
};

/* 假的禱告資料：只在這個分頁的記憶體裡，不會連到真的牆。兩張都是早先分類時寫的紙條，現在一樣要看得到。
   mode：full 可以寫、empty 牆上還沒有人寫、view 只能看、none 沒有連上（和放在 claude.ai 以外的地方一樣） */
const FAKE = mode => {
  if (mode == 'none') return;
  const T = Date.now(), D = 864e5, S = window.__db = { prayers: mode == 'empty' ? {} : { a: { text: '測試一', name: '小安', cat: '身心健康', at: T - D, done: false }, b: { text: '測試二', name: '', cat: '感謝', at: T - 2 * D, done: true } }, 'data/users/u1': { b: { own: true } } };
  const L = new Set(); let n = 0; const tell = () => L.forEach(f => f());
  const no = () => { if (mode == 'view') throw Object.assign(Error('read only'), { code: 'permission_denied' }); };
  const doc = p => { const i = p.lastIndexOf('/'), c = p.slice(0, i), id = p.slice(i + 1); return { id,
    set: async d => { no(); (S[c] = S[c] || {})[id] = d; tell(); }, update: async d => { no(); Object.assign(S[c][id], d); tell(); }, delete: async () => { no(); delete S[c]?.[id]; tell(); } }; };
  const collection = c => { const q = { orderBy: () => q, limit: () => q, doc: id => doc(c + '/' + (id || 'n' + n++)),
    onSnapshot: f => { const g = () => f({ docs: Object.entries(S[c] || {}).map(([id, d]) => ({ id, data: () => d })).sort((a, b) => (b.data().at || 0) - (a.data().at || 0)), metadata: { fromCache: false } }); L.add(g); setTimeout(g, 20); return () => L.delete(g); } }; return q; };
  window.claude = { use: async k => k == 'db' ? { collection, doc } : k == 'user' ? { id: async () => 'u1', can: async () => mode != 'view' } : null };
};

/* 開一個分頁。errors 會收集程式錯誤、壞掉的檔案 */
const page = async (S, { width = 1440, height = 900, lang = 'zh-TW', zone = 'Asia/Taipei', db = 'full', touch = false } = {}) => {
  const cx = await S.browser.newContext({ viewport: { width, height }, locale: lang, timezoneId: zone, isMobile: touch, hasTouch: touch }), p = await cx.newPage(), errors = [];
  p.on('pageerror', e => errors.push('程式錯誤：' + e.message + ' ' + ((e.stack || '').split('\n')[1] || '').trim()));
  p.on('console', m => m.type() == 'error' && !/fonts\.g|net::ERR/.test(m.text()) && !/favicon\.ico$/.test(m.location().url) && errors.push('主控台：' + m.text().slice(0, 400) + ' ' + m.location().url));
  p.on('response', r => r.status() >= 400 && errors.push(r.status() + ' ' + r.url()));
  if (process.env.NOFONTS) await p.route(/fonts\.(googleapis|gstatic)/, r => r.abort());   // 沒有網路時不要等字型
  await p.addInitScript(FAKE, db);
  return { p, errors, close: () => cx.close() };
};

/* 走進島裡：時間由工具一格一格推（每秒 60 格），平常不真的畫，要看畫面時才畫，沒有顯示卡的機器也跑得動 */
const island = async (S, o = {}) => {
  S.hook();
  const q = await page(S, { width: 960, height: 540, ...o }), { p } = q;
  await p.addInitScript(pr => {
    window.__pr = pr; window.NODRAW = 1; try { localStorage.setItem('church-seen', '1'); } catch {}
    let cb, T = performance.now(), first = 2; const real = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = f => { if (first > 0) { first--; return real(f); } cb = f; return 1; };
    const G = WebGL2RenderingContext.prototype;
    for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) { const f = G[k]; G[k] = function (...a) { if (!window.NODRAW) return f.apply(this, a); }; }
    window.adv = sec => { for (let i = Math.max(1, Math.round(sec * 60)); i--;) { T += 1000 / 60; cb(T); } };
  }, o.ratio || 1);
  /* LOWTEX=1：大張的貼圖縮成一半再送進去，記憶體小的機器才跑得動；給大一點的數字（例如 1200000），就只縮超過這麼多像素的 */
  if (process.env.LOWTEX) await p.addInitScript(lim => { const f = window.createImageBitmap.bind(window); window.createImageBitmap = (i, o) => { const w = i.naturalWidth || 0, h = i.naturalHeight || 0; return w * h > lim ? f(i, { ...o, resizeWidth: w >> 1, resizeHeight: h >> 1, resizeQuality: 'medium' }) : f(i, o); }; }, +process.env.LOWTEX > 1 ? +process.env.LOWTEX : 4e5);
  await p.goto(S.url + 'test.html'); await into(q);
  return q;
};
/* 等島準備好、按下「進入」。重新整理以後也用這個走回去 */
const into = async q => {
  const { p } = q;
  for (let k = 0; await p.evaluate(() => document.getElementById('enter').disabled); k++) { if (k > 1200) throw Error('等了十分鐘，島還沒準備好\n' + q.errors.join('\n')); await p.waitForTimeout(500); }
  await p.evaluate(() => { adv(1); document.getElementById('enter').click(); adv(6); }).catch(e => { throw Error('島沒有動起來\n' + (q.errors.join('\n') || e.message)); }); await p.waitForTimeout(1500);
};
/* 真的畫一格 */
const paint = p => p.evaluate(() => { window.NODRAW = 0; __ev('bake()'); adv(1 / 60); adv(1 / 60); window.NODRAW = 1; });

/* 這一頁找不到譯文的字。扣掉不是中文的（授權名稱）、只有中文版才用的、給開發的人看的、已經是譯文又被查了一次的 */
const src = f => fs.readFileSync(path.join(__dirname, '../src', f), 'utf8');
const skip = new Set([...JSON.parse(src('i18n/strings-zh-only.json')), ...[...src('world/90-tools.js').matchAll(/'([^'\n]*)'/g)].map(m => m[1])]);
const untranslated = async p => (await p.evaluate(() => { const P = window.I18N_PACK, done = new Set(P ? [...Object.values(P.t), ...Object.values(P.q)].map(I18N.plain) : []); return [...I18N.miss].filter(s => !done.has(s)); }))
  .filter(s => /[\u3400-\u9fff]/.test(s) && !skip.has(s));

module.exports = { start, page, island, into, paint, untranslated };
