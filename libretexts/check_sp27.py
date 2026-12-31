#!/usr/bin/env python3
"""Compares the Spring 2027 LibreTexts pages with a Word file of the manual: every character in order (spaces ignored), plus figures with descriptions,
tables and equations, and checks that the HTML is well formed and that the PDF font has every character. Needs lxml.
Usage: python3 libretexts/check_sp27.py manual.docx      (run node libretexts/build.js sp27 first)"""
import sys, re, json, html, pathlib, unicodedata
from xml.etree import ElementTree as E
R = pathlib.Path(__file__).resolve().parent; S = R.parent/'source/sp27'; sys.path.insert(0, str(S/'tools'))
from read_docx import Doc
P, B, bad = R/'sp27/pages', json.load(open(R/'sp27/book.json')), 0
SKIP = r'(Goals|Introduction|Procedure|Pre-Lab Questions|Report Sheet: Data Collection|Answer Sheet|Apply What You Learned|Post-Lab Report: Questions and Problems|Stations \d.*|Appendix [A-F]: .*)'
def flat(s): return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s.replace('☒', '□x').replace('☐', '□')).replace('−', '-').replace('\u2010', '-').replace('\u2011', '-'))
def say(*x):
    global bad; bad += 1; print('PROBLEM', *x)
def mtext(m): return ''.join(x if isinstance(x, str) else ''.join(mtext(p) for v in x.values() for p in v) for x in m)
def word(blocks, n):
    out = []; last = None
    for b in blocks:
        if 'rows' in b:   # a table split for the printed page (heading row repeated) is one table online
            h = [word(c['body'], [[], 0, 0]) for c in b['rows'][0]['cells']] if b['rows'][0]['head'] else None
            if h and h == last: b = dict(b, rows=b['rows'][1:]); n[1] -= 1
            last = h
        elif any('img' in r or 'math' in r or r.get('t', '').strip() for r in b['runs']): last = None
        if 'rows' in b: n[1] += 1; out += [word(c['body'], n) for r in b['rows'] for c in r['cells']]; continue
        t = ''
        for r in b['runs']:
            if 'img' in r: n[0].append((r['img'], r['alt']))
            elif 'math' in r: n[2] += 1; t += mtext(r['math'])
            elif 'link' in r: t += ''.join(q['t'] for q in r['runs'])
            else: t += r['t']
        if b.get('style') == 'Heading1' or (b.get('style') == 'Heading2' and re.fullmatch(SKIP, t)): continue
        out.append(re.sub(r'see page v\b', 'see Laboratory Safety', t))   # the one change made for the online pages
    return ''.join(out)
BOX = re.compile(r'<span style="display:inline-block;width:0.8em[^>]*>(&nbsp;|x)</span>')
def web(files, n):
    out = ''
    for f in files:
        h = re.sub(r'<style.*?</style>|<caption style=.*?</caption>', '', re.sub(r'(<th [^>]*>)(Observation|No\.)(?=</th>)', r'\1', (P/f).read_text()) if f in ('enzymes_report.html', 'functional_groups_report.html') else (P/f).read_text(), flags=re.S)   # names web.js adds to blank corner cells
        h = h.split('<p style="font-size:0.9em;color:#555;">These procedures')[0]
        n[0] += [(s.split('/')[-1], html.unescape(a)) for s, a in re.findall(r'<img src="([^"]*)" alt="([^"]*)"', h)]; n[1] += h.count('<table') + h.count('class="dd-box"'); n[2] += h.count('\\(') - h.count('\\(\\rightleftharpoons\\)')
        h = BOX.sub(lambda m: '□' + ('x' if m[1] == 'x' else ''), h).replace('\\(\\rightleftharpoons\\)', '⇌')
        h = re.sub(r'<h\d[^>]*>' + SKIP + r'</h\d>', '', h)
        def tex(m):
            t = re.sub(r'\\underline\{\\hspace\{[^}]*\}\}', '___', m[1])
            for a, b in (('\\rightarrow', '→'), ('\\times', '×'), ('\\approx', '≈'), ('\\dfrac', ''), ('\\strut', ''), ('\\text', ''), ('\\%', '%')): t = t.replace(a, b)
            return re.sub(r'[{}^_]', '', t) if '___' not in t else re.sub(r'[{}]', '', t)
        out += html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'\\\((.*?)\\\)', tex, h)))
    return out
