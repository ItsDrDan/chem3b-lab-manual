"""Writes the pages that do not come from the Word file: For Instructors, the three virtual lab chapters, and every page summary.
Output: sp27/virtual/pages/*.html and sp27/virtual/plan.json (used to load the LibreTexts draft). Usage: python3 virtual.py"""
import json, pathlib, html
R = pathlib.Path(__file__).resolve().parent/"sp27"; V = R/"virtual"; ID = json.load(open(R/"page_ids.json"))
if (V/"page_ids.json").exists(): ID.update(json.load(open(V/"page_ids.json")))
IMG = json.load(open(V/"image_urls.json")) if (V/"image_urls.json").exists() else {}
HUB = "https://itsdrdan.github.io/chem3blabs/"; NAVY = "#1f4e79"; MAIL = "daniel.kwasniewski@fresnocitycollege.edu"
FIRST = '<style type="text/css">/*<![CDATA[*/ .dd-first { color: inherit; } /*]]>*/</style>\n'
def box(title, body, bg="#edf4fb", edge=NAVY, color=NAVY):
    return (f'<div style="background:{bg};border-left:6px solid {edge};border-radius:6px;padding:12px 16px;margin:0 0 18px 0;page-break-inside:avoid;break-inside:avoid;">\n'
            f'<h2 style="page-break-after:avoid;break-after:avoid;margin-top:0;color:{color};">{title}</h2>\n{body}\n</div>\n')
ul = lambda L: "<ul>" + "".join(f"<li>{x}</li>" for x in L) + "</ul>"
def button(url, text, small=False):
    pad = "12px 22px" if not small else "8px 14px"
    return f'<a href="{url}" target="_blank" rel="noopener" style="display:inline-block;background:{NAVY};color:#fff;font-weight:bold;text-decoration:none;border-radius:8px;padding:{pad};"><span style="color:#fff;">{text}</span></a>'

