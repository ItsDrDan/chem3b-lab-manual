"""Turns a student manual .docx into the source files of this edition (src/*.js, fig/, alt.json, toc.json).
Usage: python3 tools/import_docx.py manual.docx          Then check with: node build.js && python3 tools/same_docx.py manual.docx out/manual.docx
It OVERWRITES src/, so use it only to take in a whole new version, before hand edits. Never run it on the Instructor Edition."""
import sys, json, re, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from read_docx import Doc
ROOT = pathlib.Path(__file__).resolve().parent.parent; KINDS = json.load(open(ROOT/'kinds.json'))
FONT = {'Hadassah Friedlaender': 'HF', 'Times New Roman': 'TNR'}
def js(x):
    if isinstance(x, Raw): return x.s
    if isinstance(x, str): return "'" + x.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n').replace('\t', '\\t') + "'"
    if isinstance(x, bool) or x is None: return {True: 'true', False: 'false', None: 'null'}[x]
    if isinstance(x, float): return repr(round(x, 4)).removesuffix('.0')
    if isinstance(x, dict): return '{' + ', '.join((k if re.fullmatch(r'\w+', k) else js(k)) + ': ' + js(v) for k, v in x.items()) + '}'
    if isinstance(x, (list, tuple)): return '[' + ', '.join(map(js, x)) + ']'
    return str(x)
class Raw:
    def __init__(s, t): s.s = t
def markup(rs, bold):
    out, b, i = '', bold, False
    for r in rs:
        if r['b'] != b: out += '**'; b = not b
        if r['i'] != i: out += '*'; i = not i
        t = r['t'].replace('*', '\\*')
        out += {'subscript': '_{%s}', 'superscript': '^{%s}'}.get(r['v'], '%s') % t
    return out + ('*' if i else '') + ('**' if b != bold else '')
def mathjs(m): return 'math(' + ', '.join(mj(x) for x in m) + ')'
def mj(x): return js(x) if isinstance(x, str) else 'frac(' + ', '.join(mj(p[0]) if len(p) == 1 else '[' + ', '.join(map(mj, p)) + ']' for p in x['f']) + ')'
def picjs(r, fn='pic', extra=''): return Raw('%s(%s, %s, %s%s)' % (fn, js(r['img']), js(r['w']/9525), js(r['h']/9525), (', {float: true}' if r.get('float') else '') + extra))
def pieces(rs, bold):
    out, cur = [], []
    for r in rs + [None]:
        if r and 't' in r: cur.append(r); continue
        if cur: out.append(markup(cur, bold)); cur = []
        if r: out.append(picjs(r) if 'img' in r else Raw(mathjs(r['math'])) if 'math' in r else Raw('link(%s, %s)' % (js(r['link']), js(markup(r['runs'], bold)))))
    return out
def layout(p):
    o = {k: v for k, v in p.items() if k != 'runs' and v is not False}
    if o.pop('pageBreakBefore', None): o['pageBreak'] = True
    ts = [r for r in p['runs'] if 't' in r]
    if ts: o.update(font=FONT[ts[0]['font']], size=int(ts[0]['size']), color=ts[0]['color'])
    return o
def diff(o, d):
    d = dict({'font': 'TNR', 'size': 24, 'color': None}, **d); d.pop('bold', None); o = dict({k: d[k] for k in ('font', 'size', 'color')}, **o)
    return {**{k: v for k, v in o.items() if d.get(k) != v}, **{k: None if k != 'keepNext' and k != 'keepLines' else False for k in d if k not in o}}
