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
  ok('寫一則', (await hit('POST', '/prayers/' + id(1), A, { text: '伺服器測試', name: '', cat: '其他' }))[0] == 200);
  ok('認得代禱、禱告、感謝，別的不收', (await hit('POST', '/prayers/' + id(6), A, { text: '主啊', kind: 'pray' }))[0] == 200 && (await hit('GET', '/state?v=0', A))[1].prayers.map(p => p.kind).sort().join() == ',pray' && (await hit('POST', '/prayers/' + id(7), A, { text: 'x', kind: 'vow' }))[0] == 400 && (await hit('DELETE', '/prayers/' + id(6), A))[0] == 200);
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
  const p1 = await open('#wall'), p2 = await open('#wall'), slips = p => p.evaluate(() => document.querySelectorAll('#ls .slip').length);
  const pick = (p, k) => p.evaluate(k => document.querySelector(`#pk [value=${k}]`).click(), k), tab = (p, f) => p.evaluate(f => document.querySelector(`#pfl [data-f="${f}"]`).click(), f);
  await p1.fill('#ptext', '請為家人禱告'); await p1.click('#psend'); await p1.waitForTimeout(800); ok('網頁上寫一則', await slips(p1) == 1);
  await p2.reload(); await p2.waitForTimeout(1500); ok('另一個人看得到，但沒有刪除鈕', await slips(p2) == 1 && await p2.evaluate(() => ![...document.querySelectorAll('#ls .rw button')].some(b => b.textContent == '刪除' && !b.hidden)));
  await p2.click('#ls .rw button'); await p2.waitForTimeout(600); await p2.fill('#ls .sd input', '願你平安'); await p2.click('#ls .sd button'); await p2.waitForTimeout(800);
  ok('為他代禱、回應', /已為你代禱 1/.test(await p2.evaluate(() => document.querySelector('#ls .rw button').textContent)) && await p2.evaluate(() => /願你平安/.test(document.querySelector('#ls .rp').textContent)));
  await p1.waitForTimeout(20500); ok('不用重新整理就會出現', await p1.evaluate(() => /願你平安/.test(document.querySelector('#ls .rp').textContent)));
  /* 只留給自己的禱告：重開還在，別人看不到，伺服器也沒有 */
  const sent = async () => (await hit('GET', '/state?v=0', B))[1].prayers.length, n0 = await sent(); await pick(p1, 'pray'); await p1.fill('#ptext', '主啊，我的電話是 0912345678'); await p1.click('#psend'); await p1.waitForTimeout(500); await p1.reload(); await p1.waitForTimeout(1500); await tab(p1, 'pray');
  ok('只留給自己的禱告不會送出去', await sent() == n0 && await p1.evaluate(() => document.querySelectorAll('#ls .slip.pv').length) == 1); await p2.reload(); await p2.waitForTimeout(1500); await tab(p2, 'pray'); ok('別人看不到', await slips(p2) == 0);
  /* 掛上牆的禱告：別人只能同心說阿們，不能回話；感謝沒有「已蒙應允」 */
  await pick(p1, 'pray'); await p1.evaluate(() => document.querySelector('[name=pv][value=all]').click()); await p1.fill('#ptext', '天父，求你看顧這一天'); await p1.click('#psend'); await p1.waitForTimeout(800); await pick(p1, 'thank'); await p1.fill('#ptext', '謝謝神'); await p1.click('#psend'); await p1.waitForTimeout(800);
  await p2.reload(); await p2.waitForTimeout(1500); await tab(p2, 'pray'); ok('別人的禱告：同心說阿們，沒有回話的地方', await p2.evaluate(() => { const s = document.querySelector('#ls .slip'); return /^同心說阿們/.test(s.querySelector('.rw button').textContent) && !s.querySelector('.sd'); }));
  await tab(p1, 'thank'); ok('感謝不用等應允', await p1.evaluate(() => { const b = [...document.querySelectorAll('#ls .slip.thank .rw button')]; return b.length == 3 && b[0].textContent == '一起感謝' && b[1].hidden && !b[2].hidden; }));
  for (const f of ['pray', 'thank']) for (let i = 0; i < 4; i++) { await tab(p1, f); if (!await p1.evaluate(() => { const b = [...document.querySelectorAll('#ls .slip .rw button')].find(b => !b.hidden && b.textContent == '刪除'); b?.click(); b?.click(); return !!b; })) break; await p1.waitForTimeout(900); }
  ok('三種都刪得掉', await sent() == 1); await tab(p1, '');
  const del = p1.locator('#ls .rw button').nth(2); await del.click(); await del.click(); await p1.waitForTimeout(1500); ok('刪掉自己的', await slips(p1) == 0 && await sent() == 0);
  api.closeAllConnections(); api.close(); const p3 = await open('#wall'); await p3.waitForTimeout(1500); ok('連不上時會說明', /連線中斷/.test(await p3.evaluate(() => document.getElementById('emp').textContent)));
  await S.close(); web.close(); console.log(bad ? `有 ${bad} 個問題` : '全部通過'); process.exitCode = bad ? 1 : 0;
})();
