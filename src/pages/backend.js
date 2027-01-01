/* GitHub Pages 版的禱告牆資料：做一個和 claude.ai 同樣用法的 window.claude，背後連到 server/worker.js。
   npm run pages 會把這支放進 dist/，claude.ai 版不會用到 */
if (!window.claude) (() => {
  const API = window.CHURCH_API || 'https://ai-church-prayers.z27195322.workers.dev', rand = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => b.toString(16).padStart(2, '0')).join('');
  /* 這個瀏覽器的鑰匙：有它才能刪自己寫的 */
  let key = ''; try { key = localStorage.getItem('church-key') || ''; } catch {}
  if (!/^[a-f0-9]{64}$/.test(key)) { key = rand(32); try { localStorage.setItem('church-key', key); } catch {} }
  const D = { v: 0, prayers: [], replies: [], amens: [], posts: [], mine: {} }, subs = new Set(); let ok = false, busy = null, timer = 0;
  const call = async (method, path, body) => {
    const c = new AbortController(), t = setTimeout(() => c.abort(), 8000);
    try {
      const r = await fetch(API + path, { method, signal: c.signal, headers: { 'x-key': key, ...(body ? { 'content-type': 'application/json' } : {}) }, body: body && JSON.stringify(body) }), d = await r.json();
      if (!r.ok) throw Object.assign(Error(d.error), { code: d.error }); return d;
    } finally { clearTimeout(t); }
  };
  const list = c => c.startsWith('data/users/') ? Object.entries(D.mine).map(([id, d]) => ({ id, data: () => d })) : D[c].map(({ id, ...d }) => ({ id, data: () => d }));
  const give = s => s.next({ docs: list(s.c), metadata: { fromCache: false } });
  const load = () => busy ||= (async () => {
    try { const d = await call('GET', '/state?v=' + D.v); const fresh = !ok || d.v != D.v; if (d.prayers) Object.assign(D, d); ok = true; if (fresh) for (const s of [...subs]) give(s); }
    catch { if (!ok) for (const s of [...subs]) s.error?.(Error('offline')); }
    finally { busy = null; }
  })();
  /* 看得到這一頁時，每 20 秒問一次有沒有新的 */
  const tick = async () => { clearTimeout(timer); if (!document.hidden && subs.size) await load(); clearTimeout(timer); timer = setTimeout(tick, 20000); };
  document.addEventListener('visibilitychange', () => { if (!document.hidden && subs.size) tick(); });
  const again = async () => { await busy; await load(); };
  const doc = p => {
    const i = p.lastIndexOf('/'), c = p.slice(0, i), id = p.slice(i + 1), own = c.startsWith('data/users/');
    return { id,
      set: async d => { if (own) { D.mine[id] = d; return; } await call('POST', `/${c}/${id}`, d); await again(); },
      update: async d => { await call('PATCH', `/${c}/${id}`, d); await again(); },
      delete: async () => { await call('DELETE', `/${c}/${id}`); await again(); } };
  };
  const collection = c => { const q = { where: () => q, orderBy: () => q, limit: () => q, doc: id => doc(c + '/' + (id || rand(10))),
    onSnapshot: (next, error) => { const s = { c, next, error }; subs.add(s); if (ok) setTimeout(() => subs.has(s) && give(s)); else tick(); return () => subs.delete(s); } }; return q; };
  window.claude = { use: async n => n == 'db' ? { collection, doc } : n == 'user' ? { id: async () => 'me', can: async () => true } : null };
})();
