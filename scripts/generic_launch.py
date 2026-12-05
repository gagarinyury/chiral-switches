"""Фактический выход дженерика по Medicaid State Drug Utilization Data (национальные строки state=XX).
Для каждого INN: строки SDUD с product_name, начинающимся на первые 9 букв INN, в окне ±3 года от первого ANDA.
Каждый NDC классифицируется по FDA NSDE (openFDA /other/nsde): ANDA или NDA AUTHORIZED GENERIC → дженерик;
NDA/BLA → бренд или переупаковщик бренда. NDC без записи в NSDE считается дженериком только если его лейблер
впервые появился не раньше квартала одобрения первого ANDA (временное правило, против переупаковщиков).
Пишет data/work/generic_launch.csv и кэш в data/raw/sdud/, data/raw/nsde/."""
import csv, json, pathlib, time, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent
SD = R/"data/raw/sdud"; SD.mkdir(parents=True, exist_ok=True); NS = R/"data/raw/nsde"; NS.mkdir(parents=True, exist_ok=True)
items = json.loads(open(R/"data/raw/medicaid_metastore.json").read())
DS = {int(x["title"].split()[-1]): x["identifier"] for x in items if x.get("title", "").startswith("State Drug Utilization Data ")}
fda = {r["inn"]: r for r in csv.DictReader(open(R/"data/work/fda_dates.csv"))}
INNS = ["omeprazole", "esomeprazole", "citalopram", "escitalopram", "cetirizine", "levocetirizine", "albuterol", "levalbuterol",
        "ofloxacin", "levofloxacin", "methylphenidate", "dexmethylphenidate", "modafinil", "armodafinil", "lansoprazole", "dexlansoprazole",
        "formoterol", "arformoterol", "milnacipran", "levomilnacipran", "eszopiclone"]

def get(url, tries=4):
    for i in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=180))
        except urllib.error.HTTPError as e:
            if e.code == 404: return {}
            time.sleep(5 * (i + 1))
        except Exception: time.sleep(5 * (i + 1))
    raise RuntimeError(url)

def sdud(year, prefix):
    f = SD/f"{year}_{prefix}.json"
    if f.exists(): return json.loads(f.read_text())
    rows, off = [], 0
    while True:
        q = urllib.parse.urlencode({"conditions[0][property]": "state", "conditions[0][value]": "XX", "conditions[0][operator]": "=",
                                    "conditions[1][property]": "product_name", "conditions[1][value]": prefix + "%", "conditions[1][operator]": "like",
                                    "limit": 500, "offset": off})
        d = get(f"https://data.medicaid.gov/api/1/datastore/query/{DS[year]}/0?{q}")
        rs = d.get("results", []); rows += rs; off += 500
        if len(rs) < 500: break
    f.write_text(json.dumps(rows)); return rows

def nsde(ndcs):
    out, todo = {}, []
    for n in ndcs:
        f = NS/f"{n}.json"
        if f.exists(): out[n] = json.loads(f.read_text())
        else: todo.append(n)
    for i in range(0, len(todo), 40):
        chunk = todo[i:i+40]
        q = urllib.parse.quote("package_ndc11:(" + "+".join(f'"{c}"' for c in chunk) + ")", safe=':()+"')  # без кавычек NSDE ничего не находит
        d = get(f"https://api.fda.gov/other/nsde.json?search={q}&limit=1000")
        found = {}
        for r in d.get("results", []):
            found.setdefault(r["package_ndc11"], []).append({k: r.get(k, "") for k in ("marketing_category", "application_number_or_citation", "marketing_start_date", "proprietary_name", "dosage_form")})
        for n in chunk:
            out[n] = found.get(n, []); (NS/f"{n}.json").write_text(json.dumps(out[n]))
        time.sleep(0.5)
    return out

def qkey(y, q): return int(y) * 4 + int(q) - 1
def fq(k): return f"{k // 4}Q{k % 4 + 1}" if k is not None else ""

def form_class(form, route=""):
    f, r = (form or "").upper(), (route or "").upper()
    if "INHAL" in f or "INHAL" in r or "AEROSOL" in f or "NEBUL" in f: return "inhalation"
    if "INJECT" in f or "INTRAVEN" in r or "INJECTION" in r or "FOR SOLUTION" in f and "ORAL" not in r: return "parenteral"
    if "OPHTHALMIC" in r or "DROPS" in f: return "ophthalmic"
    if any(t in f for t in ("TABLET", "CAPSULE", "GRANULE", "PELLET")): return "oral_solid"
    if any(t in f for t in ("SOLUTION", "SUSPENSION", "SYRUP", "ELIXIR")): return "liquid"  # NSDE не различает пероральный и ингаляционный раствор
    return "other"

def openfda(inn):
    f = R/f"data/raw/openfda/{inn}.json"
    return json.loads(f.read_text()) if f.exists() else []

def single(p, inn):
    a = p.get("active_ingredients", [])
    return len(a) == 1 and a[0]["name"].upper().split()[0] == inn.upper()

