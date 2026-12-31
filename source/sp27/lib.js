/* Building blocks for the Spring 2027 edition. Each lab in src/ is a list of these.
   Text markup: **bold**  *italic*  _{subscript}  ^{superscript}  \* for a real asterisk.
   Every block takes an optional last argument that changes its layout defaults (kinds.json), e.g. {pageBreak:true}. */
const fs = require('fs'), path = require('path'), D = require('docx');
const K = require('./kinds.json'), ALT = require('./alt.json'), FIG = path.join(__dirname, 'fig');
const FONT = {HF: 'Arial', TNR: 'Times New Roman'}, W = 9360;
const HEAD = {Heading1: 'HEADING_1', Heading2: 'HEADING_2', Heading3: 'HEADING_3', Heading4: 'HEADING_4'};

function runs(s, o = {}) {
  const out = []; let b = !!o.bold, i = false;
  for (const t of String(s).split(/(\\\*|\*\*|\*|_\{[^}]*\}|\^\{[^}]*\})/)) {
    if (!t) continue; if (t === '**') { b = !b; continue; } if (t === '*') { i = !i; continue; }
    const v = /^([_^])\{(.*)\}$/.exec(t), text = v ? v[2] : t === '\\*' ? '*' : t;
    out.push(new D.TextRun({text, bold: b, italics: i, font: FONT[o.font || 'TNR'], size: o.size || 24, color: o.color,
      ...(v ? {[v[1] === '_' ? 'subScript' : 'superScript']: true} : {}), ...(o.underline ? {underline: {type: 'single'}} : {})})); }
  return out; }
// a figure inside text or a table cell; alt text comes from alt.json. {float:true} sets it at the right margin
const pic = (name, w, h, o = {}) => ({run: () => [new D.ImageRun({type: 'png', data: fs.readFileSync(path.join(FIG, name)), transformation: {width: w, height: h}, altText: {name, title: '', description: ALT[name] || ''},
  ...(o.float ? {floating: {horizontalPosition: {relative: 'margin', align: 'right'}, verticalPosition: {relative: 'paragraph', offset: 0}, wrap: {type: D.TextWrappingType.SQUARE, side: D.TextWrappingSide.LEFT}, margins: {top: 0, bottom: 40000, left: 120000, right: 0}, allowOverlap: true}} : {})})]});
const link = (url, text) => ({run: o => [new D.ExternalHyperlink({link: url, children: runs(text, {...o, color: '0B4F9E', underline: true})})]});
const frac = (a, b) => ({frac: [a, b]});
const mk = x => typeof x === 'string' ? new D.MathRun(x) : new D.MathFraction({numerator: [].concat(x.frac[0]).map(mk), denominator: [].concat(x.frac[1]).map(mk)});
const math = (...x) => ({run: () => [new D.Math({children: x.map(mk)})]});
const content = (c, o) => [].concat(c).flatMap(x => typeof x === 'string' ? runs(x, o) : x.run(o));
function para(c, o) {
  const sp = {}; for (const k of ['before', 'after', 'line']) if (o[k] !== undefined && o[k] !== null) sp[k] = o[k]; if (o.rule) sp.lineRule = o.rule;
  const side = b => ({style: b.val, color: b.color, size: +b.sz, space: +b.space});
  return new D.Paragraph({children: content(c, o), spacing: Object.keys(sp).length ? sp : undefined, alignment: o.align, keepNext: o.keepNext || undefined, keepLines: o.keepLines || undefined, pageBreakBefore: o.pageBreak || undefined,
    run: o.mark ? {size: o.mark} : undefined, heading: HEAD[o.style] && D.HeadingLevel[HEAD[o.style]], numbering: o.level != null ? {reference: 'bul', level: o.level} : undefined,
    indent: o.left != null || o.hanging != null ? {left: o.left, hanging: o.hanging} : undefined, tabStops: o.tabs && o.tabs.map(t => ({type: t.val, position: +t.pos, leader: t.leader})),
    border: o.border && Object.fromEntries(Object.entries(o.border).map(([k, b]) => [k, side(b)]))}); }
const kind = k => (c, o) => para(c, {...K[k], ...o});
const labelled = (k, end) => (lab, c, o) => para(['**' + lab + end + '**', ...[].concat(c)], {...K[k], ...o});
const [title, h2, h3, h4, P, bullet, caption, tcaption, center] = ['title', 'h2', 'h3', 'h4', 'P', 'bullet', 'caption', 'tcaption', 'center'].map(kind);
const step = labelled('step', '\t'), item = labelled('item', '\t'), materials = (c, o) => labelled('materials', ' ')('Materials:', c, o);
const fig = (name, w, h, o) => para([pic(name, w, h)], {...K.fig, ...o});
const gap = o => para([], {...K.gap, ...o});
/* table([column widths], [rows], options). A cell is text, a pic(), an array of paragraphs, or {t: any of these, span, shade, align, ...}.
   options: head = number of header rows (1), h = row height or one per row, keep = keep the table on one page (true),
   hc / fc / bc = cell defaults for header rows, first column, and the rest. */
const CELL = {valign: 'top', margins: [60, 60, 100, 100], size: 22, after: 0}, HEADCELL = {bold: true, shade: 'E7ECF5'};
const bd = {style: 'single', size: 6, color: '000000'};
function table(widths, rows, o = {}) {
  const head = o.head ?? 1, keep = o.keep ?? true;
  return new D.Table({width: {size: widths.reduce((a, b) => a + b, 0), type: 'dxa'}, columnWidths: widths, layout: 'fixed', rows: rows.map((r, ri) => {
    const h = Array.isArray(o.h) ? o.h[ri] : ri < head ? null : o.h; let ci = 0;
    return new D.TableRow({cantSplit: true, tableHeader: ri < head, height: h ? {value: h, rule: 'atLeast'} : undefined, children: r.map(c => {
      const isO = c && typeof c === 'object' && !Array.isArray(c) && !c.run, first = ci === 0, base = {...CELL, ...(ri < head ? {...HEADCELL, ...o.hc} : {...o.bc, ...(first ? o.fc : {})}), keepNext: keep && ri < rows.length - 1, ...(isO ? c : {})};
      const span = base.span || 1, w = widths.slice(ci, ci += span).reduce((a, b) => a + b, 0), t = isO ? c.t : c, [top, bottom, left, right] = base.margins;
      return new D.TableCell({borders: {top: bd, bottom: bd, left: bd, right: bd}, width: {size: w, type: 'dxa'}, columnSpan: span > 1 ? span : undefined, verticalAlign: base.valign, margins: {top, bottom, left, right},
        shading: base.shade ? {fill: base.shade, type: 'clear', color: 'auto'} : undefined,
        children: (Array.isArray(t) ? t : [t]).map(p => p && p.p !== undefined ? para(p.p, {...base, ...p}) : para(p, base))}); })}); })}); }
module.exports = {D, K, W, FONT, FIG, runs, para, pic, link, frac, math, title, h2, h3, h4, P, bullet, caption, tcaption, center, step, item, materials, fig, gap, table};