# lab folder, title, hands-on chapter (page_ids key) or None, label, summary, goals, picture description
EXP = [
 ("e03","Hydrocarbons","exp02_hydrocarbons","Experiment 2","Build cis and trans isomers, compare organic and inorganic compounds, and use the Baeyer test to decide whether an unknown is an alkene.",
  ["Build <em>cis</em> and <em>trans</em> isomers.","Compare how organic and inorganic compounds look, melt and dissolve.","Run the Baeyer test (KMnO<sub>4</sub>), and use it to classify an unknown."],"A test tube of cyclohexane in a fume hood. The liquid stays purple after KMnO4 is added."),
 ("e04","Alcohols","exp03_alcohols","Experiment 3","Classify alcohols with models, test how they mix with water and react with an oxidizing agent, then identify an unknown alcohol.",
  ["Classify alcohols as primary, secondary or tertiary.","Watch a Lucas test and explain the results.","Test solubility and oxidation, and use all your results to identify an unknown."],"Three test tubes and a water control for the Lucas test, behind the closed window of a fume hood."),
 ("e07","Amines and Amides","exp04_amines_and_amides","Experiment 4","Build and classify amines, turn an amine into its salt with acid, and break down an amide in acid and in base.",
  ["Classify amines as primary, secondary or tertiary.","Test the odor, solubility and pH of an amine, then neutralize it with HCl.","Hydrolyze acetamide in acid and in base, and identify the products."],"A model of isopropylamine after its nitrogen atom has picked up a hydrogen ion."),
 ("e05","Aldehydes and Ketones","exp05_aldehydes_and_ketones","Experiment 5","Model carbonyl compounds, compare their odor and solubility, and classify an unknown with the iodoform and Tollens’ tests.",
  ["Build carbonyl isomers, and model oxidation and reduction.","Compare the odor and solubility of aldehydes and ketones.","Use the iodoform and Tollens’ tests to classify an unknown."],"A test tube of anisaldehyde in a fume hood with a shiny silver coating on the glass."),
 ("e06","Carboxylic Acids and Esters","exp06_carboxylic_acids_and_esters","Experiment 6","Test carboxylic acids and their salts, make esters and identify them by odor, and split an ester with a base.",
  ["Test how carboxylic acids and their salts dissolve and react.","Make esters, and name each one from its odor.","Split methyl salicylate with a base (saponification)."],"A test tube of an ester mixture in a fume hood, with a note that it smells fruity."),
 ("e08","Tests for Carbohydrates","exp07_tests_for_carbohydrates","Experiment 7","Use fermentation, Benedict’s, Seliwanoff’s and iodine tests to tell carbohydrates apart, then identify an unknown.",
  ["Run four chemical tests on known sugars and starch.","Identify an unknown carbohydrate, and test honey.","Hydrolyze sucrose and starch, and follow the change with tests."],"A test tube of starch and HCl with a golden color, beside a hot water bath at 93 °C."),
 ("e09","Lipids","exp08_lipids","Experiment 8","Classify lipids, see how lecithin mixes oil with water, find unsaturated lipids with the Baeyer test, and make hand lotion.",
  ["Classify fatty acids and the lipids made from them.","Compare oil and water with and without lecithin.","Use the Baeyer test (KMnO<sub>4</sub>) to tell saturated from unsaturated lipids.","Make hand lotion, and find out what its ingredients do."],"Two stoppered test tubes. In one, oil floats on water. In the other, the mixture is milky."),
 ("e10","Aspirin and Analgesics","exp09_aspirin_and_analgesics","Experiment 9","Make aspirin and find your percent yield, test its purity, and use thin-layer chromatography to identify pain relievers.",
  ["Make aspirin from salicylic acid, and calculate the percent yield.","Test the pH and purity of your aspirin.","Use thin-layer chromatography (TLC) to identify the pain relievers in a tablet."],"A filter flask and funnel set up for vacuum filtration, with dry white crystals in the funnel."),
 ("e15","Nucleic Acids and DNA Extraction","exp10_nucleic_acids_and_dna_extraction","Experiment 10","Extract DNA from strawberries, test what the detergent and ethanol do, and build a short piece of DNA.",
  ["Extract DNA from strawberries, and explain what each step does.","Build the sugars, base pairs and a short strand of DNA.","Follow a gene from DNA to protein."],"A test tube with ethanol layered on a red strawberry extract, beside a wooden stick."),
 ("e12","Peptides and Proteins","exp11_peptides_and_proteins","Experiment 11","Build a peptide, denature egg albumin, isolate casein from milk, and compare amino acids and proteins with color tests.",
  ["Form and break peptide bonds with models.","Isolate casein from milk at its isoelectric point, and calculate the percent casein.","See how heat, acid, base, alcohol and silver ions affect a protein.","Compare amino acids and proteins with the biuret and ninhydrin tests."],"A test tube of casein that has turned blue-violet in a color test."),
 ("e14","Vitamins","exp12_vitamins","Experiment 12","Titrate a juice and a powdered drink with iodine to measure vitamin C, then find how much of it heat destroys.",
  ["Standardize an iodine solution with a vitamin C tablet.","Read a buret, and titrate a juice and a powdered drink.","Calculate how much vitamin C was destroyed by heating."],"A buret of brown iodine solution clamped above a waste beaker, with the iodine bottle beside it.")]
WS = [
 ("wcarb","Types of Carbohydrates","workshop_types_of_carbohydrates","Workshop","Build sugars as Fischer projections, close them into rings, and join them into disaccharides and polysaccharides.",
  ["Draw glucose, galactose and fructose as Fischer projections.","Close each sugar into α and β rings (Haworth structures).","Join sugars into disaccharides, amylose, amylopectin and cellulose."],"Two glucose rings joined by a glycosidic bond, with a note that water was released."),
 ("wchir","Chirality Stations","workshop_chirality_stations","Workshop","Turn and stack 3-D models at ten stations to tell identical molecules, enantiomers and diastereomers apart.",
  ["Find the chiral carbons in a molecule, and mark them with a star.","Stack models to tell the same molecule, enantiomers and diastereomers apart.","Draw molecules with wedges and dashes."],"A 3-D ball-and-stick model of glyceraldehyde.")]
