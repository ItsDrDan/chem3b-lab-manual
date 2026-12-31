// Web styling for the Spring 2027 LibreTexts pages: colored boxes, tables, links between pages, print page breaks, and the Index.
// Only tags and styles are added; check_sp27.py still compares every word with the Word file. Color is never the only cue: every box keeps its heading.
const fs = require('fs'), path = require('path');
const NAVY = '#1f4e79', KEEP = 'page-break-inside:avoid;break-inside:avoid;', NEXT = 'page-break-after:avoid;break-after:avoid;';
const BOX = [   // heading, background, edge, heading color
  [/^Hazards( and Safety Instructions)?$/, '#fdf0ef', '#c62828', '#8a1c1c'],
  [/^Waste Instructions$/, '#fff8e1', '#e0a100', '#5f4600'],
  [/^Goals$/, '#edf4fb', NAVY, NAVY],
  [/^Where You Will See This$/, '#eef7ee', '#2e7d32', '#1e5b2e']];
const plain = h => h.replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').trim();
const addStyle = (tag, st) => / style="/.test(tag) ? tag.replace(/ style="/, ` style="${st}`) : tag.replace(/^<(\w+)/, `<$1 style="${st}"`);
const box = (bg, edge, extra = '') => `background:${bg};border-left:6px solid ${edge};border-radius:6px;padding:12px 16px;margin:0 0 18px 0;${extra}`;