def para(p):
    o = layout(p); rs = p['runs']; ts = [r for r in rs if 't' in r]; style = o.get('style')
    def call(kind, *args, bold=None):
        x = diff(o, KINDS[kind]); return kind + '(' + ', '.join([js(a) for a in args] + ([js(x)] if x else [])) + ')'
    if not rs: return call('gap')
    head = {'Heading1': 'title', 'Heading2': 'h2', 'Heading3': 'h3', 'Heading4': 'h4'}.get(style)
    if len(rs) == 1 and 'img' in rs[0] and not style and not rs[0].get('float'):
        x = diff({k: v for k, v in o.items()}, KINDS['fig']); return picjs(rs[0], 'fig', ', ' + js(x) if x else '').s
    one = lambda b: (lambda a: a[0] if len(a) == 1 else a)(pieces(rs, b))
    if head: return call(head, one(True))
    if style == 'ListParagraph': return call('bullet', one(False))
    f = ts[0] if ts else None
    if f is rs[0] and f and f['b'] and not f['i']:
        rest = lambda n: (lambda a: a[0] if len(a) == 1 else a or '')(pieces([dict(f, t=f['t'][n:])] * (len(f['t']) > n) + rs[1:], False))
        if f['t'].startswith('Materials: ') and o.get('hanging'): return call('materials', rest(11))
        m = re.match(r'([^\t]{1,5})\t', f['t'])
        if m: return call(min(('step', 'item'), key=lambda k: len(diff(o, KINDS[k]))), m[1], rest(m.end()))
    t = ''.join(r['t'] for r in ts); best = ['P'] + (['caption'] if t.startswith('Figure') else []) + (['tcaption' if t.startswith('Table') else 'center'] if o.get('align') == 'center' else [])
    return call(min(best, key=lambda k: len(diff(o, KINDS[k]))), one(False))
CELL = {'valign': 'top', 'margins': [60, 60, 100, 100], 'size': 22, 'after': 0}; HEAD = dict(CELL, bold=True, shade='E7ECF5')
def table(t):
    rows = t['rows']; head = next((i for i, r in enumerate(rows) if not r['head']), len(rows)); assert not any(r['head'] for r in rows[head:])
    n = len(rows); kn = [bool(p.get('keepNext')) for r in rows[:-1] for c in r['cells'] for p in c['body']]; keep = sum(kn)*2 >= len(kn) if kn else True
    info, groups = {}, collections.defaultdict(list)
    for ri, r in enumerate(rows):
        for ci, c in enumerate(r['cells']):
            ps = []
            for p in c['body']:
                o = layout(p); o.pop('color', None) if o.get('color') is None else 0; o.pop('font', None) if o.get('font') == 'TNR' else 0
                o['keepNext'] = bool(p.get('keepNext')); ts = [x for x in p['runs'] if 't' in x and x['t'].strip()]; o['bold'] = bool(ts) and all(x['b'] for x in ts); ps.append((o, p, bool(ts)))
            info[ri, ci] = ps; groups['hc' if ri < head else 'fc' if ci == 0 else 'bc'].append((c, ps))
    def common(g, start):
        d = dict(start)
        for k in ('valign', 'shade', 'margins', 'align', 'bold', 'size', 'after', 'before'):
            vals = collections.Counter(json.dumps(c.get(k)) if k in ('valign', 'shade', 'margins') else json.dumps(ps[0][0].get(k)) for c, ps in g if k not in ('bold', 'size') or any(x[2] for x in ps))
            if vals:
                v = json.loads(vals.most_common(1)[0][0])
                if k == 'bold': v = v or None if not start.get('bold') else v
                if d.get(k) != v: d[k] = v
        return d
    base = {'hc': common(groups['hc'], HEAD), 'bc': common(groups['bc'], CELL)}; base['fc'] = common(groups['fc'], base['bc'])
    d = lambda a, b: {k: a.get(k) for k in a if a.get(k) != b.get(k)}
    opt = {}
    if head != 1: opt['head'] = head
    hs = [r['height'] for r in rows]
    if any(hs): opt['h'] = hs[-1] if all(h == (None if i < head else hs[-1]) for i, h in enumerate(hs)) else hs
    if not keep: opt['keep'] = False
    for k, b in (('hc', HEAD), ('bc', CELL), ('fc', base['bc'])):
        x = d(base[k], b)
        if x: opt[k] = x
    out = []
    for ri, r in enumerate(rows):
        line = []
        for ci, c in enumerate(r['cells']):
            b = dict(base['hc' if ri < head else 'fc' if ci == 0 else 'bc'], keepNext=keep and ri < n-1); ps = info[ri, ci]; co = {}
            if c['span'] > 1: co['span'] = c['span']
            for k in ('valign', 'shade', 'margins'):
                if c[k] != b.get(k): co[k] = c[k]
            def pd(o, has, ref):
                x = {}
                for k in set(o) | (set(ref) - {'valign', 'shade', 'margins'}):
                    if k in ('bold', 'size', 'font', 'color') and not has: continue
                    if (o.get(k) or None) != (ref.get(k) or None) and not (k in ('after', 'before') and o.get(k) == ref.get(k)): x[k] = o.get(k)
                if o.get('after') != ref.get('after'): x['after'] = o.get('after')
                return dict(sorted(x.items()))
            ds = [pd(o, has, b) for o, p, has in ps]
            if len(ps) == 1 or all(x == ds[0] for x in ds): co.update(ds[0]); ds = [{}]*len(ps)
            eff = dict(b, **co); cont = []
            for (o, p, has), x in zip(ps, ds):
                q = pieces(p['runs'], bool(x.get('bold', eff.get('bold')))); v = q[0] if len(q) == 1 else '' if not q else None
                cont.append(v if v is not None and not x else dict(p=q if v is None else v, **x))
            v = cont[0] if len(cont) == 1 and not (isinstance(cont[0], dict)) else cont
            line.append(dict(t=v, **co) if co else v)
        out.append('  ' + js(line))
    return 'table(' + js(t['widths']) + ', [\n' + ',\n'.join(out) + ']' + (', ' + js(opt) if opt else '') + ')'
