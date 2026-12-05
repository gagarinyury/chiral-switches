"""Переток рецептов рацемат → энантиомер и переплата Medicaid (SDUD, национальные строки state=XX).
По каждой паре: рецепты и суммы по кварталам для «семьи» рацемата (бренд + дженерики) и энантиомера (бренд + дженерики).
Скрытые значения (<11 рецептов, suppression_used=true) считаются нулём — это занижает мелкие ряды.
Переплата: за «доп. годы бренда» (от выхода дженерика рацемата до выхода дженерика энантиомера) — расходы на энантиомер
минус те же рецепты по средней цене рецепта дженерика рацемата в том же квартале. Суммы до рабейтов
Medicaid получает с брендов базовый рабейт (наибольшее из 23,1 % AMP — до 2010 года 15,1 % — и разницы AMP и best price),
инфляционный рабейт (по выборке OIG за 2012 год — 54 % всех рабейтов по брендам) и дополнительные рабейты штатов; данных о рабейтах
по препаратам CMS не публикует. Поэтому валовая переплата — верхняя граница, реальная может быть заметно ниже. Колонка с вычетом
только минимального базового рабейта (бренд 15,1/23,1 %, дженерик 11/13 % (MACPAC ✅)) — промежуточная, тоже не нижняя граница.
Две оценки переплаты:
  per_rx   — рецепты энантиомера × (цена рецепта энантиомера − средняя цена рецепта дженерика рацемата); чувствительна к доле 30/90-дневных рецептов;
  per_unit — единицы энантиомера × (цена единицы − средняя цена единицы дженерика рацемата); у всех шести пар приём раз в сутки,
             поэтому единица ≈ суточная доза. Сила дозировки в SDUD не видна, поэтому эквивалентность доз (эзомепразол 40 ≈ омепразол 40,
             эсциталопрам 10 ≈ циталопрам 20) не учитывается: если таблетка эквивалентной дозы рацемата дороже средней, оценка завышена.
Цена контрфакта берётся только по рецептурным дженерикам рацемата: NDC с product_type «HUMAN OTC DRUG» в NSDE исключены
(Prilosec OTC и генерический OTC-омепразол, Prevacid 24HR); вариант с OTC — чувствительность. Исключение: цетиризин — после
перевода Zyrtec в OTC (конец 2007) рецептурного дженерика почти нет, поэтому для пары левоцетиризин/цетиризин OTC оставлен.
Устойчивость: цена единицы дженерика — взвешенная по единицам медиана цен по строкам (в SDUD встречаются строки с ошибочным
числом единиц, из-за них цена «единицы» циталопрама в 2006 году выходила $27–91); строки с > 200 единиц на рецепт (жидкие формы в мл)
и скрытые строки в расчёт по единицам не входят. Деньги: основная сумма — medicaid_amount_reimbursed (доля Medicaid),
total_amount_reimbursed оставлен для сверки с Gellad 2014.
Допущение: каждый рецепт энантиомера заменим рацематом (обосновано вердиктами HTA: 0 положительных при компараторе-рацемате).
Пишет data/work/rx_shift_quarterly.csv и data/work/rx_shift_summary.csv."""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/"scripts/generic_launch.py").read_text(); src = src[:src.index("PAIRS = [")]  # только функции загрузки
G = {"__file__": str(R/"scripts/generic_launch.py")}; exec(compile(src, "generic_launch_funcs", "exec"), G)
sdud, nsde, DS = G["sdud"], G["nsde"], G["DS"]
import json, time, urllib.parse
def wmedian(pairs):
    pairs = sorted(pairs); tot = sum(w for _, w in pairs); acc = 0
    for v, w in pairs:
        acc += w
        if acc >= tot / 2: return v
    return None
def implausible(x):
    """< 5 единиц на рецепт: инъекционные и местные формы (Nexium IV, Levaquin IV, ушные капли офлоксацина) и испорченные
    национальные строки SDUD 2004–2007 (сотни тысяч «рецептов» при единицах < 1 на рецепт; дублей нет, поля не согласованы).
    Все шесть пар — пероральные формы, упаковка не меньше 5 единиц. Такие строки исключаются из всех расчётов."""
    rx, un = num(x["number_of_prescriptions"]), num(x["units_reimbursed"])
    return rx > 0 and un / rx < 5
def unit_ok(x):
    rx, un = num(x["number_of_prescriptions"]), num(x["units_reimbursed"])
    return rx > 0 and un > 0 and un / rx <= 200
