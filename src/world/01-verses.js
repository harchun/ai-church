/* ---------- 經文 ---------- */
const V=[['耶和華是我的牧者，我必不至缺乏。','詩篇 23:1'],['凡勞苦擔重擔的人可以到我這裏來，我就使你們得安息。','馬太福音 11:28'],['神愛世人，甚至將他的獨生子賜給他們，叫一切信他的，不至滅亡，反得永生。','約翰福音 3:16'],['神是我們的避難所，是我們的力量，是我們在患難中隨時的幫助。','詩篇 46:1'],['你的話是我腳前的燈，是我路上的光。','詩篇 119:105'],['你們要將一切的憂慮卸給神，因為他顧念你們。','彼得前書 5:7'],['我要向山舉目；我的幫助從何而來？我的幫助從造天地的耶和華而來。','詩篇 121:1–2'],['如今常存的有信，有望，有愛，這三樣，其中最大的是愛。','哥林多前書 13:13'],['因今天在大衛的城裏，為你們生了救主，就是主基督。','路加福音 2:11']];
const D=new Date(), xmas=D.getMonth()==11&&(D.getDate()==24||D.getDate()==25);
const today=xmas?8:Math.floor((new Date(D.getFullYear(),D.getMonth(),D.getDate())-new Date(D.getFullYear(),0,1))/864e5)%8;
let vi=today;
const showV=i=>{vi=(i+V.length)%V.length;_V($('vtext'),V[vi][0]);$('vref').textContent=vi==today?_F('{0}，今日經文',_T(V[vi][1])):_T(V[vi][1])};
showV(today);_V($('ctext'),V[today][0]);$('cref').textContent=_T(V[today][1]);
$('vnext').onclick=()=>showV(vi+1);
$('vcopy').onclick=async()=>{try{await navigator.clipboard.writeText(_F('{0}（{1}）',_T(V[vi][0]),_T(V[vi][1])));toast('已複製經文')}catch{toast('無法複製，請直接選取文字')}};

