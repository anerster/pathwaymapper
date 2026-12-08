# PathwayMapper Version 2 — Automated Reactome Hierarchy Mapping Report

- **Generated**: 2026-12-08 13:25
- **Input CSV**: `/home/aner/GoogleDrive/Obsidianer2/AI engineer course/pathwaymapper/reports/wikipathways_10_sample.csv`
- **Engine Version**: `v2.2`
- **Architecture**: Transparent Native Multi-Label Dual-Branch Late Fusion (Branch 1: HGNC + Same-Space STRING PPI>=850 + `gene_group` + Human GO OvR `LinearSVC` + Prototype Centroid | Branch 2: 0.70 `SapBERT` PK-LoRA + 0.30 Word/Char-WB TF-IDF OvR `LinearSVC` | Monotonic 2D Platt Calibration | STRING PPI>=700 Sub-Module Decomposition | Zero black-box LLMs)
- **Assignment Mode**: `NATIVE MULTI-LABEL (max=3, tau=0.40, Branch-Split Rescue ON)`
- **Fitness Gate Mode**: `STANDARD (95% cal. random TPR)` calibrated on Tier-1 Reactome-Pool random gene lists (`models/fitness_thresholds.json`)

---

## 1. Executive Summary

| Metric | Count | Share |
|---|---:|---:|
| **Total Input Pathways** | 10 | 100.0% |
| **Fitted — Confident (`FIT_CONFIDENT`)** | 2 | 20.0% |
| **Fitted — Uncertain / Review (`FIT_UNKNOWN`)** | 6 | 60.0% |
| **Multi-Label Fitted (`>= 2` Compartments)** | 0 | 0.0% |
| **Discarded — Out-of-Hierarchy (`UNFITTABLE`)** | 2 | 20.0% |
| **Decomposed `UNFITTABLE` -> Coherent Sub-Modules** | 2 (10 sub-modules) | 20.0% |
| Missing / Unannotated `pathway_name` (Gene-Only Fallback) | 0 | 0.0% |
| Redundancy Alerts (`REDUNDANT_HIGH` / `OVERLAP_MODERATE`) | 0 / 1 | 10.0% |

### Summary Table — All Input Pathways

| # | Input Pathway Name | Genes (HGNC) | Fitness Status | Fitness Score | Branch Agreement | Redundancy | Assigned Adaptive M=10 Compartment(s) | Top-1 P_fit | Weights (G / N) |
|---:|---|---:|---|---:|---|---|---|---:|---|
| 1 | Lung pathology of COVID 19 | 20/20 | **FIT_UNKNOWN** | 0.993 | BRANCH_CONFLICT | UNIQUE (J=0.16) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections [Name-Driven] | 11.1% | 0.21 / 0.79 |
| 2 | Cardiac progenitor differentiation | 53/53 | **FIT_CONFIDENT** | 0.986 | SAME_DOMAIN_AGREE | UNIQUE (J=0.11) | Developmental Biology [Name-Driven] | 81.7% | 0.22 / 0.78 |
| 3 | Vitamin B12 metabolism | 54/54 | **UNFITTABLE** | 0.028 | BRANCH_CONFLICT | UNIQUE (J=0.07) | DISCARDED (top tentative: Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors) | 83.5% | 0.23 / 0.77 |
| 4 | Kleefstra syndrome | 29/29 | **FIT_UNKNOWN** | 0.999 | BRANCH_CONFLICT | UNIQUE (J=0.29) | Disease > Disorders of transmembrane transporters > SLC transporter disorders [Name-Driven] | 7.5% | 0.22 / 0.78 |
| 5 | 4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression | 25/25 | **FIT_UNKNOWN** | 0.848 | BRANCH_CONFLICT | **OVERLAP_MODERATE** (J=0.23) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway [Name-Driven] | 6.5% | 0.21 / 0.79 |
| 6 | Hypothesized pathways in pathogenesis of cardiovascular disease | 25/25 | **FIT_UNKNOWN** | 0.869 | SAME_DOMAIN_AGREE | UNIQUE (J=0.15) | Disease > Diseases of signal transduction by growth factor receptors and second messengers [Gene-Driven] | 6.9% | 0.22 / 0.78 |
| 7 | Photodynamic therapy induced AP 1 survival signaling | 51/51 | **FIT_UNKNOWN** | 0.544 | BRANCH_CONFLICT | UNIQUE (J=0.11) | Signal Transduction [Fused] | 3.2% | 0.21 / 0.79 |
| 8 | S1P receptor signal transduction | 25/25 | **FIT_CONFIDENT** | 0.990 | SAME_DOMAIN_AGREE | UNIQUE (J=0.12) | Signal Transduction > Signaling by Receptor Tyrosine Kinases [Name-Driven] | 12.0% | 0.22 / 0.78 |
| 9 | Cardiomyocyte signaling converging on titin | 33/33 | **FIT_UNKNOWN** | 0.357 | EXACT_AGREE | UNIQUE (J=0.11) | Muscle contraction [Gene+Name] | 8.8% | 0.21 / 0.79 |
| 10 | Corticotropin releasing hormone signaling | 93/93 | **UNFITTABLE** | 0.145 | BRANCH_CONFLICT | UNIQUE (J=0.09) | DISCARDED (top tentative: Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins) | 4.7% | 0.21 / 0.79 |

### Mapped Level-1 Reactome Domain Distribution (All Assigned Compartments)

| Reactome Level-1 Domain | Assigned Compartment Hits |
|---|---:|
| Disease | 3 |
| Signal Transduction | 2 |
| Developmental Biology | 1 |
| Gene expression (Transcription) | 1 |
| Muscle contraction | 1 |

### Metric & Parameter Guide

| Parameter | Meaning | Typical Range | Higher Value Means | Lower Value Means |
|---|---|---|---|---|
| **`Fitness`** | Calibrated biological validity score from the 8-signal Fitness Gate (raw margins, centroid cosine, max Jaccard, GO-BP coherence, gene count, domain agreement). | `0.000 – 1.000` | Coherent Reactome-like pathway (>= CONFIDENT cutoff + domain agree -> FIT_CONFIDENT). | Diffuse, multi-system, or random gene list (< UNFITTABLE cutoff -> discarded). |
| **`W (G/N)`** | Dynamic late-fusion weights (w_gene / w_name) for Branch 1 (genes) vs. Branch 2 (hybrid SapBERT + lexical pathway name); always sums to 1.00. | `0.00 – 1.00 each` | Higher G (1.00/0.00 if unnamed) = genes lead; higher N = pathway-name semantics & lexical patterns lead. | Lower branch weight = less decisive margin gap or branch bypassed. |
| **`Path z`** | Row-standardized hierarchical path margin (z_path) across all 123 Adaptive M=10 compartments (combining L1–L3 ancestor + leaf margins; Branch 1 includes prototype centroid cosine). | `~ -2.0 to +8.0+` | Compartment + ancestors stand many standard deviations above the other 122 compartments. | Near 0 = average compartment; negative = worse fit than typical Reactome compartments. |
| **`P_fit`** | Independent calibrated membership probability from the monotonic 2D Platt sigmoid (z_path + un-standardized raw_leaf); does not sum to 100% across compartments. | `0.0% – 100.0%` | Strong compartment membership (>= active multi-label cutoff assigns compartment; high per-branch confidence triggers Split Rescue). | Weak relative or absolute fit; unlikely to belong to this compartment even if ranked #1. |
| **`Top1 P`** | Fused P_fit probability of the #1 highest-ranked combined Adaptive M=10 compartment in the Executive Summary table. | `0.0% – 100.0%` | High confidence in the top fused placement (typically when both branches agree). | Lower fused confidence, often due to branch disagreement (e.g., BRANCH_CONFLICT or Split Rescue). |
| **`M=10 Fit (z / P)`** | Path z and P_fit of the Adaptive M=10 compartment that a listed Top-10 reference Reactome pathway belongs to. | `z / 0–100%` | Both the reference pathway and its parent M=10 compartment strongly fit the input. | Local gene/name overlap with that pathway, but its broader M=10 compartment fits weakly. |
| **`Bio-Cos`** | Cosine similarity vs. a Reactome pathway in Branch 1's unit-normalized bio-enriched TF-IDF space (HGNC genes + same-space STRING PPI>=850 diffusion + HGNC families + Human GO). | `0.000 – 1.000` | Strong shared biology across genes, physical interactors, paralog families, and/or GO biological processes. | Little shared gene, physical-PPI, protein-family, or GO functional signature with that reference pathway. |

---

## 2. Detailed Per-Pathway Profiles (Top-10 Per Branch + Adaptive M=10 Compartment Fitting)

### Pathway 1: Lung pathology of COVID 19

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.993` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections`** (`L4`, **`Name-Driven`**) — P_comb=`11.1%`, z=`+3.32`, P_gene=`1.3%`, P_name=`15.4%`
- **Gene Normalization**: `20` Approved HGNC genes matched out of `20` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.05`, `raw_l1_margin = +0.17`, `max_centroid_cos = 0.390`, `go_modal_share = 0.60`, `go_pairwise_jaccard = 0.0870`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-918233` TRAF3-dependent IRF activation pathway (Jaccard = `0.156`, Overlap Coef = `0.294`, Shared = `5` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TBK1, IRF3, FAM:Caspase recruitment domain containing, RIGI, MAVS, IL1B`

#### 1.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-6783783` | Interleukin-10 signaling | 0.399 | 0.117 (7) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +3.14 / 4.1% |
| 2 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.362 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.80 / 1.3% |
| 3 | `R-HSA-918233` | TRAF3-dependent IRF activation pathway | 0.354 | 0.156 (5) | Immune System > Innate Immune System | L2 | +5.84 / 32.5% |
| 4 | `R-HSA-448706` | Interleukin-1 processing | 0.342 | 0.115 (3) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +3.14 / 4.1% |
| 5 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.336 | 0.098 (4) | Developmental Biology > Developmental Cell Lineages | L2 | +1.22 / 0.7% |
| 6 | `R-HSA-3249367` | STAT6-mediated induction of chemokines | 0.322 | 0.095 (2) | Immune System > Innate Immune System | L2 | +5.84 / 32.5% |
| 7 | `R-HSA-9824856` | Defective regulation of TLR7 by endogenous ligand | 0.311 | 0.050 (1) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +3.25 / 4.5% |
| 8 | `R-HSA-933541` | TRAF6 mediated IRF7 activation | 0.294 | 0.114 (5) | Immune System > Innate Immune System | L2 | +5.84 / 32.5% |
| 9 | `R-HSA-933542` | TRAF6 mediated NF-kB activation | 0.293 | 0.098 (4) | Immune System > Innate Immune System | L2 | +5.84 / 32.5% |
| 10 | `R-HSA-5602410` | TLR3 deficiency - HSE | 0.292 | 0.050 (1) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +3.25 / 4.5% |

#### 1.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Immune System > Innate Immune System | L2 | +5.84 | 32.5% | — | `R-HSA-918233` TRAF3-dependent IRF activation pathway (0.354) |
| 2 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +3.25 | 4.5% | — | `R-HSA-9824856` Defective regulation of TLR7 by endogenous ligand (0.311) |
| 3 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +3.14 | 4.1% | — | `R-HSA-6783783` Interleukin-10 signaling (0.399) |
| 4 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +2.69 | 2.8% | — | `R-HSA-1679131` Trafficking and processing of endosomal TLR (0.255) |
| 5 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +2.09 | 1.6% | — | `R-HSA-975110` TRAF6 mediated IRF7 activation in TLR7/8 or 9 signaling (0.221) |
| 6 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 7/8 (TLR7/8) Cascade | L4 | +2.09 | 1.6% | — | `R-HSA-975110` TRAF6 mediated IRF7 activation in TLR7/8 or 9 signaling (0.221) |
| 7 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 3 (TLR3) Cascade | L4 | +2.05 | 1.6% | — | `R-HSA-9828211` Regulation of TBK1, IKKε-mediated activation of IRF3, IRF7 upon TLR3 ligation (0.264) |
| 8 | Disease > Infectious disease > Viral Infection Pathways | L3 | +1.81 | 1.3% | — | `R-HSA-9920588` Dengue virus activates/modulates innate and adaptive immune responses (0.224) |
| 9 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.80 | 1.3% | **YES** | `R-HSA-9692916` SARS-CoV-1 activates/modulates innate immune responses (0.362) |
| 10 | Signal Transduction | L1 | +1.57 | 1.0% | — | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.227) |

#### 1.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9754560` | SARS-CoV-2 modulates autophagy | 0.526 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |
| 2 | `R-HSA-9833109` | Evasion by RSV of host interferon responses | 0.513 | 0.080 (4) | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.42 / 14.1% |
| 3 | `R-HSA-9705671` | SARS-CoV-2 activates/modulates innate and adaptive immune responses | 0.496 | 0.055 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |
| 4 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.488 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |
| 5 | `R-HSA-9735871` | SARS-CoV-1 targets host intracellular signalling and regulatory pathways | 0.486 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |
| 6 | `R-HSA-9692913` | SARS-CoV-1-mediated effects on programmed cell death | 0.483 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |
| 7 | `R-HSA-9755779` | SARS-CoV-2 targets host intracellular signalling and regulatory pathways | 0.481 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |
| 8 | `R-HSA-168277` | Influenza Virus Induced Apoptosis | 0.476 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.84 / 1.7% |
| 9 | `R-HSA-9754678` | SARS-CoV-2 modulates host translation machinery | 0.473 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |
| 10 | `R-HSA-9679191` | Potential therapeutics for SARS | 0.469 | 0.017 (2) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 / 15.4% |

