#!/usr/bin/env python3
"""Builds libretexts/glossary.html, the table rows of the book's Glossary page (page 599110).
Each entry: chapter (its Introduction is linked), words, definition. The first word is the headword; the rest are only
matched by LibreTexts' pop-ups (matching is exact, so plurals are listed). Definitions follow the manual's own wording.
Keep commas out of headwords, and keep HTML style words such as "solid" out of the word lists."""
import html, pathlib, re
R = pathlib.Path(__file__).resolve().parent
PAGE = {1: 599137, 2: 599142, 3: 599147, 4: 599132, 5: 599152, 6: 599157, 7: 599162, 8: 599167, 9: 599172, 10: 599177, 11: 599182,
        12: 599187, 13: 599192, 14: 599197, 15: 599202, 16: 599207, 17: 599212, 'M': 599219, 'C': 599223}
G = [
# measurements
('M', 'significant figures', 'The digits of a measurement: all the digits you are certain of, plus one estimated digit.'),
('M', 'precision', 'How close repeated measurements are to each other.'),
('M', 'accuracy', 'How close a measurement is to the true or accepted value.'),
('M', 'random error', 'Error that makes repeated results scatter above and below an average value. Repeating the measurement and averaging reduces it.'),
('M', 'systematic error', 'Error that shifts every result in the same direction, such as a balance that is not zeroed. Repeating the measurement does not reveal it.'),
# 1 functional groups
(1, 'functional group, functional groups', 'A specific atom or group of atoms bonded in a specific way that gives a family of organic compounds its typical properties and reactions.'),
(1, 'heteroatom, heteroatoms', 'An atom other than C and H in an organic molecule, such as O, N, or Cl.'),
(1, 'hydroxyl group', 'The –OH group. It is bonded to a carbon atom in an alcohol.'),
(1, 'molar mass', 'The mass in grams of one mole of a substance (g/mol), found by adding the atomic masses of all the atoms in its formula.'),
(1, 'VSEPR theory, VSEPR', 'Valence-shell electron-pair repulsion theory: the electron groups around a central atom repel each other, so they spread out as far apart as possible. It is used to predict molecular shape.'),
(1, 'electron group, electron groups', 'A bonded atom or a lone pair on a central atom. A single, double, or triple bond each counts as one group.'),
(1, 'lone pair, lone pairs', 'A pair of electrons on an atom that is not used in a bond (a nonbonding pair).'),
(1, 'molecular shape', 'The arrangement of the atoms around a central atom. It depends on how many of the electron groups are lone pairs.'),
(1, 'electronegativity', 'The ability of an atom to attract the shared electrons in a bond.'),
(1, 'polar bond, polar bonds', 'A bond that shares electrons unequally because its two atoms have different electronegativities (a difference of about 0.5 or more). The more electronegative atom is partly negative (δ−) and the other is partly positive (δ+).'),
(1, 'polar molecule, polar molecules', 'A molecule that has polar bonds and a shape that does not let the bond dipoles cancel, so one end is partly negative and the other end is partly positive.'),
(1, 'intermolecular forces, IMF, IMFs', 'Attractions between molecules, or between ions and molecules. The larger the partial or full charges, the stronger the attraction.'),
(1, 'hydrogen bonding, hydrogen bond, hydrogen bonds', 'The attraction between an H bonded to O or N and a lone pair on another O or N. A compound with no O–H or N–H bond cannot hydrogen bond with itself.'),
(1, 'dipole–dipole forces, dipole–dipole', 'Attractions between polar molecules. They are the strongest IMF in a pure polar compound that cannot hydrogen bond with itself.'),
(1, 'London dispersion forces, London dispersion', 'Weak attractions between molecules. They are the only IMF between nonpolar molecules.'),
# 2 alkanes
(2, 'hydrocarbon, hydrocarbons', 'An organic compound made of only carbon and hydrogen.'),
(2, 'alkane, alkanes', 'A hydrocarbon with only single bonds. Alkane names end in -ane.'),
(2, 'saturated hydrocarbon, saturated hydrocarbons', 'A hydrocarbon whose carbon atoms are connected by only single bonds, so each carbon holds the maximum number of hydrogen atoms.'),
(2, 'molecular formula', 'A formula that gives only the number of each kind of atom, such as C<sub>3</sub>H<sub>8</sub>.'),
(2, 'complete structural formula', 'A drawing that shows every atom and every bond. It is also called an expanded structural formula.'),
(2, 'condensed structural formula, condensed structural formulas', 'A formula that groups the hydrogen atoms with the carbon they are bonded to, such as CH<sub>3</sub>CH<sub>2</sub>CH<sub>3</sub>.'),
(2, 'skeletal formula, skeletal structure, line-angle structural formula, line-angle', 'A zigzag drawing in which each corner and each line end is a carbon atom. The C and H atoms are not written, but heteroatoms and the hydrogens bonded to them are. It is also called a line-angle formula.'),
(2, 'wedge-dash drawing', 'A drawing that shows 3D shape: a plain line is a bond in the plane of the page, a solid wedge points toward you, and a dashed wedge points away from you.'),
(2, 'constitutional isomers', 'Compounds that have the same molecular formula but a different order of bonded atoms. One cannot be changed into the other without breaking bonds and forming new ones.'),
(2, 'density', 'Mass per unit volume, usually g/mL for a liquid.'),
(2, 'substituent, substituents', 'A branch or a halogen atom attached to the parent chain of a molecule.'),
(2, 'cycloalkane, cycloalkanes', 'An alkane whose carbon atoms are joined in a ring. It has two fewer hydrogen atoms than the alkane with the same number of carbons.'),
(2, 'haloalkane, haloalkanes, alkyl halide, alkyl halides', 'An alkane or cycloalkane in which a halogen atom (F, Cl, Br, or I) replaces a hydrogen atom. It is also called an alkyl halide.'),
('C', 'parent chain', 'The main chain of carbons that gives a compound its base name. It must contain the principal functional group.'),
('C', 'locant, locants', 'The number in a name that shows where a group is attached to the parent.'),
# 3 hydrocarbons
(3, 'alkene, alkenes', 'A hydrocarbon with at least one carbon–carbon double bond (C=C).'),
(3, 'alkyne, alkynes', 'A hydrocarbon with at least one carbon–carbon triple bond (C≡C).'),
(3, 'unsaturated hydrocarbon, unsaturated hydrocarbons', 'A hydrocarbon with a double or triple bond, such as an alkene or alkyne. The multiple bond is a very reactive site.'),
(3, 'aromatic compound, aromatic compounds', 'In CHEM 3B, a hydrocarbon that contains a benzene ring.'),
(3, 'cis–trans isomers, geometric isomers', 'Isomers that differ in the sides of a double bond their groups are on. In the cis isomer the carbon groups are on the same side, and in the trans isomer they are on opposite sides.'),
(3, 'catenation', 'The ability of carbon atoms to form stable covalent bonds with other carbon atoms, which creates long chains, rings, and complex structures.'),
(3, 'like dissolves like', 'The solubility rule that polar solvents dissolve polar and ionic substances, and nonpolar solvents dissolve nonpolar substances.'),
(3, 'combustion', 'The reaction of a compound with oxygen. Most organic compounds form carbon dioxide and water and release heat.'),
(3, 'exothermic', 'Describes a reaction that releases heat.'),
(3, 'addition reaction', 'A reaction in which atoms add across a double or triple bond, such as one Br atom bonding to each carbon of a C=C.'),
(3, 'substitution', 'A reaction in which one atom or group replaces another, such as a Br atom replacing an H atom of an alkane in bright light.'),
(3, 'diol', 'A compound with two alcohol (–OH) groups.'),
# 4 alcohols
(4, 'alcohol, alcohols', 'An organic compound with a hydroxyl group (–OH) bonded to a carbon atom that has only single bonds. It is primary (1°), secondary (2°), or tertiary (3°) when that carbon is bonded to one, two, or three other carbons.'),
(4, 'phenol, phenols', 'A compound with an –OH group bonded directly to a benzene ring. Phenol is also the name of the simplest one.'),
(4, 'Lucas reagent, Lucas test', 'Zinc chloride (ZnCl<sub>2</sub>) dissolved in concentrated hydrochloric acid. It replaces the –OH of an alcohol with –Cl, and how fast the mixture turns cloudy tells you whether the alcohol is 1°, 2°, or 3°.'),
(4, 'carbocation, carbocations', 'A carbon ion that has only three bonds and a positive charge.'),
(4, 'iron(III) chloride test', 'A test for phenols. A phenol bonds to the Fe<sup>3+</sup> ion to form a strongly colored complex ion, usually violet or purple.'),
(4, 'isomers, isomer', 'Compounds with the same molecular formula but different structures.'),
# 5 aldehydes and ketones
(5, 'carbonyl group', 'A carbon atom double-bonded to an oxygen atom (C=O).'),
(5, 'aldehyde, aldehydes', 'A compound whose carbonyl carbon has at least one hydrogen atom attached. The –CHO group is always at the end of a carbon chain.'),
(5, 'ketone, ketones', 'A compound whose carbonyl carbon is bonded to two other carbon atoms.'),
(5, 'methyl ketone, methyl ketones', 'A ketone with a methyl group bonded directly to the carbonyl carbon (CH<sub>3</sub>–CO–).'),
(5, 'iodoform test', 'A test for methyl ketones. Iodine in sodium hydroxide solution forms iodoform (CHI<sub>3</sub>), a pale yellow solid.'),
(5, 'oxidation', 'A loss of electrons. In organic chemistry, it usually means a gain of oxygen atoms or a loss of hydrogen atoms.'),
(14, 'reduction', 'A gain of electrons. An aldehyde or ketone is reduced when hydrogen atoms add to its C=O, which becomes C–OH.'),
(5, 'Tollens’ test, Tollens’ reagent', 'The silver-mirror test for aldehydes. The aldehyde is oxidized, and the silver ions in Tollens’ reagent, Ag(NH<sub>3</sub>)<sub>2</sub><sup>+</sup>, are reduced to silver metal.'),
(5, 'false positive', 'A test result that looks positive even though the substance being tested for is not there.'),
(5, 'waft', 'To fan a vapor toward your nose with your hand, with the container about 15 cm from your face. It is the safe way to smell a sample.'),
# 6 acids and esters
(6, 'carboxyl group', 'The –COOH group: a carbonyl group bonded to a hydroxyl group on the same carbon.'),
(6, 'carboxylic acid, carboxylic acids', 'An organic compound that contains a carboxyl group (–COOH). Carboxylic acids are weak acids.'),
(6, 'weak acid, weak acids', 'An acid in which only a small fraction of the molecules ionize in water.'),
(6, 'carboxylate ion', 'The –COO<sup>−</sup> ion that forms when a carboxylic acid gives up the H of its –COOH group.'),
(6, 'carboxylate salt', 'The ionic compound that forms when a carboxylic acid reacts with a strong base. It is much more soluble in water than the acid.'),
(6, 'ester, esters', 'A compound in which the H of a carboxyl group is replaced by a carbon group from an alcohol. Many esters have fruity odors.'),
(6, 'esterification', 'The reaction of a carboxylic acid with an alcohol to form an ester and water.'),
(6, 'hydrolysis', 'A reaction in which water breaks a bond and splits a molecule into smaller ones, such as an ester into its carboxylic acid and alcohol.'),
(6, 'saponification', 'The hydrolysis of an ester with a strong base such as NaOH. The products are a carboxylate salt and an alcohol. The word means soap making.'),
# 7 amines and amides
(7, 'amine, amines', 'A derivative of ammonia in which one or more hydrogen atoms have been replaced by carbon groups. It is primary (1°), secondary (2°), or tertiary (3°) when the nitrogen is bonded to one, two, or three carbon groups.'),
(7, 'aromatic amine', 'An amine whose nitrogen is bonded directly to a benzene ring, such as aniline.'),
(7, 'quaternary ammonium ion', 'An ion with four carbon groups on the nitrogen, which has no lone pair and carries a positive charge.'),
(7, 'weak base', 'A base in which only a small fraction of the molecules take an H<sup>+</sup> from water, such as ammonia or an amine.'),
(7, 'litmus paper', 'Paper that shows only whether a solution is acidic or basic. Blue litmus turns red in acid, and red litmus turns blue in base.'),
(7, 'amine salt, amine salts', 'The ionic compound that forms when an amine reacts with an acid. It is odorless and much more soluble in water than the amine.'),
(7, 'amide, amides', 'A compound with a carbonyl group bonded to a nitrogen atom. Amides are not bases.'),
(7, 'amidation', 'The reaction of a carboxylic acid with ammonia or with a primary or secondary amine to form an amide and water.'),
# 8 carbohydrate tests
(8, 'fermentation', 'The process in which enzymes in yeast break a sugar down to ethanol and carbon dioxide gas.'),
(8, 'Benedict’s test, Benedict’s reagent', 'A test for reducing sugars. The sugar’s aldehyde group reduces the blue Cu<sup>2+</sup> in Benedict’s reagent to copper(I) oxide (Cu<sub>2</sub>O), a brick-red solid.'),
(8, 'reducing sugar, reducing sugars', 'A sugar that can reduce the Cu<sup>2+</sup> in Benedict’s reagent. It has a free hemiacetal –OH, so its ring can open to the chain form.'),
(8, 'Seliwanoff’s test, Seliwanoff’s reagent', 'A test that tells ketoses from aldoses, using resorcinol in hot hydrochloric acid. A ketose turns deep red within about 1 minute, and an aldose reacts much more slowly.'),
(8, 'iodine test', 'A test for starch. Iodine fits inside the helix of amylose and gives a blue-black color.'),
# 9 lipids
(9, 'lipid, lipids', 'A biomolecule grouped by its solubility: lipids are mostly nonpolar, so they dissolve in nonpolar or low-polarity organic solvents but not in water.'),
(9, 'hydrolyzable', 'Describes a lipid with ester or amide bonds that water can break, with an acid, base, or enzyme. Waxes, fats and oils, phospholipids, and sphingolipids are hydrolyzable.'),
(9, 'triacylglycerol, triacylglycerols', 'An ester of glycerol and three fatty acids. Fats and oils are triacylglycerols.'),
(9, 'fatty acid, fatty acids', 'A long-chain carboxylic acid, usually 12 to 20 carbons long.'),
(9, 'saturated fatty acid', 'A fatty acid with only single carbon–carbon bonds.'),
(9, 'unsaturated fatty acid', 'A fatty acid with one or more C=C double bonds. In nature these are cis, which puts a bend in the chain.'),
(9, 'emulsion', 'Tiny droplets of oil spread evenly through water, as in a lotion.'),
(9, 'emulsifier', 'A substance with a polar end that attracts water and a nonpolar end that attracts oil. A lotion needs one so that its oil and water mix.'),
# 10 aspirin
(10, 'analgesic, analgesics', 'A pain reliever, such as aspirin, acetaminophen, ibuprofen, or naproxen.'),
(10, 'prostaglandins', 'Derivatives of 20-carbon fatty acids that form at the site of an injury and cause pain, fever, and inflammation. Aspirin blocks an enzyme that makes them.'),
(10, 'theoretical yield', 'The maximum mass of product that can form from the limiting reactant, calculated with stoichiometry.'),
(10, 'percent yield', 'The mass of product you actually collect divided by the theoretical yield, times 100%.'),
(10, 'positive control', 'A sample known to give a positive result. Compare your other samples with it.'),
(10, 'thin-layer chromatography, TLC', 'A way to separate the substances in a mixture on a plate coated with a thin layer of material, such as silica gel. A solvent climbs the plate and carries the substances different distances.'),
(10, 'stationary phase', 'In chromatography, the material that stays in place, such as silica gel or cellulose.'),
(10, 'mobile phase', 'In chromatography, the moving solvent that carries the mixture across the stationary phase.'),
(10, 'origin', 'The pencil line near the bottom of a TLC plate where the samples are spotted.'),
(10, 'Rf value', 'The retention factor: the distance a substance moved divided by the distance the solvent moved, both measured from the origin. It has no units and is always between 0 and 1.'),
# 11 amino acids
(11, 'amino acid, amino acids', 'A building block of proteins: a central α carbon bonded to an amino group, a carboxylic acid group, a hydrogen atom, and an R group.'),
(11, 'essential amino acid, essential amino acids', 'One of the nine amino acids the body cannot make, so they must come from the proteins we eat.'),
(11, 'R group, R groups', 'The side chain of an amino acid. The 20 amino acids differ only in their R groups.'),
(11, 'hydrophobic', '“Water-fearing”: nonpolar, like an R group made mostly of carbon and hydrogen.'),
(11, 'hydrophilic', '“Water-loving”: attracted to water, like an R group that forms hydrogen bonds with water.'),
(11, 'zwitterion, zwitterions', 'An ion with one positive charge and one negative charge, so its net charge is zero. Amino acids exist mostly as zwitterions near neutral pH.'),
(11, 'adsorption', 'Sticking to a surface, as when molecules stick to the polar surface of silica gel.'),
(11, 'ninhydrin', 'A reagent that detects free amino groups. When warmed, it gives a purple (blue-violet) color with most amino acids and proteins, and yellow with proline.'),
# 12 proteins
(12, 'peptide bond, peptide bonds', 'The amide bond that forms when the carboxylic acid group of one amino acid reacts with the amine group of another.'),
(12, 'condensation', 'A reaction that joins two molecules and releases a molecule of water. It forms esters, amides, peptide bonds, and glycosidic bonds.'),
(12, 'N-terminus', 'The end of a peptide with the free –NH<sub>2</sub> group. Its amino acid is named first.'),
(12, 'C-terminus', 'The end of a peptide with the free –COOH group. Its amino acid is named last and keeps its full name.'),
(12, 'polypeptide, polypeptides', 'A chain of many amino acids joined by peptide bonds.'),
(12, 'protein, proteins', 'A polypeptide with more than about 40 amino acids. Proteins make up skin, muscle, and hair, and act as enzymes and hormones.'),
(12, 'primary structure', 'The order (sequence) of amino acids in a protein, held together by peptide bonds.'),
(12, 'secondary structure', 'Regular folding of a protein’s backbone, such as an α helix or β-pleated sheet, held together by hydrogen bonds between peptide bonds.'),
(12, 'tertiary structure', 'The overall 3-D shape of one polypeptide chain, held by interactions between R groups.'),
(12, 'quaternary structure', 'Two or more folded polypeptide chains (subunits) held together, as in hemoglobin.'),
(12, 'denaturation', 'The unfolding of a protein when heat or a chemical disrupts its secondary, tertiary, and quaternary structures. The peptide bonds are not broken, but the protein can no longer do its job.'),
(12, 'coagulate', 'To clump together and become a solid, like an egg white as it cooks.'),
(12, 'isoelectric point', 'The pH at which a protein has a net charge of zero (pI). Its molecules no longer repel each other, so they clump together and come out of solution.'),
(12, 'casein', 'A protein found in milk.'),
(12, 'biuret test', 'A test for peptide bonds. Blue Cu<sup>2+</sup> in basic solution turns violet with molecules that have two or more peptide bonds.'),
# 13 enzymes
(13, 'enzyme, enzymes', 'A catalyst of living cells. Almost all enzymes are proteins.'),
(13, 'catalyst, catalysts', 'A substance that speeds up a reaction without being used up, by lowering the activation energy.'),
(13, 'activation energy', 'The energy barrier that reacting molecules must get over before they can form products.'),
(13, 'amylase', 'The enzyme that begins the digestion of starch. It is made by the salivary glands and the pancreas.'),
(13, 'dextrins', 'Shorter polysaccharides that form when amylase cuts a starch molecule. They give a red-brown iodine test.'),
(13, 'achromic point', 'The time it takes for the iodine test to stop changing color (to stay yellow-brown) as an enzyme breaks down starch.'),
(13, 'substrate, substrates', 'The reactant that an enzyme acts on. Starch is the substrate of amylase.'),
(13, 'active site', 'The pocket or groove on an enzyme where the substrate binds.'),
(13, 'lock-and-key model, lock-and-key', 'The older model of enzyme action, in which the active site has a rigid shape that fits only one substrate.'),
(13, 'induced-fit model, induced-fit', 'The model of enzyme action in which the active site is flexible and changes shape slightly to wrap around the substrate.'),
(13, 'optimum temperature', 'The temperature at which an enzyme is most active, about 37 °C for human enzymes.'),
(13, 'optimum pH', 'The pH at which an enzyme is most active, about 6.7–7.0 for salivary amylase.'),
(13, 'inhibitor, inhibitors', 'A substance that slows or stops an enzyme.'),
(13, 'competitive inhibitor', 'An inhibitor that looks like the substrate and blocks the active site.'),
(13, 'noncompetitive inhibitor', 'An inhibitor that binds somewhere else on the enzyme and changes its shape, so the active site no longer works well.'),
(13, 'irreversible inhibitor', 'An inhibitor that forms a strong bond to an enzyme and permanently inactivates it.'),
# 14 vitamins
(14, 'coenzyme, coenzymes', 'A molecule that helps an enzyme do its job. Many vitamins act as coenzymes.'),
(14, 'deficiency disease', 'A disease caused by a diet low in a vitamin, such as scurvy from too little vitamin C.'),
(14, 'water-soluble', 'Describes a vitamin (B or C) with many polar groups. Most are not stored in large amounts, so they must be eaten regularly.'),
(14, 'fat-soluble', 'Describes a vitamin (A, D, E, or K) that is mostly nonpolar hydrocarbon. It is stored in body fat.'),
(14, 'reducing agent', 'A substance that is easily oxidized and so reduces something else, such as vitamin C.'),
(14, 'titration', 'A way to measure exactly how much of one solution is needed to react completely with a sample.'),
(14, 'buret', 'The glassware that delivers the solution in a titration. Read its volume to the nearest 0.01 mL.'),
(14, 'indicator', 'A substance that shows the endpoint of a titration by its color. Starch is the indicator in the vitamin C titration.'),
(14, 'endpoint', 'The point in a titration when the indicator’s color change lasts. In the vitamin C titration, it is the first blue-black color that stays.'),
(14, 'standardization factor', 'The milligrams of vitamin C that react with 1 mL of your iodine solution, found by titrating a known amount of vitamin C.'),
# 15 nucleic acids
(15, 'nucleic acid, nucleic acids', 'A biomolecule that stores or carries genetic information: DNA or RNA.'),
(15, 'DNA', 'Deoxyribonucleic acid. It holds the instructions for making all of a cell’s proteins and is passed on when a cell divides.'),
(15, 'RNA', 'Ribonucleic acid. It carries copies of DNA’s instructions to the ribosomes, where proteins are built.'),
(15, 'nucleotide, nucleotides', 'The repeating unit of DNA and RNA: a phosphate group, a five-carbon sugar, and a nitrogen base.'),
(15, 'nitrogen base, nitrogen bases', 'A ring compound containing nitrogen atoms that is part of a nucleotide: A, G, C, T, or U.'),
(15, 'purine, purines', 'A nitrogen base with two fused rings: adenine or guanine.'),
(15, 'pyrimidine, pyrimidines', 'A nitrogen base with one ring: cytosine, thymine, or uracil.'),
(15, 'ribose', 'The five-carbon sugar in RNA. It has an –OH group on C2′.'),
(15, 'deoxyribose', 'The five-carbon sugar in DNA. It has only an –H on C2′, where ribose has an –OH.'),
(15, 'complementary', 'Describes two strands whose bases pair (in DNA, A with T and G with C), so the sequence of one decides the sequence of the other.'),
(15, 'antiparallel', 'Describes the two strands of DNA, which run in opposite directions: one from 5′ to 3′ and the other from 3′ to 5′.'),
(15, 'double helix', 'The shape of DNA, in which two strands twist around each other.'),
(15, 'octoploid', 'Having eight copies of each chromosome in every cell, like garden strawberries.'),
# 16 carbohydrates
(16, 'carbohydrate, carbohydrates', 'A chain of carbons with many –OH groups and one carbonyl group, or a larger molecule built from such units. Sugars, starches, and fibers are carbohydrates.'),
(16, 'monosaccharide, monosaccharides', 'A single sugar unit that cannot be broken down into smaller sugars by hydrolysis, such as glucose.'),
(16, 'disaccharide, disaccharides', 'Two monosaccharides joined by a glycosidic bond, such as maltose, lactose, or sucrose.'),
(16, 'polysaccharide, polysaccharides', 'A polymer of hundreds to many thousands of monosaccharide units joined by glycosidic bonds, such as starch.'),
(16, 'aldose, aldoses', 'A monosaccharide whose carbonyl is an aldehyde, such as glucose.'),
(16, 'ketose, ketoses', 'A monosaccharide whose carbonyl is a ketone, such as fructose.'),
(16, 'Fischer projection, Fischer projections', 'A drawing of a molecule with the carbon chain straight up and down and carbon 1 at the top. Horizontal bonds point toward you, and vertical bonds point away from you.'),
(16, 'Haworth structure, Haworth structures', 'A drawing that shows a sugar’s ring as a flat shape seen slightly from above, with each group drawn straight up or down.'),
(16, 'D sugar, D sugars', 'A sugar whose –OH is on the right in the Fischer projection, on the chiral carbon farthest from the carbonyl group. Almost all sugars in nature are D sugars.'),
(16, 'L sugar, L sugars', 'A sugar whose –OH is on the left in the Fischer projection, on the chiral carbon farthest from the carbonyl group.'),
(16, 'hemiacetal', 'The group that forms when an –OH of a sugar adds to its own aldehyde carbonyl and closes the ring. One carbon is then bonded to both an –OH and an –OR.'),
(16, 'anomeric carbon', 'The ring carbon that was the carbonyl carbon in the chain form of a sugar.'),
(16, 'anomers', 'The two ring forms of a sugar, which differ only at the anomeric carbon. For D sugars, the –OH points down in the α anomer and up in the β anomer.'),
(16, 'glycosidic bond, glycosidic bonds', 'The C–O–C bond from the anomeric carbon of one sugar to a carbon that carries an –OH group in another.'),
(16, 'starch', 'The form in which plants store glucose: a mixture of amylose and amylopectin.'),
(16, 'amylose', 'The unbranched part of starch: α-D-glucose units joined by α-1,4 glycosidic bonds.'),
(16, 'amylopectin', 'The branched part of starch: α-1,4 chains with an α-1,6 branch about every 25 glucose units.'),
(16, 'glycogen', 'The form in which animals store glucose, mainly in the liver and muscle. It branches about every 8–12 glucose units.'),
(16, 'cellulose', 'The main structural material of plants: an unbranched chain of β-D-glucose units joined by β-1,4 glycosidic bonds. It passes through our digestive tract as dietary fiber.'),
# 17 chirality
(17, 'chiral', 'Describes a molecule whose mirror image cannot be stacked exactly on top of it, like your left and right hands.'),
(17, 'achiral', 'Not chiral. The molecule and its mirror image are the same.'),
(17, 'chiral carbon, chiral carbons, chiral center', 'A carbon bonded to four different groups.'),
(17, 'enantiomers, enantiomer', 'Two molecules that are mirror images of each other and cannot be stacked exactly on top of each other.'),
(17, 'diastereomers', 'Stereoisomers that are not mirror images of each other. At least one chiral carbon is the same and at least one is reversed.'),
]


