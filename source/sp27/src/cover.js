const {P, fig} = require('../lib.js');
module.exports = [
P('**CHEM 3B**', {font: 'HF', size: 64, color: '2F5496', after: 120, before: 600, align: 'center', line: null, keepLines: false}),
P('**Laboratory Manual**', {font: 'HF', size: 56, color: '2F5496', after: 120, align: 'center', line: null, keepLines: false}),
P('*Introductory Organic and Biological Chemistry*', {size: 32, after: 360, align: 'center', line: null, keepLines: false}),
fig('cover_dan.png', 520, 403, {after: 360, before: null, keepNext: false}),
P('Alexandra Aloia', {size: 28, after: 60, align: 'center', line: null, keepLines: false}),
P('Daniel Kwasniewski, Ph.D.', {size: 28, after: 240, align: 'center', line: null, keepLines: false}),
P('Department of Chemistry', {after: 40, align: 'center', line: null, keepLines: false}),
P('Fresno City College', {after: 360, align: 'center', line: null, keepLines: false}),
P('*Spring 2027 Working Draft*', {after: 40, align: 'center', line: null, keepLines: false}),
P('An open educational resource licensed under CC BY 4.0', {size: 22, after: 0, align: 'center', line: null, keepLines: false})
];
