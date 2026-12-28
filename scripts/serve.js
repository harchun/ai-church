// 本機看網站：npm start，再用瀏覽器打開印出來的網址
// 只用 Node 內建的東西。支援片段讀取（Range），影片和音樂才能拖動
const http = require('http'), fs = require('fs'), path = require('path');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4' };

/* before(網址路徑, res)：回傳 true 表示已經自己回應了（檢查工具用） */
const serve = (root, port = 0, before) => new Promise((ok, no) => {
  root = path.resolve(root);
  const s = http.createServer((req, res) => {
    let p; try { p = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch { res.writeHead(400).end(); return; }
    if (p.endsWith('/')) p += 'index.html';
    if (before && before(p, res)) return;
    const f = path.join(root, p);
    if (!f.startsWith(root + path.sep)) { res.writeHead(403).end(); return; }
    fs.stat(f, (e, st) => {
      if (e || !st.isFile()) { res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' }).end('找不到 ' + p); return; }
      const h = { 'content-type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-cache', 'accept-ranges': 'bytes' };
      const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
      let a = 0, b = st.size - 1, code = 200;
      if (m && (m[1] || m[2])) {
        if (m[1]) { a = +m[1]; if (m[2]) b = Math.min(b, +m[2]); } else a = Math.max(0, st.size - +m[2]);
        if (a > b) { res.writeHead(416, { 'content-range': 'bytes */' + st.size }).end(); return; }
        code = 206; h['content-range'] = `bytes ${a}-${b}/${st.size}`;
      }
      h['content-length'] = Math.max(0, b - a + 1);
      res.writeHead(code, h);
      if (req.method == 'HEAD' || !st.size) { res.end(); return; }
      fs.createReadStream(f, { start: a, end: b }).on('error', () => res.destroy()).pipe(res);
    });
  });
  s.on('error', no); s.listen(port, '127.0.0.1', () => ok({ url: 'http://localhost:' + s.address().port + '/', close: () => { s.closeAllConnections?.(); s.close(); } }));
});
module.exports = serve;

if (require.main === module) (async () => {
  const root = path.join(__dirname, '..', process.argv[2] || 'site');
  for (let port = +(process.env.PORT || 8080), n = 0; ; port++, n++) {
    try { const s = await serve(root, port); console.log('AI教堂：' + s.url + '\n直接到島上：' + s.url + 'world.html\n按 Ctrl+C 結束'); return; }
    catch (e) { if (e.code != 'EADDRINUSE' || n > 20) throw e; }   // 埠號被占用就換下一個
  }
})();
