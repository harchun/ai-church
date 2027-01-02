// 不開瀏覽器的檢查：npm test
//   1. site/ 是不是最新的（改了 src/ 卻忘記 npm run build）
//   2. 程式與網頁裡的每一個中文字串有沒有列進 tr/zh-Hant.txt；有譯文的，佔位符有沒有漏。還沒翻的只列出數量，畫面上先顯示英文
//      npm test -- --add　把還沒列進去的中文自動加到 tr/zh-Hant.txt 後面（簡體中文由它轉換）
//   3. 放上 claude.ai 的上限（512 個檔案、每個 32 MB）
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const acorn = require('acorn'), walk = require('acorn-walk'), packs = require('./packs.js');
const R = path.join(__dirname, '..'), SITE = path.join(R, 'site'), CJK = /[\u3400-\u9fff]/;
let bad = 0; const fail = (...a) => { bad++; console.log('✗', ...a); }, good = s => console.log('✓', s);

/* 1. 重新建置一次，跟 site/ 逐個比 */
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ai-church-'));
try {
  execFileSync(process.execPath, [path.join(__dirname, 'build.js')], { env: { ...process.env, OUT: tmp }, stdio: 'pipe' });
  const made = ['i18n.js', 'index.html', 'site.js', 'world.html', ...packs.ALL.map(l => 'l/' + l + '.js')];
  const old = made.filter(f => { try { return !fs.readFileSync(path.join(tmp, f)).equals(fs.readFileSync(path.join(SITE, f))); } catch { return true; } });
  old.length ? fail('site/ 裡這些檔案跟 src/ 不一致，請執行 npm run build：' + old.join('、')) : good('site/ 和 src/ 一致（' + made.length + ' 個檔案）');
} catch (e) { fail('建置失敗：' + (e.stderr?.toString() || e.message).trim().split('\n').slice(0, 6).join('\n  ')); }

/* 2. 找出所有要翻的字 */
const REF = /^\S+ \d+:\d+(?:[–-]\d+)?$/, need = new Map(), add = (s, w) => { if (CJK.test(s) && !need.has(s)) need.set(s, w); };
const literals = (n, w) => { if (!n) return; if (n.type == 'Literal' && typeof n.value == 'string') add(n.value, w); else if (n.type == 'ConditionalExpression') { literals(n.consequent, w); literals(n.alternate, w); } else if (n.type == 'LogicalExpression') { literals(n.left, w); literals(n.right, w); } };
const code = (src, w, from = 0, to = 0) => walk.full(acorn.parse(src, { ecmaVersion: 'latest', locations: true }), n => { if (n.type == 'CallExpression' && !(n.loc.start.line >= from && n.loc.start.line < to) && /^(I18N\.)?(tr|tf|_T|_F)$/.test(src.slice(n.callee.start, n.callee.end))) literals(n.arguments[0], w); });
const read = f => fs.readFileSync(fs.existsSync(path.join(tmp, f)) ? path.join(tmp, f) : path.join(SITE, f), 'utf8');
const world = read('world.html'), app = world.slice(world.indexOf('<script>\n{') + 8, world.lastIndexOf('</script>'));
/* 除錯工具（90-tools.js）裡的字只給開發的人看，不翻：算出它在整支程式裡是第幾行到第幾行 */
const parts = fs.readdirSync(path.join(R, 'src/world')).filter(f => f.endsWith('.js')).sort(), rows = f => fs.readFileSync(path.join(R, 'src/world', f), 'utf8').split('\n').length - 1;
const from = 1 + parts.slice(0, parts.indexOf('90-tools.js')).reduce((a, f) => a + rows(f), 0);
code(read('site.js'), '網站'); code(app, '島', from, from + rows('90-tools.js')); code(read('i18n.js'), '語言核心');
/* 島上當識別字用、顯示時才翻的地名 */
for (const l of app.split('\n')) {
  if (/^const (homNm|chNm|parNm)=|^scName=|scName=\(\)=>/.test(l) || /const w=scName\(\)\|\|/.test(l)) for (const [, s] of l.matchAll(/'([^']*[\u3400-\u9fff][^']*)'/g)) if (!/公尺|還有|^，|^登山$|^巴別塔，$|^巴$|\{/.test(s)) add(s, '地名');
  if (/^CTYL\.(hiName|name)=/.test(l)) for (const [, s] of l.matchAll(/'([^']*[\u3400-\u9fff][^']*)'/g)) if (!/^[門坊]$/.test(s)) add(s, '城裡的地名');
  if (/^const ZS=\{/.test(l)) for (const [, m] of l.matchAll(/'([^']*)'/g)) for (const q of m.split('　')) add(q, '地名');
}
for (const s of ['自然', '濃郁', '柔和', '舊照片', '黑白', '登山石階', '巴別塔', '公有領域', '著作財產權已屆滿']) add(s, '島');
/* 直接寫在 HTML 裡的字 */
const ent = s => s.replace(/&nbsp;/g, '\u00a0').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
const html = (h, w) => {
  h = h.replace(/<!--[\s\S]*?-->/g, '').replace(/<(script|style)\b[\s\S]*?<\/\1>/gi, '');
  let off = '', deep = 0;   // translate="no" 的整塊略過
  for (const m of h.matchAll(/<(\/?)([a-zA-Z][\w-]*)((?:"[^"]*"|'[^']*'|[^'">])*)>|([^<]+)/g)) {
    if (m[4] != null) { if (!deep) add(ent(m[4]).trim().replace(/\s+/g, ' '), w); continue; }
    const t = m[2].toLowerCase();
    if (deep) { if (t == off) deep += m[1] ? -1 : 1; continue; }
    if (m[1]) continue;
    const A = Object.fromEntries([...m[3].matchAll(/([\w-]+)=(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))/g)].map(q => [q[1], ent(q[2] ?? q[3] ?? q[4] ?? '')]));
    if (A.translate == 'no') { off = t; deep = 1; continue; }
    for (const a of ['aria-label', 'placeholder', 'title', 'alt', 'label', 'data-n']) if (A[a]) add(A[a], w);
    if (t == 'meta' && A.name == 'description') add(A.content, w);
  }
};
html(read('index.html'), '網站'); html(world.slice(0, world.indexOf('<script>\n{')), '島');

