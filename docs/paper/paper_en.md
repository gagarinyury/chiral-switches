# Exclusivity Without Added Value: Chiral Switches in the United States and Europe

## Abstract

A chiral switch replaces a marketed racemic drug with one of its enantiomers. We assemble a corpus of 21 switches approved by the US Food and Drug Administration. For each we measure three things:
- the exclusivity the switch obtained, from archival Orange Book patent and exclusivity listings and actual generic entry observed in Medicaid prescription data;
- the added value recognised by independent health technology assessment (HTA) in France, Germany, the United Kingdom and Canada;
- who made the switch, and for what indication.

The corpus splits into two populations. Switches by the racemate's originator for the same indication were approved before, or within months of, the racemate's generic entry. They extended branded life of the molecule by 2.8–12.2 years (median ≈ 7.5) through enantiomer patents and patent settlements rather than regulatory exclusivity. At racemate generic entry, the enantiomer already held 74% of the molecule's Medicaid prescriptions for escitalopram and 41% for esomeprazole (84% for levofloxacin, launched seven years earlier). Medicaid paid an estimated $5.1 billion (gross; $4.1 billion net of minimum statutory rebates) above the cost of the generic racemate during these extra years; both figures are upper bounds. Across 18 French and German decisions on seven enantiomers in which the racemate was among the comparators, none found added benefit. Positive verdicts occurred only for new indications without a racemate comparator. Switches by third parties are a distinct phenomenon of later entry and repurposing. Germany's reference-pricing system placed the main enantiomers in the same reimbursement group as their racemates, capping the statutory insurers' payment where US Medicaid paid the brand premium.

**Keywords:** pharmaceutical patents; evergreening; product hopping; chiral switch; health technology assessment; reference pricing; Medicaid.

**JEL:** I11, I18, L65, O34.

---

## 1. Introduction

Pharmaceutical firms can extend the commercial life of a molecule after its core patents expire by introducing a modified version and moving prescriptions to it before generic competition arrives. The literature calls this "evergreening" or "product hopping" (Hemphill and Sampat 2012; Kapczynski, Park and Sampat 2012). One of the oldest such strategies is the *chiral switch*.

Many drugs are chiral and were first marketed as racemates, 50:50 mixtures of two mirror-image molecules (enantiomers). In a chiral switch the manufacturer develops one enantiomer alone, obtains new patents on it, and markets it as a new product. The pharmacological rationale is sometimes real: one enantiomer may carry most of the activity or of the toxicity. The strategic rationale was spelled out early (Agranat, Caner and Caldwell 2002; see Hancu and Modroiu 2022 for a recent review): launch the single enantiomer before the racemate's patents expire and shift prescriptions to it.

Whether chiral switches deliver therapeutic value has been examined case by case and, more recently, across corpora:
- Gellad et al. (2014) found that only 3 of 9 single enantiomers approved by FDA in 2001–2011 had been compared directly with their racemate before approval, with no evidence of superiority at comparable doses. Medicaid spent about $6.3 billion on them.
- Long et al. (2021) reviewed 185 randomised trials for 15 pairs. For 9 of 15 enantiomers no trial showed better efficacy or safety than the racemate.
- Egilman et al. (2019) estimated that Medicare and its beneficiaries could have saved $17.7 billion in 2011–2017 by substituting racemates for 12 enantiomers.
- The Therapeutics Initiative (2025) reached similar conclusions for three pairs in British Columbia.

These studies measure value through trial evidence or payer spending. They do not measure how much exclusivity the switches actually obtained, by what mechanism, or how independent HTA bodies in other jurisdictions judged them.

This paper fills that gap with an economic and regulatory description of the corpus. We make three contributions.
1. **Exclusivity in time and money.** We measure exclusivity as observed time: from the racemate's actual generic entry to the enantiomer's actual generic entry. We trace its source to patents, regulatory exclusivities and settlements in archival Orange Book data and in company filings.
2. **Value as assessed by HTA.** We replace trial counts with the verdicts of independent assessors in four jurisdictions, and code for each verdict whether the racemate was among the comparators.
3. **Two phenomena, not one.** We separate switches by the racemate's originator from those by third parties and licensees, and same-indication switches from new-indication ones. The pooled category hides two economically different phenomena.

The results are descriptive. The core set with complete data is small (six pairs), and we do not estimate causal effects. The contrast between the United States and Germany is nevertheless instructive. The molecules and the patents are the same, but the German reference-pricing system grouped enantiomers with their racemates, so the premium that US Medicaid paid was not available there. The case of esketamine is discussed as one member of the corpus, not as its focus.

---

## 2. Data and Methods

### 2.1 Corpus

