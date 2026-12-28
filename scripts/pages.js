// GitHub Pages 用的成品：site/ 加上代禱牆的連線 → dist/
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..'), OUT = path.join(R, 'dist');
fs.rmSync(OUT, { recursive: true, force: true }); fs.cpSync(path.join(R, 'site'), OUT, { recursive: true });
fs.copyFileSync(path.join(R, 'src/pages/backend.js'), path.join(OUT, 'backend.js'));
const tag = '<script src="i18n.js"></script>';
for (const f of ['index.html', 'world.html']) { const p = path.join(OUT, f), s = fs.readFileSync(p, 'utf8'); if (s.split(tag).length != 2) throw Error(f + ' 找不到 i18n.js 那一行'); fs.writeFileSync(p, s.replace(tag, '<script src="backend.js"></script>\n' + tag)); }
console.log('dist/ 好了');
