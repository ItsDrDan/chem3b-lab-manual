"""Reads a manual .docx into plain data (paragraphs, tables, figures, equations, page sections).
Used by import_docx.py to write source files, and by same_docx.py to prove that a rebuilt file matches."""
import zipfile, hashlib, posixpath
from lxml import etree
N = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main', 'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
     'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
     'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'}
W, M, R = ('{%s}' % N[k] for k in 'wmr')
ln = lambda e: etree.QName(e).localname
val = lambda e, d=None: d if e is None else e.get(W + 'val', True)
def flag(pr, name):
    e = pr.find(W + name) if pr is not None else None
    return None if e is None else val(e) not in ('false', 'off', '0')
class Doc:
    def __init__(self, path):
        self.z = zipfile.ZipFile(path); self.files = {}; self.unknown = set()
        self.body = self.xml('word/document.xml').find(W + 'body'); self.rels = self.relmap('word/_rels/document.xml.rels')
    def xml(self, n): return etree.fromstring(self.z.read(n), etree.XMLParser(resolve_entities=False, no_network=True))
    def relmap(self, n): return {e.get('Id'): e.get('Target') for e in self.xml(n)}
    def math(self, e):
        out = []
        for k in e:
            t = ln(k)
            if t == 'r': out.append(''.join(x.text or '' for x in k.iter(M + 't')))
            elif t == 'f': out.append({'f': [self.math(k.find(M + 'num')), self.math(k.find(M + 'den'))]})
            elif t in ('sSub', 'sSup'): out.append({t: [self.math(k.find(M + 'e')), self.math(k.find(M + t[1:].lower()))]})
            else: self.unknown.add('math ' + t)
        return out
    def image(self, d):
        box = d[0]; ext = box.find('wp:extent', N); pr = box.find('wp:docPr', N)
        blob = self.z.read(posixpath.join('word', self.rels[d.find('.//a:blip', N).get(R + 'embed')])); name = pr.get('name'); sha = hashlib.sha1(blob).hexdigest()
        if self.files.setdefault(name, (sha, blob))[0] != sha: self.unknown.add('two figures named ' + name)
        o = {'img': name, 'w': int(ext.get('cx')), 'h': int(ext.get('cy')), 'alt': pr.get('descr') or '', 'sha': sha}
        if ln(box) == 'anchor': o['float'] = 'right' if box.findtext('wp:positionH/wp:align', None, N) == 'right' else self.unknown.add('float') or '?'
        return o
    def runs(self, p):
        out = []
        for r in p:
            t = ln(r)
            if t == 'pPr': continue
            if t == 'oMath': out.append({'math': self.math(r)}); continue
            if t == 'hyperlink': out.append({'link': self.rels[r.get(R + 'id')], 'runs': self.runs(r)}); continue
            if t != 'r': self.unknown.add('in paragraph: ' + t); continue
            pr = r.find(W + 'rPr'); g = lambda n: None if pr is None or pr.find(W + n) is None else pr.find(W + n)
            f = {'b': bool(flag(pr, 'b')), 'i': bool(flag(pr, 'i')), 'v': val(g('vertAlign')), 'u': val(g('u')), 'size': val(g('sz')), 'color': val(g('color')),
                 'font': g('rFonts').get(W + 'ascii') if g('rFonts') is not None else None}
            for k in r:
                n = ln(k)
                if n == 'rPr': continue
                if n in ('t', 'tab', 'br'):
                    s = k.text or '' if n == 't' else '\t' if n == 'tab' else '\n'
                    if out and 't' in out[-1] and all(out[-1][x] == f[x] for x in f): out[-1]['t'] += s
                    elif s: out.append(dict(t=s, **f))
                elif n == 'drawing': out.append(self.image(k))
                else: self.unknown.add('in run: ' + n)
        return out
    def para(self, p):
        pr = p.find(W + 'pPr'); o = {'runs': self.runs(p)}
        for k in (pr if pr is not None else []):
            n = ln(k); a = {ln_attr(x): v for x, v in k.attrib.items()}
            if n == 'pStyle': o['style'] = a['val']
            elif n == 'spacing': o.update({{'lineRule': 'rule'}.get(x, x): v if x == 'lineRule' else int(v) for x, v in a.items()})
            elif n == 'ind': o.update({x: int(v) for x, v in a.items()})
            elif n == 'jc': o['align'] = a['val']
            elif n in ('keepNext', 'keepLines', 'pageBreakBefore'): o[n] = flag(pr, n)
            elif n == 'numPr': o['level'] = int(val(k.find(W + 'ilvl')))
            elif n == 'tabs': o['tabs'] = [{ln_attr(x): v for x, v in t.attrib.items()} for t in k]
            elif n == 'pBdr': o['border'] = {ln(b): {ln_attr(x): v for x, v in b.attrib.items()} for b in k}
            elif n == 'rPr' and {ln(y) for y in k} <= {'sz', 'szCs'}: o['mark'] = int(k[0].get(W + 'val'))   # size of an empty line
            elif n != 'sectPr': self.unknown.add('pPr ' + n)
        return o
    def table(self, t):
        rows = []
        for r in t.findall(W + 'tr'):
            pr = r.find(W + 'trPr'); h = pr.find(W + 'trHeight'); cells = []
            for c in r.findall(W + 'tc'):
                cp = c.find(W + 'tcPr'); shd = cp.find(W + 'shd'); o = {'w': int(cp.find(W + 'tcW').get(W + 'w')), 'span': int(val(cp.find(W + 'gridSpan'), 1)), 'valign': val(cp.find(W + 'vAlign')),
                    'shade': shd.get(W + 'fill') if shd is not None else None, 'margins': [int(cp.find(W + 'tcMar/' + W + s).get(W + 'w')) for s in ('top', 'bottom', 'left', 'right')], 'body': self.blocks([x for x in c if ln(x) != 'tcPr'])}
                for x in cp:
                    if ln(x) not in ('tcW', 'gridSpan', 'vAlign', 'shd', 'tcMar', 'tcBorders'): self.unknown.add('tcPr ' + ln(x))
                cells.append(o)
            rows.append({'head': flag(pr, 'tblHeader'), 'height': int(val(h)) if h is not None else None, 'cells': cells})
        return {'widths': [int(g.get(W + 'w')) for g in t.find(W + 'tblGrid')], 'total': int(t.find(W + 'tblPr/' + W + 'tblW').get(W + 'w')), 'rows': rows}
    def blocks(self, els):
        out = []
        for e in els:
            if ln(e) == 'p': out.append(self.para(e))
            elif ln(e) == 'tbl': out.append(self.table(e))
            elif ln(e) != 'sectPr': self.unknown.add('block ' + ln(e))
        return out
    def section(self, s):
        o = {'odd': val(s.find(W + 'type')) == 'oddPage'}; n = s.find(W + 'pgNumType'); o['numbers'] = {ln_attr(x): v for x, v in n.attrib.items()}
        o['page'] = [{ln_attr(x): v for x, v in s.find(W + k).attrib.items()} for k in ('pgSz', 'pgMar')]
        for ref in s:
            if ln(ref).endswith('Reference'):
                x = self.xml('word/' + self.rels[ref.get(R + 'id')]); o[ln(ref)[:6] + '_' + ref.get(W + 'type')] = ''.join(e.text or '' if ln(e) in ('t', 'instrText') else '\t' if ln(e) == 'tab' and ln(e.getparent()) == 'r' else '' for e in x.iter() if isinstance(e.tag, str))
        return o
    def sections(self):
        out, cur = [], []
        for e in self.body:
            if ln(e) == 'sectPr': out.append((self.section(e), self.blocks(cur))); cur = []; continue
            cur.append(e); s = e.find(W + 'pPr/' + W + 'sectPr') if ln(e) == 'p' else None
            if s is not None: out.append((self.section(s), self.blocks(cur))); cur = []
        return out
def ln_attr(x): return etree.QName(x).localname
