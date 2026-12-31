#!/usr/bin/env node
/* Builds the LibreTexts edition of the lab manual from the same source as the Word/PDF edition (source/src/*.js).
   The docx package is replaced by a recorder, so every lab file runs unchanged and its paragraphs, tables and figures
   are written out as LibreTexts page HTML. The wording lives in source/ only; never edit libretexts/pages by hand.
   Usage (from the repo root): node libretexts/build.js        November 2026 edition -> libretexts/pages/ and book.json
                               node libretexts/build.js sp27   Spring 2027 edition   -> libretexts/sp27/pages/ and book.json */
const path = require('path'), fs = require('fs'), Module = require('module');
const ROOT = path.join(__dirname, '..'), SRC = path.join(ROOT, 'source'), FIG = path.join(SRC, 'fig'), NEW = process.argv[2] === 'sp27', HOME = NEW ? path.join(__dirname, 'sp27') : __dirname, OUT = path.join(HOME, 'pages');
if (process.argv[2] && !NEW) throw new Error('unknown edition: ' + process.argv[2]);
const SITE = 'https://itsdrdan.github.io/chem3b-lab-manual/source/', FIGURL = SITE + 'fig/', NEWFIG = path.join(SRC, 'sp27', 'fig');
let newFigs = false;   // true while a part of the Spring 2027 edition is written: its figures are in source/sp27/fig
// figure file name -> path under source/fig (names must be unique)
const WHERE = {}; (function walk(d) { for (const e of fs.readdirSync(path.join(FIG, d), {withFileTypes: true})) { const r = d ? d + '/' + e.name : e.name;
  if (e.isDirectory()) walk(r); else if (/\.png$/.test(e.name)) (WHERE[e.name] = WHERE[e.name] || []).push(r); } })('');
// ---------- recorder in place of docx ----------
const cls = {}, mk = name => cls[name] || (cls[name] = class { constructor(o) { this.t = name; this.o = o === undefined ? {} : o; } });
const en = name => new Proxy({}, {get: (_, k) => typeof k === 'string' ? name + '.' + k : undefined});
const ENUMS = new Set(['WidthType','BorderStyle','AlignmentType','HeadingLevel','PageNumber','TabStopType','ShadingType','LevelFormat','HeightRule','VerticalAlign','TableLayoutType','SectionType','NumberFormat','UnderlineType','BreakType','PageOrientation']);
const docx = new Proxy({}, {get: (_, k) => typeof k !== 'string' ? undefined : ENUMS.has(k) ? en(k) : mk(k)});
const load = Module._load; Module._load = function (r, ...a) { return r === 'docx' ? docx : load.call(this, r, ...a); };
const L = require(path.join(SRC, 'lablib.js')), FM = require(path.join(SRC, 'src', 'frontmatter.js'));
// ---------- text ----------
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\u00a0/g, '&nbsp;');
const unknown = new Set(), figs = new Set();
const link = h => h.split(/(<[^>]*>)/).map((x, n, a) => n % 2 || /^<a /.test(a[n - 1] || '') ? x : x.replace(/https?:\/\/[^\s<)]+[^\s<).,;]/g, u => `<a href="${u}" target="_blank" rel="noopener">${u}</a>`)).join('');
function tex(k) { if (typeof k === 'string') k = {t: 'MathRun', o: k};
  const j = a => (a || []).map(tex).join('');
  if (k.t === 'MathRun') return '\\text{' + String(k.o.text || k.o).replace(/%/g, '\\%').replace(/_{2,}/g, '}\\underline{\\hspace{3.5em}}\\text{').replace(/_/g, '\\_').replace(/×/g, '}\\times\\text{').replace(/−/g, '}-\\text{') .replace(/²/g, '}^2\\text{').replace(/³/g, '}^3\\text{').replace(/≈/g, '}\\approx\\text{').replace(/→/g, '}\\rightarrow\\text{').replace(/ *([=+]) */g, '}$1\\text{') + '}';   // = and + outside \text so long equations can wrap on phones
  if (k.t === 'MathFraction') return `\\dfrac{\\strut ${j(k.o.numerator)}}{\\strut ${j(k.o.denominator)}}`;
  if (k.t === 'MathSubScript') return `${j(k.o.children)}_{${j(k.o.subScript)}}`;
  if (k.t === 'MathSuperScript') return `${j(k.o.children)}^{${j(k.o.superScript)}}`;
  unknown.add(k.t); return ''; }
