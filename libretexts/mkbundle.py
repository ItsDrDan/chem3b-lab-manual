"""Writes one JSON file with every page of sp27/ (id, title, path name, HTML) for loading the LibreTexts draft. Usage: python3 mkbundle.py out.json"""
import json, pathlib, sys
R=pathlib.Path(__file__).resolve().parent/"sp27";B=json.load(open(R/"book.json"));ID=json.load(open(R/"page_ids.json"))
sl=lambda t:t.replace(" ","_").replace("–","-");P=[];C=[];x=13
for c in B["chapters"]+B["additional"]:
    n=c["n"] if c["n"] is not None else 0 if "organic_mol" in c["src"] else x
    if c["n"] is None and n: x+=1
    C.append([ID[c["src"]],f'{n}: {c["title"]}',f'{n:02d}:_{sl(c["title"])}'])
    for i,p in enumerate(c["pages"]): P.append([ID[p["file"]],f'{n}.{i+1}: {p["title"]}',f'{n}.{i+1:02d}:_{sl(p["title"])}',(R/"pages"/p["file"]).read_text()])
for p in B["front"]+B["back"]: P.append([ID[p["file"]],p["title"],sl(p["title"]),(R/"pages"/p["file"]).read_text()])
P.append([599109,"Index",None,(R/"index.html").read_text()]); json.dump({"C":C,"P":P,"T":json.load(open(R/"index_tags.json"))},open(sys.argv[1],"w"))