def main(path):
    doc = Doc(path); secs = doc.sections(); assert not doc.unknown, doc.unknown
    assert 'instructor' not in ''.join(r.get('t', '') for r in secs[0][1][8].get('runs', [])).lower()
    (ROOT/'src').mkdir(exist_ok=True); (ROOT/'fig').mkdir(exist_ok=True)
    for f in list((ROOT/'src').glob('*.js')) + list((ROOT/'fig').glob('*.png')): f.unlink()
    alt = {}
    def walk(bs):
        for b in bs:
            for r in b.get('runs', []):
                if 'img' in r: assert alt.setdefault(r['img'], r['alt']) == r['alt'], r['img']
            for r in b.get('rows', []):
                for c in r['cells']: walk(c['body'])
    names, toc, parts = [], [], []
    for i, (s, b) in enumerate(secs):
        walk(b); t = s['header_default']; slug = re.sub(r'\W+', '_', t.lower()).strip('_')
        if i == 3: toc = [''.join(r['t'] for r in p['runs']).split('\t') for p in b[1:]]; continue
        if i == 1: continue
        m = re.match(r'experiment_(\d+)_(.*)', slug); name = {0: 'cover', 2: 'about'}.get(i) or ('exp%02d_%s' % (int(m[1]), m[2]) if m else slug)
        body = ',\n'.join(table(x) if 'rows' in x else para(x) for x in b); used = sorted({m for m in re.findall(r"(?<![\w'])(title|h2|h3|h4|P|bullet|caption|tcaption|center|step|item|materials|fig|gap|table|pic|link|math|frac)\(", body)})
        (ROOT/'src'/(name + '.js')).write_text('const {%s} = require(\'../lib.js\');\nmodule.exports = [\n%s\n];\n' % (', '.join(used), body)); names.append(name)
        if i > 3: parts.append(dict(file=name, header=t, **({'front': True} if i < 9 else {})))
    for n, (h, blob) in doc.files.items(): (ROOT/'fig'/n).write_bytes(blob)
    (ROOT/'alt.json').write_text(json.dumps(dict(sorted(alt.items())), indent=1, ensure_ascii=False) + '\n')
    (ROOT/'toc.json').write_text('[\n' + ',\n'.join(' ' + json.dumps(x, ensure_ascii=False) for x in toc) + '\n]\n')
    (ROOT/'parts.json').write_text('[\n' + ',\n'.join(' ' + json.dumps(x) for x in parts) + '\n]\n')
    print(names, len(doc.files), 'figures')
if __name__ == '__main__': main(sys.argv[1])