const tw = v => Math.round(v / 15);   // twips to CSS px
// Characters the LibreTexts PDF font does not have: small Unicode numbers become real subscripts and superscripts.
const SUB = '₀₁₂₃₄₅₆₇₈₉₊₋', SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻', NUMS = '0123456789+−', swap = (t, set, tag) => t.replace(new RegExp('[' + set + ']+', 'g'), m => `<${tag}>${[...m].map(c => NUMS[set.indexOf(c)]).join('')}</${tag}>`);
const plainChars = t => swap(swap(t, SUB, 'sub'), SUP, 'sup').replace(/\u2011/g, '-').replace(/\t/g, ' ').replace(/see page v\b/g, 'see Laboratory Safety');   // online pages have no page numbers
function inline(kids, head) { let h = '';
  for (let k of kids || []) { if (k == null) continue; if (typeof k === 'string') { h += esc(k); continue; }
    const o = k.o;
    if (k.t === 'TextRun') { if (typeof o === 'string') { h += esc(o); continue; }
      let t = (o.break ? '<br />' : '') + esc((o.text ?? '') + (o.children || []).filter(x => typeof x === 'string').join(''));
      if (!t) continue; if (newFigs) t = plainChars(t);
      if (o.subScript) t = `<sub>${t}</sub>`; if (o.superScript) t = `<sup>${t}</sup>`; if (o.underline) t = `<u>${t}</u>`;
      if (o.italics) t = `<em>${t}</em>`; if (o.bold && !head) t = `<strong>${t}</strong>`; h += t; }
    else if (k.t === 'ImageRun') { const f = o.altText.name, s = o.transformation; if (!newFigs) figs.add(f); else if (!fs.existsSync(path.join(NEWFIG, f))) unknown.add('no file ' + f); if (!o.altText.description) unknown.add('no alt ' + f);
      h += `<img src="${newFigs ? SITE + 'sp27/fig/' + f : FIGURL + (WHERE[f] || [f])[0]}" alt="${esc(o.altText.description).replace(/"/g, '&quot;')}" width="${Math.round(s.width)}" style="max-width:100%;height:auto;${o.floating ? 'float:right;margin:0 0 8px 12px;' : ''}" />`; }
    else if (k.t === 'ExternalHyperlink') h += `<a href="${esc(o.link)}" target="_blank" rel="noopener">${inline(o.children).replace(/<\/?u>/g, '')}</a>`;
    else if (k.t === 'Math') h += `\\(${(o.children || []).map(tex).join('')}\\)`;
    else unknown.add(k.t); }
  return h.replace(/<\/strong><strong>/g, '').replace(/<\/em><em>/g, '').replace(/<\/em><\/strong><strong><em>/g, ''); }
// ---------- blocks ----------
const hl = p => { const m = /HEADING_(\d)/.exec(p.o && p.o.heading || ''); return m ? +m[1] : 0; };
const center = p => /center/i.test(p.o.alignment || ''), hasImg = p => p.t === 'Paragraph' && (p.o.children || []).some(k => k.t === 'ImageRun');
const strip = h => h.replace(/<[^>]+>/g, '');
function para(p, inCell) { const o = p.o; if (typeof o === 'string') return esc(o); let h = link(inline(o.children)); if (inCell) return h;
  const st = []; if (center(p)) st.push('text-align:center');
  const i = o.indent; if (i && i.left) { st.push(`margin-left:${tw(i.left)}px`); if (i.hanging) st.push(`text-indent:-${Math.min(tw(i.hanging), tw(i.left))}px`); }
  const p0 = `<p${st.length ? ` style="${st.join(';')};"` : ''}>${h}</p>`, room = newFigs && o.spacing && o.spacing.after || 0;
  return room > 300 ? space(p0, tw(room)) : p0; }
