// 代禱牆的伺服器（Cloudflare Workers ＋ D1）。網頁端是 src/pages/backend.js
//   GET    /state?v=版本     全部資料；版本沒變就只回版本號，省讀取量
//   POST   /<集合>/<編號>    新增　　PATCH /prayers/<編號> 改「已蒙應允」　　DELETE /<集合>/<編號> 刪除
// 禱告牆上有三種：kind 是 ask 代禱、pray 禱告、thank 感謝；空白是分開之前寫的
// 只留給自己的禱告不會送到這裡來
// 每個瀏覽器有一把自己產生的鑰匙，這裡只存它的雜湊，用來認出哪些是自己寫的
const ORIGINS = ['https://harchun.github.io'], MIN = 6e4, DAY = 864e5;
const FIELDS = { prayers: { text: 600, name: 20, kind: 5, cat: 10 }, replies: { text: 300 }, posts: { title: 40, text: 4000 }, amens: {} };
const LIMIT = { write: [12, 60], amen: [60, 400] };   // 同一個網路位址：每十分鐘、每天最多幾次

const hex = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map(b => b.toString(16).padStart(2, '0')).join('');
const phone = n => (n.match(/\+?\d[\d\s().-]{6,}\d/g) || []).some(m => { const d = m.replace(/\D/g, '').length; return m[0] == '+' ? d >= 8 && d <= 15 : /^(19|20)\d\d[.\-\s]\d/.test(m) ? false : m[0] == '0' ? d >= 9 && d <= 12 : d >= 10 && d <= 12; });
const personal = t => { const n = t.normalize('NFKC'); return /https?:|www\.|line\.me/i.test(n) || /[\w.+-]+@[\w-]+\.\w/.test(n) || phone(n) || /(^|[^A-Za-z0-9])[A-Za-z][1289]\d{8}(?!\d)/.test(n); };
class No extends Error { constructor(status, code) { super(code); this.status = status; } }

const state = async (db, me, v) => {
  const now = (await db.prepare("SELECT n FROM meta WHERE k='v'").first()).n;
  if (v == now) return { v: now };
  const recent = 'SELECT id FROM prayers ORDER BY at DESC LIMIT 300', Q = [
    db.prepare('SELECT id,text,name,kind,cat,at,done FROM prayers ORDER BY at DESC LIMIT 300'),
    db.prepare(`SELECT id,pid,text,at FROM replies WHERE pid IN (${recent}) ORDER BY at DESC LIMIT 3000`),
    db.prepare(`SELECT id,pid FROM amens WHERE pid IN (${recent}) LIMIT 10000`),
    db.prepare('SELECT id,title,text,at FROM posts ORDER BY at DESC LIMIT 100')];
  if (me) Q.push(db.prepare('SELECT id FROM prayers WHERE owner=?1 UNION ALL SELECT id FROM replies WHERE owner=?1 UNION ALL SELECT id FROM posts WHERE owner=?1').bind(me), db.prepare('SELECT id,pid FROM amens WHERE owner=?').bind(me));
  const [prayers, replies, amens, posts, own, amen] = (await db.batch(Q)).map(r => r.results), mine = {};
  for (const r of own || []) mine[r.id] = { own: true };
  for (const r of amen || []) mine[r.pid] = { ...mine[r.pid], amen: r.id };
  return { v: now, prayers: prayers.map(p => ({ ...p, done: !!p.done })), replies, amens, posts, mine };
};

/* 限制次數。網路位址先跟密語、日期混在一起再雜湊，不留原本的位址，一天後刪掉 */
const allow = async (db, env, ip, kind) => {
  const t = Date.now(), who = (await hex(env.SALT + '|' + Math.floor(t / DAY) + '|' + ip)).slice(0, 32);
  const r = await db.prepare('SELECT COUNT(*) d, SUM(at>?) m FROM hits WHERE who=? AND kind=? AND at>?').bind(t - 10 * MIN, who, kind, t - DAY).first();
  if (r.m >= LIMIT[kind][0] || r.d >= LIMIT[kind][1]) throw new No(429, 'too_many');
  await db.batch([db.prepare('INSERT INTO hits VALUES(?,?,?)').bind(who, kind, t), db.prepare('DELETE FROM hits WHERE at<?').bind(t - DAY)]);
};

