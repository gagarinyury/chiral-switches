"""Проверка строк HTA, собранных с помощью ИИ-поиска: скачивает источник и ищет в тексте ожидаемые фразы.
Сплошь — строки, на которых держатся выводы; плюс случайная выборка остальных (seed 42).
Пишет data/work/hta_verify.csv; кэш источников — data/raw/verify/."""
import csv, hashlib, json, pathlib, random, re, subprocess, unicodedata, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent; C = R/"data/raw/verify"; C.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
# фрагмент URL -> (ожидаемые фразы, запрещённые фразы)
KEY = {
 "2004-06-15-AMR-2": (["Esomeprazol", "Omeprazol", "Protonenpumpenhemmer"], []),
 "2009-10-15-AMR-X": (["Esomeprazol", "Omeprazol", "Levofloxacin", "Ofloxacin"], []),
 "2011-04-14_AM-RL-IX_Protonen": (["Esomeprazol"], []),
 "2003-09-04-AMR6": (["Protonenpumpen"], []),
 "2011-02-17_AM-RL-IX-X_SSRI": (["Escitalopram", "Citalopram"], []),
 "2015-04-16_AM-RL-IX_SSRI": (["Enantiomer", "Citalopram"], []),
 "2016-02-18_AM-RL-IX-X_H1": (["Levocetirizin", "5A"], []),
 "2010-05-20-AMR-IX_H1": (["Cetirizin"], ["Levocetirizin"]),
 "2014-02-20_AM-RL-XI-X": (["Levofloxacin", "Ofloxacin"], []),
 "2015-03-19_AM-RL-IX_Protonen": (["Dexlansoprazol", "Enantiomer"], []),
 "Esketamin_D-659": (["geringen Zusatznutzen"], []),
 "Esketamin-TRD_D-658": (["nicht belegt"], []),
 "Esketamin_D-930": (["beträchtlichen Zusatznutzen", "Lithium"], []),
 "nutzenbewertung/2/": (["Dexmedetomidin"], []),
 "guidance/ta854": (["not recommended"], []),
 "guidance/ta899": (["terminated"], []),
 "smc2258": (["accepted"], []),
 "smc2539": (["not recommended"], []),
 "fullsubmission-1702": (["parent product"], []),
 "resubmission-1702": (["citalopram"], []),
 "25706": (["no comparisons of esomeprazole with other proton pump inhibitors"], []),
 "42207": (["lower cost"], []),
 "36807": (["generic"], []),
 "smc2922": (["not recommended"], []),
 "36107/": (["not recommended"], []),
 "78412": (["propofol", "midazolam"], []),
 "ccid=1334": (["FETZIMA"], []),
 "find-reports?search_api_fulltext=escitalopram": (["Cipralex"], []),
 "find-reports?search_api_fulltext=esketamine": (["Spravato"], []),
}
def norm(s): return unicodedata.normalize("NFC", re.sub(r"\s+", " ", s))
def text_of(url):
    h = hashlib.sha1(url.encode()).hexdigest()[:12]; f = C/f"{h}.bin"
    if not f.exists():
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
        except Exception as e: return None, f"ERR {e}"
    b = f.read_bytes()
    if b[:4] == b"%PDF":
        return norm(subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True).stdout), "pdf"
    t = b.decode("utf-8", "replace")
    return norm(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", t))), "html"
rows = list(csv.DictReader(open(R/"data/work/hta_all.csv")))
cand = [r for r in rows if r["country"] != "FR" and r["source_url"].startswith("http")]
key_rows = [r for r in cand if any(k in r["source_url"] for k in KEY)]
rest = [r for r in cand if r not in key_rows]
random.seed(42); sample = random.sample(rest, min(10, len(rest)))
out = []
for kind, group in (("key", key_rows), ("random", sample)):
    for r in group:
        k = next((k for k in KEY if k in r["source_url"]), None)
        need, forbid = KEY[k] if k else ([r["enantiomer"][:8]], [])
        if r["country"] == "CA" and "activeingredient" in r["source_url"]:
            need, forbid = (["[]"], []) if r["instrument"] == "not_marketed" else (need, forbid)
        txt, how = text_of(r["source_url"])
        if txt is None: res, miss = "fetch_failed", how
        else:
            low = txt.lower()
            miss = [n for n in need if n.lower() not in low] + [f"!{x}" for x in forbid if x.lower() in low]
            res = "confirmed" if not miss else "NOT_confirmed"
        out.append({"kind": kind, "country": r["country"], "enantiomer": r["enantiomer"], "instrument": r["instrument"], "id": r["id"], "date": r["date"],
                    "verdict_norm": r["verdict_norm"], "check": ";".join(need + ["!" + x for x in forbid]), "result": res, "missing": ";".join(miss) if isinstance(miss, list) else miss, "source_url": r["source_url"]})
with open(R/"data/work/hta_verify.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
from collections import Counter
print(Counter((o["kind"], o["result"]) for o in out))
for o in out:
    if o["result"] != "confirmed": print(o["kind"], o["country"], o["enantiomer"], o["date"], o["result"], o["missing"][:80], o["source_url"][:90])