function boxes(h) { const L = h.split('\n'), out = []; let open = false;
  for (const x of L) { const m = /^<h([2-4])>(.*?)<\/h\1>/.exec(x);
    if (m || (open && /^<p style="font-size:0\.9em/.test(x))) { if (open) { out.push('</div>'); open = false; } }
    const b = m && BOX.find(b => b[0].test(plain(m[2])));
    if (b) { out.push(`<div style="${box(b[1], b[2], KEEP)}">`); open = true; out.push(x.replace(/^<h(\d)>/, `<h$1 style="margin-top:0;color:${b[3]};">`)); } else out.push(x); }
  if (open) { while (out[out.length - 1] === '') out.pop(); out.push('</div>', ''); }
  return out.join('\n'); }

function tables(h) { return h.replace(/<table[\s\S]*?<\/table>/g, t => { const head = /<thead>/.test(t), cols = (t.match(/<col /g) || []).length;
  return t.replace(/ border="1"/, '').replace(/<tr[\s\S]*?<\/tr>/g, r => { let n = 0; const check = /Instructor check:|Initials or stamp|Check-[Oo]ut|stamp or signature/.test(r);
    return r.replace(/<(t[dh])([^>]*) style="([^"]*)">([\s\S]*?)<\/\1>/g, (m, tag, a, st, c) => { const first = n++ === 0, white = /background:#fff;/.test(st);
      st = `border:1px solid #9fb3c8;padding:6px 8px;` + st;
      if (tag === 'th') st = st.replace(/background:#\w+;color:#000;/, `background:${NAVY};color:#fff;`);
      else if (white && check) st = st.replace('background:#fff;', 'background:#eef7ee;');
      else if (white && first && head && cols > 1 && !/colspan/.test(a) && plain(c)) st = st.replace('background:#fff;', 'background:#f3f7fb;');
      if (!/background:#fff;/.test(st)) c = c.replace(/(<img [^>]*style=")/g, '$1mix-blend-mode:multiply;');   // no white rectangles on tinted cells
      return `<${tag}${a} style="${st}">${c}</${tag}>`; }); }); }); }

function breaks(h, report) { const L = h.split('\n');
  return L.map((x, i) => { const nx = L.slice(i + 1).find(y => y && !/^<\/?div style="background/.test(y)) || '';
    if (/^<h[2-4]/.test(x)) return addStyle(x, NEXT + (report && /^<h2/.test(x) ? `background:#e6eff8;border-left:6px solid ${NAVY};border-radius:4px;padding:6px 12px;margin:22px 0 12px 0;` : ''));
    if (/^<p/.test(x) && /^<div style="overflow-x/.test(nx) && plain(x).length < 260 && !/padding-bottom/.test(x)) return addStyle(x, NEXT);   // a short instruction stays with its table
    if (/^<figure/.test(x)) return addStyle(x, KEEP);
    return x; }).join('\n'); }

const anchors = h => h.replace(/<figure([^>]*)>([\s\S]*?)<\/figure>/g, (m, a, c) => { const k = /<figcaption>[\s\S]*?Figure ([A-F]\.)?(\d+)/.exec(c.replace(/&nbsp;/g, ' ')); return k ? `<figure id="figure-${((k[1] || '') + k[2]).toLowerCase().replace('.', '-')}"${a}>${c}</figure>` : m; })
  .replace(/<table( [^>]*)>(<caption>[\s\S]*?<\/caption>)/g, (m, a, c) => { const k = /Table ([A-F]\.)?(\d+)/.exec(plain(c)); return k ? `<table id="table-${((k[1] || '') + k[2]).toLowerCase().replace('.', '-')}"${a}>${c}` : m; })
  .replace(/<p([^>]*)>(<strong>Table ([A-F])\.(\d+): )/g, (m, a, c, l, n) => `<p id="table-${l.toLowerCase()}-${n}"${a}>${c}`)
  .replace(/<h([2-4])([^>]*)>([A-F])\. /g, (m, n, a, c) => `<h${n} id="part-${c.toLowerCase()}"${a}>${c}. `);

function links(h, me, ctx) { const {ids, chap, has} = ctx, S = '(?:&nbsp;| )', mine = chap[me];   // chap: file -> chapter; has: file -> set of anchors
  const a = (file, t, frag) => file && ids[file] ? `<a href="/@go/page/${ids[file]}${frag ? '#' + frag : ''}">${t}</a>` : t;
  const inChapter = (c, frag) => c && c.pages.map(p => p.file).find(f => has[f].has(frag));
  const front = Object.fromEntries(ctx.book.front.map(p => [p.title, p.file])), exp = n => ctx.book.chapters.find(c => c.n === +n), types = ctx.book.chapters.find(c => /types_of/.test(c.src));
  const chapLink = (c, t) => c && c !== mine ? `<a href="/@go/page/${ids[c.src]}">${t}</a>` : t;
  const RE = new RegExp([`Appendices${S}([A-F])${S}and${S}([A-F])\\b`, `(Appendix)${S}([A-F])\\b`, `(Table|Figure)${S}([A-F]\\.\\d+)`, `(Tables?|Figures?)${S}(\\d+)([a-z])?((?:${S}(?:and|to)${S}\\d+[a-z]?|–\\d+)?)(?=(${S}in${S}(?:the${S})?Experiment${S}#(\\d+))?)`, `(?:Experiment${S})?#(\\d+)\\b`, `Introduction${S}([A-F])\\b`,
    '(Laboratory Safety|Chemical Waste Disposal|Laboratory Notebooks and Reports|Measurements and Uncertainty)', '(Types of Carbohydrates)'].join('|'), 'g');
  let skip = 0, first = true;
  return h.split(/(<[^>]*>)/).map((x, i) => { if (i % 2) { if (/^<(a|h\d|caption|figcaption|style)\b/.test(x)) { skip++; first = true; } else if (/^<\/(a|h\d|caption|figcaption|style)>/.test(x)) skip--; return x; }
    if (skip) return x;
    return x.replace(RE, (t, l1, l2, ap, apL, k2, n2, k, n, sub, more, inx, expN, e, intro, fr, ty) => {
      if (l1) return 'Appendices ' + a(`appendix_${l1}.html`, l1) + ' and ' + a(`appendix_${l2}.html`, l2);
      if (ap) return a(`appendix_${apL}.html`, t);
      if (k2) { const f = `appendix_${n2[0]}.html`, id = `${k2.toLowerCase()}-${n2.toLowerCase().replace('.', '-')}`; if (!has[f] || !has[f].has(id)) { ctx.miss.push([me, t]); return t; } return f === me ? `<a href="#${id}">${t}</a>` : a(f, t, id); }
      if (k) { const id = `${k.replace(/s$/, '').toLowerCase()}-${n}`, c = expN ? exp(expN) : mine; if (!expN && has[me].has(id)) return t; const f = inChapter(c, id); if (!f) { ctx.miss.push([me, t]); return t; } return a(f, t, id); }
      if (e) { const c = exp(e); if (!c) ctx.miss.push([me, t]); return chapLink(c, t); }
      if (intro) return mine ? a(inChapter(mine, 'part-' + intro.toLowerCase()), t, 'part-' + intro.toLowerCase()) : t;
      if (fr) return front[fr] === me ? t : a(front[fr], t);
      if (ty) return chapLink(types, t);
      return t; }); }).join(''); }

function style(h, file, ctx) {
  h = boxes(h); h = tables(h); h = breaks(h, /_report\.html$|stations_(chains|rings)/.test(file));
  h = h.replace(/<p( style="([^"]*)")?><strong>Materials:/g, (m, a, st) => `<p style="background:#f3f6f9;border-left:4px solid #8aa4bf;border-radius:4px;padding:8px 12px;margin:8px 0 12px 0;${/avoid/.test(st || '') ? NEXT : ''}"><strong>Materials:`);
  h = h.replace(/((?:<p[^>]*>(?:Name|Lab Partner|Partner or group)\b[^\n]*___[^\n]*<\/p>\n)+)/g, m => `<div style="border:1px solid #9fb3c8;border-radius:6px;background:#fbfcfe;padding:10px 14px 2px 14px;margin:0 0 16px 0;overflow-wrap:anywhere;">\n${m.replace(/<p( [^>]*)?>/g, '<p style="margin:0 0 10px 0;">').replace(/((?:Name|Date|Lab Partner|Partner or group|Section)[^_<]*_{3,})(\s|&nbsp;)*/g, '<span style="display:inline-block;width:49%;min-width:250px;max-width:100%;overflow:hidden;white-space:nowrap;vertical-align:bottom;">$1</span> ')}</div>\n`);
  h = h.replace(/<div style="overflow-x:auto;(margin-bottom:14px;)?">/g, '<div style="overflow-x:auto;margin:12px 0 18px 0;">');
  return h; }

// About page for the online book: no draft line, and the extra labs are part of it.
const ABOUT = [
  [/Spring 2027 Edition, December 2026\. Adapted from the 2026 Edition \(version 1\.0, November 2026\): the experiments were reordered and renumbered to follow the Spring 2027 class schedule, the Amino Acids and Enzymes experiments were left out, Essential Lab Skills was added,/,
    'Adapted from the 2026 Edition (version 1.0): the experiments were reordered and renumbered to follow the class schedule, Essential Lab Skills was added,'],
  [/<p><img [^>]*qr_manual\.png[^>]*>/, '<p>'], [/ Scan the code to open the manual’s(&nbsp;| )website\./, ''],
  [/<p><strong>License\./, '<p><strong>Extra labs.</strong> The chapters marked “Extra Lab” are complete experiments that are not on the regular class schedule. They follow the same format, so an instructor can add one or trade it for another&nbsp;lab.</p>\n<p><strong>Print version.</strong> A black-and-white version for printing is available as a separate download: <a href="/@api/deki/files/516591/CHEM_3B_Lab_Manual_Print_Version.docx">CHEM 3B Lab Manual, print version (Word, 8&nbsp;MB)</a>. It does not include the extra&nbsp;labs.</p>\n<p><strong>License.'],
  [/CHEM 3B open textbook on LibreTexts/, '<a href="/@go/page/488223">CHEM 3B open textbook on LibreTexts</a>']];
// The online book has its own title; the Instructor Edition has no CC BY license (2026-12-30).
const RENAME = [
  ['<p><strong>CHEM 3B Laboratory Manual: Introductory Organic and Biological&nbsp;Chemistry</strong></p>', '<p><strong>Introductory Organic and Biological Chemistry Laboratory Manual: Hands-On and Virtual Experiments for CHEM&nbsp;3B</strong></p>'],
  ['<em>CHEM 3B Laboratory Manual: Introductory Organic and Biological Chemistry</em>', '<em>Introductory Organic and Biological Chemistry Laboratory Manual</em>'],
  ['https://creativecommons.org/licenses/by/4.0/</a></p>', 'https://creativecommons.org/licenses/by/4.0/</a> The Instructor Edition is a separate document and is not covered by this&nbsp;license.</p>'],
];
function about(h) { for (const [a, b] of ABOUT.concat(RENAME)) { if (!(a.test ? a.test(h) : h.includes(a))) throw new Error('About page changed: ' + a); h = h.replace(a, b); } return h; }
// A table that the Word file splits for the printed page (same heading row again, no caption) stays one table online.
const joinTables = h => { const X = '(?:(?!</table>|</thead>)[\\s\\S])*', RE = new RegExp(`(<table[^>]*>(?:<caption>${X}?</caption>)?<colgroup>${X}?</colgroup>)(<thead>${X}</thead>)((?:(?!</table>)[\\s\\S])*)</tbody></table></div>\\s*<div style="overflow-x:auto[^>]*><table[^>]*><colgroup>${X}?</colgroup>\\2<tbody>`);
  while (RE.test(h)) h = h.replace(RE, '$1$2$3'); return h; };
const title = t => t.replace(/^Workshop: (.*)/, '$1 (Workshop)').replace(/^Additional Lab: (.*)/, '$1 (Extra Lab)').replace(/^(Appendix [A-F]): /, '$1. ');

// a screen reader needs a name for the blank corner cell of a table
const CORNER = {'enzymes_report.html': 'Observation', 'functional_groups_report.html': 'No.'};
const nameCorners = (h, f) => h.replace(/(<th [^>]*>)(<\/th>)/g, (m, a, b) => { if (!CORNER[f]) throw new Error('Blank table heading in ' + f); return a + CORNER[f] + b; });
// For the LibreTexts accessibility checker: a data table with no title gets one that only screen readers see, and its columns are listed; an answer box is layout.
const HIDE = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;';
const words = h => plain(h.replace(/<br ?\/?>/g, ' ')).replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
function answerBox(h) { const end = h.indexOf('</table>') + 8, t = h.slice(0, end);   // an answer box is not data: same look, no table
  if (/<table/.test(t.slice(6)) || /rowspan/.test(t)) throw new Error('answer box is not simple: ' + t.slice(0, 200));
  const w = [...t.matchAll(/<col style="(width:[^"]*)"/g)].map(m => m[1]), st = /<table[^>]*?style="([^"]*)"/.exec(t)[1], wide = /colspan/.test(t);   // a label across the box: each row is a box of its own
  const rows = [...t.matchAll(/<tr style="([^"]*)">([\s\S]*?)<\/tr>/g)].map(r => { let n = 0; const cells = r[2].replace(/<td( colspan="\d+")? style="/g, (m, c) => `<div class="dd-cell" style="display:table-cell;${c ? '' : (w[n++] || '')}`).replace(/<\/td>/g, '</div>');
    return `<div style="display:table-row;${r[1]}">${cells}</div>`; });
  const open = x => `<div class="${x ? 'dd-box-row' : 'dd-box'}" style="display:table;box-sizing:border-box;${x ? 'margin-top:-1px;' : ''}${st}">`;
  return open(false) + (wide ? rows.join('</div>' + open(true)) : rows.join('')) + '</div>' + h.slice(end); }
function tableNames(h, f) { const count = {}, list = []; let head = '', open = [];
  for (const m of h.matchAll(/<h[2-5][^>]*>([\s\S]*?)<\/h[2-5]>|<table[^>]*>|<\/table>|<th[ >]|<caption>/g)) {
    if (m[1] !== undefined) head = words(m[1]); else if (m[0] === '</table>') open.pop();
    else if (m[0].startsWith('<table')) { const t = {at: m.index, tag: m[0], head, th: false, cap: false}; list.push(t); open.push(t); }
    else if (m[0] === '<caption>') open[open.length - 1].cap = true; else open[open.length - 1].th = true; }
  for (const t of list) if (t.th && !t.cap) { t.n = count[t.head] = (count[t.head] || 0) + 1; }
  for (const t of list.reverse()) { const rest = h.slice(t.at + t.tag.length); let tag = t.tag, cap = '';
    if (!t.th) { h = h.slice(0, t.at) + answerBox(h.slice(t.at)); continue; }
    { const row = (/<thead>[\s\S]*?<tr[\s\S]*?<\/tr>/.exec(rest) || [''])[0], cols = [...row.matchAll(/<th[^>]*>([\s\S]*?)<\/th>/g)].map(x => words(x[1])).filter(Boolean);
      if (cols.length) tag = tag.replace('<table', `<table summary="Columns: ${cols.join('; ').replace(/"/g, '&quot;')}"`);
      if (!t.cap) cap = `<caption style="${HIDE}">${t.head || 'Table on this page'}${count[t.head] > 1 ? `, table ${t.n} of ${count[t.head]}` : ''}</caption>`; }
    h = h.slice(0, t.at) + tag + cap + rest; }
  return h; }
function finish(home, book) { const dir = path.join(home, 'pages'), ids = JSON.parse(fs.readFileSync(path.join(home, 'page_ids.json'))), chap = {}, has = {}, H = {};
  for (const c of book.chapters.concat(book.additional)) c.pages.forEach(p => { chap[p.file] = c; });
  for (const f of fs.readdirSync(dir)) { let h = fs.readFileSync(path.join(dir, f), 'utf8'); if (f === 'front_about.html') h = about(h); H[f] = anchors(tableNames(nameCorners(joinTables(style(h, f)), f), f)).replace(/ target="_blank"/g, ''); has[f] = new Set([...H[f].matchAll(/ id="([^"]+)"/g)].map(m => m[1])); }
  const ctx = {ids, chap, has, book, miss: []};
  for (const f in H) fs.writeFileSync(path.join(dir, f), links(H[f], f, ctx));
  return ctx.miss; }
module.exports = {finish, title};