def same(name, blocks, files):
    a, b = [[], 0, 0], [[], 0, 0]; x, y = flat(word(blocks, a)), flat(web(files, b))
    if x != y:
        k = next((k for k, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y))); say(name, 'text differs\n   Word:', x[max(0, k-50):k+80], '\n   page:', y[max(0, k-50):k+80])
    if a != b: say(name, 'figures, tables or equations', [len(a[0]), *a[1:]], [len(b[0]), *b[1:]], [p for p in zip(*[a[0], b[0]]) if p[0] != p[1]][:2])
    tot[0] += len(x); tot[1] += len(a[0]); tot[2] += a[1]; tot[3] += a[2]
tot = [0]*4; secs = {}
for s, blocks in Doc(sys.argv[1]).sections(): secs[s['header_default'] or len(secs)] = blocks
parts = json.load(open(S/'parts.json')); ch = {c['src']: [p['file'] for p in c['pages']] for c in B['chapters']}
for p in parts: same(p['file'], secs[p['header']], [x['file'] for x in B['back']] if p['file'] == 'appendices' else ['front_' + p['file'] + '.html'] if p.get('front') else ch[p['file']])
# The About page is edited for the web on purpose (web.js, ABOUT): every other sentence must still match.
def sentences(t): return [flat(x) for x in re.split(r'(?<=\.)\s+(?=[A-Z“])', t) if x.strip()]
wa = [x for x in sentences('\n'.join(word([b], [[], 0, 0]) for b in secs[2])) if x not in flat(web(['front_about.html'], [[], 0, 0]))]
if len(wa) != 6: say('about: sentences not on the page (6 expected: two with the title, one after the license link, edition line, what changed, QR code)', wa)
for c in B['additional']:   # compared with the Word files from: node source/sp27/build.js additional
    same(c['src'], Doc(S/'out'/('additional_' + c['src'] + '.docx')).sections()[-1][1], ch.get(c['src']) or [p['file'] for p in c['pages']])
print('%d characters, %d figures, %d tables, %d equations compared' % tuple(tot))
listed = [p['file'] for c in B['chapters'] + B['additional'] for p in c['pages']] + [p['file'] for p in B['front'] + B['back']]
if sorted(listed) != sorted(f.name for f in P.glob('*.html')): say('book.json and pages/ list different files')
for f in sorted(P.glob('*.html')):
    h = re.sub(r'<style.*?</style>|<caption style=.*?</caption>', '', f.read_text(), flags=re.S)   # print sizes only
    seen = re.sub(r'<[^>]+>', '', h)   # descriptions may keep the small Unicode numbers; screen readers read them
    if re.search('[☐☒⇌⟶\u2080-\u2089\u2070-\u207f\u2011\t]', seen): say(f.name, 'has a character the LibreTexts PDF font lacks', set(re.findall('[☐☒⇌⟶\u2080-\u2089\u2070-\u207f\u2011\t]', seen)))
    try: E.fromstring('<r>' + h.replace('&nbsp;', ' ') + '</r>')
    except E.ParseError as e: say(f.name, 'not well formed', e)
    m = re.search(r'\b(page|p\.) (\d+|[ivx]+)\b', seen)
    if m: say(f.name, 'printed page number', m[0])
    for i in re.findall(r'<img [^>]*>', h):
        if not re.search(r'alt="[^"]{4,}"', i): say(f.name, 'short description', i[:160])
    for q in re.findall(r'\\\((.*?)\\\)', h):
        if re.search(r'(?<!\\)[_^%](?!\{|[23]\\text)', q): say(f.name, 'equation has an unescaped _ ^ or %', q[:120])
print(len(listed), 'pages; problems:', bad); sys.exit(bool(bad))
