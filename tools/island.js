// 檢查島：走遍每一個地方、拍照、在禱告牆上寫禱告和代禱（假的資料），再量鏡頭穩不穩
//   node tools/island.js [語言]　　例：node tools/island.js ja-JP
const { start, island, untranslated } = require('./lib.js');
(async () => {
  const S = await start(); let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log((c ? '✓ ' : '✗ ') + n + (x === '' ? '' : '　' + x)); };
  try {
    const { p, errors } = await island(S, { width: 640, height: 300, lang: process.argv[2] || 'zh-TW' });
    const ev = f => p.evaluate(f), state = () => ev(() => { const c = __ev('cam'), q = c.quaternion, o = __ev('pos'); return [c.position.x, c.position.y, c.position.z, q.x, q.y, q.z, q.w, o.x, o.y, o.z]; });
    const fine = async (n, x) => { const s = await state(); ok(n, s.every(Number.isFinite), x ?? '人在 ' + s.slice(7).map(v => v.toFixed(1)).join('、')); };

    /* 每一個地方：傳送過去，往前走兩秒 */
    for (const k of await ev(() => Object.keys(__ev('spots')))) {
      const d = await p.evaluate(k => { __ev(`go(spots['${k}'].at)`); __ev('snap=true'); adv(1.2); const a = __ev('[pos.x,pos.z]'); __ev('keys.KeyW=1'); adv(2); __ev('delete keys.KeyW'); const b = __ev('[pos.x,pos.z]'); return Math.hypot(a[0] - b[0], a[1] - b[1]); }, k);
      await fine('到 ' + k, '往前走了 ' + d.toFixed(1) + ' 公尺');
    }
    /* 每一條河、每一座池：地面不能高過水面，不然水就被草地蓋住 */
    const wet = await ev(() => { const T = __ev('T'), L = [], G = [], r = new T.Raycaster(), d = new T.Vector3(0, -1, 0); __ev('sc').traverse(o => { if (!o.isMesh || o.isInstancedMesh) return; const m = o.material, k = m.customProgramCacheKey ? String(m.customProgramCacheKey()) : ''; if (/s-turf/.test(k)) G.push(o); else if (m.userData?.wk == 5 || m.userData?.wk == 2) L.push(o); });
      const bad = L.filter(o => { const b = new T.Box3().setFromObject(o), c = b.getCenter(new T.Vector3()); r.set(new T.Vector3(c.x, c.y + 40, c.z), d); return r.intersectObjects(G).some(h => h.point.y > c.y + .01); }); return [L.length, bad.map(o => o.getWorldPosition(new T.Vector3()).toArray().map(Math.round).join(','))]; });
    ok('水面沒有被地面蓋住', wet[0] > 10 && !wet[1].length, wet[0] + ' 處水面' + (wet[1].length ? '，被蓋住的在 ' + wet[1].join('、') : ''));

    /* 只有第一人稱，天色只跟著當地的太陽：V、N 沒有作用，拍照也是從自己的眼睛看出去 */
    const E = await ev(() => {
      const eye = () => { const c = __ev('cam.position'), o = __ev('pos'); return [Math.hypot(c.x - o.x, c.z - o.z), c.y - o.y].map(v => +v.toFixed(2)); }, key = (code, t = 'keydown') => dispatchEvent(new KeyboardEvent(t, { code, key: code.slice(-1).toLowerCase(), bubbles: true })), at = () => __ev('[pos.x,pos.z]');
      __ev("go(spots['chapel'].at)"); adv(5); const R = { stand: eye(), sky: [__ev('tod')] };
      key('KeyV'); key('KeyN'); adv(2); R.after = eye(); R.sky.push(__ev('tod'), I18N.tod());
      key('KeyC'); adv(2); R.kneel = eye(); key('KeyC', 'keyup'); adv(2);
      __ev('photo(1)'); const q = at(), f = document.getElementById('p-fov'); key('KeyW'); adv(2); key('KeyW', 'keyup'); adv(1); const w = at(); R.walk = +Math.hypot(w[0] - q[0], w[1] - q[1]).toFixed(1); R.photo = eye(); f.value = 30; f.oninput({ target: f }); adv(2); R.fov = [Math.round(__ev('cam.fov'))]; __ev('photo(0)'); adv(3); R.fov.push(Math.round(__ev('cam.fov')), __ev('SET.fov'));
      R.ui = ['viewBtn', 'nightBtn', 'todseg', 'p-tod'].filter(k => document.getElementById(k)); return R; });
    const up = (e, h) => e[0] < .1 && Math.abs(e[1] - h) < .12;
    ok('只有第一人稱：鏡頭一直在自己的眼睛', up(E.stand, 1.68) && up(E.after, 1.68) && up(E.kneel, .93), [E.stand, E.after, E.kneel].map(e => e[1]).join('、') + ' 公尺高');
    ok('天色不能自己選，只跟著當地的時辰', !E.ui.length && new Set(E.sky).size == 1, E.sky.join('、') + E.ui.join());
    ok('拍照：從眼睛取景，可以慢慢走、拉近', up(E.photo, 1.68) && E.walk > 2 && E.walk < 7 && E.fov[0] == 30 && Math.abs(E.fov[1] - E.fov[2]) < 2, `走了 ${E.walk} 公尺，視野 ${E.fov.join(' → ')}`);
    await ev(() => { __ev('opening()'); adv(50); }); ok('開場飛行會結束', !await ev(() => __ev('CN.on')));

    /* 禱告牆：寫下禱告，湖上多一盞燈；擋下電話號碼；為別人代禱，大教堂多一支蠟燭。站在燈前、燭臺前，先看到別人的禱告，不是表單 */
    const wall = await p.evaluate(async () => {
      const W = t => new Promise(r => setTimeout(r, t)), q = i => document.getElementById(i), send = async t => { q('ptext').value = t; q('pform').requestSubmit(); await W(400); }, card = t => [...document.querySelectorAll('#plist .card')].find(c => c.querySelector('.txt').textContent == t);
      const num = () => [__ev('prayers.length'), __ev('lans.size'), window.__cd], open = async t => { __ev('hide()'); __ev('target=' + JSON.stringify(t)); q('act').onclick(); await W(200); return [!q('pform').hidden, !q('pnew').hidden, [...document.querySelectorAll('#plist .txt')].map(e => e.textContent)]; }, R = {};
      __ev('window.__lc=lightCandles;lightCandles=n=>{window.__cd=n;__lc(n)}'); R.wall = await open({ k: 'pray' }); R.a = num(); await send('檢查用的禱告'); R.b = num(); await send('打給我 0912345678'); R.c = num(); q('ptext').value = '';
      R.rack = await open({ k: 'pray', tab: 'wait' }); const am = card('測試一').querySelector('.am'); am.click(); await W(400); R.d = num(); R.say = [am.classList.contains('on'), !card('測試一').querySelector('.send').hidden];
      R.lamp = await open({ k: 'pray', lamp: 'b' }); R.own = card('檢查用的禱告').querySelector('.am').hidden; R.none = await open({ k: 'pray', tab: 'wait' }); q('pnew').click(); R.write = !q('pform').hidden; __ev("hide();pos.x=-14.5;pos.z=-202;near()"); R.near = __ev('[target.k,target.tab]'); return R; });
    const same = (a, b) => JSON.stringify(a) == JSON.stringify(b);
    ok('寫下禱告，湖上多一盞燈；電話號碼會被擋下', wall.wall[0] && wall.b[0] == wall.a[0] + 1 && wall.b[1] == wall.a[1] + 1 && same(wall.b, wall.c), [wall.a, wall.b, wall.c].map(v => v[0]).join(' → ') + ' 個');
    ok('在燭臺前先看到等人代禱的', !wall.rack[0] && wall.rack[1] && same(wall.rack[2], ['測試一']) && same(wall.near, ['pray', 'wait'])); ok('為他代禱，大教堂多一支蠟燭，可以再寫一句', wall.d[2] == wall.c[2] + 1 && same(wall.say, [true, true]));
    ok('在燈前先看到那個禱告；自己的禱告不能按代禱', !wall.lamp[0] && wall.lamp[2][0] == '測試二' && wall.lamp[2].length == 3 && wall.own); ok('都有人代禱了就看全部，也能改寫自己的', wall.none[2].length == 3 && wall.write);

    /* 鏡頭：真正拿去畫的方向，跟應該看的方向比。站著不動、滑鼠輕輕動、走走停停，都不能突然跳一下 */
    const R = await p.evaluate(() => {
      __ev("go(spots['chapel'].at)"); __ev('snap=true'); adv(2);
      const rd = __ev('rd'), sc = __ev('sc'), cam = __ev('cam'), r0 = rd.render, deg = 180 / Math.PI, turn = d => Math.atan2(Math.sin(d / deg), Math.cos(d / deg)) * deg; let D = null;
      rd.render = function (a, b) { const r = r0.apply(this, arguments); if (a === sc && b === cam) { const e = cam.matrixWorld.elements; D = [Math.asin(-e[9]) * deg, Math.atan2(e[8], e[10]) * deg]; } return r; };
      let s = 5; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, out = [];
      const run = (n, f, N = 300) => { let off = 0, jump = 0, last = null; for (let i = 0; i < N; i++) { f(i); adv(1 / 60);
        off = Math.max(off, Math.hypot(D[0] + __ev('pS') * deg, turn(D[1] - __ev('yS') * deg))); if (last) jump = Math.max(jump, Math.hypot(D[0] - last[0], turn(D[1] - last[1]))); last = D; } out.push([n, off, jump]); };
      run('完全不動', () => {});
      run('站著，滑鼠輕輕動', () => { if (rnd() < .08) __ev('yaw+=' + (rnd() - .5) * .004 + ';pitch+=' + (rnd() - .5) * .003); });
      run('走走停停', i => { if (i % 70 == 0) __ev('keys.KeyW=1'); if (i % 70 == 35) __ev('delete keys.KeyW'); }); __ev('delete keys.KeyW');
      run('慢慢轉頭又停下', i => { if (i % 90 < 30) __ev('yaw+=.004'); });
      rd.render = r0; return out; });
    for (const [n, off, jump] of R) ok('鏡頭：' + n, off < 1 && jump < 1, `偏差最多 ${off.toFixed(2)}°，一格之間最多轉 ${jump.toFixed(2)}°`);

    const miss = await untranslated(p); ok('沒有漏翻的字', !miss.length, miss.slice(0, 8).join('｜'));
    ok('沒有程式錯誤或壞掉的檔案', !errors.length, errors.slice(0, 6).join('\n   '));
  } catch (e) { bad++; console.log('✗ ' + e.message); }
  await S.close(); console.log(bad ? `\n有 ${bad} 個問題` : '\n全部通過'); process.exitCode = bad ? 1 : 0;
})();
