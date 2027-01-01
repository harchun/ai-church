/* ---------- 連線 ---------- */
(async()=>{
  const use=async n=>{try{return await CL()?.use(n)??null}catch{return null}};
  const slow=setTimeout(()=>{state='還沒連上禱告牆，請稍候，或確認已登入 Claude。';draw()},10000);
  use('room').then(room=>{if(!room)return;room.onPeers(c=>peersUpd(c.peers),()=>peersUpd([]));let p='';setInterval(()=>{const w=where();if(!w)return;const s=JSON.stringify(w);if(s!=p){p=s;room.presence(w).catch(()=>{})}},120)});
  const [d,user]=await Promise.all([use('db'),use('user')]);
  if(!d){clearTimeout(slow);state='登入 Claude 之後，就能在這裡讀到大家寫的禱告。';draw();return}
  db=d;try{uid=await user?.id()??null;}catch{}
  drawPosts();
  const bad=()=>{clearTimeout(slow);state='連線中斷，請重新整理頁面。';draw();toast(state)};
  if(uid)db.collection('data/users/'+uid).onSnapshot(s=>{mine=new Map(s.docs.map(x=>[x.id,x.data()]));draw();drawPosts()},()=>{});
  db.collection('prayers').orderBy('at','desc').limit(300).onSnapshot(s=>{if(!s.metadata.fromCache){clearTimeout(slow);state='湖邊還沒有燈。你可以點亮第一盞。'}prayers=rows(s);draw()},bad);
  db.collection('replies').onSnapshot(s=>{replies=rows(s);draw()},()=>{});
  db.collection('amens').onSnapshot(s=>{amens=rows(s);draw()},()=>{});
  db.collection('posts').orderBy('at','desc').limit(100).onSnapshot(s=>{posts=rows(s);drawPosts()},()=>{});
})();
}
