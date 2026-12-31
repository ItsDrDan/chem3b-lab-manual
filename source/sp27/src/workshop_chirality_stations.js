const {P, bullet, caption, fig, gap, h2, h3, item, materials, step, table, title} = require('../lib.js');
module.exports = [
title('Workshop: Chirality Stations'),
h2('Goals', {size: 28, color: '000000', after: 80, before: 0}),
bullet('Decide whether a molecule is chiral, and star its chiral carbons.'),
bullet('Tell whether two models are the same molecule, enantiomers, or diastereomers.'),
bullet('Draw molecules with wedges and dashes.'),
h2('Introduction'),
P('Many molecules in the body are **chiral**. Like your left and right hands, a chiral molecule and its mirror image cannot be stacked exactly on top of each other. Enzymes and receptors are chiral too, so the two mirror-image forms of a drug can act very differently in the body. In this workshop you move through **10 stations**. Each one has models or a printed structure.'),
h3('Chiral Carbons and Enantiomers'),
bullet('A **chiral carbon** (chiral center) is bonded to **four different groups**. Star each one (\\*).'),
bullet('A molecule with one chiral carbon is **chiral**. It has an **enantiomer** (Figure 1).'),
bullet('A molecule that matches its mirror image is **achiral**.'),
fig('fg2_ch5.png', 370, 140),
caption('**Figure 1:** The two enantiomers of 2-butanol.'),
P('To compare two models, try to place one exactly on top of the other. If every group matches, they are the **same molecule**. If mirror images do not match, they are **enantiomers**.'),
h3('Molecules with Two Chiral Carbons'),
P('A molecule with two or more chiral carbons can have **diastereomers**. These are not mirror images of each other: at least one chiral carbon is the same, and at least one is reversed. A molecule with chiral carbons can still be achiral if one half is the mirror image of the other half.'),
h3('Wedges and Dashes'),
P('A **solid wedge** points toward you. A **dashed wedge** points away from you. A **plain line** lies in the plane of the paper.'),
h3('Where You Will See This'),
bullet('**Health sciences:** One enantiomer of ibuprofen relieves pain much better than the other.'),
bullet('**Dental hygiene:** The two enantiomers of carvone taste different: spearmint and caraway.'),
bullet('**Engineering:** Special catalysts make only the enantiomer a medicine needs.'),
bullet('**Everyday life:** A left glove does not fit your right hand.'),
h2('Procedure', {before: 0, pageBreak: true}),
h3('Directions'),
materials('Snatoms kit (for stations where you build models), pencil, Answer Sheet'),
step('1.', 'Work with a partner. Your instructor tells you which station to start at.'),
step('2.', 'At each station, read the task on the station card. Look at the models from every side, and turn them to compare them. For a printed structure, draw it first.'),
step('3.', 'Record your drawings and answers in the box with that station’s number on the Answer Sheet. Star (\\*) every chiral carbon you are asked to find.'),
step('4.', 'If a station card asks you to build structures, compare them, and then take them apart. Do not take apart the models that are already there.'),
step('5.', 'Leave every station as you found it. Move on when your instructor calls time.'),
step('6.', 'When you have finished, return your Snatoms kit with all its pieces, and have your instructor stamp or sign the Answer Sheet.'),
h2('Pre-Lab Questions', {before: 240}),
item('1.', 'What makes a carbon a chiral carbon? Why is the carbon of a –CH₂– group never chiral?'),
item('2.', 'You have models of two molecules that are mirror images. How do you find out whether they are enantiomers or the same molecule?'),
item('3.', 'What do a solid wedge, a dashed wedge, and a plain line show?'),
item('4.', 'A molecule has two chiral carbons. In a second molecule, only one of them is reversed. Are the two molecules enantiomers or diastereomers? Explain.'),
item('5.', 'Name one everyday object that is chiral and one that is achiral. How can you tell?'),
h2('Answer Sheet', {border: {top: {val: 'single', color: '000000', sz: '24', space: '8'}}, before: 0, pageBreak: true}),
P('Name ___________________________________  Date ________________________________', {after: 280}),
P('Lab Partner ______________________________  Section ______________________________', {after: 280}),
table([9360], [
  ['Station 1']], {head: 0, h: 3300, fc: {bold: true}}),
table([9360], [
  ['Station 2']], {head: 0, h: 3300, fc: {bold: true}}),
table([9360], [
  ['Station 3']], {head: 0, h: 3300, fc: {bold: true}}),
gap({keepNext: true, after: 0, line: 20, rule: 'exact', mark: 2, pageBreak: true}),
table([9360], [
  ['Station 4']], {head: 0, h: 3300, fc: {bold: true}}),
table([9360], [
  ['Station 5']], {head: 0, h: 3180, fc: {bold: true}}),
table([9360], [
  ['Station 6']], {head: 0, h: 3180, fc: {bold: true}}),
table([9360], [
  ['Station 7']], {head: 0, h: 3180, fc: {bold: true}}),
gap({keepNext: true, after: 0, line: 20, rule: 'exact', mark: 2, pageBreak: true}),
table([9360], [
  ['Station 8']], {head: 0, h: 3180, fc: {bold: true}}),
table([9360], [
  ['Station 9']], {head: 0, h: 3900, fc: {bold: true}}),
table([9360], [
  ['Station 10']], {head: 0, h: 3900, fc: {bold: true}}),
gap({after: 0, line: 476, rule: 'exact'}),
table([6160, 3200], [
  [['**Workshop complete** (all stations assigned)', '☐ Snatoms kit returned with all pieces'], 'Instructor stamp or signature:']], {head: 0, h: 900, bc: {bold: true}, fc: {bold: false}}),
gap({before: null, after: null})
];
