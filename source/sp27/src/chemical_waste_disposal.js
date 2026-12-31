const {P, bullet, h2, table, tcaption, title} = require('../lib.js');
module.exports = [
title('Chemical Waste Disposal'),
P('Every wet lab has Waste Instructions that name the place for each tube, solution, and solid. Most liquid chemical waste goes in a labeled waste container, such as halogenated or non-halogenated organic waste. Read the label before you pour.'),
tcaption('**Table 1: Where Waste Goes in This Manual**'),
table([2500, 4060, 2800], [
  ['Where', 'What goes there', 'Examples'],
  ['Halogenated waste container', 'Organic compounds that contain a halogen (F, Cl, Br, I), and any mixture that contains iodine (I₂).', 'Iodine test tubes, iodine titration flasks'],
  ['Non-halogenated organic waste container', 'Organic solvents, reagents, and compounds without a halogen, and test mixtures that contain silver or copper.', 'Hexane, ethanol, acetone, esters, treated Tollens’ test tubes, and the Experiment #7 bench waste beaker after the bubbling stops'],
  [{t: '**Drain**, with plenty of water', bold: false}, 'Only the non-harmful solutions named in the Waste Instructions.', 'Salt water, sugar solutions, milk, vinegar'],
  ['Trash', 'Dry solid waste.', 'Used TLC plates, filter paper, test papers, gloves'],
  ['Broken-glass box', 'Broken glass and glass capillary tubes.', 'A chipped test tube, used capillary tubes']], {hc: {align: 'center'}, fc: {bold: true}}),
h2('General Rules', {size: 28, color: '000000', after: 120, before: 280}),
bullet('Never pour chemicals down the drain or put them in the trash unless the Waste Instructions or your instructor says so.'),
bullet('If a mixture contains iodine or an organic compound with a halogen, it goes in the halogenated container, even if it also contains other organic compounds.'),
bullet('Your instructor will tell you if a lab uses a different container than the one listed. If a lab tells you to treat a tube before you pour it, do that step first. It prevents dangerous reactions in the container.'),
bullet('Rinse test tubes into the same waste container as their contents before washing them.'),
bullet('Keep waste containers closed when you are not adding to them, and never overfill them.'),
bullet('If a glove or paper towel is wet with a hazardous chemical, ask before you throw it away.'),
bullet('If you are not sure where something goes, ask before you pour.')
];