#### 1.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.73 | 15.4% | **YES** | `R-HSA-9754560` SARS-CoV-2 modulates autophagy (0.526) |
| 2 | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.42 | 14.1% | — | `R-HSA-9833109` Evasion by RSV of host interferon responses (0.513) |
| 3 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.84 | 1.7% | — | `R-HSA-168277` Influenza Virus Induced Apoptosis (0.476) |
| 4 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +2.51 | 1.6% | — | `R-HSA-9636667` Manipulation of host energy metabolism (0.351) |
| 5 | Disease > Infectious disease > Bacterial Infection Pathways > Uptake and actions of bacterial toxins | L4 | +2.43 | 1.6% | — | `R-HSA-8942233` Intestinal infectious diseases (0.344) |
| 6 | Disease > Diseases of metabolism | L2 | +1.85 | 1.1% | — | `R-HSA-9735763` Defective PNP disrupts phosphorolysis of (deoxy)guanosine and (deoxy)inosine (0.342) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.87 | 1.1% | — | `R-HSA-5658034` HHAT G278V doesn't palmitoylate Hh-Np (0.349) |
| 8 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.53 | 0.6% | — | `R-HSA-5619039` Defective SLC12A6 causes agenesis of the corpus callosum, with peripheral neuropathy (ACCPN) (0.363) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by ERBB2 in Cancer | L3 | +1.46 | 0.6% | — | `R-HSA-9665250` Resistance of ERBB2 KD mutants to AEE788 (0.338) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.24 | 0.4% | — | `R-HSA-5467348` Truncations of AMER1 destabilize the destruction complex (0.353) |

#### 1.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.462 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |
| 2 | `R-HSA-9833109` | Evasion by RSV of host interferon responses | 0.450 | 0.080 (4) | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.08 / 9.3% |
| 3 | `R-HSA-9705671` | SARS-CoV-2 activates/modulates innate and adaptive immune responses | 0.447 | 0.055 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |
| 4 | `R-HSA-9754560` | SARS-CoV-2 modulates autophagy | 0.418 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |
| 5 | `R-HSA-9679191` | Potential therapeutics for SARS | 0.399 | 0.017 (2) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |
| 6 | `R-HSA-9735871` | SARS-CoV-1 targets host intracellular signalling and regulatory pathways | 0.394 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |
| 7 | `R-HSA-9692913` | SARS-CoV-1-mediated effects on programmed cell death | 0.393 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |
| 8 | `R-HSA-9755779` | SARS-CoV-2 targets host intracellular signalling and regulatory pathways | 0.389 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |
| 9 | `R-HSA-168277` | Influenza Virus Induced Apoptosis | 0.384 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.45 / 1.9% |
| 10 | `R-HSA-9754678` | SARS-CoV-2 modulates host translation machinery | 0.377 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 / 11.1% |

#### 1.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.32 | 11.1% | **YES** | `R-HSA-9692916` SARS-CoV-1 activates/modulates innate immune responses (0.462) |
| 2 | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.08 | 9.3% | — | `R-HSA-9833109` Evasion by RSV of host interferon responses (0.450) |
| 3 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.45 | 1.9% | — | `R-HSA-168277` Influenza Virus Induced Apoptosis (0.384) |
| 4 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +2.11 | 1.5% | — | `R-HSA-9637628` Modulation by Mtb of host immune system (0.285) |
| 5 | Disease > Infectious disease > Bacterial Infection Pathways > Uptake and actions of bacterial toxins | L4 | +2.00 | 1.3% | — | `R-HSA-8942233` Intestinal infectious diseases (0.273) |
| 6 | Disease > Infectious disease > Viral Infection Pathways > HIV Infection | L4 | +2.12 | 0.8% | — | `R-HSA-180534` Vpu mediated degradation of CD4 (0.296) |
| 7 | Disease > Diseases of metabolism | L2 | +1.51 | 0.8% | — | `R-HSA-9735763` Defective PNP disrupts phosphorolysis of (deoxy)guanosine and (deoxy)inosine (0.272) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.48 | 0.7% | — | `R-HSA-5658034` HHAT G278V doesn't palmitoylate Hh-Np (0.278) |
| 9 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.54 | 0.7% | — | `R-HSA-9824856` Defective regulation of TLR7 by endogenous ligand (0.334) |
| 10 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.14 | 0.4% | — | `R-HSA-5619039` Defective SLC12A6 causes agenesis of the corpus callosum, with peripheral neuropathy (ACCPN) (0.287) |

---

### Pathway 2: Cardiac progenitor differentiation

- **Decision**: **`FIT_CONFIDENT`** | **Fitness Score**: `0.986` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Developmental Biology`** (`L1`, **`Name-Driven`**) — P_comb=`81.7%`, z=`+5.66`, P_gene=`12.3%`, P_name=`82.1%`
- **Gene Normalization**: `53` Approved HGNC genes matched out of `53` input tokens (100% matched)
- **Branch Agreement & Weights**: `SAME_DOMAIN_AGREE` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.28`, `raw_l1_margin = +0.54`, `max_centroid_cos = 0.418`, `go_modal_share = 0.45`, `go_pairwise_jaccard = 0.0270`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9733709` Cardiogenesis (Jaccard = `0.111`, Overlap Coef = `0.296`, Shared = `8` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TBXT, BMP4, SOX1, FAM:T-box transcription factors, GATA4, MIXL1`

#### 2.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.355 | 0.111 (8) | Developmental Biology | L1 | +4.47 / 12.3% |
| 2 | `R-HSA-9823730` | Formation of definitive endoderm | 0.312 | 0.095 (6) | Developmental Biology > Gastrulation | L2 | +5.12 / 20.1% |
| 3 | `R-HSA-9827857` | Specification of primordial germ cells | 0.311 | 0.083 (5) | Reproduction | L1 | +1.50 / 1.0% |
| 4 | `R-HSA-9754189` | Germ layer formation at gastrulation | 0.305 | 0.094 (6) | Developmental Biology > Gastrulation | L2 | +5.12 / 20.1% |
| 5 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.268 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +2.23 / 1.8% |
| 6 | `R-HSA-2892245` | POU5F1 (OCT4), SOX2, NANOG repress genes related to differentiation | 0.261 | 0.057 (3) | Developmental Biology | L1 | +4.47 / 12.3% |
| 7 | `R-HSA-9834899` | Specification of the neural plate border | 0.256 | 0.061 (4) | Developmental Biology > Gastrulation | L2 | +5.12 / 20.1% |
| 8 | `R-HSA-9823739` | Formation of the anterior neural plate | 0.250 | 0.085 (5) | Developmental Biology > Gastrulation | L2 | +5.12 / 20.1% |
| 9 | `R-HSA-9758920` | Formation of lateral plate mesoderm | 0.230 | 0.036 (2) | Developmental Biology > Gastrulation | L2 | +5.12 / 20.1% |
| 10 | `R-HSA-390522` | Striated Muscle Contraction | 0.229 | 0.060 (5) | Muscle contraction | L1 | +3.15 / 4.1% |

#### 2.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Developmental Biology > Gastrulation | L2 | +5.12 | 20.1% | — | `R-HSA-9823730` Formation of definitive endoderm (0.312) |
| 2 | Developmental Biology | L1 | +4.47 | 12.3% | **YES** | `R-HSA-9733709` Cardiogenesis (0.355) |
| 3 | Muscle contraction | L1 | +3.15 | 4.1% | — | `R-HSA-390522` Striated Muscle Contraction (0.229) |
| 4 | Metabolism of proteins | L1 | +2.40 | 2.1% | — | `R-HSA-400511` Synthesis, secretion, and inactivation of Glucose-dependent Insulinotropic Polypeptide (GIP) (0.209) |
| 5 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.36 | 2.0% | — | `R-HSA-2428933` SHC-related events triggered by IGF1R (0.186) |
| 6 | Developmental Biology > Developmental Cell Lineages | L2 | +2.23 | 1.8% | — | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.268) |
| 7 | Signal Transduction > Signaling by TGFB family members | L2 | +1.65 | 1.1% | — | `R-HSA-201451` Signaling by BMP (0.193) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.56 | 1.0% | — | `R-HSA-9669921` KIT mutants bind TKIs (0.160) |
| 9 | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.55 | 1.0% | — | `R-HSA-445144` Signal transduction by L1 (0.115) |
| 10 | Reproduction | L1 | +1.50 | 1.0% | — | `R-HSA-9827857` Specification of primordial germ cells (0.311) |

#### 2.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.611 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +4.62 / 38.3% |
| 2 | `R-HSA-9733709` | Cardiogenesis | 0.600 | 0.111 (8) | Developmental Biology | L1 | +6.00 / 82.1% |
| 3 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.575 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +4.62 / 38.3% |
| 4 | `R-HSA-9981148` | Developmental Lineage of Pancreatic Endocrine Mid Progenitor Cells | 0.551 | 0.012 (1) | Developmental Biology > Developmental Cell Lineages | L2 | +4.62 / 38.3% |
| 5 | `R-HSA-210746` | Regulation of gene expression in endocrine-committed (NEUROG3+) progenitor cells | 0.549 | 0.000 (0) | Developmental Biology | L1 | +6.00 / 82.1% |
| 6 | `R-HSA-525793` | Myogenesis | 0.521 | 0.025 (2) | Developmental Biology | L1 | +6.00 / 82.1% |
| 7 | `R-HSA-381340` | Transcriptional regulation of white adipocyte differentiation | 0.517 | 0.007 (1) | Developmental Biology | L1 | +6.00 / 82.1% |
| 8 | `R-HSA-9761174` | Formation of intermediate mesoderm | 0.510 | 0.034 (2) | Developmental Biology > Gastrulation | L2 | +2.64 / 2.6% |
| 9 | `R-HSA-2892245` | POU5F1 (OCT4), SOX2, NANOG repress genes related to differentiation | 0.508 | 0.057 (3) | Developmental Biology | L1 | +6.00 / 82.1% |
| 10 | `R-HSA-9844594` | Transcriptional regulation of brown and beige adipocyte differentiation by EBF2 | 0.505 | 0.000 (0) | Developmental Biology | L1 | +6.00 / 82.1% |

#### 2.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Developmental Biology | L1 | +6.00 | 82.1% | **YES** | `R-HSA-9733709` Cardiogenesis (0.600) |
| 2 | Developmental Biology > Developmental Cell Lineages | L2 | +4.62 | 38.3% | — | `R-HSA-9968734` Differentiation of Circulating Monocytes (0.611) |
| 3 | Developmental Biology > Gastrulation | L2 | +2.64 | 2.6% | — | `R-HSA-9761174` Formation of intermediate mesoderm (0.510) |
| 4 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.53 | 1.0% | — | `R-HSA-9733458` Induction of Cell-Cell Fusion (0.422) |
| 5 | Chromatin organization | L1 | +1.64 | 0.7% | — | `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (0.486) |
| 6 | Signal Transduction > Signaling by TGFB family members | L2 | +1.33 | 0.7% | — | `R-HSA-201451` Signaling by BMP (0.428) |
| 7 | Metabolism of proteins | L1 | +1.36 | 0.6% | — | `R-HSA-2022377` Metabolism of Angiotensinogen to Angiotensins (0.361) |
| 8 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.15 | 0.6% | — | `R-HSA-139910` Activation of BMF and translocation to mitochondria (0.427) |
| 9 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +0.97 | 0.5% | — | `R-HSA-209563` Axonal growth stimulation (0.352) |
| 10 | Extracellular matrix organization | L1 | +1.07 | 0.4% | — | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.428) |

#### 2.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.546 | 0.111 (8) | Developmental Biology | L1 | +5.66 / 81.7% |
| 2 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.508 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +4.09 / 28.0% |
| 3 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.496 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +4.09 / 28.0% |
| 4 | `R-HSA-2892245` | POU5F1 (OCT4), SOX2, NANOG repress genes related to differentiation | 0.454 | 0.057 (3) | Developmental Biology | L1 | +5.66 / 81.7% |
| 5 | `R-HSA-9981148` | Developmental Lineage of Pancreatic Endocrine Mid Progenitor Cells | 0.453 | 0.012 (1) | Developmental Biology > Developmental Cell Lineages | L2 | +4.09 / 28.0% |
| 6 | `R-HSA-210746` | Regulation of gene expression in endocrine-committed (NEUROG3+) progenitor cells | 0.445 | 0.000 (0) | Developmental Biology | L1 | +5.66 / 81.7% |
| 7 | `R-HSA-525793` | Myogenesis | 0.443 | 0.025 (2) | Developmental Biology | L1 | +5.66 / 81.7% |
| 8 | `R-HSA-9761174` | Formation of intermediate mesoderm | 0.439 | 0.034 (2) | Developmental Biology > Gastrulation | L2 | +3.18 / 8.0% |
| 9 | `R-HSA-381340` | Transcriptional regulation of white adipocyte differentiation | 0.430 | 0.007 (1) | Developmental Biology | L1 | +5.66 / 81.7% |
| 10 | `R-HSA-9690406` | Transcriptional regulation of testis differentiation | 0.421 | 0.016 (1) | Developmental Biology | L1 | +5.66 / 81.7% |

#### 2.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Developmental Biology | L1 | +5.66 | 81.7% | **YES** | `R-HSA-9733709` Cardiogenesis (0.546) |
| 2 | Developmental Biology > Developmental Cell Lineages | L2 | +4.09 | 28.0% | — | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.508) |
| 3 | Developmental Biology > Gastrulation | L2 | +3.18 | 8.0% | — | `R-HSA-9761174` Formation of intermediate mesoderm (0.439) |
| 4 | Metabolism of proteins | L1 | +1.59 | 0.9% | — | `R-HSA-2022377` Metabolism of Angiotensinogen to Angiotensins (0.299) |
| 5 | Muscle contraction | L1 | +1.54 | 0.8% | — | `R-HSA-390522` Striated Muscle Contraction (0.343) |
| 6 | Signal Transduction > Signaling by TGFB family members | L2 | +1.40 | 0.7% | — | `R-HSA-201451` Signaling by BMP (0.377) |
| 7 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.10 | 0.5% | — | `R-HSA-9733458` Induction of Cell-Cell Fusion (0.334) |
| 8 | Chromatin organization | L1 | +1.23 | 0.5% | — | `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (0.388) |
| 9 | Extracellular matrix organization | L1 | +1.09 | 0.4% | — | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.352) |
| 10 | Signal Transduction > Signaling by NOTCH | L2 | +0.94 | 0.3% | — | `R-HSA-1912399` Pre-NOTCH Processing in the Endoplasmic Reticulum (0.311) |

