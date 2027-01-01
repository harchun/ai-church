/* 禱告牆上的三種話，網站和島共用這一支（建置時接進去）：
   ask 代禱：為別人求，或請大家為你求　pray 禱告：把自己的話對神說　thank 感謝：說出神已經做的事
   以前存的資料沒有 kind：類別是「感謝」的算感謝，其他都算代禱 */
const KINDS=['ask','pray','thank'],kindOf=p=>KINDS.includes(p.kind)?p.kind:p.cat=='感謝'?'thank':'ask',
KN={ask:'代禱',pray:'禱告',thank:'感謝'},
/* 寫的時候：說明、問句、輸入框裡的提示 */
KT={ask:['為別人求，或請大家為你求。','想請大家為誰、為什麼事代禱？','例如：請為我媽媽星期三的手術代禱'],
pray:['把自己的話對神說。','想對神說什麼？','用自己的話就好，說不完整也沒關係'],
thank:['說出神已經做的事。','想為什麼事感謝神？','例如：手術順利，謝謝神，也謝謝為我代禱的人']},
/* 別人看到時可以按的：代禱的為他求，禱告的同心說阿們，感謝的一起感謝 */
KB={ask:['我為你代禱','已為你代禱'],pray:['同心說阿們','已同心說阿們'],thank:['一起感謝','已一起感謝']},
/* 只留給自己的禱告：只存在這個瀏覽器裡，從來不送出去 */
DIARY={L:null,ok:true,
all(){if(!this.L)try{const a=JSON.parse(localStorage.getItem('church-diary')||'[]');this.L=Array.isArray(a)?a.filter(q=>q&&q.id&&typeof q.text=='string'):[]}catch{this.L=[];this.ok=false}return this.L},
save(){try{localStorage.setItem('church-diary',JSON.stringify(this.L));this.ok=true}catch{this.ok=false}},
add(text){const q={id:'me'+Date.now().toString(36)+Math.random().toString(36).slice(2,8),text,at:Date.now(),kind:'pray',me:1};this.L=[q,...this.all()].slice(0,500);this.save();return q},
del(id){this.L=this.all().filter(q=>q.id!=id);this.save()}};