EX = [
 ("e01","Functional Groups","functional_groups","Extra Lab","Build 12 molecules, name each functional group, and predict shape, polarity and the strongest intermolecular force.",
  ["Build molecules, and draw them in different formats.","Identify the functional group in each one.","Predict shape, bond angle, molar mass, polarity and the strongest intermolecular force."],"A 3-D model of acetamide with its amide group circled."),
 ("e02","Structures of Alkanes","structures_of_alkanes","Extra Lab","Build alkanes, cycloalkanes, haloalkanes and their isomers, then draw and name each one.",
  ["Build alkanes and their isomers.","Draw each model as wedge-dash, complete and condensed formulas.","Name alkanes, cycloalkanes and haloalkanes."],"A 3-D ball-and-stick model of cyclopentane."),
 ("e11","Amino Acids","amino_acids_tlc","Extra Lab","Build amino acids and their ions, separate them by thin-layer chromatography, and identify an unknown.",
  ["Build amino acids, and the ions they form in acid and in base.","Spot, develop and stain chromatography plates.","Measure R<sub>f</sub> values, and use them to identify an unknown."],"Two chromatography plates with purple spots at different heights."),
 ("e13","Enzymes","enzymes","Extra Lab","Follow amylase as it breaks down starch, and find how enzyme amount, temperature, pH and inhibitors change its activity.",
  ["Follow the breakdown of starch with the iodine test.","Change the enzyme amount, temperature and pH, and test inhibitors.","Graph enzyme activity, and find the best temperature and pH."],"Five test tubes in a warm-water bath beside a spot plate of iodine tests."),
 ("soap","Making and Testing Soap",None,"Extra Lab","Make soap from a fat and sodium hydroxide, then compare it with a detergent in hard water.",
  ["Make soap from a fat with NaOH, and separate it with salt.","Test its pH, its foam and how well it holds oil in water.","Compare soap with a detergent in hard water."],"A test tube of a cloudy oil and soap mixture, with drawings of how it looked at 0, 1 and 5 minutes."),
 ("digest","Digestion of Foods",None,"Extra Lab","Digest protein, fat and starch with enzymes at body temperature, and follow the products into metabolism.",
  ["Choose the pH and the controls for each enzyme.","Follow the digestion of protein, fat and starch.","Trace each product into metabolism."],"Five numbered test tubes in a 37 °C water bath, each with a pH strip above it."),
 ("urine","Urinalysis",None,"Extra Lab","Read test strips on simulated urine, confirm the results at the bench, and match each sample to a patient.",
  ["Read test strips at the right times.","Confirm glucose, protein and chloride at the bench, and measure specific gravity.","Match each sample to a patient. All samples are simulated."],"A test tube of simulated urine beside a test strip with colored pads.")]
CH = [("20","Virtual Experiments",EXP,"e10","Run Experiments 2 to 12 on a phone or computer, for practice before lab, for review, or as an approved make-up."),
      ("21","Virtual Workshops",WS,"wcarb","Build and compare sugars and chiral molecules on screen. No model kit is needed."),
      ("22","Virtual Extra Labs",EX,"e13","Seven more virtual labs, including soap, digestion and urinalysis, which have no hands-on chapter in this manual.")]