---

### Pathway 3: Vitamin B12 metabolism

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.028` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Compartments**: `DISCARDED` (top tentative: `Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors`, Combined Path z = `+5.47`, P_fit = `83.5%`)
- **Gene Normalization**: `54` Approved HGNC genes matched out of `54` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.23`, `w_name = 0.77`
- **Biological Fit Signals**: `raw_leaf_margin = -0.64`, `raw_l1_margin = -0.59`, `max_centroid_cos = 0.326`, `go_modal_share = 0.20`, `go_pairwise_jaccard = 0.0148`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9759218` Cobalamin (Cbl) metabolism (Jaccard = `0.070`, Overlap Coef = `0.571`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `FAM:Apolipoproteins, APOB, LDLR, SCARB1, APOE, CUBN`

#### 3.0 Decomposed Coherent Sub-Modules (STRING Physical PPI >= 700 Louvain)

> The full gene set was conservatively gated `UNFITTABLE` (multi-system/broad), but deterministic STRING physical PPI clustering decomposed it into coherent biological sub-modules mapped independently via Branch 1:

| Sub-Module | Genes (n) | Member HGNC Genes | Sub-Module Fitness | Mapped Reactome Compartment (Branch 1 v2) | Depth | P_gene (2D Platt) |
|---:|---:|---|---:|---|---:|---:|
| Mod 1 | 9 | `ABCA1, APOA1, APOB, APOE, LDLR, MPO, SAA1, SAA2, SCARB1` | **FIT_CONFIDENT** (1.000) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | 76.6% |
| Mod 2 | 7 | `ALB, CBLIF, CUBN, INS, INSR, LRP2, SERPINA3` | **FIT_CONFIDENT** (0.962) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | 21.5% |
| Mod 3 | 5 | `F2, F7, FGA, FGB, FGG` | **FIT_CONFIDENT** (1.000) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | 29.4% |
| Mod 4 | 4 | `NFKB1, NFKB2, RELA, TNF` | **FIT_CONFIDENT** (0.998) | Immune System > Innate Immune System | L2 | 10.7% |

#### 3.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-8964011` | HDL clearance | 0.287 | 0.054 (3) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +3.17 / 4.2% |
| 2 | `R-HSA-8964026` | Chylomicron clearance | 0.283 | 0.054 (3) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +3.17 / 4.2% |
| 3 | `R-HSA-381426` | Regulation of Insulin-like Growth Factor (IGF) transport and uptake by Insulin-like Growth Factor Binding Proteins (IGFBPs) | 0.273 | 0.053 (9) | Metabolism of proteins | L1 | +2.00 / 1.5% |
| 4 | `R-HSA-5682113` | Defective ABCA1 causes TGD | 0.267 | 0.037 (2) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | -0.82 / 0.1% |
| 5 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.265 | 0.068 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +1.17 / 0.7% |
| 6 | `R-HSA-2168880` | Scavenging of heme from plasma | 0.259 | 0.063 (4) | Vesicle-mediated transport | L1 | +2.37 / 2.1% |
| 7 | `R-HSA-9936686` | Aggregated β-amyloid interacts with fibrinogen | 0.258 | 0.055 (3) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | +0.63 / 0.4% |
| 8 | `R-HSA-114608` | Platelet degranulation | 0.256 | 0.052 (9) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.75 / 1.2% |
| 9 | `R-HSA-448706` | Interleukin-1 processing | 0.254 | 0.068 (4) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.31 / 2.0% |
| 10 | `R-HSA-6783783` | Interleukin-10 signaling | 0.254 | 0.063 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.31 / 2.0% |

#### 3.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +3.17 | 4.2% | — | `R-HSA-8964011` HDL clearance (0.287) |
| 2 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +2.92 | 3.4% | — | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.235) |
| 3 | Hemostasis | L1 | +2.72 | 2.8% | — | `R-HSA-9769733` Fibrin formation (0.244) |
| 4 | Vesicle-mediated transport | L1 | +2.37 | 2.1% | — | `R-HSA-2168880` Scavenging of heme from plasma (0.259) |
| 5 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.31 | 2.0% | — | `R-HSA-448706` Interleukin-1 processing (0.254) |
| 6 | Immune System > Innate Immune System | L2 | +2.06 | 1.6% | — | `R-HSA-5660668` CLEC7A/inflammasome pathway (0.220) |
| 7 | Metabolism of proteins | L1 | +2.00 | 1.5% | — | `R-HSA-381426` Regulation of Insulin-like Growth Factor (IGF) transport and uptake by Insulin-like Growth Factor Binding Proteins (IGFBPs) (0.273) |
| 8 | Metabolism > Metabolism of amino acids and derivatives | L2 | +1.89 | 1.3% | — | `R-HSA-1614603` Cysteine formation from homocysteine (0.205) |
| 9 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.75 | 1.2% | — | `R-HSA-114608` Platelet degranulation (0.256) |
| 10 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.57 | 1.0% | — | `R-HSA-9707616` Heme signaling (0.162) |

#### 3.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-196819` | Vitamin B1 (thiamin) metabolism | 0.839 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 / 94.3% |
| 2 | `R-HSA-9759218` | Cobalamin (Cbl) metabolism | 0.802 | 0.070 (4) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 / 94.3% |
| 3 | `R-HSA-196843` | Vitamin B2 (riboflavin) metabolism | 0.801 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 / 94.3% |
| 4 | `R-HSA-196836` | Vitamin C (ascorbate) metabolism | 0.786 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 / 94.3% |
| 5 | `R-HSA-6806664` | Metabolism of vitamin K | 0.782 | 0.000 (0) | Metabolism | L1 | +2.20 / 1.9% |
| 6 | `R-HSA-196791` | Vitamin D (calciferol) metabolism | 0.712 | 0.031 (2) | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.84 / 0.8% |
| 7 | `R-HSA-196757` | Metabolism of folate and pterines | 0.688 | 0.029 (2) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 / 94.3% |
| 8 | `R-HSA-196780` | Biotin transport and metabolism | 0.669 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 / 94.3% |
| 9 | `R-HSA-196807` | Nicotinate metabolism | 0.667 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 / 94.3% |
| 10 | `R-HSA-8964540` | Alanine metabolism | 0.639 | 0.000 (0) | Metabolism > Metabolism of amino acids and derivatives | L2 | +3.24 / 8.6% |

#### 3.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +6.23 | 94.3% | — | `R-HSA-196819` Vitamin B1 (thiamin) metabolism (0.839) |
| 2 | Metabolism > Metabolism of amino acids and derivatives | L2 | +3.24 | 8.6% | — | `R-HSA-8964540` Alanine metabolism (0.639) |
| 3 | Metabolism | L1 | +2.20 | 1.9% | — | `R-HSA-6806664` Metabolism of vitamin K (0.782) |
| 4 | Metabolism > Biological oxidations > Phase I - Functionalization of compounds | L3 | +2.13 | 1.3% | — | `R-HSA-211916` Vitamins (0.549) |
| 5 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives | L2 | +2.03 | 0.8% | — | `R-HSA-9634600` Regulation of glycolysis by fructose 2,6-bisphosphate metabolism (0.449) |
| 6 | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.84 | 0.8% | — | `R-HSA-196791` Vitamin D (calciferol) metabolism (0.712) |
| 7 | Metabolism > Aerobic respiration and respiratory electron transport | L2 | +2.04 | 0.8% | — | `R-HSA-9673163` Oleoyl-phe metabolism (0.527) |
| 8 | Metabolism > Metabolism of lipids > Fatty acid metabolism | L3 | +1.63 | 0.7% | — | `R-HSA-2046105` Linoleic acid (LA) metabolism (0.569) |
| 9 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives > Glycosaminoglycan metabolism | L3 | +1.66 | 0.6% | — | `R-HSA-174362` Transport and metabolism of PAPS (0.508) |
| 10 | Metabolism > Integration of energy metabolism | L2 | +1.79 | 0.5% | — | `R-HSA-163767` PP2A-mediated dephosphorylation of key metabolic factors (0.375) |

#### 3.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9759218` | Cobalamin (Cbl) metabolism | 0.671 | 0.070 (4) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |
| 2 | `R-HSA-196819` | Vitamin B1 (thiamin) metabolism | 0.647 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |
| 3 | `R-HSA-196843` | Vitamin B2 (riboflavin) metabolism | 0.622 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |
| 4 | `R-HSA-196836` | Vitamin C (ascorbate) metabolism | 0.611 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |
| 5 | `R-HSA-6806664` | Metabolism of vitamin K | 0.605 | 0.000 (0) | Metabolism | L1 | +1.75 / 1.1% |
| 6 | `R-HSA-196791` | Vitamin D (calciferol) metabolism | 0.583 | 0.031 (2) | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.56 / 0.8% |
| 7 | `R-HSA-196757` | Metabolism of folate and pterines | 0.553 | 0.029 (2) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |
| 8 | `R-HSA-196807` | Nicotinate metabolism | 0.522 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |
| 9 | `R-HSA-196780` | Biotin transport and metabolism | 0.519 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |
| 10 | `R-HSA-9758881` | Uptake of dietary cobalamins into enterocytes | 0.507 | 0.049 (3) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 / 83.5% |

#### 3.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.47 | 83.5% | — | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.671) |
| 2 | Metabolism > Metabolism of amino acids and derivatives | L2 | +2.93 | 6.7% | — | `R-HSA-8964540` Alanine metabolism (0.494) |
| 3 | Metabolism | L1 | +1.75 | 1.1% | — | `R-HSA-6806664` Metabolism of vitamin K (0.605) |
| 4 | Metabolism > Biological oxidations > Phase I - Functionalization of compounds | L3 | +1.65 | 0.9% | — | `R-HSA-211916` Vitamins (0.425) |
| 5 | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.56 | 0.8% | — | `R-HSA-196791` Vitamin D (calciferol) metabolism (0.583) |
| 6 | Metabolism > Aerobic respiration and respiratory electron transport | L2 | +1.65 | 0.7% | — | `R-HSA-9673163` Oleoyl-phe metabolism (0.406) |
| 7 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives | L2 | +1.64 | 0.7% | — | `R-HSA-9634600` Regulation of glycolysis by fructose 2,6-bisphosphate metabolism (0.349) |
| 8 | Metabolism > Metabolism of lipids > Fatty acid metabolism | L3 | +1.39 | 0.6% | — | `R-HSA-2046105` Linoleic acid (LA) metabolism (0.440) |
| 9 | Metabolism > Integration of energy metabolism | L2 | +1.44 | 0.5% | — | `R-HSA-163767` PP2A-mediated dephosphorylation of key metabolic factors (0.293) |
| 10 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives > Glycosaminoglycan metabolism | L3 | +1.31 | 0.5% | — | `R-HSA-174362` Transport and metabolism of PAPS (0.392) |

---

### Pathway 4: Kleefstra syndrome

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.999` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Disease > Disorders of transmembrane transporters > SLC transporter disorders`** (`L3`, **`Name-Driven`**) — P_comb=`7.5%`, z=`+2.99`, P_gene=`0.2%`, P_name=`17.8%`
- **Gene Normalization**: `29` Approved HGNC genes matched out of `29` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.08`, `raw_l1_margin = -0.08`, `max_centroid_cos = 0.554`, `go_modal_share = 0.52`, `go_pairwise_jaccard = 0.1171`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (Jaccard = `0.286`, Overlap Coef = `0.480`, Shared = `12` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `ACTL6A, SMARCC1, SMARCD1, SMARCA2, SMARCB1, SMARCA4`

#### 4.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9934037` | Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) | 0.605 | 0.286 (12) | Chromatin organization | L1 | +7.98 / 76.9% |
| 2 | `R-HSA-9933939` | Formation of the polybromo-BAF (pBAF) complex | 0.594 | 0.237 (9) | Chromatin organization | L1 | +7.98 / 76.9% |
| 3 | `R-HSA-9933946` | Formation of the embryonic stem cell BAF (esBAF) complex | 0.573 | 0.231 (9) | Chromatin organization | L1 | +7.98 / 76.9% |
| 4 | `R-HSA-9933937` | Formation of the canonical BAF (cBAF) complex | 0.571 | 0.205 (8) | Chromatin organization | L1 | +7.98 / 76.9% |
| 5 | `R-HSA-9933947` | Formation of the non-canonical BAF (ncBAF) complex | 0.555 | 0.211 (8) | Chromatin organization | L1 | +7.98 / 76.9% |
| 6 | `R-HSA-8939243` | RUNX1 interacts with co-factors whose precise effect on RUNX1 targets is not known | 0.499 | 0.218 (12) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.61 / 2.6% |
| 7 | `R-HSA-3214858` | RMTs methylate histone arginines | 0.480 | 0.138 (13) | Chromatin organization | L1 | +7.98 / 76.9% |
| 8 | `R-HSA-9824585` | Regulation of MITF-M-dependent genes involved in pigmentation | 0.448 | 0.183 (11) | Developmental Biology | L1 | +3.14 / 4.0% |
| 9 | `R-HSA-9845323` | Regulation of endogenous retroelements by Piwi-interacting RNAs (piRNAs) | 0.445 | 0.115 (13) | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +3.41 / 5.1% |
| 10 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.410 | 0.133 (4) | Disease | L1 | +2.36 / 2.1% |

