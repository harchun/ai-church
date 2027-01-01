// 檢查禱告牆的伺服器和網頁端：在本機用 SQLite 代替 D1，不碰真的資料庫（需要 Node 22 以上）
const http = require('http'), fs = require('fs'), path = require('path'), { DatabaseSync } = require('node:sqlite'), serve = require('../scripts/serve.js'), { start } = require('./lib.js');
require('../scripts/pages.js');
(async () => {
  let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log((c ? '✓ ' : '✗ ') + n, x); };
  const src = fs.readFileSync(path.join(__dirname, '../server/worker.js'), 'utf8');
  const sq = new DatabaseSync(':memory:'); sq.exec(fs.readFileSync(path.join(__dirname, '../server/schema.sql'), 'utf8'));
  const st = (q, a = []) => ({ bind: (...b) => st(q, b), first: async () => sq.prepare(q).get(...a) || null, run: () => /^\s*SELECT/i.test(q) ? { results: sq.prepare(q).all(...a), meta: {} } : { results: [], meta: sq.prepare(q).run(...a) } });
  const env = { SALT: 'x', DB: { prepare: q => st(q), batch: async L => { sq.exec('BEGIN'); try { const r = L.map(s => s.run()); sq.exec('COMMIT'); return r; } catch (e) { sq.exec('ROLLBACK'); throw e; } } } };
  const web = await serve(path.join(__dirname, '../dist')), origin = web.url.slice(0, -1);
  const { default: W } = await import('data:text/javascript,' + encodeURIComponent(src.replace("'https://harchun.github.io'", `'${origin}'`)));
  let ip = '1.1.1.1';
  const api = http.createServer(async (q, r) => { const b = []; for await (const c of q) b.push(c); const x = await W.fetch(new Request('http://x' + q.url, { method: q.method, headers: { ...q.headers, 'cf-connecting-ip': ip }, body: b.length ? Buffer.concat(b) : undefined }), env); r.writeHead(x.status, Object.fromEntries(x.headers)).end(Buffer.from(await x.arrayBuffer())); });
  await new Promise(f => api.listen(0, '127.0.0.1', f)); const API = 'http://localhost:' + api.address().port;
  const A = 'a'.repeat(64), B = 'b'.repeat(64), hit = (m, p, k, b, o = origin) => fetch(API + p, { method: m, headers: { 'x-key': k, origin: o }, body: b && JSON.stringify(b) }).then(async r => [r.status, await r.json()]), id = n => String(n).padStart(16, '0');
  ok('寫一則', (await hit('POST', '/prayers/' + id(1), A, { text: '伺服器測試', name: '' }))[0] == 200);
  ok('還開著舊頁面的人送來的類別不留', (await hit('POST', '/prayers/' + id(6), A, { text: '主啊', kind: 'ask', cat: '家庭關係' }))[0] == 200 && (await hit('GET', '/state?v=0', A))[1].prayers.every(p => !('kind' in p) && !('cat' in p)) && (await hit('DELETE', '/prayers/' + id(6), A))[0] == 200);
  ok('擋電話', (await hit('POST', '/prayers/' + id(2), A, { text: '打 0912345678' }))[1].error == 'personal'); ok('擋太長', (await hit('POST', '/prayers/' + id(2), A, { text: '字'.repeat(601) }))[0] == 400);
  ok('別的網站不能寫', (await hit('POST', '/prayers/' + id(2), A, { text: 'x' }, 'https://evil.example'))[0] == 403);
  ok('別人不能刪', (await hit('DELETE', '/prayers/' + id(1), B))[0] == 403); ok('別人不能改', (await hit('PATCH', '/prayers/' + id(1), B, { done: true }))[0] == 403);
  await hit('POST', '/replies/' + id(3), B, { pid: id(1), text: '為你禱告' }); await hit('POST', '/amens/' + id(4), B, { pid: id(1) }); await hit('POST', '/amens/' + id(5), B, { pid: id(1) });
  let s = (await hit('GET', '/state?v=0', B))[1]; ok('同一個人只算一次', s.amens.length == 1 && s.replies.length == 1 && s.mine[id(1)].amen == id(4)); ok('看不到是誰寫的', !JSON.stringify(s).includes('owner'));
  ok('沒有新的就只回版本', Object.keys((await hit('GET', '/state?v=' + s.v, B))[1]).length == 1);
  ok('主人刪除，底下的一起刪', (await hit('DELETE', '/prayers/' + id(1), A))[0] == 200 && !(await hit('GET', '/state?v=0', B))[1].replies.length);
  ip = '2.2.2.2'; let n = 0; for (let i = 0; i < 15; i++) if ((await hit('POST', '/prayers/' + id(100 + i), A, { text: '洗版' + i }))[0] == 200) n++; ok('洗版會被擋', n == 12, n + ' 則'); sq.exec('DELETE FROM prayers;UPDATE meta SET n=n+1'); ip = '3.3.3.3';
  /* 兩個訪客 */
  const S = await start(), open = async (u = '') => { const cx = await S.browser.newContext({ locale: 'zh-TW', viewport: { width: 1440, height: 900 } }), p = await cx.newPage(); p.on('pageerror', e => ok('程式錯誤', false, e.message)); await p.route(/fonts\./, r => r.abort()); await p.addInitScript(a => { window.CHURCH_API = a; }, API); await p.goto(web.url + u); await p.waitForTimeout(1500); return p; };
  const p1 = await open('#wall'), p2 = await open('#wall'), slips = p => p.evaluate(() => document.querySelectorAll('#ls .slip').length), sent = async () => (await hit('GET', '/state?v=0', B))[1].prayers.length;
  const tab = (p, f) => p.evaluate(f => document.querySelector(`#pfl [data-f="${f}"]`).click(), f), num = (p, f) => p.evaluate(f => document.querySelector(`#pfl [data-f="${f}"] small`).textContent, f);
  /* 第 i 張紙條上看得到的鈕、有沒有寫話的地方、底下的字 */
  const slip = (p, i = 0) => p.evaluate(i => { const c = document.querySelectorAll('#ls .slip')[i]; return c && { b: [...c.querySelectorAll('.rw button')].filter(b => !b.hidden).map(b => b.textContent), say: !c.querySelector('.sd').hidden, nb: c.querySelector('.nb').hidden ? '' : c.querySelector('.nb').textContent, rp: c.querySelector('.rp').textContent, me: c.querySelector('.me').textContent }; }, i);
  const press = (p, t, i = 0) => p.evaluate(([t, i]) => [...document.querySelectorAll('#ls .slip')[i].querySelectorAll('button')].find(b => !b.hidden && b.textContent.startsWith(t)).click(), [t, i]);
  ok('只有一種：寫的人不用選', await p1.evaluate(() => !document.querySelector('#pf input[type=radio], #pf select')));
  await p1.fill('#ptext', '天父，求你看顧我媽媽星期三的手術'); await p1.click('#psend'); await p1.waitForTimeout(800); let k = await slip(p1); ok('寫下禱告就掛上牆', await slips(p1) == 1 && await sent() == 1); ok('自己的禱告不能按代禱', k.b.join() == '標為已蒙應允,刪除' && !k.say && !k.nb, k.b.join());
  await p2.reload(); await p2.waitForTimeout(1500); k = await slip(p2); ok('別人看得到，只有「為他代禱」一顆鈕', await slips(p2) == 1 && k.b.join() == '為他代禱' && !k.say, k.b.join());
  await tab(p2, 'wait'); ok('還沒有人代禱的找得到', await num(p2, 'wait') == '1' && await slips(p2) == 1);
  await press(p2, '為他代禱'); await p2.waitForTimeout(800); k = await slip(p2); ok('為他代禱：數字加一，可以再寫一句，紙條不會馬上不見', k.b.join() == '已為他代禱' && /1 人代禱/.test(k.me) && k.say && await num(p2, 'wait') == '', k.b.join());
  await p2.fill('#ls .sd textarea', '願你平安'); await p2.click('#ls .sd button'); await p2.waitForTimeout(800); ok('寫一句代禱的話', /願你平安/.test((await slip(p2)).rp));
  await tab(p2, 'wait'); ok('都有人代禱了', await slips(p2) == 0 && /都有人代禱了/.test(await p2.evaluate(() => document.getElementById('emp').textContent)));
  await p1.waitForTimeout(20500); k = await slip(p1); ok('寫的人不用重新整理就看得到', k.nb == '1 個人為你代禱' && /願你平安/.test(k.rp) && k.say, k.nb);
  await press(p1, '標為已蒙應允'); await p1.waitForTimeout(800); ok('標為已蒙應允', await num(p1, 'done') == '1' && (await slip(p1)).b[0] == '改回等候中');
  await tab(p2, ''); await press(p2, '已為他代禱'); await p2.waitForTimeout(800); ok('按錯可以收回', (await slip(p2)).b.join() == '為他代禱' && !(await hit('GET', '/state?v=0', B))[1].amens.length);
  /* 早先「只留給自己」的禱告：還看得到、刪得掉，不會送出去 */
  await p1.evaluate(() => localStorage.setItem('church-diary', JSON.stringify([{ id: 'me1', text: '主啊，我的電話是 0912345678', at: Date.now() - 1e6, kind: 'pray', me: 1 }]))); await p1.reload(); await p1.waitForTimeout(1500); const all = await slips(p1); await tab(p1, 'mine');
  ok('早先只留給自己的還在「我寫的」', all == 1 && await slips(p1) == 2 && await p1.evaluate(() => document.querySelectorAll('#ls .slip.pv').length) == 1 && await sent() == 1);
  await p1.evaluate(() => { const b = document.querySelector('#ls .slip.pv button'); b.click(); b.click(); }); await p1.waitForTimeout(300); ok('也刪得掉', await slips(p1) == 1 && await p1.evaluate(() => localStorage['church-diary'] == '[]')); await tab(p1, '');
  const del = p1.locator('#ls .rw button').nth(2); await del.click(); await del.click(); await p1.waitForTimeout(1500); ok('刪掉自己的', await slips(p1) == 0 && await sent() == 0);
  api.closeAllConnections(); api.close(); const p3 = await open('#wall'); await p3.waitForTimeout(1500); ok('連不上時會說明', /連線中斷/.test(await p3.evaluate(() => document.getElementById('emp').textContent)));
  await S.close(); web.close(); console.log(bad ? `有 ${bad} 個問題` : '全部通過'); process.exitCode = bad ? 1 : 0;
})();
