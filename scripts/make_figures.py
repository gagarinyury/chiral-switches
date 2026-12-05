"""Рисунки 1–2 для статьи (PDF, векторные) → docs/paper/build/fig2_shift.pdf, fig1_timeline.pdf.

Рис. 2: доля энантиомера среди рецептов Medicaid по молекуле в событийном времени
        (0 = квартал выхода дженерика рацемата), окно «доп. лет» затенено. Шесть пар, малые мультипликаторы.
Рис. 1: шкала времени: одобрение энантиомера FDA, выход дженерика рацемата, выход дженерика энантиомера.
Источники: data/work/rx_shift_quarterly.csv, rx_shift_summary.csv (rx_shift.py), fda_dates.csv (fda_dates.py).
"""
import csv, datetime as dt, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = pathlib.Path(__file__).resolve().parent.parent
W, OUT = R/"data/work", R/"docs/paper/build"
OUT.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#222222", "#6b6b6b", "#e3e3e3"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})

ORDER = ["esomeprazole/omeprazole", "dexlansoprazole/lansoprazole", "levofloxacin/ofloxacin",
         "escitalopram/citalopram", "armodafinil/modafinil", "levocetirizine/cetirizine"]  # по доп. годам бренда
summ = {r["pair"]: r for r in csv.DictReader(open(W/"rx_shift_summary.csv"))}
quart = [r for r in csv.DictReader(open(W/"rx_shift_quarterly.csv"))]
appr = {r["inn"]: r["first_nda_date"] for r in csv.DictReader(open(W/"fda_dates.csv"))}


def qnum(q):  # "2004Q4" → 2004.75 (начало квартала)
    return int(q[:4]) + (int(q[-1]) - 1) / 4


def ydate(s):  # "2001-02-20" → дробный год
    d = dt.date.fromisoformat(s)
    return d.year + (d.timetuple().tm_yday - 1) / 365.25


# ---------- Рисунок 2: переток ----------
fig, axes = plt.subplots(2, 3, figsize=(6.5, 3.6), sharex=True, sharey=True)
for ax, pair in zip(axes.flat, ORDER):
    s = summ[pair]; t0, t1 = qnum(s["racemate_generic_launch"]), qnum(s["enant_generic_launch"])
    # ненадёжные кварталы (испорченные строки SDUD 2004–2007): сплошная линия только по надёжным кварталам,
    # через пропуск — тонкий серый пунктир между соседними надёжными точками (только для глаза, в расчёты не идёт)
    pts = [(qnum(r["quarter"]) - t0, None if r["unreliable_share"] == "True" else float(r["enant_share"]) * 100)
           for r in quart if r["pair"] == pair and (int(r["enant_rx"]) + int(r["racem_rx"])) > 0]
    pts = [p for p in pts if -6 <= p[0] <= 14]
    ax.axvspan(0, t1 - t0, color=BLUE, alpha=0.08, lw=0)
    ax.axvline(0, color=MUTED, lw=0.6, ls=(0, (2, 2)))
    good = [p for p in pts if p[1] is not None]
    ax.plot([p[0] for p in good], [p[1] for p in good], color="#9a9a9a", lw=0.8, ls=(0, (1.5, 1.5)), zorder=2)
    ax.plot([p[0] for p in pts], [float("nan") if p[1] is None else p[1] for p in pts], color=BLUE, lw=1.4,
            solid_capstyle="round", zorder=3)
    iso = [pts[i] for i in range(len(pts)) if pts[i][1] is not None and pts[i][1] > 1
           and (i == 0 or pts[i-1][1] is None) and (i == len(pts) - 1 or pts[i+1][1] is None)]
    ax.scatter([p[0] for p in iso], [p[1] for p in iso], s=5, color=BLUE, zorder=4)  # одиночные надёжные кварталы
    ax.set_title(pair.replace("/", " / "), fontsize=8, color=INK, pad=3)
    ax.set_xlim(-6, 14); ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100]); ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
    ax.tick_params(length=2, width=0.5)
for ax in axes[1]: ax.set_xlabel("Years from racemate generic entry")
for ax in axes[:, 0]: ax.set_ylabel("Enantiomer share, %")
fig.tight_layout()
fig.savefig(OUT/"fig2_shift.pdf"); fig.savefig(OUT/"fig2_shift.png", dpi=200)

# ---------- Рисунок 1: шкала времени ----------
fig, ax = plt.subplots(figsize=(6.5, 2.4))
for i, pair in enumerate(ORDER):
    s = summ[pair]; e = pair.split("/")[0]
    a, rg, eg = ydate(appr[e]), qnum(s["racemate_generic_launch"]), qnum(s["enant_generic_launch"])
    y = len(ORDER) - 1 - i
    ax.plot([min(a, rg), eg], [y, y], color=GRID, lw=1, zorder=1)
    ax.barh(y, eg - rg, left=rg, height=0.42, color=BLUE, alpha=0.85, zorder=2)
    ax.text(eg + 0.25, y, f"+{eg - rg:.1f} y", va="center", fontsize=7, color=INK)
    ax.scatter([a], [y], marker="o", s=26, facecolor="white", edgecolor=INK, lw=1, zorder=3)
    ax.scatter([rg], [y], marker="|", s=90, color=ORANGE, lw=2, zorder=4)
ax.set_yticks(range(len(ORDER))); ax.set_yticklabels([p.split("/")[0] for p in reversed(ORDER)])
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.set_xlim(1996, 2025); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=INK, label="Enantiomer FDA approval"),
                   Line2D([], [], marker="|", ls="", color=ORANGE, mew=2, ms=9, label="Racemate generic entry"),
                   Patch(color=BLUE, alpha=0.85, label="Extra years (to enantiomer generic entry)")],
          loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False, fontsize=7)
fig.tight_layout()
fig.savefig(OUT/"fig1_timeline.pdf"); fig.savefig(OUT/"fig1_timeline.png", dpi=200)
print("OK", OUT/"fig2_shift.pdf", OUT/"fig1_timeline.pdf")
