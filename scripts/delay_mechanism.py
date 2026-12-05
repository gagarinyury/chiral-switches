"""Механизм задержки дженерика энантиомера: сопоставление фактического выхода (generic_launch.csv) с истечением
патентов и эксклюзивностей по историческому Orange Book (NBER 1985–2016 + Hemphill–Sampat) для NDA энантиомера.
Пишет data/work/delay_ob.csv: по каждому патенту — самая поздняя дата истечения из всех изданий (учитывает PTE),
тип (DS — вещество, DP — продукт, U — способ применения), и выход минус истечение."""
import csv, json, pathlib
import pandas as pd
R = pathlib.Path(__file__).resolve().parent.parent
H = R/"data/raw/nber_ob/hist/4_clean_tables_stata"
pat = pd.read_stata(H/"FDA_drug_patents.dta"); exc = pd.read_stata(H/"FDA_drug_exclusivity.dta")
hs = pd.read_stata(R/"data/raw/nber_ob/obpatents8512.dta")
for d in (pat, exc): d["appl"] = d["application_number"].str.lstrip("0")
hs["appl"] = hs["nda"].astype(str)
gl = {r["inn"]: r for r in csv.DictReader(open(R/"data/work/generic_launch.csv"))}
CASES = ["esomeprazole", "escitalopram", "levocetirizine", "levofloxacin", "armodafinil", "dexlansoprazole", "eszopiclone", "dexmethylphenidate", "levalbuterol"]
def ndas(inn):
    out = []
    for r in json.loads((R/f"data/raw/openfda/{inn}.json").read_text()):
        if r["application_number"].startswith("NDA") and any(len(p.get("active_ingredients", [])) == 1 and p["active_ingredients"][0]["name"].upper().split()[0] == inn.upper() for p in r["products"]):
            out.append(r["application_number"][3:].lstrip("0"))
    return set(out)
rows = []
for inn in CASES:
    q = gl[inn]["launch_quarter"]; launch = pd.Timestamp(int(q[:4]), (int(q[-1]) - 1) * 3 + 1, 1) if q else None
    apps = ndas(inn)
    p = pat[pat["appl"].isin(apps)]
    for pn, g in p.groupby("patent_number"):
        last = g.sort_values("edition").iloc[-1]
        rows.append({"inn": inn, "kind": "patent", "code": pn, "expiry": str(g["patent_expiration"].max())[:10],
                     "first_listed_edition": int(g["edition"].min()), "last_edition": int(g["edition"].max()),
                     "DS": last["DS"], "DP": last["DP"], "use": last["use_code"], "ped": float(g["ped_extension"].max() or 0),
                     "launch_quarter": q, "launch_minus_expiry_y": round((launch - g["patent_expiration"].max()).days / 365.25, 2) if launch is not None else ""})
    for pn, g in hs[hs["appl"].isin(apps)].groupby("patent"):
        if pn in set(p["patent_number"]): continue
        e = pd.to_datetime(g["expdate"]).max()
        rows.append({"inn": inn, "kind": "patent_HS_only", "code": pn, "expiry": str(e)[:10], "launch_quarter": q,
                     "launch_minus_expiry_y": round((launch - e).days / 365.25, 2) if launch is not None else ""})
    for c, g in exc[exc["appl"].isin(apps)].groupby("exclusivity_code"):
        e = g["exclusivity_expiration"].max()
        rows.append({"inn": inn, "kind": "exclusivity", "code": c, "expiry": str(e)[:10], "first_listed_edition": int(g["edition"].min()),
                     "last_edition": int(g["edition"].max()), "launch_quarter": q,
                     "launch_minus_expiry_y": round((launch - e).days / 365.25, 2) if launch is not None else ""})
df = pd.DataFrame(rows).sort_values(["inn", "expiry"])
df.to_csv(R/"data/work/delay_ob.csv", index=False)
for inn in CASES:
    d = df[df.inn == inn]
    print(f"\n== {inn}: выход дженерика {gl[inn]['launch_quarter']}, NDA {sorted(ndas(inn))}")
    print(d[["kind", "code", "expiry", "DS", "DP", "use", "ped", "first_listed_edition", "launch_minus_expiry_y"]].to_string(index=False))
