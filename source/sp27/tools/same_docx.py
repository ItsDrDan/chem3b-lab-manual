"""Compares two manuals block by block: words, bold/italic/sub/superscript, sizes, spacing, tables, figures (picture, size, alt text), equations, links, headers and page numbering.
Usage: python3 tools/same_docx.py approved.docx rebuilt.docx      Exit code 0 only when nothing differs."""
import sys, json, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from read_docx import Doc
def norm(x):
    if isinstance(x, dict): return {k: norm(v) for k, v in x.items() if v is not None and v is not False}
    if isinstance(x, list): return [norm(v) for v in x]
    return x
def words(b): return ' '.join(''.join(r.get('t', '') for r in b['runs']) for b in [b]) if 'runs' in b else ' '.join(words(p) for r in b['rows'] for c in r['cells'] for p in c['body'])
def count(secs):
    n = dict(sections=len(secs), paragraphs=0, tables=0, figures=0, equations=0, links=0, words=0)
    def go(bs):
        for b in bs:
            if 'rows' in b: n['tables'] += 1; [go(c['body']) for r in b['rows'] for c in r['cells']]; continue
            n['paragraphs'] += 1
            for r in b['runs']:
                n['figures'] += 'img' in r; n['equations'] += 'math' in r; n['links'] += 'link' in r
                n['words'] += len(re.findall(r"[^\W_]+(?:['’][^\W_]+)*", r.get('t', '')))
    for s, b in secs: go(b)
    return n
A, B = Doc(sys.argv[1]), Doc(sys.argv[2]); a, b = A.sections(), B.sections(); bad = 0
def say(*x):
    global bad; bad += 1
    if bad <= 25: print(*x)
if A.unknown or B.unknown: say('not understood', A.unknown, B.unknown)
print('first ', count(a)); print('second', count(b))
if len(a) != len(b): say('sections', len(a), len(b))
for i, ((s, x), (t, y)) in enumerate(zip(a, b)):
    if norm(s) != norm(t): say('section', i, s, t)
    if len(x) != len(y): say('section', i, s['header_default'], 'blocks', len(x), len(y))
    for j, (p, q) in enumerate(zip(x, y)):
        p, q = norm(p), norm(q)
        if p != q:
            P, Q = json.dumps(p, sort_keys=True, ensure_ascii=False), json.dumps(q, sort_keys=True, ensure_ascii=False); k = next((k for k, (c, d) in enumerate(zip(P, Q)) if c != d), 0)
            say('section', i, 'block', j, repr(words(p)[:50]), '\n   1:', P[max(0, k-70):k+110], '\n   2:', Q[max(0, k-70):k+110])
print('differences:', bad); sys.exit(bool(bad))