def orig_date(r):
    return min((s["submission_status_date"] for s in r.get("submissions", []) if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP"), default="")

PAIRS = [(c["enantiomer"], c["racemate"]) for c in csv.DictReader(open(R/"data/work/candidates.csv"))]
res = []
for inn in INNS:
    enant = inn if any(inn == e for e, _ in PAIRS) else next((e for e, r in PAIRS if r == inn), inn)
    # форма сравнения = формы первого NDA энантиомера
    ed = openfda(enant); ndas = sorted([r for r in ed if r["application_number"].startswith("NDA") and orig_date(r)], key=orig_date)
    fn = ndas[0] if ndas else None
    target = {form_class(p.get("dosage_form"), p.get("route")) for p in (fn["products"] if fn else []) if single(p, enant)}
    target = {"liquid" if t == "inhalation" else t for t in target} | target  # ингаляционный раствор в NSDE выглядит как SOLUTION
    d = openfda(inn)
    andas = [(orig_date(r), r["application_number"]) for r in d if r["application_number"].startswith("ANDA") and orig_date(r)
             and any(single(p, inn) and form_class(p.get("dosage_form"), p.get("route")) in target for p in r.get("products", []))]
    own = [r for r in d if r["application_number"].startswith("NDA") and orig_date(r)]
    own.sort(key=orig_date)
    holder = own[0].get("sponsor_name", "") if own else ""
    orig_ndas = {r["application_number"] for r in own if r.get("sponsor_name", "") == holder}
    if not andas:
        res.append({"inn": inn, "target_forms": " ".join(sorted(target)), "note": "нет ANDA в форме сравнения (openFDA)"}); continue
    a, a_app = min(andas)
    ay, aq = int(a[:4]), (int(a[4:6]) - 1) // 3 + 1; akey = qkey(ay, aq)
    # окно: от года до первой ANDA вперёд, пока не найден выход (+1 год запаса) или до последнего года SDUD
    rows, found_year = [], None
    for y in range(max(1991, ay - 3), max(DS) + 1):
        if y not in DS: continue
        yr = sdud(y, inn.upper()[:9]); rows += yr
        if found_year is None and y >= ay:
            c = nsde(sorted({r["ndc"] for r in yr}))
            if any(c.get(r["ndc"]) and c[r["ndc"]][0]["marketing_category"].upper() in ("ANDA", "NDA AUTHORIZED GENERIC") for r in yr): found_year = y
        if found_year is not None and y >= found_year + 1: break
    cls = nsde(sorted({r["ndc"] for r in rows}))
    first_seen = {}
    for r in rows:
        k = qkey(r["year"], r["quarter"]); first_seen[r["labeler_code"]] = min(first_seen.get(r["labeler_code"], k), k)
    hits = []
    for r in rows:
        k = qkey(r["year"], r["quarter"]); c = cls.get(r["ndc"], [])
        if c:
            x = c[0]; cat = x["marketing_category"].upper(); fc = form_class(x.get("dosage_form", "") or "", "")
            ok_form = fc in target or fc == "other"
            if cat == "ANDA" and k >= akey and ok_form: hits.append((k, "NSDE_ANDA", r["labeler_code"]))
            elif cat == "NDA AUTHORIZED GENERIC" and x["application_number_or_citation"] in orig_ndas and ok_form \
                    and x["marketing_start_date"][:4] and qkey(x["marketing_start_date"][:4], (int(x["marketing_start_date"][4:6]) - 1) // 3 + 1) <= k:
                hits.append((k, "NSDE_AG", r["labeler_code"]))
        elif first_seen[r["labeler_code"]] >= akey:
            hits.append((k, "temporal", r["labeler_code"]))
    kk = min((h[0] for h in hits), default=None)
    res.append({"inn": inn, "target_forms": " ".join(sorted(target)), "first_anda_in_form": f"{a[:4]}-{a[4:6]}-{a[6:]}", "first_anda_app": a_app,
                "anda_quarter": fq(akey), "launch_quarter": fq(kk), "launch_rule": " ".join(sorted({h[1] for h in hits if h[0] == kk})),
                "launch_minus_anda_q": (kk - akey) if kk is not None else "", "first_generic_labelers": " ".join(sorted({h[2] for h in hits if h[0] == kk})),
                "sdud_years": f"{min(int(r['year']) for r in rows)}–{max(int(r['year']) for r in rows)}" if rows else "", "n_sdud_rows": len(rows), "n_ndc": len(cls), "n_ndc_in_nsde": sum(1 for v in cls.values() if v), "note": ""})
    print(res[-1], flush=True)
with open(R/"data/work/generic_launch.csv", "w", newline="") as fh:
    keys = list(next(r for r in res if "launch_quarter" in r).keys())
    w = csv.DictWriter(fh, fieldnames=keys); w.writeheader()
    for r in res: w.writerow({k: r.get(k, "") for k in keys})
print("done")
