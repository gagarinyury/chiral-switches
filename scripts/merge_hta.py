"""Сводит hta_FR/DE/UK/CA.csv в data/work/hta_all.csv (длинный формат)."""
import csv, pathlib, re
W = pathlib.Path(__file__).resolve().parent.parent/"data/work"
cmp = {}
with open(W/"hta_comparators_nonFR.csv") as fh:
    for c in csv.DictReader(fh): cmp[(c["country"], c["enantiomer"], c["date"], c["instrument"], c["id"])] = c
out = []
for cc in ["FR", "DE", "UK", "CA"]:
    with open(W/f"hta_{cc}.csv") as fh:
        for r in csv.DictReader(fh):
            out.append({"country": cc, "enantiomer": r["enantiomer"].split(" ")[0], "product_note": r["enantiomer"],
                        "instrument": r["instrument"], "id": r.get("id", "") or ((re.search(r"_(D-\d+)_", r["source_url"]) or [None, ""])[1] if cc == "DE" else ""), "date": r.get("date", ""), "verdict_norm": r["verdict_norm"],
                        "comparator": r.get("comparator", ""), "comparator_type": r.get("comparator_type", ""), "verdict_raw": r["verdict_raw"], "source_url": r["source_url"], "status": r["status"]})
            o = out[-1]; c = cmp.get((cc, o["enantiomer"], o["date"], o["instrument"], o["id"]))
            c = c or cmp.get((cc, o["enantiomer"], o["date"], o["instrument"], o["verdict_norm"]))  # DE: два решения в один день различаются вердиктом
            if cc == "FR": o["scale"] = "added_benefit"
            elif c: o["comparator_type"], o["scale"] = c["comparator_type"], c["scale"]; o["comparator"] = o["comparator"] or c["note"]
            o.setdefault("scale", "")
with open(W/"hta_all.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
from collections import Counter
print(Counter(r["country"] for r in out))
