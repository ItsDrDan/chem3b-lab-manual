#!/usr/bin/env python3
"""Checks that the LibreTexts pages have the same words as the published Word files (docx/experiments/*.docx), lab by lab,
that every figure has a description, and that the HTML is well formed. Run from anywhere after libretexts/build.js."""
import re, json, zipfile, html, sys, pathlib, collections
from xml.etree import ElementTree as E
R = pathlib.Path(__file__).resolve().parent
P, B, bad = R/'pages', json.load(open(R/'book.json')), 0
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}t'
EXP = R.parent/'docx/experiments'
DOC = {f'exp{n:02d}': next(EXP.glob(f'Exp{n:02d}_*.docx')) for n in range(1, 16)}
DOC.update(workshop_carbohydrates=EXP/'Workshop_Carbohydrates.docx', workshop_chirality=EXP/'Workshop_Chirality.docx')

def norm(s):
    return re.findall(r"[^\W_]+", s.lower())

def word_text(doc):
    t = E.fromstring(zipfile.ZipFile(doc).read('word/document.xml'))
    return norm(' '.join(''.join(x.text or '' for x in p.iter() if x.tag in (W+'t', M)) for p in t.iter(W+'p')))

def page_text(h):
    h = h.split('<p style="font-size:0.9em;color:#555;">These procedures')[0]
    h = re.sub(r'\\underline\{\\hspace\{[^}]*\}\}', ' ', h)
    h = re.sub(r'\\(dfrac|strut|times|rightleftharpoons|rightarrow|approx|text)', ' ', h)
    h = re.sub(r'</(p|li|td|th|h\d|caption|figcaption)>|<br />', ' ', h)
    return norm(html.unescape(re.sub(r'<[^>]+>', '', h)))

for c in B['chapters']:
    w = [x for p in c['pages'] for x in page_text((P/p['file']).read_text())]
    d = word_text(DOC[c['src']])
    a, b = collections.Counter(d), collections.Counter(w)
    print(c['n'], c['src'], len(d), 'words | only in Word:', dict((a-b).most_common(14)), '| only online:', dict((b-a).most_common(10)))
for f in sorted(P.glob('*.html')):
    h = f.read_text()
    for q in re.findall(r'\\\((.*?)\\\)', h):
        if re.search(r'(?<!\\)[_^%](?!\{)', q):
            bad += 1; print('EQUATION has an unescaped _ ^ or %', f.name, q[:120])
    if 'answer-space' in h or re.search('[☐⇌⟶]', h):
        bad += 1; print('will not print in the LibreTexts PDF', f.name)
    try:
        E.fromstring('<r>' + h.replace('&nbsp;', ' ') + '</r>')
    except E.ParseError as e:
        bad += 1; print('NOT WELL FORMED', f.name, e)
    for i in re.findall(r'<img [^>]*>', h):
        if not re.search(r'alt="[^"]{10,}"', i):
            bad += 1; print('short alt', f.name, i[:160])
print('problems:', bad)
sys.exit(bool(bad))