*Data and code availability.* All scripts, derived tables and a manifest of raw sources (URLs, download dates, SHA-256 checksums) are available at https://github.com/gagarinyury/chiral-switches (code under MIT, text and tables under CC BY 4.0).

A *chiral switch* is the market introduction of a single enantiomer of a chiral drug that was previously marketed as a racemate. We identified candidate switches from the United States Adopted Name prefixes used for single enantiomers (*es-*, *lev-/levo-*, *dex-/dextro-*, *ar-*), following Gellad et al. (2014) and Long et al. (2021). We retained a pair only if the racemate had been marketed before the enantiomer. For every candidate we downloaded all New Drug Application (NDA) and Abbreviated New Drug Application (ANDA) records from openFDA (`drug/drugsfda`). Approval dates are the earliest original (`ORIG`) submission with status `AP` among single-ingredient applications of that substance.

The analytic corpus has 21 pairs:
- 18 core pairs in which both the racemate and the enantiomer were approved by FDA;
- 3 pairs whose racemate was marketed only outside the United States (eszopiclone/zopiclone, dexrazoxane/razoxane) or only in veterinary medicine (dexmedetomidine/medetomidine).

Historic switches that predate the modern regulatory framework (dextroamphetamine, levonorgestrel, dexchlorpheniramine) are excluded. So are single-isomer drugs whose racemate was never marketed (e.g. levetiracetam, ropivacaine, pregabalin).

### 2.2 Who switched, and for what indication

For each enantiomer we retrieved the FDA approval letter (Drugs@FDA, via the openFDA `application_docs` field). Scanned letters were processed with OCR. From each letter we recorded:
- the applicant;
- the approved indication.

The applicant is confirmed from the letter for 17 of 21 pairs. For the racemates, original sponsors are taken from the historical record; approval letters for NDAs from before the late 1990s are not online. We classify each switch along two dimensions:

1. **Relation to the racemate's originator:** the originator itself; a licensee of the originator; or a third party.
2. **Indication:** the same indication as the racemate, or a new one.

### 2.3 Exclusivity: patents and regulatory exclusivities

We reconstructed patent and exclusivity listings over time from two archival versions of FDA's *Orange Book*:
- the NBER digitisation of the 1985–2016 editions, obtained by FOIA request (patent and exclusivity tables);
- the Hemphill–Sampat archive of Orange Book patent listings, 1985–2012.

For each patent we keep the latest expiry date observed across editions, so that patent-term extensions and pediatric extensions are captured. For applications approved after 2016 (esketamine, levamlodipine, levoketoconazole) we used the current electronic Orange Book.

### 2.4 Actual generic entry

FDA approval of an ANDA does not mean generic launch: patent litigation and settlements can delay launch by years. We therefore measure **actual generic entry** from the Medicaid State Drug Utilization Data (SDUD; national rows, 1991–2026). Each National Drug Code (NDC) in SDUD is classified with FDA's NDC SPL Data Elements file (NSDE; openFDA `other/nsde`). The generic launch quarter is the first quarter in which a generic NDC of the substance appears. Four rules guard against artefacts we encountered:

1. **Same dosage form.** Generic entry is measured in the dosage form of the enantiomer's first NDA. Without this rule, for example, esomeprazole would appear to "go generic" in 2014 through an intravenous sodium salt and a strontium salt approved under section 505(b)(2).
2. **No generic before the first ANDA.** An NDC classified in NSDE as an ANDA product counts only from the quarter of the first ANDA approval in that form. NDCs are reused: a repackager's code for branded Prilosec in 1999 appears in NSDE as an ANDA product years later.
3. **Authorized generics.** An authorized generic counts only if it is marketed under one of the originator's own NDAs.
4. **NDCs absent from NSDE** (mostly before 2009). These count as generic only if their labeler first appears no earlier than the first ANDA approval, a temporal rule that excludes repackagers of the brand.

The search runs forward from the first ANDA approval until entry is observed. SDUD suppresses cells with fewer than 11 prescriptions, so entry may be detected up to one quarter late. Injectable drugs are poorly captured in outpatient Medicaid data and are not measured.

Validation against published dates:
- omeprazole 2002Q4 and citalopram 2004Q4 (Gellad et al. 2014);
- esomeprazole 2015Q1 (generic approval in January 2015 per Egilman et al. 2019).

### 2.5 Mechanism of delayed entry

Where generic entry of the enantiomer followed ANDA approval with a delay, we compared actual entry with the expiry of the enantiomer's Orange Book patents (Section 2.3). We also searched company filings with the U.S. Securities and Exchange Commission (EDGAR full-text search, 2001 onwards) for statements on patent settlements and litigation outcomes.

### 2.6 Prescription shift and Medicaid overspending