#### 4.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Chromatin organization | L1 | +7.98 | 76.9% | — | `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (0.605) |
| 2 | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +3.41 | 5.1% | — | `R-HSA-9845323` Regulation of endogenous retroelements by Piwi-interacting RNAs (piRNAs) (0.445) |
| 3 | Developmental Biology | L1 | +3.14 | 4.0% | — | `R-HSA-9824585` Regulation of MITF-M-dependent genes involved in pigmentation (0.448) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.61 | 2.6% | — | `R-HSA-8939243` RUNX1 interacts with co-factors whose precise effect on RUNX1 targets is not known (0.499) |
| 5 | Disease | L1 | +2.36 | 2.1% | — | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.410) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.55 | 1.0% | — | `R-HSA-6804760` Regulation of TP53 Activity through Methylation (0.135) |
| 7 | Circadian clock | L1 | +1.29 | 0.8% | — | `R-HSA-9933387` RORA,B,C and NR1D1 (REV-ERBA) regulate gene expression (0.222) |
| 8 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +0.93 | 0.6% | — | `R-HSA-8953750` Transcriptional Regulation by E2F6 (0.151) |
| 9 | Organelle biogenesis and maintenance | L1 | +0.68 | 0.5% | — | `R-HSA-2151201` Transcriptional activation of mitochondrial biogenesis (0.164) |
| 10 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +0.63 | 0.4% | — | `R-HSA-192869` cRNA Synthesis (0.213) |

#### 4.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5619108` | Defective SLC27A4 causes ichthyosis prematurity syndrome (IPS) | 0.545 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.85 / 17.8% |
| 2 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.540 | 0.133 (4) | Disease | L1 | +1.66 / 1.1% |
| 3 | `R-HSA-5619098` | Defective SLC2A2 causes Fanconi-Bickel syndrome (FBS) | 0.540 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.85 / 17.8% |
| 4 | `R-HSA-5619087` | Defective SLC12A3 causes Gitelman syndrome (GS) | 0.514 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.85 / 17.8% |
| 5 | `R-HSA-5619046` | Defective SLC26A4 causes Pendred syndrome (PDS) | 0.489 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.85 / 17.8% |
| 6 | `R-HSA-5619104` | Defective SLC12A1 causes Bartter syndrome 1 (BS1) | 0.484 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.85 / 17.8% |
| 7 | `R-HSA-2206285` | MPS VI - Maroteaux-Lamy syndrome | 0.482 | 0.000 (0) | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism > Mucopolysaccharidoses | L4 | +2.73 / 2.0% |
| 8 | `R-HSA-5619068` | Defective SLC2A10 causes arterial tortuosity syndrome (ATS) | 0.480 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.85 / 17.8% |
| 9 | `R-HSA-5678420` | Defective ABCC9 causes CMD10, ATFB12 and Cantu syndrome | 0.462 | 0.000 (0) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +1.82 / 0.3% |
| 10 | `R-HSA-2206308` | MPS IV - Morquio syndrome B (Keratin metabolism) | 0.450 | 0.000 (0) | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism > Mucopolysaccharidoses | L4 | +2.73 / 2.0% |

#### 4.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.85 | 17.8% | **YES** | `R-HSA-5619108` Defective SLC27A4 causes ichthyosis prematurity syndrome (IPS) (0.545) |
| 2 | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism > Mucopolysaccharidoses | L4 | +2.73 | 2.0% | — | `R-HSA-2206285` MPS VI - Maroteaux-Lamy syndrome (0.482) |
| 3 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.00 | 1.3% | — | `R-HSA-5602415` UNC93B1 deficiency - HSE (0.421) |
| 4 | Disease | L1 | +1.66 | 1.1% | — | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.540) |
| 5 | Disease > Diseases of DNA repair | L2 | +2.04 | 1.1% | — | `R-HSA-9630221` Defective NTHL1 substrate processing (0.417) |
| 6 | Cell Cycle > Cell Cycle, Mitotic > M Phase | L3 | +1.30 | 0.9% | — | `R-HSA-2467813` Separation of Sister Chromatids (0.380) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.66 | 0.8% | — | `R-HSA-2033515` t(4;14) translocations of FGFR3 (0.369) |
| 8 | Disease > Diseases of metabolism | L2 | +1.81 | 0.7% | — | `R-HSA-9956508` SLC25A15 variants cause hyperornithinemia-hyperammonemia-homocitrullinemia syndrome (0.427) |
| 9 | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism | L3 | +1.67 | 0.6% | — | `R-HSA-3785653` Myoclonic epilepsy of Lafora (0.359) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.56 | 0.6% | — | `R-HSA-5467337` APC truncation mutants have impaired AXIN binding (0.428) |

#### 4.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.512 | 0.133 (4) | Disease | L1 | +1.81 / 1.4% |
| 2 | `R-HSA-5619108` | Defective SLC27A4 causes ichthyosis prematurity syndrome (IPS) | 0.428 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.99 / 7.5% |
| 3 | `R-HSA-5619098` | Defective SLC2A2 causes Fanconi-Bickel syndrome (FBS) | 0.423 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.99 / 7.5% |
| 4 | `R-HSA-5619087` | Defective SLC12A3 causes Gitelman syndrome (GS) | 0.403 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.99 / 7.5% |
| 5 | `R-HSA-9933946` | Formation of the embryonic stem cell BAF (esBAF) complex | 0.393 | 0.231 (9) | Chromatin organization | L1 | +2.64 / 4.1% |
| 6 | `R-HSA-9934037` | Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) | 0.388 | 0.286 (12) | Chromatin organization | L1 | +2.64 / 4.1% |
| 7 | `R-HSA-5619046` | Defective SLC26A4 causes Pendred syndrome (PDS) | 0.383 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.99 / 7.5% |
| 8 | `R-HSA-5619104` | Defective SLC12A1 causes Bartter syndrome 1 (BS1) | 0.379 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.99 / 7.5% |
| 9 | `R-HSA-9933937` | Formation of the canonical BAF (cBAF) complex | 0.378 | 0.205 (8) | Chromatin organization | L1 | +2.64 / 4.1% |
| 10 | `R-HSA-2206285` | MPS VI - Maroteaux-Lamy syndrome | 0.378 | 0.000 (0) | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism > Mucopolysaccharidoses | L4 | +2.14 / 1.6% |

#### 4.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.99 | 7.5% | **YES** | `R-HSA-5619108` Defective SLC27A4 causes ichthyosis prematurity syndrome (IPS) (0.428) |
| 2 | Chromatin organization | L1 | +2.64 | 4.1% | — | `R-HSA-9933946` Formation of the embryonic stem cell BAF (esBAF) complex (0.393) |
| 3 | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism > Mucopolysaccharidoses | L4 | +2.14 | 1.6% | — | `R-HSA-2206285` MPS VI - Maroteaux-Lamy syndrome (0.378) |
| 4 | Disease | L1 | +1.81 | 1.4% | — | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.512) |
| 5 | Disease > Diseases of DNA repair | L2 | +1.65 | 0.9% | — | `R-HSA-9630221` Defective NTHL1 substrate processing (0.329) |
| 6 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.59 | 0.9% | — | `R-HSA-5602415` UNC93B1 deficiency - HSE (0.331) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.33 | 0.6% | — | `R-HSA-2033515` t(4;14) translocations of FGFR3 (0.290) |
| 8 | Disease > Diseases of metabolism | L2 | +1.43 | 0.6% | — | `R-HSA-9956508` SLC25A15 variants cause hyperornithinemia-hyperammonemia-homocitrullinemia syndrome (0.335) |
| 9 | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism | L3 | +1.31 | 0.5% | — | `R-HSA-3785653` Myoclonic epilepsy of Lafora (0.284) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.24 | 0.5% | — | `R-HSA-5467337` APC truncation mutants have impaired AXIN binding (0.341) |

---

### Pathway 5: 4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.848` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway`** (`L3`, **`Name-Driven`**) — P_comb=`6.5%`, z=`+2.84`, P_gene=`0.3%`, P_name=`15.5%`
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.11`, `raw_l1_margin = -0.21`, `max_centroid_cos = 0.327`, `go_modal_share = 0.44`, `go_pairwise_jaccard = 0.0367`
- **Redundancy Check**: **`OVERLAP_MODERATE`** — nearest Reactome pathway: `R-HSA-9842640` Signaling by LTK in cancer (Jaccard = `0.231`, Overlap Coef = `0.857`, Shared = `6` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TSC1, TSC2, MAP2K2, MAP2K1, FAM:TSC complex, EIF4EBP1`

#### 5.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9842640` | Signaling by LTK in cancer | 0.499 | 0.231 (6) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.13 / 1.7% |
| 2 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.467 | 0.192 (5) | Signal Transduction | L1 | +6.12 / 38.3% |
| 3 | `R-HSA-9652169` | Signaling by MAP2K mutants | 0.450 | 0.160 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +2.87 / 3.2% |
| 4 | `R-HSA-389357` | CD28 dependent PI3K/Akt signaling | 0.443 | 0.174 (8) | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +2.24 / 1.8% |
| 5 | `R-HSA-9927354` | Co-stimulation by ICOS | 0.402 | 0.200 (6) | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +2.24 / 1.8% |
| 6 | `R-HSA-165181` | Inhibition of TSC complex formation by AKT (PKB) | 0.386 | 0.111 (3) | Signal Transduction | L1 | +6.12 / 38.3% |
| 7 | `R-HSA-170968` | Frs2-mediated activation | 0.337 | 0.121 (4) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.24 / 0.8% |
| 8 | `R-HSA-9027276` | Erythropoietin activates Phosphoinositide-3-kinase (PI3K) | 0.324 | 0.121 (4) | Signal Transduction | L1 | +6.12 / 38.3% |
| 9 | `R-HSA-912631` | Regulation of signaling by CBL | 0.312 | 0.146 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.87 / 1.3% |
| 10 | `R-HSA-198203` | PI3K/AKT activation | 0.310 | 0.133 (4) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.24 / 0.8% |

#### 5.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction | L1 | +6.12 | 38.3% | — | `R-HSA-5674499` Negative feedback regulation of MAPK pathway (0.467) |
| 2 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +2.87 | 3.2% | — | `R-HSA-9652169` Signaling by MAP2K mutants (0.450) |
| 3 | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +2.24 | 1.8% | — | `R-HSA-389357` CD28 dependent PI3K/Akt signaling (0.443) |
| 4 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.13 | 1.7% | — | `R-HSA-9842640` Signaling by LTK in cancer (0.499) |
| 5 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.87 | 1.3% | — | `R-HSA-912631` Regulation of signaling by CBL (0.312) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.49 | 0.9% | — | `R-HSA-9670439` Signaling by phosphorylated juxtamembrane, extracellular and kinase domain KIT mutants (0.241) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.34 | 0.8% | — | `R-HSA-1839117` Signaling by cytosolic FGFR1 fusion mutants (0.173) |
| 8 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.33 | 0.8% | — | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.259) |
| 9 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.27 | 0.8% | — | `R-HSA-5628897` TP53 Regulates Metabolic Genes (0.248) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by ERBB2 in Cancer | L3 | +1.25 | 0.8% | — | `R-HSA-9665348` Signaling by ERBB2 ECD mutants (0.227) |

#### 5.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9945556` | Transcriptional regulation of multiciliogenesis | 0.603 | 0.000 (0) | Organelle biogenesis and maintenance | L1 | +1.05 / 0.3% |
| 2 | `R-HSA-8941858` | Regulation of RUNX3 expression and activity | 0.595 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.55 / 15.5% |
| 3 | `R-HSA-8939902` | Regulation of RUNX2 expression and activity | 0.588 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.55 / 15.5% |
| 4 | `R-HSA-5660489` | MTF1 activates gene expression | 0.545 | 0.000 (0) | Cellular responses to stimuli | L1 | +0.95 / 0.3% |
| 5 | `R-HSA-6804754` | Regulation of TP53 Expression | 0.540 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.98 / 2.4% |
| 6 | `R-HSA-8934593` | Regulation of RUNX1 Expression and Activity | 0.538 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.64 / 1.0% |
| 7 | `R-HSA-9818749` | Regulation of NFE2L2 gene expression | 0.536 | 0.000 (0) | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.40 / 0.4% |
| 8 | `R-HSA-9856649` | Transcriptional and post-translational regulation of MITF-M expression and activity | 0.535 | 0.024 (2) | Developmental Biology | L1 | +2.57 / 3.2% |
| 9 | `R-HSA-1234158` | Regulation of gene expression by Hypoxia-inducible Factor | 0.527 | 0.000 (0) | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.49 / 3.3% |
| 10 | `R-HSA-8869496` | TFAP2A acts as a transcriptional repressor during retinoic acid induced cell differentiation | 0.526 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.55 / 15.5% |