let inAppendix = false;   // reference tables may run over a page
function tbl(t, caption) { const rows = t.o.rows, ncol = (t.o.columnWidths || []).length, tot = (t.o.columnWidths || []).reduce((a, b) => a + b, 0);
  const wide = newFigs && ncol > 1 && rows.some(r => r.o.children.some(c => (c.o.children || []).some(p => (p.o.children || []).some(k => k.t === 'ImageRun' && k.o.transformation.width > 250))));   // keeps large drawings readable on phones
  const tall = rows.reduce((a, r) => a + Math.max(34, tw(r.o.height && r.o.height.value || 0)), 0);   // short tables stay on one printed page
  let h = `<table border="1" cellpadding="6" style="border-collapse:collapse;width:100%;${ncol > 3 || wide ? "min-width:560px;" : ""}${tall < 430 && !inAppendix ? "page-break-inside:avoid;" : ""}">`;
  if (caption) h += `<caption>${caption}</caption>`;
  if (tot) h += '<colgroup>' + t.o.columnWidths.map(w => `<col style="width:${(100 * w / tot).toFixed(1)}%;" />`).join('') + '</colgroup>';
  let body = false, hdr = false;
  rows.forEach((r, ri) => { const isH = !!r.o.tableHeader; if (isH && !hdr) { h += '<thead>'; hdr = true; }
    if (!isH && !body) { h += (hdr ? '</thead>' : '') + '<tbody>'; body = true; }
    const ht = r.o.height && r.o.height.value; h += `<tr style="${ht ? `height:${tw(ht)}px;` : ''}page-break-inside:avoid;${(!ht || tw(ht) < 40) && rows[ri + 1] && rows[ri + 1].o.height && tw(rows[ri + 1].o.height.value) >= 60 ? 'page-break-after:avoid;' : ''}">`;   // a label row stays with its writing box
    for (const c of r.o.children) { const txt = (c.o.children || []).map(k => k.t === 'Paragraph' ? para(k, true) : k.t === 'Table' ? tbl(k) : (unknown.add(k.t), '')).join('<br />');
      const al = (c.o.children || [])[0], st = ['vertical-align:' + (/center/i.test(c.o.verticalAlign || '') ? 'middle' : 'top')];
      if (al && /center/i.test(al.o.alignment || '')) st.push('text-align:center'); if (al && /right/i.test(al.o.alignment || '')) st.push('text-align:right');
      const f = c.o.shading && c.o.shading.fill; st.push('background:#' + (f && f !== 'auto' ? f : 'fff'), 'color:#000');   // LibreTexts PDFs print header text white
      const tag = isH ? 'th' : 'td';
      h += `<${tag}${isH ? ' scope="col"' : ''}${c.o.columnSpan > 1 ? ` colspan="${c.o.columnSpan}"` : ''}${c.o.rowSpan > 1 ? ` rowspan="${c.o.rowSpan}"` : ''} style="${st.join(';')};">${isH ? txt.replace(/<\/?strong>/g, '') : txt}</${tag}>`; }
    h += '</tr>'; });
  if (!body) h += '</thead><tbody>'; h += '</tbody></table>';
  return `<div style="overflow-x:auto;${newFigs ? 'margin-bottom:14px;' : ''}">${h}</div>`; }
// Writing space goes on the question itself: LibreTexts' PDF maker drops empty paragraphs.
const space = (h, px) => { const m = /^<(p|ul|div|figure)( style="([^"]*)")?>/.exec(h || ''); if (!m) throw new Error('no block for answer space: ' + String(h).slice(0, 80));
  const old = /padding-bottom:(\d+)px;/.exec(m[3] || ''), st = (m[3] || '').replace(/padding-bottom:\d+px;page-break-inside:avoid;/, '');
  return `<${m[1]} style="${st}padding-bottom:${px + (old ? +old[1] : 0)}px;page-break-inside:avoid;">` + h.slice(m[0].length); };
