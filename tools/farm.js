// 檢查「同工的日子」：從牧師說的第一句話，一路玩到收成、賣菜、重新整理網頁
//   node tools/farm.js [語言]　　例：node tools/farm.js en-US
//   SHOTS=資料夾　順便拍照
const { start, island, into, paint, untranslated } = require('./lib.js');
(async () => {
  const S = await start(); let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log((c ? '✓ ' : '✗ ') + n + (x === '' ? '' : '　' + x)); };
  try {
    const q = await island(S, { width: 1280, height: 720, lang: process.argv[2] || 'zh-TW' }), { p, errors } = q;
    const ev = (f, a) => p.evaluate(f, a), W = t => p.waitForTimeout(t), F = k => ev(k => __ev(k), k), shot = async n => { if (!process.env.SHOTS) return; await ev(() => adv(.4)); await paint(p); await p.screenshot({ path: process.env.SHOTS + '/' + n + '.png' }); };
    /* 在頁面裡用的：說話、走路、站過去看著一個地方、按下去 */
    const tools = () => ev(() => {
      const key = (c, t = 'keydown') => dispatchEvent(new KeyboardEvent(t, { code: c, key: c.replace(/^Key/, '').toLowerCase(), bubbles: true }));
      window.G = {
        key, lab: () => { const a = document.getElementById('act'); return a.hidden ? '' : a.textContent; },
        /* 按 E 聽完一段話；pick 是遇到選項時選第幾個。順便看字有沒有超出畫面 */
        talk(pick = 0) { const L = []; for (let n = 0; __ev('UI.dlg') && n < 80; n++) { key('KeyE'); adv(.05); const r = document.getElementById('say').getBoundingClientRect(); if (!__ev('UI.dlg')) break; if (__ev('DL.n<DL.s.length')) { key('KeyE'); adv(.02); } const t = __ev('DL.s'); if (L[L.length - 1] != t) L.push(t); if (r.top < 0 || r.bottom > innerHeight + 1 || r.width > innerWidth) G.over = t; if (__ev('!!DL.ch')) { key('Digit' + (pick + 1)); adv(.05); } } return L; },
        to(x, z, a, b, y) { __ev(`pos.x=${x};pos.z=${z};pos.y=0;mvx=mvz=spd=0;climb=ark=false;snap=true;yaw=Math.atan2(${x - a},${z - b})`); adv(.3); __ev(`pitch=Math.atan2(cam.position.y-(HOM.y+${y}),Math.hypot(${x - a},${z - b}))`); adv(.2); __ev('near()'); },
        home(x, z, a, b, y = .3) { const [X, Z] = __ev('[HOM.x,HOM.z]'); G.to(X + x, Z + z, X + a, Z + b, y); },
        cell(i) { const [x, z] = __ev(`gdP(${i})`), [X, Z] = __ev('[HOM.x,HOM.z]'); G.home(x - X + .15, z - Z + 1.25, x - X, z - Z, .05); return __ev('FAM.cel') == i; },
        press(s = 1.4) { key('KeyE'); key('KeyE', 'keyup'); adv(s); __ev('near()'); },
        walk(P, max = 150) { let T = 0, i = 0, st = 0; while (i < P.length && T < max) { const [x, z] = __ev('[pos.x,pos.z]'), [a, b] = P[i]; if (Math.hypot(a - x, b - z) < 1.2) { i++; continue; } __ev(`yaw=Math.atan2(${x}-(${a}),${z}-(${b}));keys.KeyW=1;keys.run=1`); adv(.1); T += .1; const [u, v] = __ev('[pos.x,pos.z]'); st = Math.hypot(u - x, v - z) < .12 ? st + 1 : 0; if (st > 12) break; } __ev('delete keys.KeyW;delete keys.run'); adv(.3); return i == P.length ? T : -1; },
        /* 按 B 打開背包，看看有哪些東西，再按 B 收起來 */
        bag(pick) { key('KeyB'); adv(.3); const q = [...document.querySelectorAll('#bagP .slot')], P = document.getElementById('bagP').getBoundingClientRect(), I = document.getElementById('bagI'); if (pick) q.find(b => b.dataset.k == pick)?.click(); const R = I.getBoundingClientRect(), o = { on: __ev("UI.hub&&tab=='bag'"), have: q.filter(b => !b.classList.contains('off')).map(b => b.dataset.k + (b.querySelector('b')?.textContent || '')).join(), none: q.filter(b => b.classList.contains('off')).map(b => b.dataset.k).join(), text: I.innerText.replace(/\n+/g, ' / '), fit: P.width > 400 && P.left >= 0 && P.right <= innerWidth && P.bottom <= innerHeight && R.left >= P.right && R.right <= innerWidth && I.scrollWidth <= I.clientWidth + 1 }; return o; },
        unbag() { key('KeyB'); adv(.2); return !__ev('UI.hub'); },
        st: () => __ev('FRM.st'), task: () => document.getElementById('task').textContent,
      };
    });
    await tools(); const st = () => ev(() => G.st()), fade = async () => { for (let i = 0; i < 12; i++) { await W(160); await ev(() => adv(.15)); } };
    await p.evaluate(async () => { __ev('hmLoad')(); for (let i = 0; i < 1200 && !__ev('HM.on'); i++) await new Promise(r => setTimeout(r, 50)); }); ok('小屋和園子載進來', await F('!!HM.on'));

    /* 背包一進島就有 */
    const b0 = await ev(() => { adv(.3); const e = document.getElementById('bagB'), r = e.getBoundingClientRect(), seen = e.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)) && r.right <= innerWidth && r.bottom <= innerHeight, o = G.bag(); return { ...o, seen }; }); await shot('0-bag'); ok('一進島，右下角就有背包，按 B 打得開', b0.seen && b0.on && b0.fit && !b0.have && b0.none == 'hoe,jar,sic,bas,bro,ham', b0.text); ok('再按一次 B 收起來', await ev(() => G.unbag()));
    await ev(() => { document.getElementById('bagB').click(); adv(.3); }); ok('點背包也打得開', await F("UI.hub&&tab=='bag'")); await ev(() => document.querySelector('#bagI button').click()); await W(1500); await ev(() => adv(.5)); ok('「去找牧師」把人帶到門口', await F('!UI.hub&&Math.hypot(pos.x-PT.x,pos.z-PT.z)<14'));

    /* 牧師 */
    const P0 = await ev(() => { __ev('at_(PT.x-.6,PT.z+2.8,0)'); adv(.4); __ev('near()'); const l = G.lab(), t = G.task(); G.press(.2); const a = G.talk(1), s1 = G.st(); adv(.3); return [l, t, a, s1]; }); await W(600);
    await shot('1-pastor'); ok('牧師在大教堂門口等，可以先不答應', P0[0] && P0[1] && P0[2].length == 4 && P0[3] == 0, P0[1]);
    const P1 = await ev(() => { adv(.6); __ev('near()'); G.press(.2); const a = G.talk(0); return [a.length, G.st()]; }); ok('回來再問一次，答應當同工', P1[1] == 1);
    const P2 = await ev(() => { let t = 0; while (t < 70 && (__ev('!!PT.path') || Math.hypot(...__ev('[PT.x-pos.x,PT.z-pos.z]')) > 3.4)) { const [a, b, x, z] = __ev('[PT.x,PT.z,pos.x,pos.z]'); __ev(`yaw=Math.atan2(${x}-(${a}),${z}-(${b}));if(${Math.hypot(a - x, b - z) > 3.2})keys.KeyW=1;else delete keys.KeyW`); adv(.1); t += .1; } __ev('delete keys.KeyW'); adv(.5); __ev('near()'); return [t, G.lab(), __ev('pos.z')]; });
    ok('跟著他走進大教堂', P2[0] < 60 && P2[2] < -190 && P2[1], P2[0].toFixed(0) + ' 秒'); await ev(() => { G.press(.2); G.talk(); }); await fade();
    ok('到了市集的種子攤', await st() == 2, await ev(() => G.task())); await ev(() => { __ev('near()'); G.press(.2); G.talk(); }); await fade();
    ok('拿到兩包種子，回到東門', await st() == 3 && await F('FRM.inv.s0==8&&FRM.inv.s1==6')); { const b = await ev(() => { const o = G.bag('s1'); document.querySelector('#bagI button').click(); o.sel = __ev('FRM.sel'); G.unbag(); __ev('FRM.sel=0'); return o; }); ok('兩包種子在背包裡，點一下能改先種哪一種', b.on && b.fit && b.have == 's08,s16' && b.sel == 1, b.text); } await ev(() => { __ev('near()'); G.press(.2); G.talk(); }); ok('拿到鑰匙', await st() == 4, await ev(() => G.task())); { const b = await ev(() => { const o = G.bag('bro'); G.unbag(); return o; }); ok('四樣工具和鑰匙進了背包，掃把和鎚子還沒有', b.fit && b.have == 'hoe,jar,sic,bas,s08,s16,key' && b.none == 'bro,ham', b.text); }
    const T = await ev(() => G.walk([[360, -112], [420, -113], [480, -118], [540, -124], [588, -129], [596, -150], [602, -170], [604.4, -182.2]])); ok('沿著大路走得到家', T > 0, T.toFixed(0) + ' 秒');

    /* 整理屋子 */
    await ev(() => { G.home(-1.6, 5.2, -1.6, 2.9, 1.2); G.press(1.2); }); ok('用鑰匙開門，出現五樣要整理的', await st() == 5 && await ev(() => document.querySelectorAll('#chores li').length) == 5); await W(1000); await shot('2-mess');
    const did = async (n, x, z, a, b, y, s = 1.5) => { const l = await ev(v => { G.home(...v.slice(0, 5)); const l = G.lab(); if (l) G.press(v[5]); return l; }, [x, z, a, b, y, s]); if (!l) ok(n, false, '沒有出現提示'); return l; };
    await did('掃把', -1.6, 1.6, -2.52, 2.1, 1, .5); await did('鎚子', -2, .62, -3.25, .62, 1.3, .5); ok('屋裡有掃把和鎚子', await F('!FRM.tb&&!FRM.th'));
    for (const [x, z, a, b] of [[1.15, 2.35, 1.15, 1.05], [-1.5, 1, -2.65, 1.5], [.25, 1, .25, -.45], [-1.2, -.5, -1.7, -1.75], [1.5, -.9, 2.65, -1.25], [-1.5, -.2, -2.7, -.72]]) await did('雜物', x, z, a, b, .3); ok('雜物清乾淨', await F('!!FRM.ch[0]'));
    await ev(() => { for (const [i, [x, z]] of __ev('DRT.map(q=>[q[0],q[1]])').entries()) for (let n = 0; n < 4 && __ev(`FRM.dt[${i}]`) > 0; n++) { const r = Math.hypot(x, z) || 1, c = (v, m) => Math.max(-m, Math.min(m, v)); G.home(c(x - x / r * 1.2, 3), c(z - z / r * 1.2, 2.1), x, z, .14); G.press(1.3); } }); ok('地板掃乾淨', await F('!!FRM.ch[1]'));
    for (const [x, z, a, b] of [[6.4, 1.6, 5.3, -.2], [-4.4, 5.9, -5, 4.2], [-5, -6, -5.6, -4.4]]) await did('木頭', x, z, a, b, .1); ok('在院子裡撿木頭', await F('(FRM.inv.wood||0)>=10'), await F('FRM.inv.wood') + ' 根');
    await did('門', -1.6, 1.2, -1.6, 2.75, 1.2); await W(700); await did('南窗', 1.7, 1.4, 1.7, 2.95, 1.4); await W(700); await did('西窗', -1.9, -.3, -3.4, -.3, 1.5); await W(900); await ev(() => adv(.3)); ok('門窗修好', await F('!!FRM.ch[3]'));
    await did('梯子', -2.9, 5.6, -2.98, 4, 1.4, .2); for (let i = 0; i < 40 && await F('!!FAM.lad'); i++) { await ev(() => adv(.3)); await W(160); } await W(400); await ev(() => adv(.3)); ok('爬上梯子補好屋頂，再下來', await F('!!FRM.ch[2]&&!FAM.lad'), '站在 ' + await F('[(pos.x-HOM.x).toFixed(1),(pos.z-HOM.z).toFixed(1)].join()'));
    await did('爐火', .9, -.3, 1.3, -1.95, .5); await W(1100); await ev(() => adv(1)); ok('爐火生起來', await F('!!FRM.ch[4]')); await shot('3-tidy');
    for (let i = 0; i < 30 && await st() < 6; i++) { await W(200); await ev(() => adv(.2)); } await W(900); ok('五樣都好了，有人敲門', await st() == 6, await ev(() => G.task()));
    await ev(() => { adv(.3); G.home(-1.6, 2.2, -1.5, 4.7, 1.5); G.press(.2); G.talk(); }); await fade(); await W(1000); await ev(() => adv(1)); await shot('4-home'); ok('家具搬進來', await F('!!FRM.fur&&UI.dlg')); await ev(() => G.talk()); await fade(); ok('屋後的園子', await st() == 7, await ev(() => G.task()));

    /* 園子：按住 E 只重複同一種活 */
    const hold = await ev(() => { G.cell(0); const k = __ev('FRM.cells.slice(0,6).map(c=>c.k).join()'); G.key('KeyE'); adv(1.6); for (const i of [1, 2, 3, 4, 5]) { G.cell(i); adv(2.6); } G.key('KeyE', 'keyup'); adv(.5); return [k, __ev('FRM.cells.slice(0,6).map(c=>c.k).join()'), G.st()]; }); ok('按住 E 一路割過去，清好的地不會被翻掉', !/6/.test(hold[1].replace(/7/g, '')) && hold[1].split(',').every(k => k >= 5) && hold[2] == 8, hold[0] + ' → ' + hold[1]);
    const till = await ev(() => { let n = 0; for (let i = 0; i < 6 && n < 4; i++) if (__ev(`FRM.cells[${i}].k`) == 5) { G.cell(i); G.press(); n++; } for (let i = 6; i < 24 && n < 4; i++) { const k = __ev(`FRM.cells[${i}].k`); if (k == 0) { G.cell(i); G.press(); G.press(); n++; } } return __ev('FRM.cells.filter(c=>c.k==6).length'); }); await ev(() => adv(.3)); ok('翻土', till >= 4 || await st() == 9, till + ' 格'); await shot('5-field');
    const sow = await ev(() => { const L = __ev('FRM.cells.map((c,i)=>c.k==6?i:-1).filter(i=>i>=0)').slice(0, 4); L.forEach((i, n) => { G.cell(i); if (n == 3) { dispatchEvent(new WheelEvent('wheel', { deltaY: 100 })); adv(.2); } G.press(); }); window.__sown = L; return [L.map(i => __ev(`FRM.cells[${i}].c`)).join(), G.st(), __ev('JSON.stringify(FRM.inv)')]; }); ok('種下四格，滾輪換種子', sow[0] == '0,0,0,1' && sow[1] == 10, sow[0]);
    await ev(() => { G.home(1.6, -6.5, 1.6, -8.2, .6); G.press(.8); }); await W(900); await ev(() => adv(2)); ok('在水井裝滿水瓶', await F('FRM.jar') == 12);
    await ev(() => { for (const i of __sown) { G.cell(i); G.press(); } }); await W(700); await ev(() => adv(.3)); ok('澆水', await F('FRM.jar') == 8 && await st() == 11 && await F(`__sown.every(i=>FRM.cells[i].w>hmT0())`)); await shot('6-wet');
    const old = await ev(() => { const L = __ev('FRM.cells.slice(0,24).map((c,i)=>c.k==4||c.k==7&&c.u&&gdF(c,hmT0())>=1?i:-1).filter(i=>i>=0)'); for (const i of L.slice(0, 2)) { G.cell(i); for (let n = 0; n < 4 && !(__ev(`FRM.cells[${i}].k`) == 7 && __ev(`gdF(FRM.cells[${i}],hmT0())`) < 1); n++) G.press(); } return [L.length, __ev('FRM.inv.lek||0')]; }); ok('收成草底下的韭菜', old[0] > 1 && old[1] >= 2, old[1] + ' 份');
    await ev(() => { G.home(-3, -8.5, -3.6, -10.1, .5); G.press(.4); }); ok('打開寄賣箱', await F('open') == 'box'); await shot('7-box'); await ev(() => document.querySelector('#p-box button.main').click()); await W(500); await ev(() => { __ev('hide()'); adv(.6); }); ok('放進寄賣箱', await st() == 12 && await F('FRM.box.lek') >= 2 && !await F('FRM.inv.lek')); await W(600);
    await ev(() => { const [x, z] = __ev('[PT.x-HOM.x,PT.z-HOM.z]'); G.home(x - .2, z + 2.3, x, z, 1.5); G.press(.2); G.talk(); }); await W(1200); await ev(() => adv(.5)); ok('牧師說歡迎你，同工', await st() == 13 && await F('FRM.m') == 20); await shot('8-welcome');

    /* 重新整理：都還在 */
    const snap = 'JSON.stringify({a:FRM.st,i:FRM.inv,m:FRM.m,j:FRM.jar,b:FRM.box,t:FRM.bt,f:FRM.fur,ch:FRM.ch,c:FRM.cells.map(c=>c.k<7?[c.k,c.hp||0]:[7,c.c,Math.round(c.g),c.w])})'; await ev(() => __ev('fmSave()')); const A = await F(snap);
    await p.reload(); await into(q); await tools(); ok('重新整理以後，進度一樣', await F(snap) == A); ok('回來從自己家開始', await F('Math.hypot(pos.x-HOM.x,pos.z-HOM.z)<20'), await ev(() => document.getElementById('where').textContent));
    await p.evaluate(async () => { for (let i = 0; i < 1200 && !__ev('HM.on'); i++) await new Promise(r => setTimeout(r, 50)); adv(1); }); ok('屋子還是整理好的樣子', await F('HMI.visible&&HMO.tn.visible&&!HMO.rb.visible&&HMU.uHl.value>.9&&HMO.f0.visible'));

    /* 時間往前：韭菜四小時、天亮前收寄賣箱 */
    const grow = await ev(() => { const L = __ev('FRM.cells.map((c,i)=>c.k==7&&c.c==0&&c.w>hmT0()?i:-1).filter(i=>i>=0)'); __ev('FRM.sk=(FRM.sk||0)+4.2*HRS;HM.skip=FRM.sk;settle();gdDraw();fmHud()'); const r = L.filter(i => __ev(`gdF(FRM.cells[${i}],hmT0())`) >= 1).length, t = G.task(); G.cell(L[0]); G.press(); return [L.length, r, t, __ev('FRM.inv.lek||0'), __ev(`gdF(FRM.cells[${L[0]}],hmT0())`), __ev(`FRM.cells[${L[0]}].k`)]; }); ok('韭菜四小時就熟，割了還會再長', grow[0] >= 3 && grow[1] == grow[0] && grow[3] == 1 && grow[4] < .3 && grow[5] == 7, grow[2]); await shot('9-ripe');
    const dry = await ev(() => { const c = 23; __ev(`FRM.cells[${c}]={k:7,c:4,g:0,u:hmT0(),w:hmT0()+WETT}`); __ev('FRM.sk+=40*HRS;HM.skip=FRM.sk'); const a = __ev(`gdF(FRM.cells[${c}],hmT0())`); __ev('FRM.sk+=40*HRS;HM.skip=FRM.sk'); const b = __ev(`gdF(FRM.cells[${c}],hmT0())`); __ev('settle();gdDraw();fmHud()'); return [a, b, __ev('FRM.pay'), G.task()]; }); ok('忘了澆水只會停著，不會枯', dry[0] == dry[1] && dry[0] > .2 && dry[0] < .4, '小麥長到 ' + (dry[0] * 100).toFixed(0) + '%'); ok('天亮以後寄賣箱裡有錢', dry[2] >= 12, dry[3]);
    await ev(() => { G.home(-3, -8.5, -3.6, -10.1, .5); G.press(.4); }); ok('拿到錢', await F('FRM.m') == 20 + dry[2] && !await F('FRM.pay'), await F('FRM.m') + '');
    await ev(() => { __ev('at_(-90.6,12.4,-Math.PI/2+.1,.05)'); adv(.6); __ev('near()'); G.press(.2); G.talk(); adv(.3); }); ok('種子攤', await F('open') == 'shop'); await shot('10-shop'); const m0 = await F('FRM.m'); await ev(() => document.querySelectorAll('#p-shop .it button')[2].click()); ok('買一包種子', await F('FRM.m') == m0 - 10 && await F('FRM.inv.s1') >= 1); await ev(() => { __ev('hide()'); adv(.3); });
    { const b = await ev(() => { __ev('give("lek",3,1);give("stone",1,1)'); return G.bag('lek'); }); await shot('11-bag'); ok('收成也在背包裡，六樣工具都齊了', b.on && b.fit && !b.none && /lek\d/.test(b.have) && /key/.test(b.have), b.have + '　' + b.text); await ev(() => G.unbag()); }
    ok('對話都在畫面裡', !await ev(() => G.over), await ev(() => G.over || ''));

    const miss = (await untranslated(p)).filter(s => !/^[\d{]/.test(s)); ok('這個語言的字都翻好了', !miss.length, miss.slice(0, 8).join('｜')); ok('沒有程式錯誤或壞掉的檔案', !errors.length, errors.slice(0, 5).join('\n'));
  } catch (e) { bad++; console.log('✗ ' + (e.stack || e)); }
  console.log(bad ? `\n有 ${bad} 個問題` : '\n全部通過'); S.close?.(); process.exit(bad ? 1 : 0);
})();