#### 5.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.55 | 15.5% | **YES** | `R-HSA-8941858` Regulation of RUNX3 expression and activity (0.595) |
| 2 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.49 | 3.3% | — | `R-HSA-1234158` Regulation of gene expression by Hypoxia-inducible Factor (0.527) |
| 3 | Developmental Biology | L1 | +2.57 | 3.2% | — | `R-HSA-9856649` Transcriptional and post-translational regulation of MITF-M expression and activity (0.535) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.98 | 2.4% | — | `R-HSA-6804754` Regulation of TP53 Expression (0.540) |
| 5 | Sensory Perception | L1 | +2.24 | 1.7% | — | `R-HSA-2453902` The canonical retinoid cycle in rods (twilight vision) (0.380) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.64 | 1.0% | — | `R-HSA-8934593` Regulation of RUNX1 Expression and Activity (0.538) |
| 7 | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +2.00 | 0.9% | — | `R-HSA-9841922` MLL4 and MLL3 complexes regulate expression of PPARG target genes in adipogenesis and hepatic steatosis (0.495) |
| 8 | Cell-Cell communication > Cell junction organization > Cell-cell junction organization > Adherens junctions interactions | L4 | +1.68 | 0.8% | — | `R-HSA-9764302` Regulation of CDH19 Expression and Function (0.509) |
| 9 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.24 | 0.6% | — | `R-HSA-9018519` Estrogen-dependent gene expression (0.509) |
| 10 | Circadian clock | L1 | +1.30 | 0.5% | — | `R-HSA-9931509` Expression of BMAL (ARNTL), CLOCK, and NPAS2 (0.454) |

#### 5.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9945556` | Transcriptional regulation of multiciliogenesis | 0.482 | 0.000 (0) | Organelle biogenesis and maintenance | L1 | +0.79 / 0.3% |
| 2 | `R-HSA-8941858` | Regulation of RUNX3 expression and activity | 0.479 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.84 / 6.5% |
| 3 | `R-HSA-8939902` | Regulation of RUNX2 expression and activity | 0.474 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.84 / 6.5% |
| 4 | `R-HSA-1295596` | Spry regulation of FGF signaling | 0.449 | 0.079 (3) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | -0.33 / 0.0% |
| 5 | `R-HSA-9614399` | Regulation of localization of FOXO transcription factors | 0.448 | 0.029 (1) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.84 / 6.5% |
| 6 | `R-HSA-9856649` | Transcriptional and post-translational regulation of MITF-M expression and activity | 0.446 | 0.024 (2) | Developmental Biology | L1 | +2.00 / 1.7% |
| 7 | `R-HSA-8934593` | Regulation of RUNX1 Expression and Activity | 0.439 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.14 / 1.2% |
| 8 | `R-HSA-5660489` | MTF1 activates gene expression | 0.432 | 0.000 (0) | Cellular responses to stimuli | L1 | +0.93 / 0.3% |
| 9 | `R-HSA-6804754` | Regulation of TP53 Expression | 0.431 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.62 / 2.8% |
| 10 | `R-HSA-9818749` | Regulation of NFE2L2 gene expression | 0.431 | 0.000 (0) | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.07 / 0.3% |

#### 5.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.84 | 6.5% | **YES** | `R-HSA-8941858` Regulation of RUNX3 expression and activity (0.479) |
| 2 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.62 | 2.8% | — | `R-HSA-6804754` Regulation of TP53 Expression (0.431) |
| 3 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.22 | 2.5% | — | `R-HSA-1234158` Regulation of gene expression by Hypoxia-inducible Factor (0.423) |
| 4 | Signal Transduction | L1 | +2.12 | 1.8% | — | `R-HSA-5674499` Negative feedback regulation of MAPK pathway (0.411) |
| 5 | Developmental Biology | L1 | +2.00 | 1.7% | — | `R-HSA-9856649` Transcriptional and post-translational regulation of MITF-M expression and activity (0.446) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.14 | 1.2% | — | `R-HSA-8934593` Regulation of RUNX1 Expression and Activity (0.439) |
| 7 | Sensory Perception | L1 | +1.70 | 1.0% | — | `R-HSA-2514859` Inactivation, recovery and regulation of the phototransduction cascade (0.304) |
| 8 | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +1.37 | 0.5% | — | `R-HSA-9841922` MLL4 and MLL3 complexes regulate expression of PPARG target genes in adipogenesis and hepatic steatosis (0.401) |
| 9 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.16 | 0.5% | — | `R-HSA-9018519` Estrogen-dependent gene expression (0.414) |
| 10 | Cell-Cell communication > Cell junction organization > Cell-cell junction organization > Adherens junctions interactions | L4 | +1.19 | 0.5% | — | `R-HSA-9764302` Regulation of CDH19 Expression and Function (0.408) |

---

### Pathway 6: Hypothesized pathways in pathogenesis of cardiovascular disease

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.869` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Disease > Diseases of signal transduction by growth factor receptors and second messengers`** (`L2`, **`Gene-Driven`**) — P_comb=`6.9%`, z=`+2.97`, P_gene=`13.3%`, P_name=`2.8%`
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `SAME_DOMAIN_AGREE` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.18`, `raw_l1_margin = -0.52`, `max_centroid_cos = 0.463`, `go_modal_share = 0.32`, `go_pairwise_jaccard = 0.0276`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-3304356` SMAD2/3 Phosphorylation Motif Mutants in Cancer (Jaccard = `0.148`, Overlap Coef = `0.667`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TGFBR2, SMAD2, TGFBR1, SMAD3, SMAD4, FAM:SMAD family`

#### 6.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-3656532` | TGFBR1 KD Mutants in Cancer | 0.463 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.57 / 13.3% |
| 2 | `R-HSA-3304356` | SMAD2/3 Phosphorylation Motif Mutants in Cancer | 0.463 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.57 / 13.3% |
| 3 | `R-HSA-3311021` | SMAD4 MH2 Domain Mutants in Cancer | 0.415 | 0.120 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.57 / 13.3% |
| 4 | `R-HSA-3315487` | SMAD2/3 MH2 Domain Mutants in Cancer | 0.415 | 0.120 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.57 / 13.3% |
| 5 | `R-HSA-3645790` | TGFBR2 Kinase Domain Mutants in Cancer | 0.365 | 0.077 (2) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.57 / 13.3% |
| 6 | `R-HSA-9839389` | TGFBR3 regulates TGF-beta signaling | 0.362 | 0.100 (3) | Signal Transduction > Signaling by TGFB family members | L2 | +4.51 / 12.7% |
| 7 | `R-HSA-3656535` | TGFBR1 LBD Mutants in Cancer | 0.337 | 0.074 (2) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.57 / 13.3% |
| 8 | `R-HSA-2173788` | Downregulation of TGF-beta receptor signaling | 0.315 | 0.085 (4) | Signal Transduction > Signaling by TGFB family members | L2 | +4.51 / 12.7% |
| 9 | `R-HSA-2129379` | Molecules associated with elastic fibres | 0.314 | 0.088 (5) | Extracellular matrix organization | L1 | +1.13 / 0.7% |
| 10 | `R-HSA-8952158` | RUNX3 regulates BCL2L11 (BIM) transcription | 0.303 | 0.071 (2) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.76 / 6.9% |

#### 6.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.57 | 13.3% | **YES** | `R-HSA-3304356` SMAD2/3 Phosphorylation Motif Mutants in Cancer (0.463) |
| 2 | Signal Transduction > Signaling by TGFB family members | L2 | +4.51 | 12.7% | — | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.362) |
| 3 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.76 | 6.9% | — | `R-HSA-8952158` RUNX3 regulates BCL2L11 (BIM) transcription (0.303) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.07 | 1.6% | — | `R-HSA-8939246` RUNX1 regulates transcription of genes involved in differentiation of myeloid cells (0.114) |
| 5 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.89 | 1.4% | — | `R-HSA-9652169` Signaling by MAP2K mutants (0.203) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.83 | 1.3% | — | `R-HSA-6804756` Regulation of TP53 Activity through Phosphorylation (0.068) |
| 7 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.59 | 1.0% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.276) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.41 | 0.9% | — | `R-HSA-9670439` Signaling by phosphorylated juxtamembrane, extracellular and kinase domain KIT mutants (0.083) |
| 9 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.39 | 0.9% | — | `R-HSA-430116` GP1b-IX-V activation signalling (0.159) |
| 10 | Hemostasis | L1 | +1.33 | 0.8% | — | `R-HSA-210993` Tie2 Signaling (0.173) |

#### 6.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-8862803` | Deregulated CDK5 triggers multiple neurodegenerative pathways in Alzheimer's disease models | 0.460 | 0.000 (0) | Disease | L1 | +2.40 / 1.9% |
| 2 | `R-HSA-432142` | Platelet sensitization by LDL | 0.403 | 0.024 (1) | Hemostasis | L1 | +2.42 / 3.5% |
| 3 | `R-HSA-9860927` | Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells | 0.401 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.33 / 0.6% |
| 4 | `R-HSA-5619035` | Defective SLC17A5 causes Salla disease (SD) and ISSD | 0.395 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.25 / 6.2% |
| 5 | `R-HSA-6809583` | Retinoid metabolism disease events | 0.381 | 0.000 (0) | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +2.21 / 1.5% |
| 6 | `R-HSA-9845620` | Enhanced binding of GP1BA variant to VWF multimer:collagen | 0.376 | 0.000 (0) | Disease | L1 | +2.40 / 1.9% |
| 7 | `R-HSA-8964041` | LDL remodeling | 0.372 | 0.000 (0) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +0.54 / 0.2% |
| 8 | `R-HSA-111995` | phospho-PLA2 pathway | 0.369 | 0.038 (1) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | -1.01 / 0.0% |
| 9 | `R-HSA-5619068` | Defective SLC2A10 causes arterial tortuosity syndrome (ATS) | 0.368 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.25 / 6.2% |
| 10 | `R-HSA-3229133` | Glycogen storage disease type Ib (SLC37A4) | 0.365 | 0.000 (0) | Disease > Diseases of metabolism > Diseases of carbohydrate metabolism | L3 | +1.10 / 0.3% |

#### 6.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +3.25 | 6.2% | — | `R-HSA-5619035` Defective SLC17A5 causes Salla disease (SD) and ISSD (0.395) |
| 2 | Hemostasis | L1 | +2.42 | 3.5% | — | `R-HSA-432142` Platelet sensitization by LDL (0.403) |
| 3 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.53 | 2.8% | **YES** | `R-HSA-9725371` Nuclear events stimulated by ALK signaling in cancer (0.288) |
| 4 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.08 | 2.2% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.322) |
| 5 | Disease | L1 | +2.40 | 1.9% | — | `R-HSA-8862803` Deregulated CDK5 triggers multiple neurodegenerative pathways in Alzheimer's disease models (0.460) |
| 6 | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +2.21 | 1.5% | — | `R-HSA-6809583` Retinoid metabolism disease events (0.381) |
| 7 | Drug ADME | L1 | +1.90 | 1.5% | — | `R-HSA-9754706` Atorvastatin ADME (0.341) |
| 8 | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +2.26 | 1.2% | — | `R-HSA-5682294` Defective ABCA12 causes ARCI4B (0.360) |
| 9 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.55 | 0.6% | — | `R-HSA-9818032` NFE2L2 regulating MDR associated enzymes (0.314) |
| 10 | Cellular responses to stimuli | L1 | +1.33 | 0.6% | — | `R-HSA-9860927` Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells (0.401) |

#### 6.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-8862803` | Deregulated CDK5 triggers multiple neurodegenerative pathways in Alzheimer's disease models | 0.375 | 0.000 (0) | Disease | L1 | +1.71 / 1.0% |
| 2 | `R-HSA-2129379` | Molecules associated with elastic fibres | 0.336 | 0.088 (5) | Extracellular matrix organization | L1 | +0.33 / 0.1% |
| 3 | `R-HSA-432142` | Platelet sensitization by LDL | 0.335 | 0.024 (1) | Hemostasis | L1 | +2.19 / 2.6% |
| 4 | `R-HSA-9860927` | Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells | 0.334 | 0.000 (0) | Cellular responses to stimuli | L1 | +0.97 / 0.4% |
| 5 | `R-HSA-3656532` | TGFBR1 KD Mutants in Cancer | 0.320 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.97 / 6.9% |
| 6 | `R-HSA-111995` | phospho-PLA2 pathway | 0.320 | 0.038 (1) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | -0.79 / 0.0% |
| 7 | `R-HSA-9733709` | Cardiogenesis | 0.317 | 0.020 (1) | Developmental Biology | L1 | +0.65 / 0.2% |
| 8 | `R-HSA-5619035` | Defective SLC17A5 causes Salla disease (SD) and ISSD | 0.310 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.48 / 3.1% |
| 9 | `R-HSA-9845620` | Enhanced binding of GP1BA variant to VWF multimer:collagen | 0.310 | 0.000 (0) | Disease | L1 | +1.71 / 1.0% |
| 10 | `R-HSA-3304356` | SMAD2/3 Phosphorylation Motif Mutants in Cancer | 0.303 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.97 / 6.9% |