function html(list, shift) { const out = []; let ul = 0; const close = n => { while (ul > n) { out.push('</li></ul>'); ul--; } };
  for (let i = 0; i < list.length; i++) { const p = list[i]; if (!p) continue;
    if (p.t === 'Table') { close(0); out.push(tbl(p)); continue; }
    if (p.t !== 'Paragraph') { unknown.add(p.t); continue; }
    const nb = p.o.numbering, lv = hl(p);
    if (nb) { const n = nb.level + 1; if (ul >= n) { close(n); out.push('</li><li>'); } while (ul < n) { out.push('<ul><li>'); ul++; } out.push(link(inline(p.o.children))); continue; }
    close(0);
    if (lv) { const n = Math.max(2, lv - shift); out.push(`<h${n}>${inline(p.o.children, true)}</h${n}>`); continue; }
    if (hasImg(p) && !(newFigs && p.o.children.some(k => k.t === 'ImageRun' && k.o.floating))) {   // a picture beside text stays in its paragraph
      const nx = list[i + 1], cap = nx && nx.t === 'Paragraph' && center(nx) && !hasImg(nx) && /^\s*Figure/.test(strip(inline(nx.o.children))) ? inline(nx.o.children) : '';
      out.push(`<figure style="text-align:center;margin:1em 0;">${inline(p.o.children)}${cap ? `<figcaption>${cap}</figcaption>` : ''}</figure>`); if (cap) i++; continue; }
    const t = inline(p.o.children);
    if (!t) { const sp = p.o.spacing || {}, a = Math.max(sp.after || 0, newFigs && sp.lineRule === 'exact' ? sp.line : 0); if (a > 300 && out.length && !(newFigs && /<table/.test(out[out.length - 1]))) { let k = out.length - 1; if (/^<\/li><\/ul>/.test(out[k])) while (!out[k].startsWith('<ul')) k--; out[k] = space(out[k], tw(a)); } continue; }
    if (center(p) && /^\s*Table/.test(strip(t)) && list[i + 1] && list[i + 1].t === 'Table') { out.push(tbl(list[++i], t)); continue; }
    out.push(para(p)); }
  close(0); return out.join('\n').replace(/<li>\n/g, '<li>').replace(/\n<\/li>/g, '</li>'); }
// ---------- labs ----------
const LABS = [['exp01','Functional Groups'],['exp02','Structures of Alkanes'],['exp03','Hydrocarbons'],['exp04','Alcohols and Phenols'],['exp05','Aldehydes and Ketones'],['exp06','Carboxylic Acids and Esters'],['exp07','Amines and Amides'],['exp08','Tests for Carbohydrates'],['exp09','Lipids'],['exp10','Aspirin and Analgesics'],['exp11','Amino Acids'],['exp12','Peptides and Proteins'],['exp13','Enzymes'],['exp14','Vitamins'],['exp15','Nucleic Acids and DNA Extraction'],['workshop_carbohydrates','Workshop- Types of Carbohydrates'],['workshop_chirality','Workshop- Chirality Stations']];
function collect(name) { const f = path.join(SRC, name.includes('/') ? name : 'src/' + name) + '.js', save = process.argv; global.__COLLECT = []; process.argv = [save[0], f, FIG, '/dev/null'];
  require(f); process.argv = save; const g = global.__COLLECT; global.__COLLECT = null; if (g.length !== 1) throw new Error(name + ': ' + g.length + ' builds'); return g[0].children.flat(Infinity); }
