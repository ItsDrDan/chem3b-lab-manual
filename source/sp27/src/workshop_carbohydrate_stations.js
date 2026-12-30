const {P, bullet, caption, fig, gap, h2, h3, step, table, title} = require('../lib.js');
module.exports = [
title('Workshop: Carbohydrate Stations'),
h2('Goals', {size: 28, color: '000000', after: 80, before: 0}),
bullet('Draw sugars as Fischer projections, and label them D or L.'),
bullet('Tell whether two sugars are enantiomers or diastereomers.'),
bullet('Identify hemiacetals, hemiketals, acetals, and ketals in sugar rings.'),
h2('Directions'),
step('1.', 'Work with a partner or a small group. Your instructor tells you which station to start at.'),
step('2.', 'Read the task on the station card. Turn the models to compare them, but do not take them apart.'),
step('3.', 'Record your drawings and answers in the box with that station’s number.'),
step('4.', 'Leave the station as you found it. Move on when your instructor calls time.'),
step('5.', 'After Station 5 and after Station 10, have your instructor stamp or sign your page.'),
h2('Stations 1–5: Open Chains'),
bullet('A **chiral carbon** is bonded to **four different groups**. Mark each one with a star (\\*).'),
bullet('**Enantiomers** are mirror images that do not match. Every chiral carbon is reversed.'),
bullet('**Diastereomers** are not mirror images. Only some of the chiral carbons are reversed.'),
bullet('In a **Fischer projection**, each cross is a carbon, and the carbonyl carbon is at or near the top. Horizontal lines point toward you, and vertical lines point away from you.'),
bullet('**D or L:** find the chiral carbon farthest from the carbonyl group. If its –OH is on the **right**, the sugar is **D**. If it is on the **left**, the sugar is **L** (Figure 1).'),
fig('fg2_cs3.png', 612, 326),
caption('**Figure 1:** How to hold each model, and its Fischer projection. In D-threose, the bottom chiral carbon makes it D. Hold longer chains the same way, and turn the model to see one chiral carbon at a time.'),
h3('Answers: Stations 1–5', {before: 0, pageBreak: true}),
P('Name ___________________________________  Date ________________________________', {after: 280}),
P('Partner or group __________________________  Section ______________________________', {after: 280}),
table([3120, 3120, 3120], [
  ['Station 1', 'Station 2', 'Station 3']], {head: 0, h: 5000, bc: {bold: true}}),
gap({after: 0, line: 436, rule: 'exact'}),
table([4680, 4680], [
  ['Station 4', 'Station 5']], {head: 0, h: 4400, bc: {bold: true}}),
gap({after: 0, line: 436, rule: 'exact'}),
table([6160, 3200], [
  [['Stations 1–5 complete', {p: '☐ Stations left as we found them', bold: false}], 'Instructor stamp or signature:']], {head: 0, h: 900, bc: {bold: true}}),
h2('Stations 6–10: Rings', {before: 0, pageBreak: true}),
P('When a sugar forms a ring, its carbonyl carbon becomes the **anomeric carbon**. It is the ring carbon bonded to **two oxygen atoms**. The groups on it tell you its name. A **glycosidic bond** is part of an acetal or ketal.', {keepNext: true}),
table([3700, 5660], [
  ['Groups on the anomeric carbon', 'Name'],
  ['–OH, –OR, and an H', '**Hemiacetal** (formed from an aldehyde)'],
  ['–OH, –OR, and no H', '**Hemiketal** (formed from a ketone)'],
  ['Two –OR groups and an H', '**Acetal** (a hemiacetal that reacted with an alcohol)'],
  ['Two –OR groups and no H', '**Ketal** (a hemiketal that reacted with an alcohol)']], {hc: {align: 'center'}, fc: {bold: true}}),
h3('Answers: Stations 6–10'),
P('Name ___________________________________  Date ________________________________', {after: 280}),
P('Partner or group __________________________  Section ______________________________', {after: 280}),
table([9360], [
  ['Station 6']], {head: 0, h: 3350, fc: {bold: true}}),
table([9360], [
  ['Station 7']], {head: 0, h: 3350, fc: {bold: true}}),
gap({keepLines: true, after: 0, line: 264, pageBreak: true}),
table([9360], [
  ['Station 8']], {head: 0, h: 3500, fc: {bold: true}}),
table([9360], [
  ['Station 9']], {head: 0, h: 3900, fc: {bold: true}}),
table([9360], [
  ['Station 10']], {head: 0, h: 3500, fc: {bold: true}}),
gap({after: 0, line: 436, rule: 'exact'}),
table([6160, 3200], [
  [['Stations 6–10 complete', {p: '☐ Stations left as we found them', bold: false}], 'Instructor stamp or signature:']], {head: 0, h: 900, bc: {bold: true}}),
gap({before: null, after: null})
];