#### 6.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.97 | 6.9% | **YES** | `R-HSA-3656532` TGFBR1 KD Mutants in Cancer (0.320) |
| 2 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.48 | 3.1% | — | `R-HSA-5619035` Defective SLC17A5 causes Salla disease (SD) and ISSD (0.310) |
| 3 | Hemostasis | L1 | +2.19 | 2.6% | — | `R-HSA-432142` Platelet sensitization by LDL (0.335) |
| 4 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.69 | 1.3% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.284) |
| 5 | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +1.78 | 1.1% | — | `R-HSA-6809583` Retinoid metabolism disease events (0.301) |
| 6 | Disease | L1 | +1.71 | 1.0% | — | `R-HSA-8862803` Deregulated CDK5 triggers multiple neurodegenerative pathways in Alzheimer's disease models (0.375) |
| 7 | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +1.75 | 0.9% | — | `R-HSA-5678420` Defective ABCC9 causes CMD10, ATFB12 and Cantu syndrome (0.284) |
| 8 | Drug ADME | L1 | +1.38 | 0.7% | — | `R-HSA-9754706` Atorvastatin ADME (0.269) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.45 | 0.6% | — | `R-HSA-5339717` Signaling by LRP5 mutants (0.256) |
| 10 | Signal Transduction > Signaling by TGFB family members | L2 | +1.11 | 0.4% | — | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.280) |

---

### Pathway 7: Photodynamic therapy induced AP 1 survival signaling

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.544` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Signal Transduction`** (`L1`, **`Fused`**) — P_comb=`3.2%`, z=`+2.47`, P_gene=`1.2%`, P_name=`3.2%`
- **Gene Normalization**: `51` Approved HGNC genes matched out of `51` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.44`, `raw_l1_margin = -0.07`, `max_centroid_cos = 0.387`, `go_modal_share = 0.35`, `go_pairwise_jaccard = 0.0319`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-450341` Activation of the AP-1 family of transcription factors (Jaccard = `0.109`, Overlap Coef = `0.600`, Shared = `6` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `BID, FAM:BCL2 homology region 3 (BH3) only, BMF, BCL2L11, BAK1, MAPK8`

#### 7.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-111453` | BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members | 0.367 | 0.091 (5) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 / 8.1% |
| 2 | `R-HSA-450341` | Activation of the AP-1 family of transcription factors | 0.344 | 0.109 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.95 / 3.4% |
| 3 | `R-HSA-69416` | Dimerization of procaspase-8 | 0.335 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.77 / 1.2% |
| 4 | `R-HSA-5218900` | CASP8 activity is inhibited | 0.335 | 0.088 (5) | Programmed Cell Death | L1 | +1.78 / 1.2% |
| 5 | `R-HSA-3371378` | Regulation by c-FLIP | 0.335 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.77 / 1.2% |
| 6 | `R-HSA-6785807` | Interleukin-4 and Interleukin-13 signaling | 0.331 | 0.089 (13) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.95 / 3.4% |
| 7 | `R-HSA-111452` | Activation and oligomerization of BAK protein | 0.319 | 0.039 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 / 8.1% |
| 8 | `R-HSA-114294` | Activation, translocation and oligomerization of BAX | 0.312 | 0.039 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 / 8.1% |
| 9 | `R-HSA-2559580` | Oxidative Stress Induced Senescence | 0.297 | 0.073 (12) | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.93 / 1.4% |
| 10 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.295 | 0.087 (6) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +0.92 / 0.6% |

#### 7.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 | 8.1% | — | `R-HSA-111453` BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members (0.367) |
| 2 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.95 | 3.4% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.344) |
| 3 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +2.33 | 2.0% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.344) |
| 4 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 7/8 (TLR7/8) Cascade | L4 | +2.33 | 2.0% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.344) |
| 5 | Disease | L1 | +2.29 | 1.9% | — | `R-HSA-9661069` Defective binding of RB1 mutants to E2F1,(E2F2, E2F3) (0.212) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.20 | 1.8% | — | `R-HSA-6803204` TP53 Regulates Transcription of Genes Involved in Cytochrome C Release (0.245) |
| 7 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +2.12 | 1.7% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.344) |
| 8 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +2.09 | 1.6% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.344) |
| 9 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 3 (TLR3) Cascade | L4 | +2.07 | 1.6% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.344) |
| 10 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.93 | 1.4% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.297) |

#### 7.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5357786` | TNFR1-induced proapoptotic signaling | 0.560 | 0.041 (3) | Signal Transduction | L1 | +2.66 / 3.2% |
| 2 | `R-HSA-2424491` | DAP12 signaling | 0.506 | 0.000 (0) | Immune System > Innate Immune System | L2 | +1.64 / 0.8% |
| 3 | `R-HSA-2485179` | Activation of the phototransduction cascade | 0.504 | 0.000 (0) | Sensory Perception | L1 | +1.30 / 0.6% |
| 4 | `R-HSA-75158` | TRAIL  signaling | 0.502 | 0.035 (2) | Signal Transduction | L1 | +2.66 / 3.2% |
| 5 | `R-HSA-2514859` | Inactivation, recovery and regulation of the phototransduction cascade | 0.497 | 0.000 (0) | Sensory Perception | L1 | +1.30 / 0.6% |
| 6 | `R-HSA-209560` | NF-kB is activated and signals survival | 0.496 | 0.016 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +2.52 / 2.6% |
| 7 | `R-HSA-9707616` | Heme signaling | 0.495 | 0.021 (2) | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.24 / 2.7% |
| 8 | `R-HSA-75157` | FasL/ CD95L signaling | 0.483 | 0.037 (2) | Signal Transduction | L1 | +2.66 / 3.2% |
| 9 | `R-HSA-6811558` | PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling | 0.482 | 0.031 (5) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.77 / 0.8% |
| 10 | `R-HSA-211736` | Stimulation of the cell death response by PAK-2p34 | 0.481 | 0.000 (0) | Programmed Cell Death > Apoptosis | L2 | +1.36 / 0.6% |

#### 7.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.63 | 4.2% | — | `R-HSA-186763` Downstream signal transduction (0.448) |
| 2 | Signal Transduction | L1 | +2.66 | 3.2% | **YES** | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.560) |
| 3 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.24 | 2.7% | — | `R-HSA-9707616` Heme signaling (0.495) |
| 4 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +2.52 | 2.6% | — | `R-HSA-209560` NF-kB is activated and signals survival (0.496) |
| 5 | Immune System > Adaptive Immune System | L2 | +1.61 | 1.2% | — | `R-HSA-202433` Generation of second messenger molecules (0.420) |
| 6 | Immune System > Innate Immune System | L2 | +1.64 | 0.8% | — | `R-HSA-2424491` DAP12 signaling (0.506) |
| 7 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.77 | 0.8% | — | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.482) |
| 8 | Sensory Perception | L1 | +1.30 | 0.6% | — | `R-HSA-2485179` Activation of the phototransduction cascade (0.504) |
| 9 | Programmed Cell Death > Apoptosis | L2 | +1.36 | 0.6% | — | `R-HSA-211736` Stimulation of the cell death response by PAK-2p34 (0.481) |
| 10 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.42 | 0.5% | — | `R-HSA-170984` ARMS-mediated activation (0.442) |

#### 7.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5357786` | TNFR1-induced proapoptotic signaling | 0.498 | 0.041 (3) | Signal Transduction | L1 | +2.47 / 3.2% |
| 2 | `R-HSA-75158` | TRAIL  signaling | 0.442 | 0.035 (2) | Signal Transduction | L1 | +2.47 / 3.2% |
| 3 | `R-HSA-75157` | FasL/ CD95L signaling | 0.429 | 0.037 (2) | Signal Transduction | L1 | +2.47 / 3.2% |
| 4 | `R-HSA-209560` | NF-kB is activated and signals survival | 0.425 | 0.016 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +2.20 / 2.1% |
| 5 | `R-HSA-9707616` | Heme signaling | 0.419 | 0.021 (2) | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.17 / 2.5% |
| 6 | `R-HSA-5357956` | TNFR1-induced NF-kappa-B signaling pathway | 0.419 | 0.037 (3) | Signal Transduction | L1 | +2.47 / 3.2% |
| 7 | `R-HSA-6811558` | PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling | 0.419 | 0.031 (5) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.49 / 0.7% |
| 8 | `R-HSA-111453` | BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members | 0.419 | 0.091 (5) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.65 / 1.1% |
| 9 | `R-HSA-2424491` | DAP12 signaling | 0.417 | 0.000 (0) | Immune System > Innate Immune System | L2 | +1.41 / 0.6% |
| 10 | `R-HSA-3371378` | Regulation by c-FLIP | 0.414 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.44 / 0.7% |

#### 7.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction | L1 | +2.47 | 3.2% | **YES** | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.498) |
| 2 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.17 | 2.5% | — | `R-HSA-9707616` Heme signaling (0.419) |
| 3 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +2.20 | 2.1% | — | `R-HSA-209560` NF-kB is activated and signals survival (0.425) |
| 4 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.01 | 1.8% | — | `R-HSA-186763` Downstream signal transduction (0.384) |
| 5 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.65 | 1.1% | — | `R-HSA-111453` BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members (0.419) |
| 6 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 7/8 (TLR7/8) Cascade | L4 | +1.57 | 0.8% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.394) |
| 7 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +1.57 | 0.8% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.394) |
| 8 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 3 (TLR3) Cascade | L4 | +1.56 | 0.8% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.394) |
| 9 | Programmed Cell Death > Apoptosis | L2 | +1.44 | 0.7% | — | `R-HSA-3371378` Regulation by c-FLIP (0.414) |
| 10 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.49 | 0.7% | — | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.419) |

---

### Pathway 8: S1P receptor signal transduction

- **Decision**: **`FIT_CONFIDENT`** | **Fitness Score**: `0.990` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Signal Transduction > Signaling by Receptor Tyrosine Kinases`** (`L2`, **`Name-Driven`**) — P_comb=`12.0%`, z=`+3.36`, P_gene=`1.7%`, P_name=`16.2%`
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `SAME_DOMAIN_AGREE` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.64`, `raw_l1_margin = +0.64`, `max_centroid_cos = 0.260`, `go_modal_share = 0.60`, `go_pairwise_jaccard = 0.0502`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-211163` AKT-mediated inactivation of FOXO1A (Jaccard = `0.115`, Overlap Coef = `0.750`, Shared = `3` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `GO_F:GO:0004930, GNAI1, GO_P:GO:0007186, GO_P:GO:0007200, GO_P:GO:0007189, GO_P:GO:0007193`

#### 8.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-434316` | Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion | 0.340 | 0.100 (3) | Metabolism > Integration of energy metabolism | L2 | +3.04 / 3.7% |
| 2 | `R-HSA-211163` | AKT-mediated inactivation of FOXO1A | 0.337 | 0.115 (3) | Developmental Biology | L1 | +1.60 / 1.0% |
| 3 | `R-HSA-399997` | Acetylcholine regulates insulin secretion | 0.320 | 0.094 (3) | Metabolism > Integration of energy metabolism | L2 | +3.04 / 3.7% |
| 4 | `R-HSA-165181` | Inhibition of TSC complex formation by AKT (PKB) | 0.302 | 0.111 (3) | Signal Transduction | L1 | +2.06 / 1.6% |
| 5 | `R-HSA-419408` | Lysosphingolipid and LPA receptors | 0.287 | 0.114 (4) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.89 / 7.7% |
| 6 | `R-HSA-418217` | G beta:gamma signalling through PLC beta | 0.284 | 0.071 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.44 / 5.2% |
| 7 | `R-HSA-8941332` | RUNX2 regulates genes involved in cell migration | 0.273 | 0.100 (3) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +0.25 / 0.3% |
| 8 | `R-HSA-500657` | Presynaptic function of Kainate receptors | 0.271 | 0.070 (3) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +1.94 / 1.4% |
| 9 | `R-HSA-392451` | G beta:gamma signalling through PI3Kgamma | 0.263 | 0.064 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.44 / 5.2% |
| 10 | `R-HSA-392170` | ADP signalling through P2Y purinoceptor 12 | 0.263 | 0.068 (3) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +0.41 / 0.4% |

#### 8.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.89 | 7.7% | — | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.287) |
| 2 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.44 | 5.2% | — | `R-HSA-418217` G beta:gamma signalling through PLC beta (0.284) |
| 3 | Metabolism > Integration of energy metabolism | L2 | +3.04 | 3.7% | — | `R-HSA-434316` Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion (0.340) |
| 4 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.90 | 3.3% | — | `R-HSA-198765` Signalling to ERK5 (0.186) |
| 5 | Metabolism > Metabolism of lipids | L2 | +2.30 | 1.9% | — | `R-HSA-1660661` Sphingolipid de novo biosynthesis (0.157) |
| 6 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.12 | 1.7% | **YES** | `R-HSA-1358803` Downregulation of ERBB2:ERBB3 signaling (0.230) |
| 7 | Signal Transduction | L1 | +2.06 | 1.6% | — | `R-HSA-165181` Inhibition of TSC complex formation by AKT (PKB) (0.302) |
| 8 | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +1.94 | 1.4% | — | `R-HSA-500657` Presynaptic function of Kainate receptors (0.271) |
| 9 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.77 | 1.2% | — | `R-HSA-198693` AKT phosphorylates targets in the nucleus (0.246) |
| 10 | Developmental Biology | L1 | +1.60 | 1.0% | — | `R-HSA-211163` AKT-mediated inactivation of FOXO1A (0.337) |

