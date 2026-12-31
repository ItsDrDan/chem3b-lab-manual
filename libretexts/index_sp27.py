#!/usr/bin/env python3
"""Builds libretexts/sp27/index.html, the Index page (599109) of the Spring 2027 LibreTexts edition: key words with links to the pages that teach them.
Glossary words plus the lab words below. A word is listed where it is bold, in a heading, or in a caption (4 pages at most); otherwise where it first appears.
Usage: python3 libretexts/index_sp27.py   (run node libretexts/build.js sp27 first)"""
import re, html, json, pathlib
from glossary import G
R = pathlib.Path(__file__).resolve().parent/'sp27'; B = json.load(open(R/'book.json')); ID = json.load(open(R/'page_ids.json'))
EXTRA = '''accident|accidents; allergies|allergy; aldose|aldoses; alkyl group|alkyl groups; amylopectin; amylose; aspirin; balance; Baeyer test; beaker tongs; Benedict’s test|Benedict’s reagent; biuret test|biuret reagent; Büchner funnel; buret; casein; cellulose; chemical label|chemical labels; cholesterol; condensed formula|condensed structure|condensed structural formula; cyclohexane; cyclohexene; dipeptide; DNA extraction; electronegativity; Erlenmeyer flask; expanded structure; fermentation test|fermentation; fire extinguisher; Fischer projection|Fischer projections; fume hood; fructose; galactose; glucose; glycogen; goggles; graduated cylinder; halogenated waste|halogenated waste container; hand lotion; Haworth structure|Haworth structures; hazard symbols; hot plate|hot plates; hot water bath; hydrolysis; iodine test; iodoform test; isoelectric point; IUPAC naming|IUPAC names|IUPAC name; ketose|ketoses; lab coat; lab notebook|notebook; lactose; line structure|line structures; Lucas test; maltose; melting point|melting points; meniscus; metric prefixes; molecular formula; non-halogenated organic waste|non-halogenated organic waste container; ninhydrin|ninhydrin test; nucleotide|nucleotides; percent yield; periodic table; pH; phenol|phenols; polyatomic ions; potassium permanganate|KMnO4; pregnancy|pregnant; salicylic acid; Seliwanoff’s test|Seliwanoff’s reagent; significant figures; soluble; solubility; solubility rules; spill|spills; starch; stock bottle|stock bottles; sucrose; taring|tare; test tube holder; theoretical yield; thermometer; thin-layer chromatography|TLC; titration; Tollens’ test|Tollens’ reagent; triglyceride|triglycerides|triacylglycerol|triacylglycerols; vacuum filtration; vitamin C|ascorbic acid; waste containers|waste container; wafting|waft; watch glass'''
CASE = {'pH', 'TLC', 'IMF', 'IMFs', 'VSEPR', 'DNA', 'RNA', 'D', 'L'}
terms = {}
for _, w, _ in G: v = [x.strip() for x in w.split(',')]; terms.setdefault(v[0], v)
for e in EXTRA.split(';'): v = [x.strip() for x in e.split('|')]; terms[v[0]] = list(dict.fromkeys(terms.get(v[0], []) + v))
pages = []   # file, label
n = 13
for p in B['front']: pages.append((p['file'], p['title']))
for c in B['chapters'] + B['additional']:
    k = c['n'] if c['n'] is not None else 0 if 'organic_molecules' in c['src'] else n
    if c['n'] is None and k: n += 1
    for i, p in enumerate(c['pages']):
        if re.search(r'_(intro|procedure|chains|rings)\.html', p['file']): pages.append((p['file'], f'{k}.{i+1}'))
for p in B['back']: pages.append((p['file'], p['title'][:10]))
norm = lambda h: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h)).replace('\xa0', ' ')).replace("'", '’')
T = {}
for f, _ in pages:
    if 'about' in f: continue
    h = re.sub(r'<style.*?</style>|<colgroup.*?</colgroup>', '', (R/'pages'/f).read_text(), flags=re.S)
    T[f] = (norm(re.sub(r'</(p|li|td|th|h\d|figcaption|caption)>', ' ; ', h)), ' ; '.join(norm(x) for x in re.findall(r'<strong>(.*?)</strong>|', h) + re.findall(r'<h\d[^>]*>(.*?)</h\d>', h) if x))
def find(vs, t): return any(re.search(r'(?<![\w-])' + re.escape(v) + r'(?![\w-])', t, 0 if v in CASE or v in ('DNA', 'KMnO4') else re.I) for v in vs)
rows, none = [], []
tags = {}   # LibreTexts builds the printed Index from page tags: page id -> key words
DROP = {'triacylglycerol', 'waft', 'condensed structural formula'}   # same entry under another word
PLUS = {'periodic table': 'appendix_F.html', 'IUPAC naming': 'appendix_C.html', 'amino acid': 'appendix_E.html'}
for head, vs in terms.items():
    if head in DROP: continue
    strong = [(f, l) for f, l in pages if f in T and (find(vs, T[f][1]) or PLUS.get(head) == f)]; weak = [(f, l) for f, l in pages if f in T and 'uncertainty' not in f and find(vs, T[f][0])]
    at = (strong or weak[:2])[:4]
    if not at: none.append(head); continue
    for f, l in at: tags.setdefault(ID[f], []).append(head)
    rows.append((head, ', '.join(f'<a href="/@go/page/{ID[f]}">{l}</a>' for f, l in at)))
key = lambda r: re.sub(r'[^a-z0-9]', '', r[0].lower().replace('ü', 'u')) or r[0]
rows.sort(key=key); out, last = [], ''
for head, a in rows:
    L = key((head,))[0].upper()
    if L != last: out += (['</ul>'] if last else []) + [f'<h2 style="color:#1f4e79;border-bottom:2px solid #1f4e79;margin:18px 0 8px 0;page-break-after:avoid;">{L}</h2>', '<ul style="list-style:none;padding-left:0;margin:0;columns:2 260px;">']; last = L
    out.append(f'<li style="padding-left:18px;text-indent:-18px;break-inside:avoid;">{html.escape(head)}, {a}</li>')
# LibreTexts hides .showprint on screen and needs it to print an Index page, so the style shows it on screen too
(R/'index.html').write_text('<style type="text/css">/*<![CDATA[*/ @media screen { .showprint.print-index { display: block !important; visibility: visible !important; } } /*]]>*/</style>\n<div class="showprint print-index">\n<p>Key words and the sections that explain or use them. Definitions are in the <a href="/@go/page/599110">Glossary</a>.</p>\n' + '\n'.join(out) + '\n</ul>\n</div>\n')
json.dump(tags, open(R/'index_tags.json', 'w'), ensure_ascii=False, indent=0)
print(len(rows), 'words;', 'not in this edition:', none)
