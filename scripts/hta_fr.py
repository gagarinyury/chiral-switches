"""Оценки ASMR HAS для оригинальных брендов энантиомеров из BDPM (ANSM) -> data/work/hta_FR.csv.
Генерики и дополнения линейки исключены; комбинации исключены."""
import csv, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent; B = R/"data/raw/bdpm"
rd = lambda f: [l.rstrip("\r\n").split("\t") for l in open(B/f, encoding="utf-8", errors="replace")]
cis = {r[0]: r for r in rd("CIS_bdpm.utf8.txt")}
links = {r[0]: r[1] for r in rd("HAS_LiensPageCT_bdpm.utf8.txt") if len(r) > 1}
BRANDS = {"INEXIUM": "esomeprazole", "SEROPLEX": "escitalopram", "XYZALL": "levocetirizine", "TAVANIC": "levofloxacin",
          "SPRAVATO": "esketamine", "ESKESIA": "esketamine", "DEXDOR": "dexmedetomidine", "SAVENE": "dexrazoxane",
          "CARDIOXANE": "dexrazoxane", "ELVORINE": "levoleucovorin", "NOXIBEN": "eszopiclone", "NIMBEX": "cisatracurium",
          "KETESSE": "dexketoprofen", "CHIROCAINE": "levobupivacaine"}
skip = re.compile(r"compl[ée]ments? de gamme|g[ée]n[ée]rique", re.I)
norm = {"I": "added_value_major", "II": "added_value_important", "III": "added_value_moderate", "IV": "added_value_minor", "V": "no_added_value"}
seen, out = set(), []
for r in rd("CIS_HAS_ASMR_bdpm.utf8.txt"):
    if len(r) < 6 or r[0] not in cis: continue
    brand = cis[r[0]][1].split()[0].upper()
    if brand not in BRANDS or skip.search(r[5]): continue
    key = (BRANDS[brand], r[1])
    if key in seen: continue
    seen.add(key)
    txt = re.sub(r"<br>|\s+", " ", r[5]).strip()
    out.append({"enantiomer": BRANDS[brand], "instrument": "HAS_ASMR", "id": r[1], "date": f"{r[3][:4]}-{r[3][4:6]}-{r[3][6:]}",
                "product": cis[r[0]][1][:60], "motif": r[2], "verdict_raw": f"ASMR {r[4]}: {txt[:400]}", "verdict_norm": norm.get(r[4], r[4]),
                "source_url": links.get(r[1], "BDPM CIS_HAS_ASMR_bdpm.txt"), "status": "✅"})
out.sort(key=lambda x: (x["enantiomer"], x["date"]))
with open(R/"data/work/hta_FR.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o["enantiomer"], o["date"], o["motif"][:28], o["verdict_raw"][:8], o["product"][:30])

# --- Компаратор (вручную по тексту заключения; ключ — номер CT) ---
# racemate_explicit — рацемат назван прямо; class_incl_racemate — класс, куда входит продающийся во Франции рацемат;
# strategy — «терапевтическая стратегия» без названного компаратора; placebo / other_drugs / none — рацемат не входит.
COMP = {
 "CT-12359": ("propofol, midazolam", "other_drugs"), "CT-4069": ("нет альтернативы", "none"),
 "CT-5257": ("autres traitements médicamenteux disponibles (вкл. циталопрам)", "class_incl_racemate"),
 "CT-7494": ("ISRS, IRSN, autres antidépresseurs (вкл. циталопрам)", "class_incl_racemate"),
 "CT-18432": ("placebo + nouvel antidépresseur oral", "placebo"), "CT-20784": ("placebo + nouvel antidépresseur oral", "placebo"),
 "CT-18966": ("stratégie thérapeutique (qui comprend la kétamine) — кетамин назван как часть стратегии", "class_incl_racemate"),
 "CT-20110": ("alternatives disponibles (анестезия; кетамин не назван)", "strategy"),
 "CT-4795": ("autres IPP (вкл. омепразол)", "class_incl_racemate"), "CT-6152": ("autres IPP (вкл. омепразол)", "class_incl_racemate"),
 "CT-7094": ("stratégie thérapeutique", "strategy"), "CT-7254": ("seul IPP enregistré dans cette indication", "none"),
 "CT-19375": ("stratégie thérapeutique (insomnie)", "strategy"),
 "CT-5267": ("autres antihistaminiques H1 oraux (вкл. цетиризин)", "class_incl_racemate"),
 "CT-135": ("fluoroquinolones indiquées (вкл. офлоксацин)", "class_incl_racemate"), "CT-2120": ("fluoroquinolones indiquées (вкл. офлоксацин)", "class_incl_racemate"),
 "CT-7022": ("не указан", "strategy"), "CT-1829": ("autres spécialités à base d'acide folinique (рацемат)", "racemate_explicit"),
}
for o in out:
    o["comparator"], o["comparator_type"] = COMP.get(o["id"], ("", ""))
with open(R/"data/work/hta_FR.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
missing = [o["id"] for o in out if not o["comparator_type"]]
print("без компаратора:", missing)
