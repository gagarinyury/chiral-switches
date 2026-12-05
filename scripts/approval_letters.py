"""Письма FDA об одобрении (Drugs@FDA, через openFDA application_docs) для первого NDA каждого INN.
Сохраняет PDF в data/raw/letters/, текст — рядом; печатает адресата и фразу о показании."""
import csv, json, pathlib, re, subprocess, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent; L = R/"data/raw/letters"; L.mkdir(parents=True, exist_ok=True)
fda = {r["inn"]: r for r in csv.DictReader(open(R/"data/work/fda_dates.csv"))}
out = []
for inn, r in fda.items():
    app = r["first_nda_app"]
    if not app: continue
    f = R/f"data/raw/openfda/{inn}.json"
    rec = next((x for x in json.loads(f.read_text()) if x["application_number"] == app), None)
    docs = [d for s in rec.get("submissions", []) if s.get("submission_type") == "ORIG" for d in s.get("application_docs", []) if d.get("type") == "Letter"]
    row = {"inn": inn, "app": app, "letter_url": docs[0]["url"].replace("http://", "https://") if docs else "", "addressee_auto": "", "indication_auto_UNVERIFIED": ""}
    if docs:
        pdf = L/f"{app}.pdf"
        if not pdf.exists():
            try:
                req = urllib.request.Request(row["letter_url"], headers={"User-Agent": "Mozilla/5.0"})
                pdf.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            except Exception as e:
                row["addressee_auto"] = f"ERR {e}"
        if pdf.exists() and pdf.stat().st_size > 1000:
            txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
            (L/f"{app}.txt").write_text(txt)
            t = re.sub(r"\s+", " ", txt)
            m = re.search(r"((?:[A-Z][\w.&,'-]* ){0,6}(?:Inc|Incorporated|Corporation|Corp|Company|L\.?P|LLC|Ltd|Limited|Pharmaceuticals?|Laboratories|AG|AB|A/S|S\.A)\b\.?)", t)
            row["addressee_auto"] = m.group(1).strip() if m else ""
            m = re.search(r"((?:indicated|for the treatment|for the (?:prevention|management|relief|short-term|maintenance))[^.]{0,220}\.)", t, re.I)
            row["indication_auto_UNVERIFIED"] = m.group(1) if m else ""
    out.append(row)
with open(R/"data/work/approval_letters.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o["inn"][:18].ljust(18), o["app"], "|", o["addressee_auto"][:45].ljust(45), "|", o["indication_auto_UNVERIFIED"][:110])