const { strings, zhOnly, lines } = packs, known = new Set([...strings.filter(Boolean), ...zhOnly]);
const S = path.join(R, 'src/i18n/'), verse = new Set([...packs.VERSES.map(v => v[2]), ...Object.keys(JSON.parse(fs.readFileSync(S + 'verse-alias.json', 'utf8')))]);
const lost = [...need].filter(([s]) => !known.has(s) && !verse.has(s) && !REF.test(s) && s != ' 章 ');
if (lost.length && process.argv.includes('--add')) {
  const f = S + 'tr/zh-Hant.txt'; let i = strings.length, t = fs.readFileSync(f, 'utf8').replace(/\n*$/, '\n');
  for (const [s] of lost) t += i++ + '|' + s + '\n'; fs.writeFileSync(f, t); good('加了 ' + lost.length + ' 句到 tr/zh-Hant.txt，請再執行一次 npm run build 和 npm test'); process.exit(0);
}
lost.length ? lost.forEach(([s, w]) => fail(`${w}有一句還沒放進 src/i18n/tr/zh-Hant.txt：${s}`)) : good('程式與網頁裡的中文都列在 tr/zh-Hant.txt 裡（' + need.size + ' 句）');

/* 每一種語言：缺號、佔位符、方位、殘留的中文 */
const holes = s => [...new Set(s.match(/\{\d\}/g) || [])].sort().join();
let n = 0; const todo = [];
for (const l of packs.ALL) {
  if (l == 'zh-Hans') continue;   // 簡體由繁體自動轉
  const T = lines(l), before = bad; let miss = 0;
  strings.forEach((s, i) => {
    if (s == null || s == ' 章 ') return;
    const t = T[i]; if (t == null && strings.some((q, k) => q == s && T[k])) return;   // 同一個字列了兩次，有一個翻了就好
    if (t == null || !t.trim()) { miss++; return; }
    if (holes(s) != holes(t)) fail(`${l} 第 ${i} 句的 {0} 對不上：${s} → ${t}`);
    if (l != 'ja' && CJK.test(t)) fail(`${l} 第 ${i} 句還有中文：${t}`);
    if (s.includes('|') && t.split('|').length != 4) fail(`${l} 第 ${i} 句的方位要有四段：${t}`);
  });
  for (const i in T) if (strings[i] == null) fail(`${l} 多出第 ${i} 句：${T[i]}`);
  const V = packs.table('verses/' + l);
  for (const [i, r, t] of packs.VERSES) if (!V[i]?.trim()) fail(`${l} 缺第 ${i} 節經文：${r} ${t}`);
  if (miss) todo.push(l + ' ' + miss + ' 句'); else if (bad == before) n++;
}
good(n + ' 種語言的譯文和經文完整，簡體中文由繁體自動轉換' + (todo.length ? '；還沒翻的先顯示英文：' + todo.join('、') : ''));

/* 3. 檔案數與大小 */
const all = []; (function dir(d) { for (const f of fs.readdirSync(d, { withFileTypes: true })) f.isDirectory() ? dir(path.join(d, f.name)) : all.push([path.relative(SITE, path.join(d, f.name)), fs.statSync(path.join(d, f.name)).size]); })(SITE);
const sum = all.reduce((a, q) => a + q[1], 0), big = all.filter(q => q[1] > 32 * 1048576);
if (all.length > 512) fail(`site/ 有 ${all.length} 個檔案，超過 claude.ai 的 512 個`); if (big.length) fail('超過 32 MB：' + big.map(q => q[0]).join('、'));
good(`site/ 共 ${all.length} 個檔案、${(sum / 1048576).toFixed(0)} MB`);

fs.rmSync(tmp, { recursive: true, force: true });
console.log(bad ? `\n有 ${bad} 個問題` : '\n全部通過'); process.exitCode = bad ? 1 : 0;
