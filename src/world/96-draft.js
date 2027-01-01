/* ---------- 保留未送出的文字 ---------- */
const fields=['ptext','pname','pcat','pkind','stitle','stext'];
const boot=d=>{for(const i of fields)if(d&&typeof d[i]=='string'&&d[i])$(i).value=d[i];form();drawPosts();draw()};
try{const hot=SITE?SITE.hot:window.claude?.hot;hot?.snapshot?.(()=>Object.fromEntries(fields.map(i=>[i,$(i).value])));hot?.ready?hot.ready(boot):boot(hot?.data)}catch{boot()}

