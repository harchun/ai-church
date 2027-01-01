// 拍島上的一個地方
//   node tools/shot.js 地方 [時辰] [語言] [檔名]
//   例：node tools/shot.js chapel dusk zh-TW church.png
//   地方：不寫就會列出來。也可以給座標「x,z,方向」（公尺；北邊是 -z；方向是弧度，0 朝北）
//   想從空中拍：「x,y,z>x,y,z」（鏡頭在哪裡 > 看哪裡），FOV 環境變數可以改視角
//   時辰：dawn 清晨、noon 白天、dusk 黃昏、night 夜晚　　W、H 環境變數可以改大小
const { start, island, paint } = require('./lib.js');
(async () => {
  const [at, tod = 'noon', lang = 'zh-TW', out = (at || '').replace(/[^\w.-]+/g, '_') + '_' + tod + '.png'] = process.argv.slice(2), S = await start(), air = (at || '').includes('>') && at.split('>').map(q => q.split(',').map(Number));
  try {
    const { p, errors } = await island(S, { width: +(process.env.W || 1280), height: +(process.env.H || 720), lang });
    const spots = await p.evaluate(() => Object.keys(__ev('spots')));
    if (!at || !air && !/^-?[\d.]+,/.test(at) && !spots.includes(at)) { console.log('可以去的地方：' + spots.join('、')); return; }
    await p.evaluate(([at, tod, xy, air]) => {
      window.NODRAW = 0; __ev(`I18N.tod=()=>'${tod}';setTod('${tod}',1)`); window.NODRAW = 1;   // 反光用的天空要真的畫出來
      if (air) { window.__cam = [air[0], air[1], air[2]]; __ev(`pos.x=${air[1][0]};pos.z=${air[1][2]}`); document.body.classList.add('cine'); }
      else if (xy) { const [x, z, a = 0] = at.split(',').map(Number); __ev(`pos.x=${x};pos.z=${z};yaw=${a};pitch=0`); } else __ev(`go(spots['${at}'].at)`);
      __ev('snap=true'); adv(1.5);
    }, [at, tod, /^-?[\d.]+,/.test(at), air && [...air, +(process.env.FOV || 50)]]);
    await p.waitForTimeout(6000); await p.evaluate(() => adv(1)); await paint(p);   // 等走近才載入的東西
    await p.screenshot({ path: out, timeout: 300000 });
    console.log('存好了：' + out); errors.forEach(e => console.log('✗', e));
  } finally { await S.close(); }
})();
