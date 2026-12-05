"""Даты одобрения FDA для пар «рацемат → энантиомер» из openFDA drugsfda.

Для каждого INN берёт все заявки, где действующее вещество — только этот INN
(любая соль), и считает:
  - first_nda: самое раннее ORIG/AP среди NDA (дата одобрения оригинала);
  - first_anda: самое раннее ORIG/AP среди ANDA (первый одобренный дженерик, прокси выхода дженерика).
Пишет data/work/fda_dates.csv и сырые ответы в data/raw/openfda/.
Источник: https://open.fda.gov/apis/drug/drugsfda/
"""
import csv, json, pathlib, sys, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/openfda"; RAW.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "data/work/fda_dates.csv"

PAIRS = [line.split(",") for line in (ROOT / "data/work/candidates.csv").read_text().splitlines()[1:] if line.strip()]
NAMES = sorted({n for p in PAIRS for n in (p[0], p[1]) if n})


def fetch(name):
    f = RAW / f"{name}.json"
    if f.exists():
        return json.loads(f.read_text())
    out, skip = [], 0
    while True:
        q = urllib.parse.quote(f'products.active_ingredients.name:"{name.upper()}"')
        url = f"https://api.fda.gov/drug/drugsfda.json?search={q}&limit=100&skip={skip}"
        try:
            d = json.load(urllib.request.urlopen(url, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                break
            raise
        out += d["results"]; skip += 100
        if skip >= d["meta"]["results"]["total"]:
            break
        time.sleep(0.3)
    f.write_text(json.dumps(out))
    return out


def single(prod, name):
    ings = prod.get("active_ingredients", [])
    return len(ings) == 1 and ings[0]["name"].upper().split()[0] == name.upper()


rows = []
for name in NAMES:
    recs = fetch(name)
    best = {"NDA": None, "ANDA": None}
    for r in recs:
        kind = "NDA" if r["application_number"].startswith("NDA") else "ANDA" if r["application_number"].startswith("ANDA") else None
        if not kind or not any(single(p, name) for p in r.get("products", [])):
            continue
        for s in r.get("submissions", []):
            if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP" and s.get("submission_status_date"):
                cand = (s["submission_status_date"], r["application_number"],
                        "; ".join(sorted({p["brand_name"] for p in r["products"] if single(p, name)})), r.get("sponsor_name", ""))
                if best[kind] is None or cand < best[kind]:
                    best[kind] = cand
    n_single = sum(1 for r in recs if any(single(p, name) for p in r.get("products", [])))
    rows.append({"inn": name, "n_apps_single_ingredient": n_single,
                 "first_nda_date": best["NDA"][0] if best["NDA"] else "", "first_nda_app": best["NDA"][1] if best["NDA"] else "",
                 "first_nda_current_brands": best["NDA"][2] if best["NDA"] else "", "first_nda_current_holder": best["NDA"][3] if best["NDA"] else "",
                 "first_anda_date": best["ANDA"][0] if best["ANDA"] else "", "first_anda_app": best["ANDA"][1] if best["ANDA"] else ""})
    print(name, rows[-1]["first_nda_date"], rows[-1]["first_nda_current_brands"], rows[-1]["first_anda_date"], file=sys.stderr)

with OUT.open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("written", OUT)
