#!/usr/bin/env node
/* Builds the Spring 2027 student manual as Word.
   node build.js                 -> out/CHEM3B_Lab_Manual_SP2027.docx
   node build.js additional      -> out/additional_*.docx (or name one, such as enzymes)
   node build.js exp02           -> out/exp02_hydrocarbons.docx (one part, with the manual's header and page numbers) */
const fs = require('fs'), path = require('path'), L = require('./lib.js'), {D, W, FONT} = L, {TNR, HF} = FONT;
const {unzipSync, zipSync, strFromU8, strToU8} = require('fflate');
const TOC = require('./toc.json'), PARTS = require('./parts.json'), only = process.argv[2];
const T = o => new D.TextRun({font: TNR, ...o}), read = f => require('./src/' + f + '.js');
const page = {size: {width: 12240, height: 15840}, margin: {top: 1160, right: 1080, bottom: 1000, left: 1800, header: 708, footer: 708}};   // bound on the inside edge
const hdr = (t, even) => new D.Header({children: [new D.Paragraph({alignment: even ? 'left' : 'right', border: {bottom: {style: 'single', size: 4, color: '8EA9DB', space: 4}}, spacing: {after: 120}, children: [T({text: t, size: 18, italics: true, color: '595959'})]})]});
const name = {text: 'CHEM 3B Laboratory Manual', size: 18, color: '595959'}, num = t => T({children: [t, D.PageNumber.CURRENT].filter(Boolean), size: 22});
const ftr = even => new D.Footer({children: [new D.Paragraph({tabStops: [{type: 'right', position: W}], children: even ? [num(), T({...name, text: '\t' + name.text})] : [T(name), num('\t')]})]});
const none = c => new c({children: [new D.Paragraph({children: []})]});
const section = (children, o = {}) => ({properties: {page: {...page, pageNumbers: o.numbers}, ...(o.odd ? {type: 'oddPage'} : {})}, children,
  headers: {default: o.header ? hdr(o.header) : none(D.Header), even: o.header ? hdr(o.header, true) : none(D.Header)}, footers: {default: o.plain ? none(D.Footer) : ftr(), even: o.plain ? none(D.Footer) : ftr(true)}});
const roman = {formatType: 'lowerRoman'};
const contents = () => [L.P('**Contents**', {font: 'HF', size: 56, color: '2F5496', before: null, after: 240, line: null, keepLines: false}),
  ...TOC.map(([t, p], i) => L.P(t + '\t' + p, {before: i && t.split(/[ #]/)[0] !== TOC[i - 1][0].split(/[ #]/)[0] && /^(App|Work)/.test(t) ? 160 : 0, after: 50, line: null, keepLines: false, tabs: [{val: 'right', pos: W, leader: 'dot'}]}))];
const extra = only && require('./additional.json').filter(a => a.file === only || only === 'additional');
if (extra && extra.length) { fs.mkdirSync(path.join(__dirname, 'out'), {recursive: true});   // additional labs use the older helpers in ../lablib.js and the figures in ../fig; each writes its own file
  for (const a of extra) { process.argv = [process.argv[0], a.file, path.join(__dirname, '..', 'fig'), path.join(__dirname, 'out', 'additional_' + a.file + '.docx')]; require('./additional/' + a.file + '.js'); }
  return; }
const secs = []; let docTitle = 'CHEM 3B Laboratory Manual';
if (!only) secs.push(section(read('cover'), {plain: true}), section([new D.Paragraph({children: []})], {plain: true}), section(read('about'), {plain: true}), section(contents(), {numbers: {start: 1, ...roman}}));
let first = true;
for (const {file, header, front} of PARTS) { if (only && !file.startsWith(only)) { if (!front) first = false; continue; }
  const start = only ? TOC.find(([t]) => t.replace('#', '').startsWith(header.replace('Appendices', 'Appendix A'))) : null; if (only) docTitle += ': ' + header;
  secs.push(section(read(file), {header, odd: !front, numbers: front ? roman : start ? {start: +start[1], formatType: 'decimal'} : first ? {start: 1, formatType: 'decimal'} : undefined})); if (!front) first = false; }
if (!secs.length) throw new Error('no part named ' + only);
const st = (n, font, size, color, before, after) => ({id: 'Heading' + n, name: 'Heading ' + n, basedOn: 'Normal', next: 'Normal', quickFormat: true, run: {font, size, bold: true, color}, paragraph: {spacing: {before, after}, keepNext: true, outlineLevel: n - 1}});
const doc = new D.Document({evenAndOddHeaderAndFooters: true, creator: 'Alexandra Aloia and Daniel Kwasniewski, Ph.D.', title: docTitle, description: 'CC BY 4.0', features: {updateFields: false},
  styles: {default: {document: {run: {font: TNR, size: 24, language: {value: 'en-US'}}}}, paragraphStyles: [st(1, HF, 56, '2F5496', 0, 240), st(2, HF, 40, '000000', 320, 160), st(3, HF, 28, '000000', 280, 120), {...st(4, TNR, 24, '000000', 160, 100), run: {font: TNR, size: 24, bold: true, italics: false, color: '000000'}},
    {id: 'TOC1', name: 'toc 1', basedOn: 'Normal', next: 'Normal', run: {font: TNR, size: 24}, paragraph: {spacing: {before: 60, after: 60}}}]},
  numbering: {config: [{reference: 'bul', levels: ['•', '◦'].map((text, level) => ({level, format: 'bullet', text, alignment: 'left', style: {paragraph: {indent: {left: 720 * (level + 1), hanging: 360}}}}))}]}, sections: secs});
D.Packer.toBuffer(doc).then(b => { const z = unzipSync(new Uint8Array(b)); let x = strFromU8(z['word/settings.xml']);   // two settings the docx package cannot write
  x = x.replace(/(<w:settings[^>]*>(<w:displayBackgroundShape\/>)?)/, '$1<w:mirrorMargins/>').replace('</w:compat>', '</w:compat><w:doNotAutoCompressPictures/>'); z['word/settings.xml'] = strToU8(x);
  const out = path.join(__dirname, 'out'); fs.mkdirSync(out, {recursive: true}); const f = path.join(out, only ? PARTS.find(p => p.file.startsWith(only)).file + '.docx' : 'CHEM3B_Lab_Manual_SP2027.docx');
  fs.writeFileSync(f, Buffer.from(zipSync(z, {level: 6}))); console.log('wrote', f, secs.length, 'sections'); });
