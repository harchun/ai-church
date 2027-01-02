// 把 src/ 組成 site/：npm run build
//   src/i18n → site/i18n.js、site/l/*.js（十三個語言包，正體中文不需要）
//   src/web  → site/index.html、site/site.js
//   src/world → site/world.html
//   src/shared → 網站和島都用的程式
// site/a、site/s 裡的模型、貼圖、聲音、影片不經過這裡，直接就是成品
const fs = require('fs'), path = require('path'), vm = require('vm'), wrap = require('./wrap.js'), packs = require('./packs.js');
const R = path.join(__dirname, '..'), SRC = path.join(R, 'src'), OUT = process.env.OUT ? path.resolve(process.env.OUT) : path.join(R, 'site');
const read = f => fs.readFileSync(path.join(SRC, f), 'utf8'), list = (d, e) => fs.readdirSync(path.join(SRC, d)).filter(f => f.endsWith(e)).sort().map(f => d + '/' + f);
const write = (f, s) => { fs.mkdirSync(OUT, { recursive: true }); fs.writeFileSync(path.join(OUT, f), s); return (Buffer.byteLength(s) / 1024).toFixed(0) + ' KB'; };
// src/shared 裡的程式，網站和島都用：接在 /*PRAYER*/ 的地方，壓成一行，行號才不會跑掉
const shared = s => { if (s.split('/*PRAYER*/').length != 2) throw Error('找不到放共用程式的地方 /*PRAYER*/'); return s.replace('/*PRAYER*/', () => read('shared/prayer.js').replace(/\s*\n\s*/g, ' ').trim()); };
const check = (s, f) => new vm.Script(s, { filename: f });   // 語法有錯就在這裡停下來，不會寫出壞的檔案

/* 語言核心：時區代表城市的座標塞進去 */
const i18n = read('i18n/i18n.js').replace('/*TZ*/', () => read('i18n/tz.txt'));
check(i18n, 'i18n.js'); console.log('i18n.js   ', write('i18n.js', i18n));

/* 網站 */
const html = list('web', '.html').filter(f => /\/\d/.test(f)).map(read).join('').replace('<!--SPRITE-->', () => read('web/sprite.html').trim());
console.log('index.html', write('index.html', html));
let site = list('web', '.js').map(read).join('');
for (const [tag, f] of [['PINS', 'pins.json'], ['FILMS', 'films.json']]) {
  const re = new RegExp('/\\*' + tag + '\\*/.*?/\\*END\\*/', 's'); if (!re.test(site)) throw Error('網站程式裡找不到 ' + tag);
  site = site.replace(re, () => read('web/' + f).trim());
}
site = wrap(shared(site)).code; check(site, 'site.js'); console.log('site.js   ', write('site.js', site));

/* 島：src/world 的 js 照檔名順序接成同一支程式，共用同一個範圍 */
const js = shared(list('world', '.js').map(read).join('')), lineOf = js.split('\n');
const world = wrap(js, { fn: '_T', skip: (n, up) => {
  const l = lineOf[n.loc.start.line - 1];
  if (/MB 佈景|無計時/.test(l) || /^\s*(影|主|縮|光芒|暈|收)$/.test(n.value)) return true;                       // 除錯用的字
  if (/profG|PG_\.|pfBox|lfShow|LF\.|b0=await ms|say\('量第|^R\.sort\(\(a,b\)=>b\[0\]|^const C=\[\];R\.forEach|e==sky\?'天空'/.test(l)) return true;   // 量測工具
  if (/^scName=|scName=\(\)=>/.test(l)) return true;                                                             // 地名當識別字用，顯示時才翻
  if (/const w=scName\(\)\|\|/.test(l) && up.some(a => a.type == 'VariableDeclarator' && a.id.name && /^(w|zn)$/.test(a.id.name))) return true;
  if (/^const ZS=\{|^CTYL\.(hiName|name)=|^const GTN=|^const homNm=/.test(l)) return true;
  return /look1='自然'|lookTo\('自然'\)/.test(l) && n.value == '自然';
} }).code;
check(world, 'world.js'); console.log('world.html', write('world.html', read('world/page.html').replace('/*APP*/', () => world)));

/* 語言包 */
console.log('l/*.js     ', packs(path.join(OUT, 'l')), '種語言');
