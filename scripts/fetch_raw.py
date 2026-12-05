"""Загрузка сырых данных и манифест с датами и контрольными суммами.

python scripts/fetch_raw.py            — скачать недостающие файлы, посчитать SHA-256, записать data/MANIFEST_raw.csv
python scripts/fetch_raw.py --refresh  — перекачать все статические файлы (даты выгрузки обновятся)

Статические источники качаются здесь. Кэши API (openFDA, письма FDA, SDUD, NSDE, источники проверки HTA)
наполняют свои скрипты: fda_dates.py, approval_letters.py, generic_launch.py, verify_hta.py. Для них манифест
фиксирует число файлов и общий хеш каталога.
data/raw/ не коммитится, а манифест коммитится.
"""
import csv, datetime as dt, hashlib, pathlib, subprocess, sys, urllib.request, zipfile

R = pathlib.Path(__file__).resolve().parent.parent
RAW = R/"data/raw"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh) research-script"}
BDPM = "https://base-donnees-publique.medicaments.gouv.fr/download/file/"
NBER = "https://data.nber.org/fda/orange-book/"
STATIC = [
    # (url, путь в data/raw, описание)
    ("https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx", "ema/medicines.xlsx", "EMA: реестр лекарств"),
    (BDPM + "CIS_bdpm.txt", "bdpm/CIS_bdpm.txt", "ANSM BDPM: спецификации, даты AMM"),
    (BDPM + "CIS_COMPO_bdpm.txt", "bdpm/CIS_COMPO_bdpm.txt", "ANSM BDPM: состав"),
    (BDPM + "CIS_HAS_ASMR_bdpm.txt", "bdpm/CIS_HAS_ASMR_bdpm.txt", "ANSM BDPM: ASMR HAS"),
    (BDPM + "CIS_HAS_SMR_bdpm.txt", "bdpm/CIS_HAS_SMR_bdpm.txt", "ANSM BDPM: SMR HAS"),
    (BDPM + "HAS_LiensPageCT_bdpm.txt", "bdpm/HAS_LiensPageCT_bdpm.txt", "ANSM BDPM: ссылки на заключения CT"),
    (NBER + "historical/1986-2016/4_clean_tables_stata.zip", "nber_ob/hist_stata.zip", "NBER: Orange Book 1985–2016 (FOIA), патенты и эксклюзивность"),
    (NBER + "bhaven/obpatents8512.dta", "nber_ob/obpatents8512.dta", "Hemphill–Sampat: патенты Orange Book 1985–2012"),
    (NBER + "bhaven/documentation_29sep.pdf", "nber_ob/bhaven_doc.pdf", "Hemphill–Sampat: документация"),
    ("https://data.medicaid.gov/api/1/metastore/schemas/dataset/items?show-reference-ids=false", "medicaid_metastore.json", "Medicaid: каталог наборов (идентификаторы SDUD по годам)"),
    ("https://www.accessdata.fda.gov/scripts/cder/ob/patent_info.cfm?Product_No=001&Appl_No=211243&Appl_type=N", "orangebook/ob_211243.html", "Orange Book (текущий): Spravato"),
    ("https://www.accessdata.fda.gov/scripts/cder/ob/patent_info.cfm?Product_No=001&Appl_No=214133&Appl_type=N", "orangebook/ob_214133.html", "Orange Book (текущий): Recorlev"),
    ("https://www.accessdata.fda.gov/scripts/cder/ob/patent_info.cfm?Product_No=001&Appl_No=212895&Appl_type=N", "orangebook/ob_212895.html", "Orange Book (текущий): Conjupri"),
]
CACHES = [("openfda", "openFDA drugsfda по INN (fda_dates.py)"), ("letters", "письма FDA об одобрении (approval_letters.py)"),
          ("verify", "источники проверки HTA (verify_hta.py)"), ("sdud", "Medicaid SDUD, национальные строки (generic_launch.py)"),
          ("nsde", "FDA NSDE по NDC (generic_launch.py)"), ("nsde_full", "FDA NSDE, тип продукта (rx_shift.py)"),
          ("edgar", "SEC EDGAR, поиск и документы (edgar_settlements.py)"), ("dpd", "Health Canada DPD (control_canada.py)"),
          ("openfda_nme", "openFDA, новые молекулярные вещества (control_canada.py)")]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def post(path):
    """Перекодировка BDPM в UTF-8 и распаковка архива NBER — как ожидают остальные скрипты."""
    if path.parent.name == "bdpm" and path.suffix == ".txt" and not path.name.endswith(".utf8.txt"):
        (path.with_name(path.stem + ".utf8.txt")).write_text(path.read_bytes().decode("latin-1"), encoding="utf-8")
    if path.name == "hist_stata.zip":
        zipfile.ZipFile(path).extractall(path.parent/"hist")


def main(refresh=False):
    old = {}
    man = R/"data/MANIFEST_raw.csv"
    if man.exists():
        old = {r["path"]: r for r in csv.DictReader(open(man))}
    rows = []
    for url, rel, desc in STATIC:
        p = RAW/rel; p.parent.mkdir(parents=True, exist_ok=True)
        fetched = old.get(rel, {}).get("fetched_utc", "")
        if refresh or not p.exists():
            p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300).read())
            fetched = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
            post(p)
        elif not fetched:
            fetched = dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ") + " (mtime)"
        rows.append({"path": rel, "kind": "file", "source": url, "description": desc, "fetched_utc": fetched,
                     "bytes": p.stat().st_size, "sha256": sha(p), "n_files": 1})
    for d, desc in CACHES:
        p = RAW/d
        files = sorted(x for x in p.rglob("*") if x.is_file()) if p.exists() else []
        agg = hashlib.sha256("".join(f"{x.relative_to(p)}:{sha(x)}\n" for x in files).encode()).hexdigest() if files else ""
        newest = max((x.stat().st_mtime for x in files), default=None)
        rows.append({"path": d + "/", "kind": "cache_dir", "source": "API (см. скрипт)", "description": desc,
                     "fetched_utc": dt.datetime.fromtimestamp(newest, dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ") + " (новейший файл)" if newest else "",
                     "bytes": sum(x.stat().st_size for x in files), "sha256": agg, "n_files": len(files)})
    with open(man, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(f"{r['path']:<34} {r['n_files']:>5} {r['bytes']:>11} {r['sha256'][:12]} {r['fetched_utc']}")


if __name__ == "__main__":
    main(refresh="--refresh" in sys.argv)
