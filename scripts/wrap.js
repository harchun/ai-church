// 把程式裡的中文字串包進翻譯函式：'走進去' → tr('走進去')
// 經文、出處、物件的鍵、比對用的字串都保持原樣（顯示的地方另外處理）
const acorn = require('acorn'), walk = require('acorn-walk');

const CJK = /[\u3400-\u9fff]/, REF = /^\S+ \d+:\d+(?:[–-]\d+)?$/;
const verses = new Set(require('./packs.js').VERSES.filter(v => v[0] < 200).map(v => v[2]));   // 200 以後的是窗上、牆上刻的短句，照一般文字翻

module.exports = (src, { fn = 'tr', skip = () => false } = {}) => {
  const tree = acorn.parse(src, { ecmaVersion: 'latest', locations: true });
  const spots = [], done = [], left = [], code = n => src.slice(n.start, n.end);
  walk.fullAncestor(tree, (n, _, up) => {
    const p = up[up.length - 2];
    if (n.type == 'TemplateElement' && CJK.test(n.value.cooked || '')) return left.push(['template', n.loc.start.line + ' ' + n.value.cooked.slice(0, 120)]);
    if (n.type != 'Literal' || typeof n.value != 'string' || !CJK.test(n.value)) return;
    if (p.type == 'Property' && p.key === n && !p.computed) return left.push(['key', n.value]);
    if (p.type == 'CallExpression' && p.arguments[0] === n) {
      const c = code(p.callee);
      if (/^(tr|tf|I18N\.\w+)$/.test(c) || c == fn) return;
      if (/\.(replace|startsWith|includes|indexOf|test|split)$/.test(c)) return left.push([c.slice(-20), n.value]);
    }
    if (p.type == 'CallExpression' && /\.replace$/.test(code(p.callee))) return left.push(['replace2', n.value]);
    if (p.type == 'ConditionalExpression') {
      const g = up[up.length - 3];
      if (g?.type == 'CallExpression' && g.arguments[0] === p && /^tf$/.test(code(g.callee))) return;
    }
    if (p.type == 'BinaryExpression' && /^[=!]=/.test(p.operator)) return left.push(['cmp', n.value]);
    if (REF.test(n.value) || verses.has(n.value)) return left.push(['經文', n.value]);
    if (skip(n, up)) return left.push(['opt', n.value]);
    spots.push([n.start, n.end]);
    done.push([n.loc.start.line, n.value]);
  });
  let out = '', at = 0;
  for (const [a, b] of spots.sort((x, y) => x[0] - y[0])) { out += src.slice(at, a) + fn + '(' + src.slice(a, b) + ')'; at = b; }
  return { code: out + src.slice(at), done, left };
};