#### 8.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-186763` | Downstream signal transduction | 0.642 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +3.70 / 16.2% |
| 2 | `R-HSA-1170546` | Prolactin receptor signaling | 0.575 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +1.04 / 0.5% |
| 3 | `R-HSA-445144` | Signal transduction by L1 | 0.562 | 0.045 (2) | Developmental Biology > Nervous system development > Axon guidance | L3 | +0.82 / 0.2% |
| 4 | `R-HSA-879415` | Advanced glycosylation endproduct receptor signaling | 0.541 | 0.056 (2) | Immune System > Innate Immune System | L2 | +0.31 / 0.1% |
| 5 | `R-HSA-428930` | Thromboxane signalling through TP receptor | 0.524 | 0.000 (0) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.65 / 1.4% |
| 6 | `R-HSA-9634597` | GPER1 signaling | 0.517 | 0.045 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +1.99 / 1.0% |
| 7 | `R-HSA-912526` | Interleukin receptor SHC signaling | 0.514 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +0.21 / 0.1% |
| 8 | `R-HSA-8875656` | MET receptor recycling | 0.512 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +2.37 / 0.8% |
| 9 | `R-HSA-77387` | Insulin receptor recycling | 0.504 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +3.70 / 16.2% |
| 10 | `R-HSA-5654219` | Phospholipase C-mediated cascade: FGFR1 | 0.492 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.63 / 2.9% |

#### 8.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +3.70 | 16.2% | **YES** | `R-HSA-186763` Downstream signal transduction (0.642) |
| 2 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.57 | 3.9% | — | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.466) |
| 3 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.63 | 2.9% | — | `R-HSA-5654219` Phospholipase C-mediated cascade: FGFR1 (0.492) |
| 4 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.65 | 1.4% | — | `R-HSA-428930` Thromboxane signalling through TP receptor (0.524) |
| 5 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.26 | 1.3% | — | `R-HSA-167021` PLC-gamma1 signalling (0.480) |
| 6 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +1.99 | 1.0% | — | `R-HSA-9634597` GPER1 signaling (0.517) |
| 7 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.84 | 0.8% | — | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.382) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +2.37 | 0.8% | — | `R-HSA-8875656` MET receptor recycling (0.512) |
| 9 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs | L3 | +2.33 | 0.7% | — | `R-HSA-9024909` BDNF activates NTRK2 (TRKB) signaling (0.370) |
| 10 | Metabolism > Metabolism of lipids | L2 | +0.99 | 0.7% | — | `R-HSA-1660499` Synthesis of PIPs at the plasma membrane (0.411) |

#### 8.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-186763` | Downstream signal transduction | 0.523 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +3.36 / 12.0% |
| 2 | `R-HSA-445144` | Signal transduction by L1 | 0.468 | 0.045 (2) | Developmental Biology > Nervous system development > Axon guidance | L3 | +0.62 / 0.2% |
| 3 | `R-HSA-1170546` | Prolactin receptor signaling | 0.458 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +0.92 / 0.4% |
| 4 | `R-HSA-879415` | Advanced glycosylation endproduct receptor signaling | 0.450 | 0.056 (2) | Immune System > Innate Immune System | L2 | +0.26 / 0.1% |
| 5 | `R-HSA-9634597` | GPER1 signaling | 0.448 | 0.045 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.30 / 2.1% |
| 6 | `R-HSA-428930` | Thromboxane signalling through TP receptor | 0.443 | 0.000 (0) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.38 / 0.8% |
| 7 | `R-HSA-419408` | Lysosphingolipid and LPA receptors | 0.427 | 0.114 (4) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.86 / 6.0% |
| 8 | `R-HSA-912526` | Interleukin receptor SHC signaling | 0.417 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +0.20 / 0.1% |
| 9 | `R-HSA-434316` | Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion | 0.415 | 0.100 (3) | Metabolism > Integration of energy metabolism | L2 | +1.00 / 0.4% |
| 10 | `R-HSA-8875656` | MET receptor recycling | 0.414 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +2.18 / 1.2% |

#### 8.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +3.36 | 12.0% | **YES** | `R-HSA-186763` Downstream signal transduction (0.523) |
| 2 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.86 | 6.0% | — | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.427) |
| 3 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.37 | 2.5% | — | `R-HSA-5654219` Phospholipase C-mediated cascade: FGFR1 (0.399) |
| 4 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.40 | 2.4% | — | `R-HSA-167021` PLC-gamma1 signalling (0.393) |
| 5 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.30 | 2.1% | — | `R-HSA-9634597` GPER1 signaling (0.448) |
| 6 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +2.18 | 1.2% | — | `R-HSA-8875656` MET receptor recycling (0.414) |
| 7 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs | L3 | +2.09 | 1.1% | — | `R-HSA-9024909` BDNF activates NTRK2 (TRKB) signaling (0.294) |
| 8 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.83 | 1.0% | — | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.330) |
| 9 | Signal Transduction | L1 | +1.50 | 0.8% | — | `R-HSA-5632681` Ligand-receptor interactions (0.355) |
| 10 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.38 | 0.8% | — | `R-HSA-428930` Thromboxane signalling through TP receptor (0.443) |

---

### Pathway 9: Cardiomyocyte signaling converging on titin

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.357` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Muscle contraction`** (`L1`, **`Gene+Name`**) — P_comb=`8.8%`, z=`+3.13`, P_gene=`11.9%`, P_name=`5.3%`
- **Gene Normalization**: `33` Approved HGNC genes matched out of `33` input tokens (100% matched)
- **Branch Agreement & Weights**: `EXACT_AGREE` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.57`, `raw_l1_margin = -0.35`, `max_centroid_cos = 0.254`, `go_modal_share = 0.24`, `go_pairwise_jaccard = 0.0171`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-5674499` Negative feedback regulation of MAPK pathway (Jaccard = `0.114`, Overlap Coef = `0.667`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TTN, NPR1, GUCY1B1, TCAP, GO_P:GO:0006936, NPR2`

#### 9.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.332 | 0.114 (4) | Signal Transduction | L1 | +3.87 / 7.6% |
| 2 | `R-HSA-9652169` | Signaling by MAP2K mutants | 0.311 | 0.088 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.89 / 1.4% |
| 3 | `R-HSA-9010642` | ROBO receptors bind AKAP5 | 0.296 | 0.105 (4) | Developmental Biology > Nervous system development > Axon guidance | L3 | +2.04 / 1.5% |
| 4 | `R-HSA-442720` | CREB1 phosphorylation through the activation of Adenylate Cyclase | 0.280 | 0.093 (4) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +0.75 / 0.5% |
| 5 | `R-HSA-163358` | PKA-mediated phosphorylation of key metabolic factors | 0.274 | 0.086 (3) | Metabolism > Integration of energy metabolism | L2 | +2.23 / 1.8% |
| 6 | `R-HSA-164378` | PKA activation in glucagon signalling | 0.248 | 0.087 (4) | Metabolism > Integration of energy metabolism | L2 | +2.23 / 1.8% |
| 7 | `R-HSA-163615` | PKA activation | 0.248 | 0.082 (4) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.07 / 1.6% |
| 8 | `R-HSA-392517` | Rap1 signalling | 0.243 | 0.089 (4) | Immune System > Adaptive Immune System | L2 | -0.00 / 0.2% |
| 9 | `R-HSA-170968` | Frs2-mediated activation | 0.235 | 0.071 (3) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +0.71 / 0.5% |
| 10 | `R-HSA-6802946` | Signaling by moderate kinase activity BRAF mutants | 0.225 | 0.067 (5) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.89 / 1.4% |

#### 9.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Muscle contraction | L1 | +4.43 | 11.9% | **YES** | `R-HSA-390522` Striated Muscle Contraction (0.207) |
| 2 | Signal Transduction | L1 | +3.87 | 7.6% | — | `R-HSA-5674499` Negative feedback regulation of MAPK pathway (0.332) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.97 | 3.5% | — | `R-HSA-390696` Adrenoceptors (0.210) |
| 4 | Metabolism > Integration of energy metabolism | L2 | +2.23 | 1.8% | — | `R-HSA-163358` PKA-mediated phosphorylation of key metabolic factors (0.274) |
| 5 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.07 | 1.6% | — | `R-HSA-163615` PKA activation (0.248) |
| 6 | Developmental Biology > Nervous system development > Axon guidance | L3 | +2.04 | 1.5% | — | `R-HSA-9010642` ROBO receptors bind AKAP5 (0.296) |
| 7 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +1.94 | 1.4% | — | `R-HSA-9768919` NPAS4 regulates expression of target genes (0.160) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.89 | 1.4% | — | `R-HSA-9652169` Signaling by MAP2K mutants (0.311) |
| 9 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.85 | 1.3% | — | `R-HSA-163615` PKA activation (0.248) |
| 10 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.47 | 0.9% | — | `R-HSA-6804757` Regulation of TP53 Degradation (0.118) |

#### 9.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-390522` | Striated Muscle Contraction | 0.503 | 0.030 (2) | Muscle contraction | L1 | +2.78 / 5.3% |
| 2 | `R-HSA-9733709` | Cardiogenesis | 0.462 | 0.017 (1) | Developmental Biology | L1 | +1.79 / 1.0% |
| 3 | `R-HSA-5576890` | Phase 3 - rapid repolarisation | 0.458 | 0.000 (0) | Muscle contraction | L1 | +2.78 / 5.3% |
| 4 | `R-HSA-210993` | Tie2 Signaling | 0.458 | 0.000 (0) | Hemostasis | L1 | +2.00 / 1.3% |
| 5 | `R-HSA-9856532` | Mechanical load activates signaling by PIEZO1 and integrins in osteocytes | 0.457 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.67 / 0.9% |
| 6 | `R-HSA-201451` | Signaling by BMP | 0.455 | 0.000 (0) | Signal Transduction > Signaling by TGFB family members | L2 | +1.52 / 1.0% |
| 7 | `R-HSA-9931530` | Phosphorylation and nuclear translocation of the CRY:PER:kinase complex | 0.445 | 0.000 (0) | Circadian clock | L1 | +1.66 / 1.0% |
| 8 | `R-HSA-9913351` | Formation of the dystrophin-glycoprotein complex (DGC) | 0.444 | 0.000 (0) | Extracellular matrix organization | L1 | +1.00 / 0.4% |
| 9 | `R-HSA-525793` | Myogenesis | 0.437 | 0.000 (0) | Developmental Biology | L1 | +1.79 / 1.0% |
| 10 | `R-HSA-165160` | PDE3B signalling | 0.434 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +0.55 / 0.2% |

#### 9.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Muscle contraction | L1 | +2.78 | 5.3% | **YES** | `R-HSA-390522` Striated Muscle Contraction (0.503) |
| 2 | Immune System > Innate Immune System | L2 | +2.43 | 1.7% | — | `R-HSA-2730905` Role of LAT2/NTAL/LAB on calcium mobilization (0.400) |
| 3 | Hemostasis | L1 | +2.00 | 1.3% | — | `R-HSA-210993` Tie2 Signaling (0.458) |
| 4 | Developmental Biology | L1 | +1.79 | 1.0% | — | `R-HSA-9733709` Cardiogenesis (0.462) |
| 5 | Signal Transduction > Signaling by TGFB family members | L2 | +1.52 | 1.0% | — | `R-HSA-201451` Signaling by BMP (0.455) |
| 6 | Circadian clock | L1 | +1.66 | 1.0% | — | `R-HSA-9931530` Phosphorylation and nuclear translocation of the CRY:PER:kinase complex (0.445) |
| 7 | Cellular responses to stimuli | L1 | +1.67 | 0.9% | — | `R-HSA-9856532` Mechanical load activates signaling by PIEZO1 and integrins in osteocytes (0.457) |
| 8 | Neuronal System | L1 | +1.41 | 0.6% | — | `R-HSA-112303` Electric Transmission Across Gap Junctions (0.414) |
| 9 | Cell Cycle | L1 | +1.50 | 0.6% | — | `R-HSA-349425` Autodegradation of the E3 ubiquitin ligase COP1 (0.329) |
| 10 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.09 | 0.4% | — | `R-HSA-9818035` NFE2L2 regulating ER-stress associated genes (0.360) |

#### 9.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-390522` | Striated Muscle Contraction | 0.440 | 0.030 (2) | Muscle contraction | L1 | +3.13 / 8.8% |
| 2 | `R-HSA-9733709` | Cardiogenesis | 0.385 | 0.017 (1) | Developmental Biology | L1 | +1.40 / 0.7% |
| 3 | `R-HSA-9634597` | GPER1 signaling | 0.375 | 0.054 (4) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +0.17 / 0.1% |
| 4 | `R-HSA-210993` | Tie2 Signaling | 0.374 | 0.000 (0) | Hemostasis | L1 | +1.35 / 0.6% |
| 5 | `R-HSA-9856532` | Mechanical load activates signaling by PIEZO1 and integrins in osteocytes | 0.371 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.44 / 0.7% |
| 6 | `R-HSA-5576890` | Phase 3 - rapid repolarisation | 0.369 | 0.000 (0) | Muscle contraction | L1 | +3.13 / 8.8% |
| 7 | `R-HSA-201451` | Signaling by BMP | 0.368 | 0.000 (0) | Signal Transduction > Signaling by TGFB family members | L2 | +1.38 / 0.7% |
| 8 | `R-HSA-445355` | Smooth Muscle Contraction | 0.364 | 0.013 (1) | Muscle contraction | L1 | +3.13 / 8.8% |
| 9 | `R-HSA-5687128` | MAPK6/MAPK4 signaling | 0.364 | 0.028 (3) | Signal Transduction | L1 | +1.10 / 0.3% |
| 10 | `R-HSA-525793` | Myogenesis | 0.364 | 0.000 (0) | Developmental Biology | L1 | +1.40 / 0.7% |

#### 9.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Muscle contraction | L1 | +3.13 | 8.8% | **YES** | `R-HSA-390522` Striated Muscle Contraction (0.440) |
| 2 | Immune System > Innate Immune System | L2 | +1.86 | 1.1% | — | `R-HSA-2730905` Role of LAT2/NTAL/LAB on calcium mobilization (0.327) |
| 3 | Signal Transduction > Signaling by TGFB family members | L2 | +1.38 | 0.7% | — | `R-HSA-201451` Signaling by BMP (0.368) |
| 4 | Cellular responses to stimuli | L1 | +1.44 | 0.7% | — | `R-HSA-9856532` Mechanical load activates signaling by PIEZO1 and integrins in osteocytes (0.371) |
| 5 | Developmental Biology | L1 | +1.40 | 0.7% | — | `R-HSA-9733709` Cardiogenesis (0.385) |
| 6 | Hemostasis | L1 | +1.35 | 0.6% | — | `R-HSA-210993` Tie2 Signaling (0.374) |
| 7 | Circadian clock | L1 | +1.14 | 0.5% | — | `R-HSA-9931530` Phosphorylation and nuclear translocation of the CRY:PER:kinase complex (0.361) |
| 8 | Neuronal System | L1 | +1.11 | 0.5% | — | `R-HSA-112303` Electric Transmission Across Gap Junctions (0.329) |
| 9 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +1.19 | 0.4% | — | `R-HSA-8939256` RUNX1 regulates transcription of genes involved in WNT signaling (0.291) |
| 10 | Cell Cycle | L1 | +1.03 | 0.4% | — | `R-HSA-349425` Autodegradation of the E3 ubiquitin ligase COP1 (0.270) |

---

### Pathway 10: Corticotropin releasing hormone signaling

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.145` (cutoffs: `UNFITTABLE < 0.332`, `FIT_CONFIDENT >= 0.879`)
- **Assigned Compartments**: `DISCARDED` (top tentative: `Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins`, Combined Path z = `+2.72`, P_fit = `4.7%`)
- **Gene Normalization**: `93` Approved HGNC genes matched out of `93` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.55`, `raw_l1_margin = -0.24`, `max_centroid_cos = 0.336`, `go_modal_share = 0.42`, `go_pairwise_jaccard = 0.0262`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-418597` G alpha (z) signalling events (Jaccard = `0.093`, Overlap Coef = `0.250`, Shared = `12` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `KRT1, BCL2, FAM:Caspase recruitment domain containing, CTNNB1, RELA, FAM:Caspases`

#### 10.0 Decomposed Coherent Sub-Modules (STRING Physical PPI >= 700 Louvain)

> The full gene set was conservatively gated `UNFITTABLE` (multi-system/broad), but deterministic STRING physical PPI clustering decomposed it into coherent biological sub-modules mapped independently via Branch 1:

| Sub-Module | Genes (n) | Member HGNC Genes | Sub-Module Fitness | Mapped Reactome Compartment (Branch 1 v2) | Depth | P_gene (2D Platt) |
|---:|---:|---|---:|---|---:|---:|
| Mod 1 | 19 | `AKT1, ARRB1, ARRB2, BRAF, ERN1, GRK3, GRK6, HSP90AA1, MAP2K1, MAP3K5, MAPK1, MAPK14, ... (+7 more)` | **FIT_CONFIDENT** (0.954) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | 5.9% |
| Mod 2 | 14 | `CXCL8, GNA11, GNAI1, GNAI2, GNAO1, GNAQ, GNAS, GNB1, GNB2, GNB3, GNB5, IL2, ... (+2 more)` | **FIT_CONFIDENT** (0.987) | Hemostasis > Platelet activation, signaling and aggregation | L2 | 12.9% |
| Mod 3 | 10 | `BCL2, CTNNB1, GSK3B, JUP, NFKB1, NFKBIA, NR4A1, RELA, SP1, TCF4` | **FIT_UNKNOWN** (0.916) | Cell-Cell communication > Cell junction organization > Cell-cell junction organization > Adherens junctions interactions | L4 | 13.9% |
| Mod 4 | 9 | `CREB1, FOS, FOSB, FOSL1, FOSL2, JUNB, JUND, MAPK8, MAPK9` | **FIT_CONFIDENT** (0.996) | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | 7.8% |
| Mod 5 | 4 | `CRH, CRHBP, CRHR1, CRHR2` | **FIT_CONFIDENT** (0.959) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | 54.5% |
| Mod 6 | 4 | `PRKCA, PRKCB, PRKCD, PRKCQ` | **FIT_CONFIDENT** (0.998) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | 8.3% |

#### 10.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-418597` | G alpha (z) signalling events | 0.299 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +1.10 / 0.7% |
| 2 | `R-HSA-456926` | Thrombin signalling through proteinase activated receptors (PARs) | 0.282 | 0.087 (10) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.69 / 1.1% |
| 3 | `R-HSA-450341` | Activation of the AP-1 family of transcription factors | 0.279 | 0.062 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.26 / 1.9% |
| 4 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.279 | 0.073 (8) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.69 / 1.1% |
| 5 | `R-HSA-2871796` | FCERI mediated MAPK activation | 0.261 | 0.059 (7) | Immune System > Innate Immune System | L2 | +2.34 / 2.0% |
| 6 | `R-HSA-9856530` | High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells | 0.259 | 0.065 (10) | Cellular responses to stimuli | L1 | +1.51 / 1.0% |
| 7 | `R-HSA-6802946` | Signaling by moderate kinase activity BRAF mutants | 0.245 | 0.069 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +0.43 / 0.4% |
| 8 | `R-HSA-6802955` | Paradoxical activation of RAF signaling by kinase inactive BRAF | 0.245 | 0.069 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +0.43 / 0.4% |
| 9 | `R-HSA-9649948` | Signaling downstream of RAS mutants | 0.245 | 0.069 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +0.43 / 0.4% |
| 10 | `R-HSA-9656223` | Signaling by RAF1 mutants | 0.245 | 0.071 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +0.43 / 0.4% |

#### 10.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Immune System > Innate Immune System | L2 | +2.34 | 2.0% | — | `R-HSA-2871796` FCERI mediated MAPK activation (0.261) |
| 2 | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +2.32 | 2.0% | — | `R-HSA-194002` Glucocorticoid biosynthesis (0.224) |
| 3 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.26 | 1.9% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.279) |
| 4 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +1.78 | 1.2% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.279) |
| 5 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +1.74 | 1.2% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.279) |
| 6 | Signal Transduction > Signaling by TGFB family members | L2 | +1.74 | 1.2% | — | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.178) |
| 7 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.69 | 1.1% | — | `R-HSA-9634638` Estrogen-dependent nuclear events downstream of ESR-membrane signaling (0.279) |
| 8 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.69 | 1.1% | — | `R-HSA-456926` Thrombin signalling through proteinase activated receptors (PARs) (0.282) |
| 9 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.66 | 1.1% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.182) |
| 10 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +1.61 | 1.1% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.279) |