NF = R/"data/raw/nsde_full"; NF.mkdir(parents=True, exist_ok=True)
def nsde_type(ndcs):
    out, todo = {}, []
    for n in ndcs:
        f = NF/f"{n}.json"
        if f.exists(): out[n] = json.loads(f.read_text())
        else: todo.append(n)
    for i in range(0, len(todo), 40):
        chunk = todo[i:i+40]
        q = urllib.parse.quote("package_ndc11:(" + "+".join(f'"{c}"' for c in chunk) + ")", safe=':()+"')
        d = G["get"](f"https://api.fda.gov/other/nsde.json?search={q}&limit=1000")
        found = {}
        for r in (d or {}).get("results", []): found.setdefault(r["package_ndc11"], r.get("product_type", ""))
        for n in chunk:
            out[n] = found.get(n, ""); (NF/f"{n}.json").write_text(json.dumps(out[n]))
        time.sleep(0.5)
    return out
gl = {r["inn"]: r for r in csv.DictReader(open(R/"data/work/generic_launch.csv"))}
PAIRS = [  # энантиомер, рацемат, префиксы энантиомера, префиксы рацемата (бренды и INN, как пишутся в SDUD)
    ("esomeprazole", "omeprazole", ["NEXIUM", "ESOMEPRAZ"], ["PRILOSEC", "OMEPRAZOL"]),
    ("escitalopram", "citalopram", ["LEXAPRO", "ESCITALOP"], ["CELEXA", "CITALOPRA"]),
    ("levocetirizine", "cetirizine", ["XYZAL", "LEVOCETIR"], ["ZYRTEC", "CETIRIZIN"]),
    ("levofloxacin", "ofloxacin", ["LEVAQUIN", "LEVOFLOXA"], ["FLOXIN", "OFLOXACIN"]),
    ("armodafinil", "modafinil", ["NUVIGIL", "ARMODAFIN"], ["PROVIGIL", "MODAFINIL"]),
    ("dexlansoprazole", "lansoprazole", ["DEXILANT", "KAPIDEX", "DEXLANSOP"], ["PREVACID", "LANSOPRAZ"]),
]
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return 0.0
qrows, summ = [], []
for e, r, pe, pr in PAIRS:
    rq, eq = gl[r]["launch_quarter"], gl[e]["launch_quarter"]
    y0, y1 = 1991, min(max(DS), int(eq[:4]) + 2 if eq else max(DS))
    agg, flags = {}, {}  # flags: (квартал, сторона) → [рецепты в неправдоподобных строках, все рецепты]
    for side, prefs in (("enant", pe), ("racem", pr)):
        for y in range(y0, y1 + 1):
            if y not in DS: continue
            for pf in prefs:
                for x in sdud(y, pf):
                    if not x["product_name"].upper().startswith(pf): continue
                    k = (int(x["year"]), int(x["quarter"]))
                    fl = flags.setdefault((k, side), [0.0, 0.0]); fl[1] += num(x["number_of_prescriptions"])
                    if implausible(x):
                        fl[0] += num(x["number_of_prescriptions"]); continue
                    a = agg.setdefault(k, {"enant_rx": 0, "enant_usd": 0, "enant_units": 0, "racem_rx": 0, "racem_usd": 0, "racem_gen_rx": 0, "racem_gen_usd": 0, "racem_gen_units": 0, "racem_genall_rx": 0, "racem_genall_usd": 0, "racem_genall_units": 0})
                    a[f"{side}_rx"] += num(x["number_of_prescriptions"]); a[f"{side}_usd"] += num(x["total_amount_reimbursed"])
                    a[f"{side}_mcd"] = a.get(f"{side}_mcd", 0) + num(x["medicaid_amount_reimbursed"])
                    if side == "enant" and unit_ok(x):
                        a["enant_units"] += num(x["units_reimbursed"]); a["enant_vusd"] = a.get("enant_vusd", 0) + num(x["medicaid_amount_reimbursed"])
    # дженерик рацемата = строки с INN-префиксом, начиная с квартала выхода (бренд-строки исключены)
    grows = [x for y in (range(int(rq[:4]), y1 + 1) if rq else []) if y in DS for x in sdud(y, pr[-1])
             if (int(x["year"]), int(x["quarter"])) >= (int(rq[:4]), int(rq[-1])) and not implausible(x)]
    ptype = nsde_type(sorted({x["ndc"] for x in grows}))
    keep_otc = (r == "cetirizine")
    for x in grows:
        k = (int(x["year"]), int(x["quarter"]))
        a = agg.setdefault(k, {"enant_rx": 0, "enant_usd": 0, "enant_units": 0, "racem_rx": 0, "racem_usd": 0, "racem_gen_rx": 0, "racem_gen_usd": 0, "racem_gen_units": 0, "racem_genall_rx": 0, "racem_genall_usd": 0, "racem_genall_units": 0})
        rx, usd, un = num(x["number_of_prescriptions"]), num(x["total_amount_reimbursed"]), num(x["units_reimbursed"])
        a["racem_genall_rx"] += rx; a["racem_genall_usd"] += usd; a["racem_genall_units"] += un
        mcd = num(x["medicaid_amount_reimbursed"])
        if unit_ok(x): a.setdefault("gen_all_up", []).append((mcd / un, un))
        if keep_otc or "OTC" not in ptype.get(x["ndc"], "").upper():
            a["racem_gen_rx"] += rx; a["racem_gen_usd"] += mcd; a["racem_gen_units"] += un
            if unit_ok(x): a.setdefault("gen_up", []).append((mcd / un, un))
    launch_unrel = None
    over, over_u, over_otc, over_net, over_oig, share_at_launch, peak, peak_in = 0.0, 0.0, 0.0, 0.0, 0.0, None, (0, None), (0, None)
    for k in sorted(agg):
        a = agg[k]; tot = a["enant_rx"] + a["racem_rx"]
        sh = a["enant_rx"] / tot if tot else 0
        qs = f"{k[0]}Q{k[1]}"
        # квартал ненадёжен для долей, если у энантиомера или у рацемата > 20 % рецептов пришлось на исключённые строки
        unrel = any(fl[1] > 0 and fl[0] / fl[1] > 0.2 for fl in (flags.get((k, "enant"), [0, 0]), flags.get((k, "racem"), [0, 0])))
        if sh > peak[0] and not unrel: peak = (sh, qs)
        if qs == rq: share_at_launch = sh; launch_unrel = unrel
        in_extra = rq and eq and (int(rq[:4]), int(rq[-1])) <= k < (int(eq[:4]), int(eq[-1]))
        gp = a["racem_gen_usd"] / a["racem_gen_rx"] if a["racem_gen_rx"] else None
        emcd = a.get("enant_mcd", 0)
        ov = (emcd - a["enant_rx"] * gp) if (in_extra and gp) else 0.0
        gu = wmedian(a.get("gen_up", []))
        ou = (a.get("enant_vusd", 0) - a["enant_units"] * gu) if (in_extra and gu) else 0.0
        gua = wmedian(a.get("gen_all_up", []))
        oa = (a.get("enant_vusd", 0) - a["enant_units"] * gua) if (in_extra and gua) else 0.0
        # чувствительность: только минимальный федеральный базовый рабейт (бренд 15,1 % до 2010 / 23,1 % с 2010; дженерик 11 % / 13 %)
        rb, rg = (0.151, 0.11) if k[0] < 2010 else (0.231, 0.13)
        on = (a.get("enant_vusd", 0) * (1 - rb) - a["enant_units"] * gu * (1 - rg)) if (in_extra and gu) else 0.0
        # иллюстрация: средний рабейт по брендам Medicaid 47 % расходов (OIG OEI-03-13-00650, 200 брендов, 2012) против минимального дженерикового
        oo = (a.get("enant_vusd", 0) * (1 - 0.47) - a["enant_units"] * gu * (1 - rg)) if (in_extra and gu) else 0.0
        over += ov; over_u += ou; over_otc += oa; over_net += on; over_oig += oo
        if in_extra and sh > peak_in[0] and not unrel: peak_in = (sh, qs)
        qrows.append({"pair": f"{e}/{r}", "quarter": qs, "enant_rx": int(a["enant_rx"]), "racem_rx": int(a["racem_rx"]), "enant_share": round(sh, 4), "unreliable_share": unrel,
                      "enant_usd": round(a["enant_usd"]), "racem_generic_usd_per_rx": round(gp, 2) if gp else "", "enant_usd_per_unit": round(a.get("enant_vusd", 0) / a["enant_units"], 3) if a["enant_units"] else "",
                      "racem_generic_usd_per_unit": round(gu, 3) if gu else "", "in_extra_years": bool(in_extra), "overspend_per_rx_usd": round(ov), "overspend_per_unit_usd": round(ou)})
    summ.append({"pair": f"{e}/{r}", "racemate_generic_launch": rq, "enant_generic_launch": eq,
                 "enant_share_at_racemate_generic_launch": round(share_at_launch, 3) if share_at_launch is not None else "", "launch_quarter_unreliable": launch_unrel,
                 "peak_enant_share_any": round(peak[0], 3), "peak_quarter_any": peak[1],
                 "peak_enant_share_in_extra_years": round(peak_in[0], 3), "peak_quarter_in_extra_years": peak_in[1], "overspend_per_rx_usd": round(over), "overspend_per_unit_usd": round(over_u), "overspend_per_unit_incl_otc_usd": round(over_otc), "overspend_per_unit_net_min_basic_rebate_usd": round(over_net), "overspend_per_unit_net_oig47_usd": round(over_oig),
                 "enant_spend_2001_2011_total_usd": round(sum(agg[k]["enant_usd"] for k in agg if 2001 <= k[0] <= 2011)),
                 "enant_spend_2001_2011_medicaid_usd": round(sum(agg[k].get("enant_mcd", 0) for k in agg if 2001 <= k[0] <= 2011))})
    print(summ[-1], flush=True)
for fn, rows in (("rx_shift_quarterly.csv", qrows), ("rx_shift_summary.csv", summ)):
    with open(R/"data/work"/fn, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
