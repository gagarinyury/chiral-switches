"""Сводит candidates.csv + fda_dates.csv + ручные EU/FR поля в data/work/corpus_draft.csv."""
import csv, datetime as dt, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
fda = {r["inn"]: r for r in csv.DictReader(open(R/"data/work/fda_dates.csv"))}
cand = list(csv.DictReader(open(R/"data/work/candidates.csv")))
# Франция: дата AMM из BDPM (CIS_bdpm.txt, ANSM, выгрузка 05.12.2026) для оригинального бренда; ASMR из CIS_HAS_ASMR_bdpm.txt.
FR = {
 "omeprazole": ("MOPRAL", "1987-04-15", ""), "esomeprazole": ("INEXIUM", "2000-09-12", "V (реоценка 2009-03-18)"),
 "citalopram": ("SEROPRAM", "1994-12-26", ""), "escitalopram": ("SEROPLEX", "2002-08-21", "V (2008-03-19; 2013-06-12)"),
 "ofloxacin": ("OFLOCET", "1986-07-30", ""), "levofloxacin": ("TAVANIC", "1998-12-30", "V (2003, 2006, 2009)"),
 "zopiclone": ("IMOVANE", "1984-12-10", ""), "esketamine": ("SPRAVATO", "2019-12-18", "V (2020-06-24; 2024-07-17)"),
 "modafinil": ("MODIODAL", "1992-06-24", ""), "lansoprazole": ("LANZOR", "1990-12-11", ""),
 "formoterol": ("FORADIL", "1994-07-22", ""), "atracurium": ("TRACRIUM", "1986-05-21", ""),
 "cisatracurium": ("NIMBEX", "1996-04-30", ""), "ketoprofen": ("PROFENID", "≤1988-12-28 🔍", ""),
 "dexketoprofen": ("KETESSE", "1998-03-09", ""), "amlodipine": ("AMLOR", "1990-08-21", ""),
 "dexrazoxane": ("CARDIOXANE / SAVENE", "1995-10-09 / 2006-07-28", "SAVENE: III (2007-03-14, новое показание)"),
 "dexmedetomidine": ("DEXDOR", "2011-09-16", "V (2012-11-21)"), "levoleucovorin": ("ELVORINE", "1997-07-09", "V (2006-03-29)"),
 "methylphenidate": ("RITALINE", "1995-07-31 🔍 (дата CIS, не первая)", ""), "cetirizine": ("ZYRTEC", "≤1996-11-14 🔍", ""),
}
EMA = {"esketamine": "EMA центр. 2019-12-18 (Spravato)", "dexmedetomidine": "EMA центр. 2011-09-15 (Dexdor)",
       "dexrazoxane": "EMA центр. 2006-07-27 (Savene)", "eszopiclone": "EMA: заявка отозвана 2009-05-13 (Lunivia)",
       "esomeprazole": "EMA центр. только OTC 2013-08-26 (Nexium Control); Rx — MRP", "levofloxacin": "EMA центр. только ингал. 2015-03-25 (Quinsair); Rx — MRP"}
GROUP = {"core": "esomeprazole escitalopram levocetirizine levalbuterol levofloxacin levobupivacaine esketamine dexmethylphenidate armodafinil dexlansoprazole arformoterol levomilnacipran levoleucovorin levobetaxolol levamlodipine levoketoconazole cisatracurium dexfenfluramine".split(),
         "racemate_outside_US": "eszopiclone dexrazoxane dexmedetomidine".split(),
         "EU_only": "dexibuprofen dexketoprofen levosulpiride levodropropizine levomethadone".split(),
         "historic_exclude": "dextroamphetamine levonorgestrel dexchlorpheniramine".split()}