For the six pairs in which both generic entries are observed, we aggregated SDUD prescriptions, units and reimbursement by quarter for the racemate family (brand and generics) and the enantiomer family.

- **Shift.** The enantiomer's share of prescriptions within the molecule family, measured at the quarter of racemate generic entry and at its maximum within the *extra-years window*. The window runs from racemate generic entry to enantiomer generic entry.
- **Overspending.** Within that window: Medicaid reimbursement for the enantiomer minus the cost of the same number of units at the price of the generic racemate in the same quarter. All six pairs are dosed once daily, so a unit approximates a daily dose. Dosage strength is not observed in SDUD, so dose equivalence (e.g. escitalopram 10 mg ≈ citalopram 20 mg) is not modelled.
- **Counterfactual unit price.** The unit-weighted median, across NDC rows, of the Medicaid amount per unit for prescription generics of the racemate. Over-the-counter NDCs (NSDE product type) are excluded; cetirizine is the exception, because it became OTC in late 2007. Liquid forms (more than 200 units per prescription) and suppressed rows are excluded.

*Transparency note.* Our first specification used the ratio of summed reimbursement to summed units. For escitalopram it produced a negative overspend (−$837 million). The cause was 2006 SDUD rows with implausible unit counts: the implied unit price of generic citalopram was $27–91, against a typical $0.2–0.5. We therefore switched to the weighted median. With the median, per-prescription and per-unit estimates agree closely (escitalopram: $1.23 and $1.25 billion).

*Implausible rows.* Plotting the quarterly series revealed a second problem in the same source. In 2004–2007, some national SDUD rows report hundreds of thousands of prescriptions with fewer units than prescriptions (for one citalopram NDC in 2006Q3, 975,858 prescriptions and 193,759 units). The rows are not duplicates, and the fields are mutually inconsistent. We exclude every row with fewer than five units per prescription. Outside 2004–2007 this rule removes mainly injectable and topical forms (intravenous esomeprazole and levofloxacin, ofloxacin ear drops), which are not substitutes for the oral products studied, and a few small oral rows (at most 146 prescriptions each). Quarters in which more than 20% of the enantiomer's or the racemate's reported prescriptions fell in excluded rows are bridged by dotted segments in Figure 2, and we do not report peak shares that would rest on them. The exclusion changes total gross overspending by less than 1%.

*Rebates.* Amounts are gross of manufacturer rebates. Under the Medicaid Drug Rebate Program, brand manufacturers pay:
- a basic rebate: the greater of 15.1% (from 2010, 23.1%) of the average manufacturer price and the AMP–best-price difference;
- an inflation-indexed rebate;
- in many states, supplemental rebates.

Generic manufacturers pay a basic rebate of 11% (13% from 2010) (MACPAC 2018). Drug-level rebates are not public, and the omitted components are large. For 200 brand-name drugs in 2012, total Medicaid rebates equalled 47% of Medicaid expenditures, and 54% of the statutory rebates owed were inflation-based (OIG 2015). We therefore report three figures: gross overspending; a variant net of the *minimum* basic rebate on both sides; and an illustration that applies the 2012 average of 47% to the enantiomer and the minimum basic rebate to the generic racemate. The 2012 average is not specific to our drugs or years, so the third figure indicates scale, not a bound. True net overspending is below the first two figures.

*Assumption.* The counterfactual assumes that every enantiomer prescription could have been filled with the racemate. Section 3.5 shows that no health technology assessment (HTA) body found added benefit of the enantiomer when the racemate was among the comparators.

### 2.7 Health technology assessment

We collected the decisions of independent assessors in four jurisdictions:
- **France:** Commission de la Transparence, *amélioration du service médical rendu* (ASMR), from the national drug database BDPM;
- **Germany:** reference-price (*Festbetrag*) grouping decisions and early benefit assessments under §35a SGB V (G-BA);
- **United Kingdom:** NICE technology appraisals, Scottish Medicines Consortium (SMC), AWMSG;
- **Canada:** CADTH Common Drug Review and the PMPRB level of therapeutic improvement.

We coded two things for each decision:
1. **The comparator set:**
   - racemate named explicitly;
   - a therapeutic class or strategy that includes a marketed racemate;
   - other drugs;
   - placebo;
   - no alternative.
2. **The scale on which the decision is made:**
   - added therapeutic benefit (ASMR, §35a);
   - reference pricing (Festbetrag);
   - cost-effectiveness (NICE, SMC, AWMSG, CDR);
   - price regulation (PMPRB).

German, UK and Canadian records were first collected by AI-assisted search (Section 2.9) and then verified. All 33 records on which a conclusion rests were checked against the source document (`data/work/hta_verify.csv`), as was a random sample of 10 further records.