#### 10.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-982772` | Growth hormone receptor signaling | 0.682 | 0.017 (2) | Immune System > Cytokine Signaling in Immune system | L2 | +3.26 / 7.9% |
| 2 | `R-HSA-9634597` | GPER1 signaling | 0.609 | 0.062 (8) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 / 6.5% |
| 3 | `R-HSA-375281` | Hormone ligand-binding receptors | 0.570 | 0.000 (0) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.19 / 8.8% |
| 4 | `R-HSA-1170546` | Prolactin receptor signaling | 0.562 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +3.26 / 7.9% |
| 5 | `R-HSA-170670` | Adenylate cyclase inhibitory pathway | 0.524 | 0.019 (2) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +0.32 / 0.1% |
| 6 | `R-HSA-5687128` | MAPK6/MAPK4 signaling | 0.522 | 0.000 (0) | Signal Transduction | L1 | +2.72 / 4.2% |
| 7 | `R-HSA-181429` | Serotonin Neurotransmitter Release Cycle | 0.509 | 0.000 (0) | Neuronal System > Transmission across Chemical Synapses | L2 | +0.93 / 0.4% |
| 8 | `R-HSA-9020958` | Interleukin-21 signaling | 0.507 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.84 / 4.5% |
| 9 | `R-HSA-2424491` | DAP12 signaling | 0.504 | 0.017 (2) | Immune System > Innate Immune System | L2 | +1.54 / 0.4% |
| 10 | `R-HSA-170660` | Adenylate cyclase activating pathway | 0.501 | 0.000 (0) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 / 6.5% |

#### 10.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.19 | 8.8% | — | `R-HSA-375281` Hormone ligand-binding receptors (0.570) |
| 2 | Immune System > Cytokine Signaling in Immune system | L2 | +3.26 | 7.9% | — | `R-HSA-982772` Growth hormone receptor signaling (0.682) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 | 6.5% | — | `R-HSA-9634597` GPER1 signaling (0.609) |
| 4 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.84 | 4.5% | — | `R-HSA-9020958` Interleukin-21 signaling (0.507) |
| 5 | Signal Transduction | L1 | +2.72 | 4.2% | — | `R-HSA-5687128` MAPK6/MAPK4 signaling (0.522) |
| 6 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.60 | 1.1% | — | `R-HSA-3371497` HSP90 chaperone cycle for steroid hormone receptors (SHR) in the presence of ligand (0.456) |
| 7 | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.43 | 0.7% | — | `R-HSA-8853659` RET signaling (0.484) |
| 8 | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.28 | 0.4% | — | `R-HSA-193993` Mineralocorticoid biosynthesis (0.499) |
| 9 | Immune System > Innate Immune System | L2 | +1.54 | 0.4% | — | `R-HSA-2424491` DAP12 signaling (0.504) |
| 10 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs | L3 | +1.16 | 0.4% | — | `R-HSA-9024909` BDNF activates NTRK2 (TRKB) signaling (0.438) |

#### 10.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-982772` | Growth hormone receptor signaling | 0.568 | 0.017 (2) | Immune System > Cytokine Signaling in Immune system | L2 | +2.70 / 4.4% |
| 2 | `R-HSA-9634597` | GPER1 signaling | 0.529 | 0.062 (8) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.60 / 4.1% |
| 3 | `R-HSA-1170546` | Prolactin receptor signaling | 0.462 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +2.70 / 4.4% |
| 4 | `R-HSA-375281` | Hormone ligand-binding receptors | 0.460 | 0.000 (0) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.66 / 4.7% |
| 5 | `R-HSA-418597` | G alpha (z) signalling events | 0.455 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.60 / 4.1% |
| 6 | `R-HSA-170670` | Adenylate cyclase inhibitory pathway | 0.443 | 0.019 (2) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +0.25 / 0.1% |
| 7 | `R-HSA-193993` | Mineralocorticoid biosynthesis | 0.437 | 0.031 (3) | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.50 / 0.7% |
| 8 | `R-HSA-5687128` | MAPK6/MAPK4 signaling | 0.434 | 0.000 (0) | Signal Transduction | L1 | +2.33 / 2.8% |
| 9 | `R-HSA-194002` | Glucocorticoid biosynthesis | 0.428 | 0.051 (5) | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.50 / 0.7% |
| 10 | `R-HSA-416482` | G alpha (12/13) signalling events | 0.428 | 0.030 (5) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.60 / 4.1% |

#### 10.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.72 | 4.7% | — | `R-HSA-6785807` Interleukin-4 and Interleukin-13 signaling (0.424) |
| 2 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.66 | 4.7% | — | `R-HSA-375281` Hormone ligand-binding receptors (0.460) |
| 3 | Immune System > Cytokine Signaling in Immune system | L2 | +2.70 | 4.4% | — | `R-HSA-982772` Growth hormone receptor signaling (0.568) |
| 4 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.60 | 4.1% | — | `R-HSA-9634597` GPER1 signaling (0.529) |
| 5 | Signal Transduction | L1 | +2.33 | 2.8% | — | `R-HSA-5687128` MAPK6/MAPK4 signaling (0.434) |
| 6 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.61 | 1.1% | — | `R-HSA-3371497` HSP90 chaperone cycle for steroid hormone receptors (SHR) in the presence of ligand (0.381) |
| 7 | Immune System > Innate Immune System | L2 | +1.71 | 0.8% | — | `R-HSA-2424491` DAP12 signaling (0.427) |
| 8 | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +1.50 | 0.7% | — | `R-HSA-193993` Mineralocorticoid biosynthesis (0.437) |
| 9 | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.16 | 0.5% | — | `R-HSA-8853659` RET signaling (0.412) |
| 10 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.09 | 0.4% | — | `R-HSA-199920` CREB phosphorylation (0.395) |

---