# chapter numbers in the Spring 2027 edition (same pages, renumbered 2026-12-30)
SP27 = {1: 16, 2: 17, 3: 2, 4: 3, 5: 5, 6: 6, 7: 4, 8: 7, 9: 8, 10: 9, 11: 18, 12: 11, 13: 19, 14: 12, 15: 10, 16: 13, 17: 14}

def rows(new=False):
    for ch, words, d in sorted(G, key=lambda e: e[1].split(',')[0].lower()):
        lab = {'M': 'Measurements and Uncertainty', 'C': 'Appendix C'}.get(ch, f'Section {SP27.get(ch) if new else ch}.1')
        cells = [('Word(s)', words), ('Definition', d), ('Image', '&nbsp;'), ('Caption', '&nbsp;'),
                 ('Link', f'<a href="/@go/page/{PAGE[ch]}">{lab}</a>'), ('Source', '&nbsp;')]
        yield '<tr>' + ''.join(f'<td data-th="{k}">{v}</td>' for k, v in cells) + '</tr>'


if __name__ == '__main__':
    seen, bad = set(), 0
    text = ' '.join(html.unescape(re.sub(r'<[^>]+>', '', p.read_text())) for p in (R / 'pages').glob('*.html')).lower().replace(' ', ' ')
    for ch, words, d in G:
        for w in (x.strip().lower() for x in words.split(',')):
            if w in seen:
                bad += 1; print('listed twice:', w)
            seen.add(w)
            if w not in text:
                print('not word for word in the manual:', w)
        if not d.endswith('.'):
            bad += 1; print('no period:', words)
    (R / 'glossary.html').write_text('\n'.join(rows()) + '\n')
    (R / 'sp27/glossary.html').write_text('\n'.join(rows(True)) + '\n')   # the rows on the live page
    print(len(G), 'entries,', len(seen), 'words, problems:', bad)
