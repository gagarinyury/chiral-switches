"""Ось эксклюзивности по историческому Orange Book (NBER, 1985–2016, FOIA) + патенты Hemphill–Sampat 1985–2012.
Для каждого INN: все NDA с этим веществом без комбинаций (из openFDA), по ним — патенты и коды эксклюзивности,
когда-либо листившиеся в Orange Book. Пишет data/work/ob_by_inn.csv и ob_patents_long.csv."""
import csv, json, pathlib
import pandas as pd
R = pathlib.Path(__file__).resolve().parent.parent
H = R/"data/raw/nber_ob/hist/4_clean_tables_stata"
pat = pd.read_stata(H/"FDA_drug_patents.dta"); exc = pd.read_stata(H/"FDA_drug_exclusivity.dta")
pat["appl"] = pat["application_number"].str.lstrip("0"); exc["appl"] = exc["application_number"].str.lstrip("0")
hs = pd.read_stata(R/"data/raw/nber_ob/obpatents8512.dta"); hs["appl"] = hs["nda"].astype(str)
cand = list(csv.DictReader(open(R/"data/work/candidates.csv")))
names = sorted({c[k] for c in cand for k in ("enantiomer", "racemate")})

def ndas(name):
    f = R/f"data/raw/openfda/{name}.json"
    if not f.exists(): return []
    out = []
    for r in json.loads(f.read_text()):
        if not r["application_number"].startswith("NDA"): continue
        ok = any(len(p.get("active_ingredients", [])) == 1 and p["active_ingredients"][0]["name"].upper().split()[0] == name.upper() for p in r.get("products", []))
        if not ok: continue
        d = min((s["submission_status_date"] for s in r.get("submissions", []) if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP"), default="")
        out.append((r["application_number"][3:].lstrip("0"), r.get("sponsor_name", ""), d, "; ".join(sorted({p["brand_name"] for p in r["products"]}))))
    return sorted(out, key=lambda x: x[2])

rows, longrows = [], []
for n in names:
    nd = ndas(n)
    if not nd: continue
    apps = {a for a, *_ in nd}; first = nd[0]
    p = pat[pat["appl"].isin(apps)]; e = exc[exc["appl"].isin(apps)]; h = hs[hs["appl"].isin(apps)]
    pf = p[p["appl"] == first[0]]
    for _, x in p.drop_duplicates(["appl", "patent_number"]).iterrows():
        longrows.append({"inn": n, "appl": x["appl"], "patent": x["patent_number"], "exp": str(x["patent_expiration"])[:10], "DS": x["DS"], "DP": x["DP"], "use": x["use_code"], "first_edition": int(p[(p["appl"] == x["appl"]) & (p["patent_number"] == x["patent_number"])]["edition"].min())})
    allexp = list(p["patent_expiration"].dropna()) + list(pd.to_datetime(h["expdate"]).dropna())
    rows.append({"inn": n, "n_nda": len(nd), "first_nda": first[0], "first_brand": first[3], "current_holder_openfda": first[1], "first_date": first[2],
                 "n_patents_all_ndas": len(set(p["patent_number"]) | set(h["patent"])), "n_patents_first_nda": pf["patent_number"].nunique(),
                 "max_patent_exp_all": str(max(allexp))[:10] if allexp else "",
                 "max_patent_exp_first_nda": str(pf["patent_expiration"].max())[:10] if len(pf) else "",
                 "excl_codes": " ".join(sorted(set(e["exclusivity_code"]))), "max_excl_exp": str(e["exclusivity_expiration"].max())[:10] if len(e) else "",
                 "ob_editions": f"{p['edition'].min()}–{p['edition'].max()}" if len(p) else ""})
pd.DataFrame(rows).to_csv(R/"data/work/ob_by_inn.csv", index=False)
pd.DataFrame(longrows).to_csv(R/"data/work/ob_patents_long.csv", index=False)
print(pd.DataFrame(rows)[["inn", "n_nda", "first_brand", "n_patents_all_ndas", "n_patents_first_nda", "max_patent_exp_first_nda", "max_patent_exp_all", "excl_codes"]].to_string(index=False, max_colwidth=22))
