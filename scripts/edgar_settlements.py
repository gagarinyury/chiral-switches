"""Мировые соглашения по энантиомерам в отчётах SEC (полнотекстовый поиск EDGAR, 2001+).
Для каждого случая — запрос и интервал дат; скачивает найденные документы и вырезает фразы,
где рядом бренд и слова settle/license/launch/enter. Пишет data/work/edgar_settlements.csv; кэш — data/raw/edgar/."""
import csv, hashlib, json, pathlib, re, time, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent; C = R/"data/raw/edgar"; C.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "ResearchScript admin@example.org"}  # обезличенный контакт; формат с почтой требует SEC
CASES = [  # (энантиомер, запрос, начало, конец, бренд для фраз)
    ("armodafinil", '\"NUVIGIL\"', "2010-01-01", "2012-12-31", "NUVIGIL"),
    ("esomeprazole", '\"NEXIUM\"', "2008-01-01", "2009-06-30", "NEXIUM"),
    ("eszopiclone", '\"LUNESTA\"', "2009-01-01", "2014-12-31", "LUNESTA"),
    ("dexlansoprazole", '\"DEXILANT\"', "2016-01-01", "2022-12-31", "DEXILANT"),
    ("levocetirizine", '\"XYZAL\"', "2009-01-01", "2011-12-31", "XYZAL"),
    ("levalbuterol", '\"XOPENEX\"', "2006-01-01", "2010-12-31", "XOPENEX"),
    ("escitalopram", '\"LEXAPRO\"', "2006-01-01", "2012-06-30", "LEXAPRO"),
]
def get(url, js=True):
    f = C/(hashlib.sha1(url.encode()).hexdigest()[:16] + (".json" if js else ".htm"))
    if not f.exists():
        for i in range(4):
            try:
                f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()); break
            except Exception as e:
                time.sleep(3 * (i + 1)); err = e
        else: return None
        time.sleep(0.3)
    b = f.read_bytes()
    return json.loads(b) if js else b.decode("utf-8", "replace")
out = []
for inn, q, a, b, brand in CASES:
    d = get("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": q, "dateRange": "custom", "startdt": a, "enddt": b}))
    hits = (d or {}).get("hits", {}).get("hits", [])
    print(f"== {inn}: {len(hits)} документов (всего {(d or {}).get('hits', {}).get('total', {}).get('value')})")
    for h in hits[:25]:
        s = h["_source"]; adsh, fn = h["_id"].split(":"); cik = s["ciks"][0].lstrip("0")
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{fn}"
        html = get(url, js=False)
        if not html: continue
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", html))).replace("&#8217;", "'").replace("&nbsp;", " ")
        for m in re.finditer(r"[^.]{0,400}" + brand + r"[^.]{0,500}\.", t, re.I):
            sent = m.group(0).strip()
            if re.search(r"settle|licens|launch|enter the market|market entry|generic version", sent, re.I) and re.search(r"20\d\d", sent):
                out.append({"inn": inn, "file_date": s["file_date"], "form": s.get("root_forms", [s.get("form", "")])[0] if s.get("root_forms") else s.get("form", ""),
                            "company": s["display_names"][0][:60], "url": url, "sentence": sent[:900]})
seen, uniq = set(), []
for o in out:
    k = (o["inn"], o["sentence"][:200])
    if k not in seen: seen.add(k); uniq.append(o)
with open(R/"data/work/edgar_settlements.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["inn", "file_date", "form", "company", "url", "sentence"]); w.writeheader(); w.writerows(uniq)
from collections import Counter; print(Counter(o["inn"] for o in uniq))