SUM = {  # hands-on chapters
 "workshop_organic_molecules":"Count bonds, find the shape around a carbon atom, and draw organic molecules as expanded, condensed and line structures.",
 "exp01_essential_lab_skills":"Practice the skills used all semester: reading labels, measuring liquids and solids, running a hot water bath, and converting grams to moles.",
 "exp02_hydrocarbons":"Build cis and trans isomers, compare organic and inorganic compounds, and use the Baeyer test to decide whether an unknown is an alkene.",
 "exp03_alcohols":"Classify alcohols by structure, test their solubility and oxidation, and identify an unknown alcohol.",
 "exp04_amines_and_amides":"Classify amines, neutralize one with acid, and use odor and litmus paper to detect the products of amide hydrolysis.",
 "exp05_aldehydes_and_ketones":"Compare aldehydes and ketones, and classify an unknown with the iodoform and Tollens’ tests.",
 "exp06_carboxylic_acids_and_esters":"Test carboxylic acids and their salts, make esters and identify them by odor, and split an ester with a base.",
 "exp07_tests_for_carbohydrates":"Use chemical tests to tell carbohydrates apart, identify an unknown, test a food, and hydrolyze sucrose or starch.",
 "exp08_lipids":"Classify lipids, find the unsaturated ones with the Baeyer test, and make a hand lotion.",
 "exp09_aspirin_and_analgesics":"Make aspirin, calculate the percent yield, test its purity, and identify pain relievers by thin-layer chromatography.",
 "exp10_nucleic_acids_and_dna_extraction":"Extract DNA from strawberries, and build models that show how its two strands pair.",
 "exp11_peptides_and_proteins":"Build a peptide, isolate casein from milk, denature a protein, and compare amino acids and proteins with color tests.",
 "exp12_vitamins":"Titrate a juice and a powdered drink with iodine to measure vitamin C, then find how much of it heat destroys.",
 "workshop_types_of_carbohydrates":"Classify sugars, draw their ring structures, and name the bonds that join them into disaccharides and polysaccharides.",
 "workshop_chirality_stations":"Compare models to tell identical molecules, enantiomers and diastereomers apart, and draw molecules with wedges and dashes.",
 "workshop_carbohydrate_stations":"Draw sugars as Fischer projections, compare stereoisomers, and find the acetals and hemiacetals in sugar rings.",
 "functional_groups":"Build models of organic compounds, identify their functional groups, and predict their shape, polarity and intermolecular forces.",
 "structures_of_alkanes":"Build, draw and name alkanes, their isomers, cycloalkanes and haloalkanes.",
 "amino_acids_tlc":"Build and classify amino acids, separate them by thin-layer chromatography, and identify an unknown.",
 "enzymes":"Follow amylase as it breaks down starch, and find how enzyme amount, temperature, pH and inhibitors change its activity."}
BOOK = ("A free, openly licensed lab manual for CHEM 3B (Introductory Organic and Biological Chemistry) at Fresno City College, written for nursing, dental hygiene and other "
        "health science students. It includes experiments, workshops, pre-lab questions and report sheets, plus virtual labs that run on a phone or computer.")
def section(l):
    d, t, key, label, s, goals, alt = l; url = f"{HUB}labs/{d}/"
    hands = (f'<p><strong>Hands-on version:</strong> <a href="/@go/page/{ID[key]}">{t} ({label})</a> in this manual.</p>' if key else
             '<p><strong>Hands-on version:</strong> none in this manual. This lab is virtual only.</p>')
    return (FIRST + f'<p>{s}</p>\n<figure style="max-width:560px;margin:0 auto 18px auto;text-align:center;page-break-inside:avoid;break-inside:avoid;"><img src="{IMG.get(d,"IMG:"+d)}" alt="{html.escape(alt)}" style="width:auto;max-width:100%;height:auto;border:1px solid #9fb3c8;border-radius:8px;"></figure>\n'
        + box("What You Will Practice", ul(goals))
        + box("Open the Virtual Lab", f'<p>{button(url, "Open the virtual lab")}</p>\n<p style="overflow-wrap:anywhere;">Web address: <a href="{url}" target="_blank" rel="noopener">{url}</a></p>\n{hands}\n'
              f'<p>Anyone can practice here. To use it as a make-up lab, <a href="/@go/page/{ID.get("virtual_how","HOW")}">ask your instructor for a make-up link</a>.</p>', "#eef7ee", "#2e7d32", "#1e5b2e"))
HOW = (FIRST + '<p>Each virtual lab is a simulation you run in a web browser. The numbered experiments and workshops follow the same procedure, data tables and calculations as the hands-on chapters in this&nbsp;manual.</p>\n'
 + box("When to Use Them", ul(["<strong>Before lab:</strong> learn the steps and the calculations before you work with real chemicals.","<strong>After lab:</strong> review before a quiz or the lab practical.","<strong>Make-up lab:</strong> only when your instructor approves&nbsp;it."]))
 + '<h2>What to Expect</h2>\n' + ul(["The labs are free. There is no account to make and nothing to install.","They work on a phone, tablet, Chromebook or computer.","You read the balance, thermometer and buret yourself, and mistakes change your data, as they would in a real&nbsp;lab.",
   "Calculations are checked step by step. After three tries, you can show the&nbsp;answer.","Your work is saved in your browser, so finish on the same device and&nbsp;browser."])
 + '\n<h2>Make-Up Labs</h2>\n<p>Every part of a virtual lab is open for practice. The report you turn in for credit opens only with a <strong>make-up link</strong> from your instructor. You can get the link before or after you do the lab, because your work is&nbsp;saved.</p>\n'
 + box("Not a Replacement for Lab","<p>A virtual lab does not teach you to handle real glassware and chemicals safely, and it does not count as a hands-on experiment. Do not try any of these procedures at&nbsp;home.</p>","#fdf0ef","#c62828","#8a1c1c")
 + box("Open the Virtual Lab Hub", f'<p>{button(HUB,"See all the virtual labs")}</p>\n<p style="overflow-wrap:anywhere;">Web address: <a href="{HUB}" target="_blank" rel="noopener">{HUB}</a></p>',"#eef7ee","#2e7d32","#1e5b2e")
 + f'<p><strong>For instructors:</strong> the <a href="{HUB}faculty.html" target="_blank" rel="noopener">instructor guide</a> explains how to assign a lab, use make-up links and read a&nbsp;report.</p>\n'
 + '<p><strong>Credits.</strong> The virtual labs were made by Daniel Kwasniewski, Fresno City College, to go with this manual. Their text and pictures are licensed under CC BY&nbsp;4.0.</p>\n')
