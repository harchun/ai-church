// 檢查網站：先照著客人的走法走一遍，再把每一種語言的每一頁打開來看
//   node tools/site.js            全部（約幾分鐘）
//   node tools/site.js --quick    只走一遍，不掃語言
//   node tools/site.js en ja      只看這幾種語言
//   SHOTS=資料夾                  順便把每一頁拍下來
const fs = require('fs'), path = require('path'), { start, page, untranslated } = require('./lib.js');
const PAGES = ['top', 'island', 'windows', 'wall', 'bible', 'news', 'about'];
const LANGS = { 'zh-Hant': 'zh-TW', 'zh-Hans': 'zh-CN', en: 'en-US', ja: 'ja-JP', ko: 'ko-KR', es: 'es-ES', pt: 'pt-BR', fr: 'fr-FR', de: 'de-DE', it: 'it-IT', ru: 'ru-RU', vi: 'vi-VN', th: 'th-TH', fil: 'fil-PH' };
let bad = 0; const ok = (n, c, x) => { if (!c) bad++; console.log((c ? '✓ ' : '✗ ') + n + (x == null ? '' : '　' + JSON.stringify(x))); };

/* 走一遍：橫幅、進出世界、代禱、人物、地圖、讀經、手機選單 */
const walk = async S => {
  const { p, errors, close } = await page(S), E = f => p.evaluate(f), W = t => p.waitForTimeout(t), go = h => p.click(`#nav a[href="#${h}"]`);
  const txt = q => p.evaluate(q => document.querySelector(q)?.textContent ?? null, q), num = q => p.evaluate(q => document.querySelectorAll(q).length, q);
  const vis = () => E(() => document.querySelector('.view:not([hidden])')?.id), hash = () => E(() => location.hash);
  /* 島換成一張假的小頁面，這裡只看進得去、出得來（島本身用 tools/island.js 檢查） */
  await p.route(/world\.html/, r => r.fulfill({ contentType: 'text/html', body: '<!DOCTYPE html><title>w</title><body><button id=x onclick="parent.AISITE.exit()">out</button><script>parent.AISITE.hello();document.title=parent.AISITE.place||"none"</script>' }));
  await p.goto(S.url); await W(1500);
  ok('首頁', await vis() == 'top'); ok('燈數和代禱', await txt('#lamps .rt b') == '2 盞燈' && await num('#ph li') == 2);
  await p.click('#hn'); await W(900); ok('下一張橫幅', await txt('#cnt span') == '2 / 9');
  await p.click('#hp'); await W(700); await p.click('#hp'); await W(700); ok('往回繞到最後', await txt('#cnt span') == '9 / 9');
  await p.focus('#hs'); await p.keyboard.press('ArrowRight'); await W(700); ok('方向鍵', await txt('#cnt span') == '1 / 9');
  await p.click('#hn'); await W(700); await p.click('#ht button:nth-child(4)'); await W(800); await p.click('.sl.on .bt'); await W(400); ok('橫幅打開地方', await txt('#pdh') == '會幕與約櫃'); await p.keyboard.press('Escape'); await W(200);
  await p.click('#medal'); await W(700); ok('按徽章進到島上', await hash() == '#world' && await E(() => !document.getElementById('play').hidden));
  await p.frameLocator('#play iframe').locator('#x').click(); await W(600); ok('離開島回到首頁', await E(() => document.getElementById('play').hidden) && /^(#top)?$/.test(await hash()));
  await E(() => scrollTo(0, document.getElementById('places').offsetTop)); await W(300); const y0 = await E(() => scrollY);
  ok('地方表先列聖城裡的', await E(() => [...document.querySelectorAll('#tb tbody tr')].filter(r => !r.hidden).length) == 13 && await E(() => document.querySelector('#tb tr[data-k=ark]').hidden));
  await p.click('#plt [data-o="1"]'); await W(200); ok('換成城外的', await E(() => [...document.querySelectorAll('#tb tbody tr')].filter(r => !r.hidden).length) == 8);
  await p.click('#tb tr[data-k=ark]'); await W(400); await p.click('#pd .go'); await W(700); ok('從方舟進去', await hash() == '#world-ark' && await E(() => document.querySelector('#play iframe').contentDocument.title) == 'ark');
  await p.goBack(); await W(600); ok('瀏覽器的上一頁也能離開，捲動位置不變', await E(() => document.getElementById('play').hidden) && Math.abs(await E(() => scrollY) - y0) < 4);
  await go('wall'); await W(500); ok('禱告牆', await vis() == 'wall' && await num('#ls .slip') == 2);
  await p.fill('#ptext', '請為家人禱告'); await p.click('#psend'); await W(700); ok('掛上一則代禱', await txt('#pfl [data-f=""] small') == '3' && await num('#ls .slip.ask') == 2 && await txt('#ls .slip.lit .tx') == '請為家人禱告');
  await p.fill('#ptext', '我的電話 0912345678'); await p.click('#psend'); await W(300); ok('電話號碼會被擋下', await txt('#pfl [data-f=""] small') == '3'); await p.fill('#ptext', '');
  await E(() => document.querySelector('#pk [value=pray]').click()); await W(100); ok('禱告可以選要給誰看，預設只留給自己', await E(() => !document.getElementById('pv').hidden && document.getElementById('pwho').hidden && !document.getElementById('pnm').hidden));
  await p.fill('#ptext', '主啊，陪我過這一天'); await p.click('#psend'); await W(500); ok('只留給自己的禱告', await num('#ls .slip.pv') == 1 && await E(() => JSON.parse(localStorage['church-diary']).length) == 1); await p.click('#pfl [data-f=""]'); await W(200); ok('不會混在大家的裡面', await num('#ls .slip.pv') == 0);
  await go('island'); await W(900); await E(() => { location.hash = 'people'; }); await W(900); await p.click('.dm[data-k=elijah]'); await W(500); ok('人物換成以利亞', await txt('#pi h3') == '以利亞');
  await p.click('#pi li:nth-child(1) button'); await W(1500); ok('從人物翻到經文', await vis() == 'bible' && /列王紀上 17/.test(await txt('#bt h3')) && /烏鴉/.test(await txt('#bt .hit')));
  await go('island'); await W(700); await E(() => { location.hash = 'map'; }); await W(1200); await p.click('#dial button:nth-child(4)'); await W(500); ok('地圖轉到夜晚', /^夜晚/.test(await txt('#dl')));
  await go('windows'); await W(800); await p.click('#wn'); await W(800); ok('下一扇彩繪玻璃', await txt('#wv b') == '生命樹');
  await go('bible'); await W(700); await p.fill('#bq', '牧者'); await p.keyboard.press('Enter'); await W(700); ok('搜尋經文', /出現在/.test(await txt('#bt h3')), await txt('#bt h3'));
  await p.click('#sosb'); await W(300); ok('求助電話', await E(() => document.getElementById('sos').open)); await p.click('#sos .xx');
  await p.setViewportSize({ width: 390, height: 844 }); await W(400); await p.click('#more'); await W(300); await p.click('#nav a[href="#how"]'); await W(900); ok('手機選單', await vis() == 'island');
  ok('沒有程式錯誤或壞掉的檔案', !errors.length, errors.length ? errors.slice(0, 5) : null); await close();
  /* 沒有接上資料庫（放在 claude.ai 以外）：網站照常能看，禱告牆說明原因 */
  const q = await page(S, { db: 'none' }); await q.p.goto(S.url + '#wall'); await q.p.waitForTimeout(11500);
  ok('沒有資料庫時不會壞', !q.errors.length, await q.p.evaluate(() => document.getElementById('wst').innerText.split('\n').filter(s => /登入|連/.test(s)).slice(0, 2))); await q.close();
  /* 牆上還沒有人寫的時候，說明的字不能被旁邊的經文擠成一條 */
  for (const width of [720, 1040, 1440]) { const q = await page(S, { db: 'empty', width, lang: 'en-US' }); await q.p.goto(S.url + '#wall'); await q.p.waitForTimeout(1800); const w = await q.p.evaluate(() => Math.round(document.getElementById('emp').getBoundingClientRect().width)); ok('空的牆，寬 ' + width, w > 220, w); await q.close(); }
};

/* 每一種語言、電腦和手機的寬度、每一頁：有沒有漏翻、排版有沒有撐破 */
const sweep = async (S, only) => {
  if (process.env.SHOTS) fs.mkdirSync(process.env.SHOTS, { recursive: true });
  for (const [l, loc] of Object.entries(LANGS).filter(([l]) => !only.length || only.includes(l))) {
    const wrong = [];
    for (const [width, height] of [[1440, 900], [390, 844]]) {
      const { p, errors, close } = await page(S, { width, height, lang: loc, touch: width < 500 }); await p.goto(S.url); await p.waitForTimeout(1200);
      if (await p.evaluate(() => I18N.lang) != l) wrong.push('語言認成 ' + await p.evaluate(() => I18N.lang));
      for (const v of PAGES) {
        await p.evaluate(h => { location.hash = h; }, v); await p.waitForTimeout(700);
        const over = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); if (over > 1) wrong.push(`${v}（寬 ${width}）超出 ${over}px`);
        if (process.env.SHOTS) await p.screenshot({ path: path.join(process.env.SHOTS, `${l}_${v}_${width}.png`) });
      }
      const miss = await untranslated(p); if (miss.length) wrong.push('漏翻：' + miss.slice(0, 5).join('｜')); wrong.push(...errors.slice(0, 3)); await close();
    }
    ok(l, !wrong.length, wrong.length ? wrong : null);
  }
};
(async () => {
  const S = await start();
  const A = process.argv.slice(2), only = A.filter(a => LANGS[a]);
  try { if (!only.length) await walk(S); if (!A.includes('--quick')) await sweep(S, only); } catch (e) { bad++; console.log('✗ ' + e.message); }
  await S.close(); console.log(bad ? `\n有 ${bad} 個問題` : '\n全部通過'); process.exitCode = bad ? 1 : 0;
})();