grp = {e: g for g, es in GROUP.items() for e in es}
def d(s): return dt.date(int(s[:4]), int(s[4:6]), int(s[6:])) if s else None
def iso(s): return f"{s[:4]}-{s[4:6]}-{s[6:]}" if s else ""
def yrs(a, b): return f"{(a-b).days/365.25:+.1f}" if a and b else ""
out = []
for c in cand:
    e, r = c["enantiomer"], c["racemate"]; fe, fr = fda.get(e, {}), fda.get(r, {})
    out.append({"group": grp.get(e, "?"), "enantiomer": e, "racemate": r,
        "fda_racemate_nda": iso(fr.get("first_nda_date", "")), "fda_racemate_current_brands": fr.get("first_nda_current_brands", ""),
        "fda_enant_nda": iso(fe.get("first_nda_date", "")), "fda_enant_current_brands": fe.get("first_nda_current_brands", ""), "fda_enant_app": fe.get("first_nda_app", ""),
        "fda_racemate_first_anda": iso(fr.get("first_anda_date", "")), "fda_enant_first_anda": iso(fe.get("first_anda_date", "")),
        "enant_nda_minus_racemate_generic_y": yrs(d(fe.get("first_nda_date")), d(fr.get("first_anda_date"))),
        "generic_gap_y": yrs(d(fe.get("first_anda_date")), d(fr.get("first_anda_date"))),
        "fr_racemate": " ".join(FR.get(r, ("", "", ""))[:2]).strip(), "fr_enant": " ".join(FR.get(e, ("", "", ""))[:2]).strip(),
        "has_asmr_enant": FR.get(e, ("", "", ""))[2], "eu_central": EMA.get(e, ""), "note": c["note"]})
with open(R/"data/work/corpus_draft.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o["group"][:6], o["enantiomer"], o["fda_racemate_nda"], o["fda_enant_nda"], o["fda_racemate_first_anda"], o["fda_enant_first_anda"], o["enant_nda_minus_racemate_generic_y"], o["generic_gap_y"], sep=" | ")

# --- Главная таблица: мотивы + метрика product hopping ---
mot = {r["enantiomer"]: r for r in csv.DictReader(open(R/"data/work/motives.csv"))}
REL = {"originator": "оригинатор", "licensee_of_originator": "лицензиат оригинатора", "third_party": "третья сторона", "mixed": "смешанно"}
IND = {"same": "то же", "same_expanded": "то же (+)", "new": "новое"}
gl = {r["inn"]: r for r in csv.DictReader(open(R/"data/work/generic_launch.csv"))}
CENSOR = {"methylphenidate": "≤", "albuterol": ""}  # SDUD начинается в 1991: выход раньше не виден
def qn(q): return int(q[:4]) * 4 + int(q[-1]) - 1 if q else None
def lq(inn):
    q = gl.get(inn, {}).get("launch_quarter", "")
    return (CENSOR.get(inn, "") + q) if q else ""
lines = ["| Энантиомер | Кто | Показание | FDA энантиомер | Выход дженерика рацемата | Выход дженерика энантиомера | Опережение, лет | Доп. годы бренда | ANDA→выход (рац./энант.), кв. |",
         "|---|---|---|---|---|---|---|---|---|"]
for o in out:
    m = mot.get(o["enantiomer"])
    if not m: continue
    e, r = o["enantiomer"], o["racemate"]
    rq, eq = gl.get(r, {}).get("launch_quarter", ""), gl.get(e, {}).get("launch_quarter", "")
    lead = ""
    if rq and o["fda_enant_nda"]:
        en = int(o["fda_enant_nda"][:4]) * 4 + (int(o["fda_enant_nda"][5:7]) - 1) // 3
        lead = ("≥" if CENSOR.get(r) else "") + f"{(en - qn(rq)) / 4:+.1f}"
    gap = ("≥" if CENSOR.get(r) else "") + f"{(qn(eq) - qn(rq)) / 4:+.1f}" if rq and eq else ("нет дженерика" if rq and not eq and r in gl else "")
    if m["indication_relation"] == "new" and lead: lead, gap = "н/с", "н/с"  # другое показание — опережение не сравнимо
    flag = " ◀" if lead.startswith("-") and m["relation"] in ("originator", "licensee_of_originator") and m["indication_relation"] != "new" else ""
    lag = f"{gl.get(r, {}).get('launch_minus_anda_q', '')}/{gl.get(e, {}).get('launch_minus_anda_q', '')}" if (r in gl or e in gl) else ""
    lines.append(f"| {e} | {REL[m['relation']]} | {IND[m['indication_relation']]} | {o['fda_enant_nda'] or '🔍'} | {lq(r) or '—'} | {lq(e) or '—'} | {lead or '—'}{flag} | {gap or '—'} | {lag or '—'} |")
(R/"data/work/main_table.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