const PARTS = [['intro','Introduction',/^(Goals)$/],['procedure','Safety and Procedure',/^Hazards/],['prelab','Pre-Lab Questions',/^Pre-Lab/],['report','Report Sheet',/^Report Sheet/],['questions','Post-Lab Report',/^Post-Lab/]];
const FOOT = '\n<p style="font-size:0.9em;color:#555;">These procedures are written for a supervised teaching laboratory.</p>\n';   // LibreTexts adds its own credit line to every page
fs.rmSync(OUT, {recursive: true, force: true}); fs.mkdirSync(OUT, {recursive: true});
const book = {title: 'CHEM 3B Laboratory Manual', front: [], chapters: [], back: []}, sizes = [];
// "D. [structure] ____" question parts line up with the typed parts instead of sitting centered
const partFig = h => h.replace(/<figure style="text-align:center;margin:1em 0;([^"]*)">(<strong>[A-Z]\.\s*<\/strong>)<img ([^>]*?)style="/g, '<figure style="text-align:left;margin:1em 0 1em 36px;$1">$2<img $3style="display:inline-block;vertical-align:middle;');
const lastSpace = h => { const L = h.split('\n'), px = [...h.matchAll(/padding-bottom:(\d+)px/g)].map(m => +m[1]).pop(), k = L.length - 1; if (px && /^<p/.test(L[k]) && !/padding-bottom/.test(L[k])) L[k] = space(L[k], px); return L.join('\n'); };
// The LibreTexts PDF holds every picture to 3 in tall (216 pt). Figures that would print under 92% of their size in the manual get a print rule with that size.
const tallPrint = h => { const rules = []; h = h.replace(/<img src="([^"]*\/source\/([^"]+\.png))"([^>]*?) width="(\d+)"/g, (m, u, f, rest, w) => { const b = fs.readFileSync(path.join(SRC, f)), W = b.readUInt32BE(16), H = b.readUInt32BE(20), wpt = Math.min(w * 0.75, 478.8, 475 * W / H);
  if (wpt * H / W * 0.92 <= 216) return m; const c = 'dd-tall' + (rules.length + 1), inch = (wpt / 72).toFixed(2); rules.push(`img.${c} { width: ${inch}in !important; height: auto !important; max-width: ${inch}in !important; max-height: 6.7in !important; }`); return `<img src="${u}"${rest} width="${w}" class="${c}"`; });
  // The PDF maker drops the first style block on a page, so a dummy comes first and the print rules go last on the page.
  return rules.length ? '<style type="text/css">/*<![CDATA[*/ .dd-first { color: inherit; } /*]]>*/</style>\n' + h.trimEnd() +
    `\n<style type="text/css">/*<![CDATA[*/ @media print { ${rules.join(' ')} } /*]]>*/</style>\n` : h; };
const save = (file, list, shift) => { inAppendix = /^appendix/.test(file); const BOX = '<span style="display:inline-block;width:0.8em;height:0.8em;border:1px solid #333;line-height:0.8em;">&nbsp;</span>';   // the PDF font has no checkbox character
  const h = partFig(/_(prelab|questions)/.test(file) ? lastSpace(html(list, shift)) : html(list, shift)).replace(/☐/g, BOX).replace(/☒/g, BOX.replace('&nbsp;', 'x')).replace(/\\text\{ *\}/g, '').replace(/ +\}(?=\\times|-)/g, '}').replace(/(\\times|-)\\text\{ +/g, '$1\\text{').split('<p style="text-align:center;">\\(').join('<p style="text-align:center;overflow-x:auto;overflow-y:hidden;padding:4px 0;">\\(').replace(/⟶/g, '→').replace(/⇌/g, '\\(\\rightleftharpoons\\)').replace('<h2>Answer Sheet</h2>', '<h2 style="page-break-before:always;">Answer Sheet</h2>') + (/_procedure/.test(file) ? FOOT : '\n'); fs.writeFileSync(path.join(OUT, file), NEW ? tallPrint(h) : h); sizes.push(h.length); return file; };
function chapter(src, title, n, all, parts) { const name = path.basename(src), ch = {n, title, src: name, pages: []}; let cur = null; all = all.filter(p => hl(p) !== 1);
  const bins = {}; for (const p of all) { const lv = hl(p), t = lv ? strip(inline(p.o.children, true)) : ''; const m = lv && parts.find(x => x[2].test(t) && !bins[x[0]] && (!x[3] || x[3](bins))); if (m) cur = m[0]; if (!cur) throw new Error(name + ': text before Goals');
    (bins[cur] = bins[cur] || []).push(p); }
  for (const [key, label] of parts) { let b = bins[key]; if (!b) continue; const first = strip(inline(b[0].o.children, true)), hazards = /^Hazards/.test(first);
    if (key !== 'intro' && !hazards) b = b.slice(1);             // the page title already says it
    if (hazards) { const k = b.findIndex(p => hl(p) === 2); b.slice(0, k).forEach(p => { if (hl(p) > 2) p.o.heading = 'HeadingLevel.HEADING_' + (hl(p) - 1); }); }
    const own = key !== 'intro' && !hazards; ch.pages.push({title: key === 'procedure' && !hazards ? 'Procedure' : /^Answer Sheet/.test(first) ? 'Answer Sheet' : label, file: save(`${name}_${key}.html`, b, own ? 1 : 0)}); }
  return ch; }
if (!NEW) {
LABS.forEach(([name, title], n) => book.chapters.push(chapter(name, title, n + 1, collect(name), PARTS)));
for (const [fn, t] of [['toStudent','To the Student'],['safety','Laboratory Safety'],['contract','Laboratory Safety Agreement'],['waste','Chemical Waste Disposal'],['notebook','Laboratory Notebooks and Reports'],['measurement','Measurements and Uncertainty']])
  book.front.push({title: t, file: save(`front_${fn}.html`, FM[fn]().flat(Infinity).filter(p => hl(p) !== 1), 0)});
book.front.push({title: 'About This Manual', file: save('front_copyright.html', FM.copyright().flat(Infinity), 0)});
let ap = null; const apx = []; for (const p of collect('appendix')) { if (hl(p) === 1) { ap = {t: strip(inline(p.o.children, true)), l: []}; apx.push(ap); } else if (ap) ap.l.push(p); else if (p.o.children && inline(p.o.children)) unknown.add('text before appendix A'); }
apx.forEach(a => book.back.push({title: a.t.replace(': ', '- '), file: save('appendix_' + a.t[9] + '.html', a.l, 0)}));
} else {
const WEB = require('./web.js');
const PART27 = [['intro', 'Introduction', /^Goals$/], ['procedure', 'Safety and Procedure', /^(Hazards|Procedure)/], ['prelab', 'Pre-Lab Questions', /^Pre-Lab/], ['report', 'Report Sheet', /^(Report|Answer) Sheet/], ['questions', 'Apply What You Learned', /^Apply What/]];
const STATIONS = [['intro', 'Goals and Directions', /^Goals$/], ['chains', 'Open Chains (Stations 1–5)', /^Stations 1/], ['rings', 'Rings (Stations 6–10)', /^Stations 6/]];
const S27 = path.join(SRC, 'sp27'), part = f => require(path.join(S27, 'src', f + '.js')).flat(Infinity), dash = WEB.title;
newFigs = true;
for (const {file, header, front} of require(path.join(S27, 'parts.json'))) {
  if (front) { book.front.push({title: header, file: save(`front_${file}.html`, part(file).filter(p => hl(p) !== 1), 0)}); continue; }
  if (file === 'appendices') { let a = null; const apx = []; for (const p of part(file)) { if (hl(p) === 1) { a = {t: strip(inline(p.o.children, true)), l: []}; apx.push(a); } else if (a) a.l.push(p); else throw new Error('text before Appendix A'); }
    apx.forEach(x => book.back.push({title: dash(x.t), file: save('appendix_' + x.t[9] + '.html', x.l, 0)})); continue; }
  const m = /^Experiment (\d+): (.*)/.exec(header); book.chapters.push(chapter(file, m ? m[2] : dash(header), m ? +m[1] : null, part(file), /carbohydrate_stations/.test(file) ? STATIONS : PART27)); }
book.front.push({title: 'About This Manual', file: save('front_about.html', part('about'), 0)});
newFigs = false;   // the additional labs use the November 2026 helpers and figures; only complete labs go online
book.additional = require(path.join(S27, 'additional.json')).filter(a => a.status === 'complete').map(a => { const c = chapter('sp27/additional/' + a.file, dash(a.title), null, collect('sp27/additional/' + a.file), PARTS); return c; });
}
if (NEW) { const m = require('./web.js').finish(HOME, book); console.log('references with no target:', m); }
fs.writeFileSync(path.join(HOME, 'book.json'), JSON.stringify(book, null, 1) + '\n');
const miss = [...figs].filter(f => (WHERE[f] || []).length !== 1);
console.log(sizes.length, 'pages;', book.chapters.concat(book.additional || []).map(c => c.pages.length).join(','), '; figures', figs.size, '; missing files', miss, '; not handled', [...unknown]);
if (unknown.size || miss.length) process.exitCode = 1;
