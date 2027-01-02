// 語言包：src/i18n 裡的文字 → site/l/<語言>.js
//   tr/<語言>.txt      介面文字，每行「編號|文字」，zh-Hant 是原文
//   verses/<語言>.txt  經文，每行「編號|文字」；zh-Hant 是「編號|出處|經文」，沒有經文的只用到出處
const fs = require('fs'), path = require('path'), OpenCC = require('opencc-js');
const S = path.join(__dirname, '../src/i18n/'), read = f => JSON.parse(fs.readFileSync(S + f, 'utf8'));
const zhOnly = read('strings-zh-only.json'), alias = read('verse-alias.json'), books = read('book-names.json'), psalm = read('psalm-names.json');
const table = f => { const D = {}; for (const s of fs.readFileSync(S + f + '.txt', 'utf8').split('\n')) { const m = /^(\d+)\|(.*)$/.exec(s); if (m) D[m[1]] = m[2]; } return D; };
const lines = l => table('tr/' + l);

const strings = []; for (const [i, s] of Object.entries(lines('zh-Hant'))) strings[i] = s;   // 沒用到的編號就空著
/* [編號, 出處, 經文] */
const CITED = Object.entries(table('verses/zh-Hant')).map(([i, s]) => { const k = s.indexOf('|'); return [+i, s.slice(0, k), s.slice(k + 1)]; }), VERSES = CITED.filter(v => v[2]);
const ZH = books['zh-Hant'], REF = new RegExp('^(' + [...ZH].sort((a, b) => b.length - a.length).join('|') + ') (\\d+):(\\d+)(?:[–-](\\d+))?$');
const parse = r => { const m = REF.exec(r.trim()); return m && [ZH.indexOf(m[1]), +m[2], +m[3], +(m[4] || m[3])]; };

/* 各譯本的章節編號不完全一樣：德文、法文、俄文的詩篇把標題算一節等等 */
const locate = (l, b, c, v) => {
  if (b == 18) {
    if (['de', 'fr', 'ru'].includes(l) && [46, 42, 4, 5, 19].includes(c)) v++;
    if (['de', 'fr', 'ru'].includes(l) && c == 52) v += 2;   // 標題佔兩節
    if (l == 'ru' && c >= 10 && c <= 147) c--;
  }
  if (b == 26 && ['de', 'ru'].includes(l) && c == 4) { if (v <= 3) { c = 3; v += 30; } else v -= 3; }
  if (b == 17 && ['es', 'fr'].includes(l) && c == 38 && v >= 39) { c = 39; v -= 38; }
  return [b, c, v];
};
/* 書名＋章的標示，直接用各語言的書名組出來 */
const RANGES = [['創世記 6–9 章', 0, '6–9'], ['出埃及記 20 章', 1, '20'], ['出埃及記 14 章', 1, '14'], ['出埃及記 15 章', 1, '15'], ['出埃及記 25–40 章', 1, '25–40'], ['創世記 11 章', 0, '11'], ['但以理書 4 章', 26, '4']];

/* 法文的標點前面要有不斷行的空格 */
const frenchSpace = x => x.replace(/ ([;!?])/g, '\u202f$1').replace(/ ([:»])/g, '\u00a0$1').replaceAll('« ', '«\u00a0');

/* 簡體中文：轉字之後，再換成大陸的用詞 */
const WORDS = [['重新整理', '刷新'], ['网路', '网络'], ['搜寻', '搜索'], ['连结', '链接'], ['登入', '登录'], ['连线中断', '连接中断'], ['正在连线', '正在连接'], ['连上线', '连上网'], ['没有载入', '没有加载'], ['滑鼠', '鼠标'], ['选单', '菜单'], ['全萤幕', '全屏'], ['装置', '设备'], ['解析度', '分辨率'], ['设定', '设置'], ['字型', '字体'], ['线上教会', '在线教会'], ['开启声音', '打开声音'], ['个人资料', '个人信息'], ['取样', '采样'], ['帐号', '账号'], ['手把', '手柄'], ['公分', '厘米'], ['公尺', '米'], ['社群版', '社区版'], ['桌机版', '桌面版'], ['身分证字号', '身份证号码'], ['电子邮件', '电子邮箱'], ['分页', '标签页']];
const toHans = OpenCC.Converter({ from: 't', to: 'cn' });
const quotes = x => x.replaceAll('「', '“').replaceAll('」', '”').replaceAll('『', '‘').replaceAll('』', '’');
const hans = x => { x = x.replace(/著(?!作)/g, '着'); for (const [a, b] of WORDS) x = x.replaceAll(a, b); return x; };

const pack = l => {
  if (l == 'zh-Hans') {
    const t = {}, q = {};
    for (const k of [...strings.filter(Boolean), ...zhOnly]) t[k] = quotes(hans(toHans(k)));
    for (const [, , k] of VERSES) q[k] = quotes(toHans(k));
    for (const k in alias) q[k] = quotes(toHans(k));
    return { bn: ZH.map(b => toHans(b)), t, q };
  }
  const T = {}, N = books[l], A = table('verses/' + l), ja = l == 'ja';
  if (l != 'en') for (const [i, v] of Object.entries(lines('en'))) if (strings[i]) T[strings[i]] = v;   // 還沒翻的先用英文頂著
  for (const [i, v] of Object.entries(lines(l))) if (strings[i]) T[strings[i]] = l == 'fr' ? frenchSpace(v) : v;
  for (const [k, b, c] of RANGES) T[k] = N[b] + ' ' + c;
  const q = {}; for (const [i, , k] of VERSES) if (i in A) q[k] = A[i]; for (const k in alias) q[k] = A[alias[k]];
  const n = {};
  for (const r of new Set(CITED.map(v => v[1]))) {
    const [b, c, v, w] = parse(r), x = locate(l, b, c, v), y = locate(l, b, c, w);
    if (x[0] != b || x[1] != c || x[2] != v) n[r] = [...x, w != v ? y[2] : 0];
  }
  T['、'] = ja ? '、' : l == 'th' ? ' ' : ', ';
  T['{0}（{1}）'] = ja ? '{0}（{1}）' : l == 'ko' ? '{0}({1})' : '{0} ({1})';
  T['{0}，{1}'] = ja ? '{0}、{1}' : l == 'th' ? '{0} {1}' : '{0}, {1}';
  const P = { bn: N, t: T, q };
  if (Object.keys(n).length) P.n = Object.fromEntries(Object.entries(n).sort(([a], [b]) => a < b ? -1 : 1));
  if (psalm[l]) P.ps = psalm[l];
  if (l == 'de') P.sep = ',';
  return P;
};

const ALL = ['zh-Hans', 'en', 'ja', 'ko', 'es', 'pt', 'fr', 'de', 'it', 'ru', 'vi', 'th', 'fil'];
module.exports = out => { fs.mkdirSync(out, { recursive: true }); for (const l of ALL) fs.writeFileSync(path.join(out, l + '.js'), 'window.I18N_PACK=' + JSON.stringify(pack(l)) + ';\n'); return ALL.length; };
Object.assign(module.exports, { strings, zhOnly, table, lines, ALL, VERSES });
