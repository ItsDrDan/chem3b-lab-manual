const {P, bullet, h2, title} = require('../lib.js');
module.exports = [
title('Laboratory Notebooks and Reports'),
P('A laboratory notebook is a permanent record of what you planned, what you did, and what you observed. Professional scientists, nurses, and clinical laboratory staff keep records with the same care, because a record that is complete and honest can be checked by someone else. In this course, this manual is your notebook. Write your data and answers on the Report Sheets in this manual, and keep them in the book.'),
h2('Before Lab', {size: 28, color: '000000', after: 120, before: 280}),
bullet('Fill in your name, the date, your lab partner, and your section at the top of the Report Sheet.'),
bullet('Read the goals, and make sure you can say the purpose in your own words.'),
bullet('Try the Pre-Lab Questions.'),
bullet('Look over the tables on the Report Sheet, so you know what data to collect.'),
h2('During Lab', {size: 28, color: '000000', after: 120, before: 280}),
bullet('Record all data and observations directly in ink as you work, never on scrap paper to copy later.'),
bullet('Record everything you observe, including colors, odors, precipitates, gas bubbles, temperature changes, and anything unexpected. An observation that seems unimportant may explain a result later.'),
bullet('If you have trouble telling some colors apart, tell your instructor. A partner can confirm a color change with you, and you can record it as lighter, darker, cloudy, or clear.'),
bullet('Record every measurement with its units and with all the digits the instrument gives (see Measurements and Uncertainty).'),
bullet('If you make a mistake, draw a single line through it so it can still be read. Do not erase, use correction fluid, or tear out pages.'),
bullet('Use unknown codes exactly as they are written on the sample.'),
h2('After Lab', {size: 28, color: '000000', after: 120, before: 280}),
bullet('Show every calculation, with units, at least once. If you use a spreadsheet, write out one example calculation by hand.'),
bullet('Answer the Apply What You Learned questions in complete sentences where a sentence is asked for.'),
bullet('Your data must be your own. Copying data from another student or making up data is academic dishonesty.')
];