### 2.8 Market presence outside the United States

To ask whether switches are less often launched in HTA jurisdictions, we compared Canadian market presence of the 20 enantiomers with a control group. The control group is all new molecular entities approved by FDA in 2001–2013 (original NDAs with submission class *Type 1*, single ingredient; n = 255). Market presence means at least one Health Canada Drug Product Database (DPD) product with status *Marketed*, *Cancelled Post Market* or *Dormant*. The same procedure was applied to both groups.


### 2.9 Use of AI tools

The author used AI assistants based on large language models to write and run the data-collection and analysis scripts, to search public regulatory documents and extract information from them, and to draft the text. All data come from the public sources listed in the references. Every figure in the paper is reproduced by the scripts in the accompanying repository (https://github.com/gagarinyury/chiral-switches), and the records on which conclusions rest were checked against the primary documents (`data/work/hta_verify.csv`). The author reviewed all code, data and text and takes full responsibility for the content.

---

## 3. Results

### 3.1 Two populations of switches

The 21 switches split into two groups that differ in who switches and when (Table 1).

**Group 1: the originator, same indication (8 pairs).** Esomeprazole, escitalopram, levocetirizine, levofloxacin, armodafinil, dexlansoprazole, cisatracurium, levobetaxolol. Seven of the eight were approved *before* the first ANDA approval for the racemate, by 0.6–5.1 years. The eighth, levobetaxolol, followed about four months after.

**Group 2: third parties and licensees.** Levalbuterol, levobupivacaine, levoleucovorin and levamlodipine (third parties) and dexmethylphenidate (a licensee of the originator) were approved 10–24 years after their racemate's first ANDA approval. Arformoterol (Sepracor) is the exception: no generic of the racemate in the same nebulised form existed until 2021. Eszopiclone's racemate was never approved in the United States. All five switches to a *new* indication are in this group:
- esketamine (treatment-resistant depression; racemate an anaesthetic);
- levoketoconazole (Cushing's syndrome; racemate an antifungal);
- dexrazoxane (cardioprotection);
- levomilnacipran (major depression; racemate approved in the US for fibromyalgia);
- dexmedetomidine (human sedation; racemate veterinary).

The remaining pair, dexfenfluramine/fenfluramine (approved in 1996 and withdrawn in 1997), is absent from openFDA and is kept in Table 1 for completeness only; it is excluded from all timing, HTA and market-presence analyses, which therefore cover at most 20 enantiomers.

Regulatory exclusivity in the two groups differs accordingly. The archival Orange Book (1985–2016) contains exactly one grant of new-chemical-entity exclusivity to an enantiomer of a previously approved racemate under section 505(u) of the FD&C Act (code *NCE\**): levomilnacipran, expiring 25 July 2018. Section 505(u) requires a different therapeutic category, which the fibromyalgia/depression split supplied. The current Orange Book adds levoketoconazole (NCE\* to 30 December 2026, orphan exclusivity to 30 December 2028). Originator same-indication switches received at most three-year new-product exclusivity (*NP*). Their long protection came from patents, as described next.

### 3.2 Years of additional brand life

For six Group 1 pairs both generic entries are observed in Medicaid data (Table 2, Figure 1). The enantiomer was approved 0.8–6.8 years before the racemate went generic. The molecule then kept a branded, patent-protected version for **2.8 to 12.2 additional years** after the racemate's generic entry (median ≈ 7.5):

| Pair | Enantiomer approved relative to racemate generic entry (years) | Additional years of brand life |
|---|---|---|
| esomeprazole / omeprazole | −1.8 | 12.2 |
| dexlansoprazole / lansoprazole | −0.8 | 12.2 |
| levofloxacin / ofloxacin | −6.8 | 7.8 |
| escitalopram / citalopram | −2.2 | 7.2 |
| armodafinil / modafinil | −5.0 | 4.0 |
| levocetirizine / cetirizine | −0.8 | 2.8 |

![Timeline of the six pairs: FDA approval of the enantiomer, generic entry of the racemate, and the additional years of branded life until generic entry of the enantiomer. Sources: openFDA Drugs@FDA; CMS State Drug Utilization Data and FDA NSDE (Section 2.4).](fig1_timeline.pdf){width=100%}

The racemates' generics entered within one quarter of the first ANDA approval (−1 to +1 quarter; the −1 for modafinil is an authorized generic launched one quarter before the first ANDA approval). For three enantiomers, generic entry lagged ANDA approval by 16–19 quarters: escitalopram, armodafinil and dexlansoprazole.

### 3.3 Mechanism of delay: patents and settlements

Two mechanisms account for the enantiomers' additional protection (Table 3).

- **Compound patent upheld or run to expiry.**
  - **Escitalopram.** Generic entry (2012Q1) coincides with the expiry of reissue patent RE34,712 plus pediatric exclusivity (14 March 2012). In September 2007 the Federal Circuit had upheld this composition-of-matter patent and an injunction against a generic challenger (Forest Laboratories, Form 10-K, 2008 and 2009).
  - **Levofloxacin.** Generic entry (2011Q2) coincides with the expiry of compound patent 5,053,407 (20 June 2011, with pediatric extension).
- **Settlement before patent expiry.**
  - **Esomeprazole.** A 2008 AstraZeneca–Ranbaxy settlement licensed generic entry from 27 May 2014, although substance patents were listed to 2016–2018. Actual entry was 2015Q1.
  - **Armodafinil.** A settlement allowed Mylan to sell generic armodafinil from June 2016 (Teva, Form 6-K, 2012); Medicaid data show entry in 2016Q2.
  - **Dexlansoprazole.** It appears among Endo/Par's first-to-file settlements with "confidential terms" (Endo, Form 8-K, 2019 and 2020).

### 3.4 Prescription shift and Medicaid spending

The enantiomer captured a large share of prescriptions before the racemate became cheap (Table 4, Figure 2). At the quarter of racemate generic entry it accounted for:
- **74%** of Medicaid prescriptions in the escitalopram/citalopram family;
- 41% for esomeprazole/omeprazole;
- 84% for levofloxacin/ofloxacin; levofloxacin had been on the market for almost seven years by then.

In these three pairs the share stayed above 40% for at least four years after generic entry (Figure 2).

![Enantiomer share of Medicaid prescriptions within the molecule family, by quarter, relative to the quarter of racemate generic entry. Shaded: the extra-years window. Dotted grey segments bridge quarters affected by corrupted SDUD rows (Section 2.6); they are drawn for readability and are not data. Source: CMS State Drug Utilization Data, national rows.](fig2_shift.pdf){width=100%}

For dexlansoprazole the share at racemate generic entry was only 3%, three quarters after its approval (January 2009; generic lansoprazole entered in 2009Q4). Its share rose to 32% *after* generic lansoprazole was available (2013Q1), so the shift in this case followed rather than preceded generic entry.

Within the extra-years windows, Medicaid's gross payment above the cost of the generic racemate was approximately:
- $3.37 billion for esomeprazole;
- $1.25 billion for escitalopram;
- $0.47 billion for dexlansoprazole.

The total across five pairs is **$5.11 billion**, excluding levofloxacin, whose racemate is dosed twice daily so that units are not equivalent. Net of the minimum basic rebates only, it is **$4.05 billion**. Both are upper bounds (Section 2.6). With the 2012 average rebate of 47% applied to the enantiomers, the figure would be about $2.4 billion. Two molecules launched in 2001–2002, esomeprazole and escitalopram, account for about 90% of the gross total.

Armodafinil is a counter-example. In the first quarters after generic entry, generic modafinil cost more per unit than branded armodafinil, and the estimated overspend is close to zero. Egilman et al. (2019) found the same for Medicare. Levocetirizine shows almost no shift in Medicaid, because its racemate moved over the counter in late 2007.

The magnitudes agree with Gellad et al. (2014) to within an order of magnitude. Our Medicaid spending on esomeprazole and escitalopram in 2001–2011 is 9–13% below their figures if their "amount spent by state Medicaid programs" is the Medicaid share, and 18–33% above if it is the total reimbursed amount. Their paper does not state which.

### 3.5 What independent assessors concluded

Across France and Germany, on the added-benefit and reference-pricing scales, **18 decisions on seven enantiomers included the racemate in the comparator set, and none found added benefit** (Table 5). Several are repeated decisions on the same molecule (six on esomeprazole, four on escitalopram), so the count measures the consistency of assessors over time rather than independent observations:
- France: 9 of 9 decisions concluded ASMR V (no improvement), for esomeprazole, escitalopram, levocetirizine, levofloxacin, levoleucovorin and injectable esketamine. For injectable esketamine, ketamine was named as part of the therapeutic strategy.
- Germany: 9 decisions. A 2003 guidance note of the Federal Joint Committee found no adequate evidence of clinically relevant differences between proton-pump inhibitors, and 8 reference-price (Festbetrag) decisions placed the enantiomer in the same group as its racemate, for:
  - esomeprazole (15 June 2004);
  - escitalopram (by 17 February 2011);
  - levofloxacin (by 15 October 2009);
  - dexlansoprazole (19 March 2015).

The G-BA's 2015 decision text describes dexlansoprazole as "the R-enantiomer of lansoprazole".

All four positive verdicts were reached with comparators that excluded the racemate:
- dexrazoxane for anthracycline extravasation (ASMR III, "no therapeutic alternative");
- intravenous esomeprazole for prevention of ulcer rebleeding (ASMR IV, "the only proton-pump inhibitor registered in this indication");
- intranasal esketamine in Germany in 2021 (minor added benefit, psychiatric emergency) and in 2023 (considerable added benefit, treatment-resistant depression). The 2023 comparator was augmentation with lithium or quetiapine, or a combination of two antidepressants.

On the cost-effectiveness scale:
- The SMC initially did not recommend escitalopram in 2002, finding "no clear benefits ... over the parent product – citalopram". It accepted a resubmission in 2003 as cost-effective with the same clinical finding.
- CADTH recommended that escitalopram not be listed (2007) and that esketamine not be reimbursed (2020).
- NICE did not recommend esketamine (TA854, 2022).

### 3.6 Presence in an HTA jurisdiction (hypothesis)

Of the 20 enantiomers, 50% had ever been marketed in Canada, against 84% of FDA new molecular entities approved in 2001–2013 (one-sided Fisher exact test, p = 0.0007). The gap is concentrated among third-party switches: 33% marketed (p = 0.001), against 64% for originator or licensee switches (p ≈ 0.09). The third parties are small US-focused firms, so firm characteristics may explain the gap as well as a strategy of avoiding assessors that compare with the racemate. We therefore treat this as a hypothesis, not a finding.

---

## 4. Discussion

### 4.1 What a chiral switch buys

The originator same-indication switches follow a consistent pattern:
- **Timing.** The enantiomer is approved before the racemate goes generic (Section 3.1) and has already taken a large share of prescriptions when generics arrive (Section 3.4).
- **Source of protection.** FDA's policy of not treating an enantiomer of an approved racemate as a new chemical entity (FDA 1992) held throughout the period, so regulatory exclusivity contributed at most three years of new-product exclusivity. The additional brand life came from enantiomer patents. Some were upheld in court (escitalopram); others were exchanged for agreed entry dates in settlements (esomeprazole, armodafinil, dexlansoprazole).
- **Size.** The median of roughly seven and a half additional years was obtained for products that no HTA body found better than their generic precursor.

The pattern is consistent with product hopping: value to the firm comes from moving demand before generic entry, not from a therapeutic advance. Two pairs qualify this:
- **Levocetirizine** obtained almost no Medicaid shift, because its racemate moved over the counter at the same time.
- **Armodafinil** carried no premium over the newly generic, and initially more expensive, modafinil. A long exclusivity does not by itself imply a large transfer from payers.

### 4.2 Value: what assessors say and why

The HTA results resolve an apparent tension in the clinical literature. Some trials report numerical advantages of an enantiomer, typically at non-equivalent doses (Long et al. 2021). Assessors asking whether the enantiomer improves on available care reached the same answer whenever the racemate or its therapeutic class was among the options: no added benefit (ASMR V; Festbetrag grouping with the racemate). Positive verdicts appeared only where the enantiomer entered an indication in which the racemate was not an option:
- dexrazoxane for extravasation;
- intravenous esomeprazole for ulcer rebleeding;
- intranasal esketamine for treatment-resistant depression in Germany.

The same distinction appears in US regulation. Section 505(u), the only route to new-chemical-entity exclusivity for an enantiomer, requires a different therapeutic category. It was used once in 1985–2016 (levomilnacipran) and once more since (levoketoconazole). Regulators and assessors thus converge on a single criterion: a new indication can justify new exclusivity, a purer molecule for the same indication cannot.

### 4.3 The same patents, different payers

The patents in Section 3.3 are US patents. The same molecules were marketed in France and Germany in the same years (Section 3.5); we did not reconstruct their European patent protection. What we can compare is the payer's response. Germany grouped esomeprazole with omeprazole from 2004, escitalopram with citalopram, levofloxacin with ofloxacin, and dexlansoprazole with lansoprazole. Statutory insurers therefore reimbursed the enantiomer at the group reference price, and any price above it fell on the manufacturer or the patient. The European regulator takes the same starting position as FDA: an enantiomer of an authorised racemate is presumed not to be a new active substance unless clinically relevant differences in safety or efficacy are shown (EMA 2012). France rated each switch ASMR V. Under Article R163-5 I 2° of the French Social Security Code, a medicine that brings "neither an improvement in medical benefit ... nor savings in the cost of drug treatment" cannot be listed for reimbursement, so an ASMR V product is listed only at a price that saves money relative to its comparators. US Medicaid had no comparable instrument and paid the branded price for every prescription shifted.

We do not observe German or French spending, so the comparison is institutional rather than quantified. It suggests, however, that the economic consequences of a weak secondary patent depend less on the patent than on whether payers act on an assessment of added value.

### 4.4 Third-party switches

Third-party switches are a different phenomenon and should not be pooled with lifecycle extensions:
- Firms such as Sepracor, Spectrum, CSPC and Strongbridge entered years after the racemate was generic, competing against it rather than replacing their own product.
- Some found new indications with recognised value: esketamine in Germany, dexrazoxane in France.
- They were also less often present in Canada (Section 3.6). This may reflect firm size rather than an avoidance of HTA, and we treat it as a hypothesis.

Unsuccessful switch attempts never reach our corpus, which conditions on approval. Two recent examples are esmethadone, the S-enantiomer of racemic methadone, whose development for major depression was terminated effective 7 July 2025 after a phase 3 futility analysis (Relmada Therapeutics, Form 10-K, March 2025 and March 2026), and arketamine, the R-enantiomer of ketamine, whose phase 2a trial (NCT05414422) did not meet its primary endpoint according to the sponsor's January 2023 announcement (as reported in the trade press). A study of attempts would be needed to estimate the expected return to a switch.

### 4.5 A closed window, an open mechanism

The same-indication switches by originators in our corpus were approved between 1995 (cisatracurium) and 2009 (dexlansoprazole); none followed. A plausible explanation, which we do not test, is supply: the originator switches targeted racemic blockbusters launched in the 1980s and 1990s, and few comparable racemates have approached generic entry since. Whatever the cause, every switch in our corpus approved after 2009 was a third-party entry or a new indication, so the originator chiral switch for the same indication appears to be largely a historical episode.

The mechanism, however, does not depend on chirality. It has three parts: a secondary patent on a modified version of an established molecule, settlements that convert a contested patent into an agreed entry date, and a payer that does not tie reimbursement to an assessment of added value. The same three parts apply to other secondary modifications, such as salts, polymorphs, prodrugs and new formulations (Kapczynski et al. 2012), and to reformulation-based product hopping, which US courts have examined under antitrust law (New York v. Actavis, 2d Cir. 2015). Chiral switches are a well-documented test case for these strategies: the modification is chemically minimal, the comparator is unambiguous, and the assessors' verdicts are public.

### 4.6 Policy implications

Three implications follow, each within the limits of a descriptive study.
1. **Formulary use of HTA verdicts.** Payers without reference pricing could act on existing assessments: therapeutic-class reference pricing, exclusion lists (Egilman et al. 2019) or step therapy through the generic racemate. The French and German verdicts are public and consistent.
2. **Settlement review.** Of the five delays whose mechanism we could trace, three involved patent settlements (esomeprazole, armodafinil, dexlansoprazole); in two of them entry followed the agreed date. Settlements involving secondary enantiomer patents are a natural object of antitrust review.
3. **Coherence of exclusivity.** The 505(u) criterion already ties new exclusivity to new indications. Extending the same logic to patent-settlement review and to Medicaid preferred-drug decisions would align US policy with the assessors' consistent view.

### 4.7 Limitations

- **Sample size.** The core set with complete data is six pairs. All results are descriptive and the confidence that can be placed in aggregate figures is limited.
- **Medicaid only.** Prescription shifts and spending are observed in Medicaid, not in commercial insurance or Medicare. Suppressed cells (< 11 prescriptions) are treated as zero; injectable drugs are not measured.
- **Rebates.** Spending figures are gross of inflation-indexed and state supplemental rebates and are upper bounds. Drug-level net figures are unknown; the 2012 program-wide average (47% of expenditures; OIG 2015) suggests that net overspending could be roughly half the gross figure.
- **Data errors.** National SDUD rows for 2004–2007 contain internally inconsistent records. We exclude them (Section 2.6), which leaves some quarters unobserved.
- **Dose equivalence.** Unit-based counterfactuals assume one unit per day for both members of a pair. Strength-specific prices are not observed.
- **Settlements.** Agreed entry dates are documented for two pairs (esomeprazole, armodafinil). For dexlansoprazole a settlement exists but its terms are confidential. The mechanism for levocetirizine and eszopiclone is unresolved.
- **HTA data collection.** German, UK and Canadian decisions were collected with assistance. All decision records on which conclusions rest (33 of 33) and a random sample of 10 others were verified against source documents.
- **Originators.** Original sponsors of older racemates are partly taken from the historical record rather than primary approval documents.
- **Clinical efficacy.** We do not assess comparative efficacy ourselves; we rely on the verdicts of HTA bodies.

### 4.8 Conclusion

For the same indication, chiral switches by originators bought about seven and a half additional years of branded life through patents and settlements, without any independent assessor finding added value relative to the racemate. Whether this translated into payer cost depended on the payer. A US public insurer paid billions; German statutory insurers capped payment at the racemate's reference price. Where independent assessors did find value, it came from new indications, the same criterion that US law already uses for enantiomer exclusivity.

---

## References

*Literature*
- Agranat I, Caner H, Caldwell J. Putting chirality to work: the strategy of chiral switches. *Nat Rev Drug Discov* 2002;1(10):753–768. doi:10.1038/nrd915
- Egilman AC, Zhang AD, Wallach JD, Ross JS. Medicare Part D spending on single-enantiomer drugs versus their racemic precursors. *Ann Intern Med* 2019;171(7):521–523. doi:10.7326/M19-1085
- Gellad WF, Choi P, Mizah M, Good CB, Kesselheim AS. Assessing the chiral switch: approval and use of single-enantiomer drugs, 2001 to 2011. *Am J Manag Care* 2014;20(3):e90–e97.
- Hancu G, Modroiu A. Chiral switch: between therapeutical benefit and marketing strategy. *Pharmaceuticals* 2022;15(2):240. doi:10.3390/ph15020240
- Hemphill CS, Sampat BN. Evergreening, patent challenges, and effective market life in pharmaceuticals. *J Health Econ* 2012;31(2):327–339. doi:10.1016/j.jhealeco.2012.01.004
- Kapczynski A, Park C, Sampat B. Polymorphs and prodrugs and salts (oh my!): an empirical analysis of "secondary" pharmaceutical patents. *PLoS One* 2012;7(12):e49470. doi:10.1371/journal.pone.0049470
- Long AS, Zhang AD, Meyer CE, Egilman AC, Ross JS, Wallach JD. Evaluation of trials comparing single-enantiomer drugs to their racemic precursors: a systematic review. *JAMA Netw Open* 2021;4(5):e215731. doi:10.1001/jamanetworkopen.2021.5731
- Therapeutics Initiative, University of British Columbia. Comparative analysis of the efficacy and safety of various single enantiomer and racemic mixture pairs. Drug Assessment Working Group, November 2025.

*Regulation and policy*
- European Medicines Agency. Reflection paper on considerations given to designation of a single stereo isomeric form (enantiomer), a complex, a derivative, or a different salt or ester as new active substance in relation to the relevant reference active substance. 2012.
- Code de la sécurité sociale (France), art. R163-5 (version in force since 1 July 2021).
- Relmada Therapeutics, Inc. Form 10-K, filed 27 March 2025 and 19 March 2026 (SEC EDGAR).
- Office of Inspector General, US Department of Health and Human Services. Medicaid rebates for brand-name drugs exceeded Part D rebates by a substantial margin. OEI-03-13-00650, April 2015.
- New York ex rel. Schneiderman v. Actavis PLC, 787 F.3d 638 (2d Cir. 2015).
- Federal Food, Drug, and Cosmetic Act §505(u) (Food and Drug Administration Amendments Act of 2007).
- U.S. Food and Drug Administration. FDA's Policy Statement for the Development of New Stereoisomeric Drugs. 1 May 1992; 57 Fed Reg 22249 (27 May 1992).
- Medicaid and CHIP Payment and Access Commission (MACPAC). Medicaid Payment for Outpatient Prescription Drugs. Issue brief, 2018; Improving Operations of the Medicaid Drug Rebate Program, 2018.

*Data*
- U.S. FDA, openFDA `drug/drugsfda`, `other/nsde` (accessed 5 December 2026); Drugs@FDA approval letters.
- National Bureau of Economic Research. Orange Book patent and exclusivity data, 1985–2016 (FOIA). https://data.nber.org/fda/orange-book/historical/1986-2016/
- Hemphill CS, Sampat BN. Archival Orange Book patent data, 1985–2012 (OBPATENTS8512). NBER, 2013.
- Centers for Medicare & Medicaid Services. State Drug Utilization Data, 1991–2026 (data.medicaid.gov).
- U.S. SEC EDGAR full-text search: Forest Laboratories Form 10-K (2008, 2009); AstraZeneca (2009); Teva Form 6-K (May 2012); Endo Form 8-K (January 2019, January 2020); Sepracor Form 10-Q (2009); Perrigo Form 10-Q (2011).
- ANSM, Base de données publique des médicaments (CIS_HAS_ASMR); Haute Autorité de Santé, Commission de la Transparence opinions.
- Gemeinsamer Bundesausschuss: Festbetragsgruppen decisions (2003–2016), §35a decisions on esketamine (2021, 2023).
- NICE TA854, TA899; Scottish Medicines Consortium advice 17/02 and others; AWMSG.
- CDA-AMC (CADTH) Reimbursement Review reports SR0064-000, SR0621-000; PMPRB Annual Report 2016; Health Canada Drug Product Database.

