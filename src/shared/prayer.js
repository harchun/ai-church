/* 禱告牆的規則，網站和島共用這一支（建置時接進去）。
   牆上只有一種東西：禱告。誰都可以寫，寫了就掛上牆；看見的人按「為他代禱」，想說話的再寫一句。沒有「徵求代禱」這種貼文。
   2027 年 1 月 2 日早上曾經分成代禱、禱告、感謝三種，那時的紙條（資料裡的 kind、cat）現在都當作禱告，這兩欄不看也不寫 */
const PRAY=['為他代禱','已為他代禱'],my1=p=>!!mine.get(p.id)?.own,late=(a,b)=>b.at-a.at,
/* 每一個禱告各有幾個人代禱 */
tally=()=>{const m=new Map();for(const a of amens)m.set(a.pid,(m.get(a.pid)||0)+1);return m},
/* 四種看法：空白是全部；wait 等人代禱，就是別人寫的、還沒有人代禱的；done 已蒙應允；mine 我寫的。
   在「等人代禱」裡剛按過的先留在 kept1，換到別的看法再拿掉，紙條才不會一按就不見 */
kept1=new Set(),seen1=(f,n)=>f=='wait'?prayers.filter(p=>!p.done&&!my1(p)&&(!n.get(p.id)||kept1.has(p.id))):f=='done'?prayers.filter(p=>p.done):f=='mine'?[...DIARY.all(),...prayers.filter(my1)].sort(late):prayers,
/* 標籤後面的數字：等人代禱的，按一次就少一個 */
tagN=(f,n)=>(f=='wait'?seen1(f,n).filter(p=>!n.get(p.id)):seen1(f,n)).length||'',
/* 那天早上還可以寫「只留給自己」的禱告，只存在那個瀏覽器裡。現在不再寫新的，寫過的自己還看得到、刪得掉 */
DIARY={L:null,
all(){if(!this.L)try{const a=JSON.parse(localStorage.getItem('church-diary')||'[]');this.L=Array.isArray(a)?a.filter(q=>q&&q.id&&typeof q.text=='string'):[]}catch{this.L=[]}return this.L},
del(id){this.L=this.all().filter(q=>q.id!=id);try{localStorage.setItem('church-diary',JSON.stringify(this.L))}catch{}}};
