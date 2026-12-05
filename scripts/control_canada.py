"""Контрольная группа для наблюдения №3 («переключения не выводят в HTA-страны»).
Базовая частота: доля новых молекулярных веществ (FDA, ORIG с классом TYPE 1, одобрены 2001–2013, NDA, одно действующее вещество),
которые когда-либо продавались в Канаде (Health Canada DPD: есть продукт со статусом Marketed / Cancelled Post Market / Dormant).
Той же процедурой проверяются энантиомеры корпуса. Пишет data/work/control_canada.csv."""
import csv, json, pathlib, time, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent
C = R/"data/raw/dpd"; C.mkdir(parents=True, exist_ok=True); O = R/"data/raw/openfda_nme"; O.mkdir(parents=True, exist_ok=True)
def get(url, cache):
    if cache.exists(): return json.loads(cache.read_text())
    for i in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=60)); break
        except urllib.error.HTTPError as e:
            if e.code == 404: d = []; break
            time.sleep(3 * (i + 1))
        except Exception: time.sleep(3 * (i + 1))
    else: return None
    cache.write_text(json.dumps(d)); time.sleep(0.2); return d
# 1) NME 2001–2013 из openFDA
apps = []
for skip in range(0, 2000, 1000):
    q = urllib.parse.urlencode({"search": 'submissions.submission_class_code:"TYPE 1"', "limit": 1000, "skip": skip})
    d = get(f"https://api.fda.gov/drug/drugsfda.json?{q}", O/f"type1_{skip}.json") or {}
    apps += d.get("results", [])
nme = {}
for r in apps:
    if not r["application_number"].startswith("NDA"): continue
    orig = [s for s in r.get("submissions", []) if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP"
            and "TYPE 1" in (s.get("submission_class_code") or "")]
    if not orig: continue
    dt = min(s["submission_status_date"] for s in orig)
    if not ("20010101" <= dt <= "20131231"): continue
    ings = {a["name"].upper() for p in r.get("products", []) for a in p.get("active_ingredients", [])}
    if len(ings) != 1: continue
    base = next(iter(ings)).split()[0]
    nme.setdefault(base, (dt, r["application_number"], r.get("sponsor_name", "")))
SWITCH = ["esomeprazole", "escitalopram", "levocetirizine", "levalbuterol", "levofloxacin", "levobupivacaine", "eszopiclone", "esketamine",
          "dexmethylphenidate", "armodafinil", "dexlansoprazole", "arformoterol", "levomilnacipran", "levoleucovorin", "levobetaxolol",
          "levamlodipine", "levoketoconazole", "cisatracurium", "dexrazoxane", "dexmedetomidine"]
MARKETED = {"MARKETED", "CANCELLED POST MARKET", "DORMANT"}
def canada(ing):
    rows = get(f"https://health-products.canada.ca/api/drug/activeingredient/?lang=en&type=json&ingredientname={urllib.parse.quote(ing)}", C/f"ai_{ing}.json") or []
    codes = sorted({x["drug_code"] for x in rows if x.get("ingredient_name", "").upper().split()[0:1] == [ing.upper()]})
    if not codes: return "absent", 0
    for c in codes[:8]:
        st = get(f"https://health-products.canada.ca/api/drug/status/?lang=en&type=json&id={c}", C/f"st_{c}.json") or []
        st = st if isinstance(st, list) else [st]
        if any((s.get("status") or "").upper() in MARKETED for s in st): return "marketed", len(codes)
    return "authorized_never_marketed", len(codes)
out = []
for grp, items in (("switch", [(s, "", "", "") for s in SWITCH]), ("nme_2001_2013", [(k.lower(), *v) for k, v in sorted(nme.items())])):
    for ing, dt, app, sp in items:
        st, n = canada(ing)
        out.append({"group": grp, "ingredient": ing, "fda_date": dt, "app": app, "current_holder": sp, "canada": st, "n_dpd_codes": n})
with open(R/"data/work/control_canada.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
from collections import Counter
for g in ("switch", "nme_2001_2013"):
    c = Counter(o["canada"] for o in out if o["group"] == g); n = sum(c.values())
    print(g, n, dict(c), f"marketed share = {c['marketed'] / n:.2f}")
