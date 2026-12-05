# Хиральные переключения: эксклюзивность против подтверждённой ценности

Препринт для arXiv econ.GN. Описательный экономико-регуляторный анализ корпуса хиральных переключений (рацемат → одиночный энантиомер) в США и Европе. Тема строго регуляторная и экономическая.

## Где что лежит

| Файл | Что это |
|---|---|
| `docs/ЧЕРНОВИК_СТАТЬИ.md` | Черновик статьи: структура, ключевые результаты, ограничения |
| `docs/paper/paper_en.md`, `tables.md`, `build/paper_en.pdf`, `build/paper_en.tex` | Статья на английском, таблицы, PDF и исходник LaTeX для arXiv |
| `docs/ЖУРНАЛ.md` | Лабораторный журнал: шаги, проверки, ловушки данных, решения по ревью |
| `data/MANIFEST_raw.csv` | Сырые источники: URL, дата выгрузки, размер, SHA-256 |
| `data/work/` | Рабочие таблицы (см. ниже) |
| `scripts/` | Всё воспроизводится скриптами |

Главные таблицы в `data/work/`:
- `corpus_draft.csv`, `main_table.md` — корпус пар, даты FDA, выход дженериков, опережение, дополнительные годы бренда.
- `motives.csv` — кто сделал переключение (оригинатор, лицензиат, третья сторона) и показание (то же или новое), по письмам FDA.
- `hta_all.csv` — вердикты HTA: FR, DE, UK, CA, с компаратором и шкалой; `hta_verify.csv` — проверка строк.
- `ob_by_inn.csv`, `delay_ob.csv` — патенты и эксклюзивность по историческому Orange Book.
- `generic_launch.csv` — фактический выход дженериков (Medicaid SDUD + FDA NSDE).
- `rx_shift_*.csv` — переток рецептов и переплата Medicaid; `edgar_settlements.csv` — мировые соглашения по отчётам SEC.

## Пересборка

```
python3 -m venv .venv && .venv/bin/pip install pandas openpyxl matplotlib
.venv/bin/python -I scripts/fetch_raw.py          # статические источники + манифест
.venv/bin/python -I scripts/fda_dates.py          # openFDA
.venv/bin/python -I scripts/approval_letters.py   # письма FDA (pdftotext; 4 скана — OCR tesseract вручную, см. ниже)
.venv/bin/python -I scripts/ob_exclusivity.py
.venv/bin/python -I scripts/hta_fr.py && .venv/bin/python -I scripts/merge_hta.py
.venv/bin/python -I scripts/generic_launch.py     # Medicaid SDUD + NSDE (долго)
.venv/bin/python -I scripts/build_corpus.py
.venv/bin/python -I scripts/delay_mechanism.py
.venv/bin/python -I scripts/edgar_settlements.py
.venv/bin/python -I scripts/rx_shift.py
.venv/bin/python -I scripts/control_canada.py     # контрольная группа (Health Canada DPD)
.venv/bin/python -I scripts/verify_hta.py
.venv/bin/python -I scripts/make_tables.py        # таблицы 1–5 → docs/paper/tables.md
./scripts/build_pdf.sh                           # рисунки 1–2 (make_figures.py), LaTeX и PDF (pandoc + pdflatex)
```

Ручные (курируемые) входы: `data/work/candidates.csv` (список пар), `motives.csv` (заявитель и показание по письмам FDA; сканы писем NDA 21-153, 20-997, 21-278, 21-114 распознаны `tesseract` вручную), `hta_comparators_nonFR.csv` (разметка компараторов), `delay_mechanism.csv` (механизм задержки по найденным документам SEC). `edgar_settlements.py` использует обезличенный User-Agent; SEC может потребовать реальный контакт — подставьте свой.

Данные Германии, Великобритании и Канады собраны вручную и с помощью ИИ-поиска (`hta_DE/UK/CA.csv`), ключевые строки проверены (`hta_verify.csv`).