subj = "CHEM%203B%20Instructor%20Edition%20request"; body = "Name%3A%0ASchool%3A%0APosition%3A%0ACourse%20I%20teach%3A%0ALink%20to%20my%20school%20directory%20or%20department%20page%3A%0A"
INS = (FIRST + '<p>An <strong>Instructor Edition</strong> of this manual is available free to instructors and lab staff. It includes instructor notes for the labs and answer keys. It is a working draft, and we welcome corrections and&nbsp;suggestions.</p>\n'
 + box("Request a Copy", '<p>Email us from your school address with:</p>\n' + ul(["your name, school and position","the course you teach","a link to your school’s directory or department page that lists&nbsp;you"])
   + f'\n<p style="overflow-wrap:anywhere;"><strong>Email:</strong> <a href="mailto:{MAIL}?subject={subj}&amp;body={body}">{MAIL}</a></p>\n<p>We confirm that each request comes from an instructor or staff member before we send the&nbsp;file.</p>')
 + box("Please Keep It Private","<p>Please do not post the Instructor Edition online or share it with students, because it contains&nbsp;answers. It is not covered by this manual’s CC BY license, so it may not be&nbsp;reposted.</p>","#fff8e1","#e0a100","#5f4600")
 + '<h2>Teaching from This Manual?</h2>\n<p>Tell us which labs you use and what you changed. Your notes help us improve the next&nbsp;edition.</p>\n')
P = [dict(key="front_instructors", parent=599106, after=599219, title="For Instructors", name="12:_For_Instructors", file="front_instructors.html", summary="How instructors and lab staff can request the free Instructor Edition, with instructor notes and answer keys.", authors=2)]
(V/"pages"/"front_instructors.html").write_text(INS); C = []; prev = ID["enzymes"]
for n, t, labs, tile, s in CH:
    C.append(dict(key="virtual_ch"+n, title=f"{n}: {t}", name=f"{n}:_{t.replace(' ','_')}", summary=s, tile=tile))
    rows = [("virtual_how","How the Virtual Labs Work",HOW,"What the virtual labs are for, how they work, and how to use one as an approved make-up lab.",None)] if n == "20" else []
    rows += [("virtual_"+l[0], l[1]+" (Virtual Lab)", section(l), l[4], l[0]) for l in labs]
    for i, (k, tt, h, sm, im) in enumerate(rows, 1):
        (V/"pages"/f"{k}.html").write_text(h); P.append(dict(key=k, parent="virtual_ch"+n, title=f"{n}.{i}: {tt}", name=f"{n}.{i:02d}:_{tt.replace(' ','_')}", file=f"{k}.html", summary=sm, img=im, authors=1))
S = {str(ID[k]): v for k, v in SUM.items()}; S["599104"] = BOOK
json.dump(dict(chapters=C, pages=[{**p, "html": (V/"pages"/p["file"]).read_text()} for p in P], summaries=S), open(V/"plan.json","w"), ensure_ascii=False, indent=1)
assert set(SUM) == {k for k in ID if not k.endswith(".html") and not k.startswith(("virtual","front_ins"))}, "a chapter has no summary"
print(len(C), "chapters", len(P), "pages", len(S), "summaries; longest", max(len(x) for x in S.values()))