const write = async (req, env, c, id, me) => {
  const db = env.DB, bump = db.prepare("UPDATE meta SET n=n+1 WHERE k='v'");
  if (!me) throw new No(401, 'no_key');
  if (!FIELDS[c] || !/^[a-z0-9]{16,32}$/.test(id || '')) throw new No(400, 'bad_request');
  if (req.method == 'DELETE') {
    /* 只能刪自己寫的；代禱的主人可以連底下的回應一起刪 */
    const S = c == 'prayers'
      ? [['DELETE FROM replies WHERE pid=?1 AND EXISTS(SELECT 1 FROM prayers WHERE id=?1 AND owner=?2)'], ['DELETE FROM amens WHERE pid=?1 AND EXISTS(SELECT 1 FROM prayers WHERE id=?1 AND owner=?2)'], ['DELETE FROM prayers WHERE id=?1 AND owner=?2']]
      : [[`DELETE FROM ${c} WHERE id=?1 AND (owner=?2${c == 'posts' ? '' : ` OR EXISTS(SELECT 1 FROM prayers p WHERE p.id=${c}.pid AND p.owner=?2)`})`]];
    const r = await db.batch([...S.map(([q]) => db.prepare(q).bind(id, me)), bump]);
    if (!r[S.length - 1].meta.changes && await db.prepare(`SELECT 1 x FROM ${c} WHERE id=?`).bind(id).first()) throw new No(403, 'permission_denied');
    return;
  }
  const raw = await req.text(); if (raw.length > 20000) throw new No(413, 'too_long');
  let b; try { b = JSON.parse(raw); } catch { throw new No(400, 'bad_request'); }
  if (!b || typeof b != 'object') throw new No(400, 'bad_request');
  if (req.method == 'PATCH' && c == 'prayers') {
    const r = await db.batch([db.prepare('UPDATE prayers SET done=? WHERE id=? AND owner=?').bind(b.done ? 1 : 0, id, me), bump]);
    if (!r[0].meta.changes) throw new No(403, 'permission_denied'); return;
  }
  if (req.method != 'POST') throw new No(405, 'bad_request');
  const o = {};
  for (const [k, max] of Object.entries(FIELDS[c])) {
    o[k] = typeof b[k] == 'string' ? b[k].trim() : '';
    if (o[k].length > max) throw new No(400, 'too_long'); if (!o[k] && /text|title/.test(k)) throw new No(400, 'empty');
  }
  if (c == 'prayers' && !/^(ask|pray|thank)?$/.test(o.kind)) throw new No(400, 'bad_request');
  if (personal(Object.values(o).join(' '))) throw new No(400, 'personal');
  if (c == 'replies' || c == 'amens') { if (typeof b.pid != 'string' || !await db.prepare('SELECT 1 x FROM prayers WHERE id=?').bind(b.pid).first()) throw new No(404, 'not_found'); o.pid = b.pid; }
  await allow(db, env, req.headers.get('cf-connecting-ip') || '', c == 'amens' ? 'amen' : 'write');
  if (c != 'amens') o.at = Date.now();
  const K = ['id', 'owner', ...Object.keys(o)];
  await db.batch([db.prepare(`INSERT OR IGNORE INTO ${c}(${K}) VALUES(${K.map(() => '?')})`).bind(id, me, ...Object.values(o)), bump]);
};

export default {
  async fetch(req, env) {
    const origin = req.headers.get('origin') || '', H = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', vary: 'origin' };
    if (ORIGINS.includes(origin)) Object.assign(H, { 'access-control-allow-origin': origin, 'access-control-allow-methods': 'GET,POST,PATCH,DELETE', 'access-control-allow-headers': 'content-type,x-key', 'access-control-max-age': '86400' });
    if (req.method == 'OPTIONS') return new Response(null, { status: 204, headers: H });
    const send = (d, status = 200) => new Response(JSON.stringify(d), { status, headers: H });
    try {
      const u = new URL(req.url), [, c, id] = u.pathname.split('/'), key = req.headers.get('x-key') || '', me = /^[a-f0-9]{64}$/.test(key) ? await hex(key) : '';
      if (req.method == 'GET') return c == 'state' ? send(await state(env.DB, me, u.searchParams.get('v'))) : send({ error: 'not_found' }, 404);
      if (!ORIGINS.includes(origin)) throw new No(403, 'permission_denied');
      await write(req, env, c, id, me); return send({ ok: true });
    } catch (e) { if (e instanceof No) return send({ error: e.message }, e.status); console.error(e); return send({ error: 'unavailable' }, 503); }
  },
};
