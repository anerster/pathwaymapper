# PathwayMapper v2 — Automated Reactome Hierarchy Mapping Report

- **Generated**: 2026-12-07 13:04
- **Input CSV**: `/home/aner/GoogleDrive/Obsidianer2/AI engineer course/pathwaymapper/reports/wikipathways_10_sample.csv`
- **Architecture**: Transparent Native Multi-Label Dual-Branch Late Fusion (Branch 1: HGNC + `gene_group` + Human GO OvR `LinearSVC` Path Fusion | Branch 2: `SapBERT` + Epoch-6 PK-LoRA OvR `LinearSVC` Path Fusion | 2D Platt Sigmoid Calibration | Zero black-box LLMs)
- **Assignment Mode**: `NATIVE MULTI-LABEL (max=3, tau=0.40, Branch-Split Rescue ON)`
- **Fitness Gate Mode**: `STANDARD (95% cal. random TPR)` calibrated on Tier-1 Reactome-Pool random gene lists (`models/fitness_thresholds.json`)

---

## 1. Executive Summary

| Metric | Count | Share |
|---|---:|---:|
| **Total Input Pathways** | 10 | 100.0% |
| **Fitted — Confident (`FIT_CONFIDENT`)** | 2 | 20.0% |
| **Fitted — Uncertain / Review (`FIT_UNKNOWN`)** | 5 | 50.0% |
| **Multi-Label Fitted (`>= 2` Compartments)** | 2 | 20.0% |
| **Discarded — Out-of-Hierarchy (`UNFITTABLE`)** | 3 | 30.0% |
| Missing / Unannotated `pathway_name` (Gene-Only Fallback) | 0 | 0.0% |
| Redundancy Alerts (`REDUNDANT_HIGH` / `OVERLAP_MODERATE`) | 0 / 1 | 10.0% |

### Summary Table — All Input Pathways

| # | Input Pathway Name | Genes (HGNC) | Fitness Status | Fitness Score | Branch Agreement | Redundancy | Assigned Adaptive M=10 Compartment(s) | Top-1 P_fit | Weights (G / N) |
|---:|---|---:|---|---:|---|---|---|---:|---|
| 1 | Lung pathology of COVID 19 | 20/20 | **FIT_UNKNOWN** | 0.983 | BRANCH_SPLIT_RESCUED | UNIQUE (J=0.16) | [1] Disease > Infectious disease > Viral Infection Pathways [Name-Driven] ; [2] Immune System > Innate Immune System [Gene-Driven] | 37.8% | 0.21 / 0.79 |
| 2 | Cardiac progenitor differentiation | 53/53 | **FIT_CONFIDENT** | 0.960 | SAME_DOMAIN_AGREE | UNIQUE (J=0.11) | Developmental Biology [Name-Driven] | 76.5% | 0.21 / 0.79 |
| 3 | Vitamin B12 metabolism | 54/54 | **UNFITTABLE** | 0.072 | EXACT_AGREE | UNIQUE (J=0.07) | DISCARDED (top tentative: Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors) | 96.7% | 0.22 / 0.78 |
| 4 | Kleefstra syndrome | 29/29 | **FIT_UNKNOWN** | 0.980 | BRANCH_CONFLICT | UNIQUE (J=0.29) | Chromatin organization [Gene-Driven] | 7.2% | 0.21 / 0.79 |
| 5 | 4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression | 25/25 | **FIT_UNKNOWN** | 0.808 | BRANCH_SPLIT_RESCUED | **OVERLAP_MODERATE** (J=0.23) | [1] Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway [Name-Driven] ; [2] Signal Transduction [Gene-Driven] | 20.1% | 0.21 / 0.79 |
| 6 | Hypothesized pathways in pathogenesis of cardiovascular disease | 25/25 | **FIT_UNKNOWN** | 0.538 | BRANCH_CONFLICT | UNIQUE (J=0.15) | Disease > Diseases of signal transduction by growth factor receptors and second messengers [Gene-Driven] | 13.4% | 0.21 / 0.79 |
| 7 | Photodynamic therapy induced AP 1 survival signaling | 51/51 | **FIT_UNKNOWN** | 0.364 | BRANCH_CONFLICT | UNIQUE (J=0.11) | Cellular responses to stimuli > Cellular responses to stress [Fused] | 3.1% | 0.21 / 0.79 |
| 8 | S1P receptor signal transduction | 25/25 | **FIT_CONFIDENT** | 0.945 | SAME_DOMAIN_AGREE | UNIQUE (J=0.12) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) [Fused] | 11.8% | 0.21 / 0.79 |
| 9 | Cardiomyocyte signaling converging on titin | 33/33 | **UNFITTABLE** | 0.128 | BRANCH_CONFLICT | UNIQUE (J=0.11) | DISCARDED (top tentative: Muscle contraction) | 29.0% | 0.22 / 0.78 |
| 10 | Corticotropin releasing hormone signaling | 93/93 | **UNFITTABLE** | 0.103 | BRANCH_CONFLICT | UNIQUE (J=0.09) | DISCARDED (top tentative: Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors)) | 11.4% | 0.21 / 0.79 |

### Mapped Level-1 Reactome Domain Distribution (All Assigned Compartments)

| Reactome Level-1 Domain | Assigned Compartment Hits |
|---|---:|
| Disease | 2 |
| Signal Transduction | 2 |
| Immune System | 1 |
| Developmental Biology | 1 |
| Chromatin organization | 1 |
| Gene expression (Transcription) | 1 |
| Cellular responses to stimuli | 1 |

### Metric & Parameter Guide

| Parameter | Meaning | Typical Range | Higher Value Means | Lower Value Means |
|---|---|---|---|---|
| **`Fitness`** | Calibrated biological validity score from the 8-signal Fitness Gate (raw margins, centroid cosine, max Jaccard, GO-BP coherence, gene count, domain agreement). | `0.000 – 1.000` | Coherent Reactome-like pathway (>= CONFIDENT cutoff + domain agree -> FIT_CONFIDENT). | Diffuse, multi-system, or random gene list (< UNFITTABLE cutoff -> discarded). |
| **`W (G/N)`** | Dynamic late-fusion weights (w_gene / w_name) for Branch 1 (genes) vs. Branch 2 (pathway name); always sums to 1.00. | `0.00 – 1.00 each` | Higher G (1.00/0.00 if unnamed) = genes lead; higher N (~0.21/0.79) = SapBERT name semantics lead. | Lower branch weight = less decisive margin gap or branch bypassed. |
| **`Path z`** | Row-standardized hierarchical path margin (z_path) across all 123 Adaptive M=10 compartments (combining L1–L3 ancestor + leaf margins). | `~ -2.0 to +8.0+` | Compartment + ancestors stand many standard deviations above the other 122 compartments. | Near 0 = average compartment; negative = worse fit than typical Reactome compartments. |
| **`P_fit`** | Independent calibrated membership probability from the 2D Platt sigmoid (z_path + un-standardized raw_leaf); does not sum to 100% across compartments. | `0.0% – 100.0%` | Strong compartment membership (>= 40% assigns multi-label; >= 50% gene / >= 45% name triggers Split Rescue). | Weak relative or absolute fit; unlikely to belong to this compartment even if ranked #1. |
| **`Top1 P`** | Fused P_fit probability of the #1 highest-ranked combined Adaptive M=10 compartment in the Executive Summary table. | `0.0% – 100.0%` | High confidence in the top fused placement (typically when both branches agree). | Lower fused confidence, often due to branch disagreement (e.g., BRANCH_CONFLICT or Split Rescue). |
| **`M=10 Fit (z / P)`** | Path z and P_fit of the Adaptive M=10 compartment that a listed Top-10 reference Reactome pathway belongs to. | `z / 0–100%` | Both the reference pathway and its parent M=10 compartment strongly fit the input. | Local gene/name overlap with that pathway, but its broader M=10 compartment fits weakly. |
| **`Bio-Cos`** | Cosine similarity vs. a Reactome pathway in Branch 1's unit-normalized bio-enriched TF-IDF space (HGNC genes + HGNC protein families + Human GO). | `0.000 – 1.000` | Strong shared biology across genes, paralog families, and/or GO biological processes. | Little shared gene, protein-family, or GO functional signature with that reference pathway. |

---

## 2. Detailed Per-Pathway Profiles (Top-10 Per Branch + Adaptive M=10 Compartment Fitting)

### Pathway 1: Lung pathology of COVID 19

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.983` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Adaptive M=10 Compartments (`2`)**:
  - `[1]` **`Disease > Infectious disease > Viral Infection Pathways`** (`L3`, **`Name-Driven`**) — P_comb=`37.8%`, z=`+3.22`, P_gene=`1.2%`, P_name=`52.8%`
  - `[2]` **`Immune System > Innate Immune System`** (`L2`, **`Gene-Driven`**) — P_comb=`0.1%`, z=`+0.77`, P_gene=`56.6%`, P_name=`0.0%`
- **Gene Normalization**: `20` Approved HGNC genes matched out of `20` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_SPLIT_RESCUED` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.04`, `raw_l1_margin = +0.20`, `max_centroid_cos = 0.379`, `go_modal_share = 0.60`, `go_pairwise_jaccard = 0.0870`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-918233` TRAF3-dependent IRF activation pathway (Jaccard = `0.156`, Overlap Coef = `0.294`, Shared = `5` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `IRF3, TBK1, FAM:Caspase recruitment domain containing, IL1B, STING1, MAVS`

#### 1.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-6783783` | Interleukin-10 signaling | 0.387 | 0.117 (7) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.98 / 4.3% |
| 2 | `R-HSA-448706` | Interleukin-1 processing | 0.340 | 0.115 (3) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.98 / 4.3% |
| 3 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.333 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.85 / 0.9% |
| 4 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.328 | 0.098 (4) | Developmental Biology > Developmental Cell Lineages | L2 | +1.18 / 0.9% |
| 5 | `R-HSA-918233` | TRAF3-dependent IRF activation pathway | 0.317 | 0.156 (5) | Immune System > Innate Immune System | L2 | +5.89 / 56.6% |
| 6 | `R-HSA-3249367` | STAT6-mediated induction of chemokines | 0.289 | 0.095 (2) | Immune System > Innate Immune System | L2 | +5.89 / 56.6% |
| 7 | `R-HSA-9960525` | CASP5-mediated substrate cleavage | 0.289 | 0.087 (2) | Immune System > Innate Immune System | L2 | +5.89 / 56.6% |
| 8 | `R-HSA-9960519` | CASP4-mediated substrate cleavage | 0.288 | 0.087 (2) | Immune System > Innate Immune System | L2 | +5.89 / 56.6% |
| 9 | `R-HSA-5660668` | CLEC7A/inflammasome pathway | 0.284 | 0.083 (2) | Immune System > Innate Immune System | L2 | +5.89 / 56.6% |
| 10 | `R-HSA-5602410` | TLR3 deficiency - HSE | 0.278 | 0.050 (1) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.72 / 4.0% |

#### 1.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Immune System > Innate Immune System | L2 | +5.89 | 56.6% | **YES** | `R-HSA-918233` TRAF3-dependent IRF activation pathway (0.317) |
| 2 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.98 | 4.3% | — | `R-HSA-6783783` Interleukin-10 signaling (0.387) |
| 3 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.72 | 4.0% | — | `R-HSA-5602410` TLR3 deficiency - HSE (0.278) |
| 4 | Disease > Infectious disease > Viral Infection Pathways | L3 | +1.91 | 1.2% | **YES** | `R-HSA-9920588` Dengue virus activates/modulates innate and adaptive immune responses (0.212) |
| 5 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +2.69 | 1.2% | — | `R-HSA-1679131` Trafficking and processing of endosomal TLR (0.229) |
| 6 | Signal Transduction | L1 | +1.42 | 1.0% | — | `R-HSA-5626978` TNFR1-mediated ceramide production (0.212) |
| 7 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.85 | 0.9% | — | `R-HSA-9692916` SARS-CoV-1 activates/modulates innate immune responses (0.333) |
| 8 | Developmental Biology > Developmental Cell Lineages | L2 | +1.18 | 0.9% | — | `R-HSA-9968734` Differentiation of Circulating Monocytes (0.328) |
| 9 | Developmental Biology | L1 | +1.16 | 0.8% | — | `R-HSA-9942503` Differentiation of naive CD4+ T cells to T helper 1 cells (Th1 cells) (0.241) |
| 10 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +2.01 | 0.7% | — | `R-HSA-975110` TRAF6 mediated IRF7 activation in TLR7/8 or 9 signaling (0.187) |

#### 1.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9754560` | SARS-CoV-2 modulates autophagy | 0.739 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |
| 2 | `R-HSA-9705671` | SARS-CoV-2 activates/modulates innate and adaptive immune responses | 0.704 | 0.055 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |
| 3 | `R-HSA-9833109` | Evasion by RSV of host interferon responses | 0.701 | 0.080 (4) | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.58 / 52.8% |
| 4 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.693 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |
| 5 | `R-HSA-9692913` | SARS-CoV-1-mediated effects on programmed cell death | 0.683 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |
| 6 | `R-HSA-168277` | Influenza Virus Induced Apoptosis | 0.680 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +3.08 / 1.9% |
| 7 | `R-HSA-9754678` | SARS-CoV-2 modulates host translation machinery | 0.671 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |
| 8 | `R-HSA-9735871` | SARS-CoV-1 targets host intracellular signalling and regulatory pathways | 0.671 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |
| 9 | `R-HSA-9679191` | Potential therapeutics for SARS | 0.670 | 0.017 (2) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |
| 10 | `R-HSA-9755779` | SARS-CoV-2 targets host intracellular signalling and regulatory pathways | 0.665 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 / 48.2% |

#### 1.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.58 | 52.8% | **YES** | `R-HSA-9833109` Evasion by RSV of host interferon responses (0.701) |
| 2 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.90 | 48.2% | — | `R-HSA-9754560` SARS-CoV-2 modulates autophagy (0.739) |
| 3 | Disease > Diseases of metabolism | L2 | +2.14 | 2.5% | — | `R-HSA-9956551` OTC leader sequence variants cause OTC deficiency (0.463) |
| 4 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +3.08 | 1.9% | — | `R-HSA-168277` Influenza Virus Induced Apoptosis (0.680) |
| 5 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.03 | 1.7% | — | `R-HSA-5658034` HHAT G278V doesn't palmitoylate Hh-Np (0.494) |
| 6 | Disease > Infectious disease > Bacterial Infection Pathways > Uptake and actions of bacterial toxins | L4 | +2.21 | 1.3% | — | `R-HSA-8942233` Intestinal infectious diseases (0.491) |
| 7 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +2.08 | 0.7% | — | `R-HSA-9639775` Antimicrobial action and antimicrobial resistance in Mtb (0.500) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by ERBB2 in Cancer | L3 | +1.44 | 0.6% | — | `R-HSA-9665250` Resistance of ERBB2 KD mutants to AEE788 (0.456) |
| 9 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.47 | 0.5% | — | `R-HSA-5619045` Defective SLC34A2 causes pulmonary alveolar microlithiasis (PALM) (0.509) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.40 | 0.5% | — | `R-HSA-5467348` Truncations of AMER1 destabilize the destruction complex (0.475) |

#### 1.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.617 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |
| 2 | `R-HSA-9705671` | SARS-CoV-2 activates/modulates innate and adaptive immune responses | 0.606 | 0.055 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |
| 3 | `R-HSA-9833109` | Evasion by RSV of host interferon responses | 0.597 | 0.080 (4) | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.22 / 37.8% |
| 4 | `R-HSA-9754560` | SARS-CoV-2 modulates autophagy | 0.586 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |
| 5 | `R-HSA-9679191` | Potential therapeutics for SARS | 0.555 | 0.017 (2) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |
| 6 | `R-HSA-9692913` | SARS-CoV-1-mediated effects on programmed cell death | 0.549 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |
| 7 | `R-HSA-168277` | Influenza Virus Induced Apoptosis | 0.545 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.70 / 1.5% |
| 8 | `R-HSA-9735871` | SARS-CoV-1 targets host intracellular signalling and regulatory pathways | 0.540 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |
| 9 | `R-HSA-9755779` | SARS-CoV-2 targets host intracellular signalling and regulatory pathways | 0.533 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |
| 10 | `R-HSA-9754678` | SARS-CoV-2 modulates host translation machinery | 0.533 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 / 33.3% |

#### 1.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.22 | 37.8% | **YES** | `R-HSA-9833109` Evasion by RSV of host interferon responses (0.597) |
| 2 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.47 | 33.3% | — | `R-HSA-9692916` SARS-CoV-1 activates/modulates innate immune responses (0.617) |
| 3 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.70 | 1.5% | — | `R-HSA-168277` Influenza Virus Induced Apoptosis (0.545) |
| 4 | Disease > Diseases of metabolism | L2 | +1.76 | 1.4% | — | `R-HSA-9956551` OTC leader sequence variants cause OTC deficiency (0.365) |
| 5 | Disease > Infectious disease > Bacterial Infection Pathways > Uptake and actions of bacterial toxins | L4 | +1.89 | 0.9% | — | `R-HSA-8942233` Intestinal infectious diseases (0.389) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.59 | 0.9% | — | `R-HSA-5658034` HHAT G278V doesn't palmitoylate Hh-Np (0.392) |
| 7 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +1.81 | 0.6% | — | `R-HSA-9639775` Antimicrobial action and antimicrobial resistance in Mtb (0.394) |
| 8 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.42 | 0.3% | — | `R-HSA-9824856` Defective regulation of TLR7 by endogenous ligand (0.420) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.13 | 0.3% | — | `R-HSA-5467348` Truncations of AMER1 destabilize the destruction complex (0.380) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by ERBB2 in Cancer | L3 | +1.08 | 0.3% | — | `R-HSA-9665250` Resistance of ERBB2 KD mutants to AEE788 (0.368) |

---

### Pathway 2: Cardiac progenitor differentiation

- **Decision**: **`FIT_CONFIDENT`** | **Fitness Score**: `0.960` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Developmental Biology`** (`L1`, **`Name-Driven`**) — P_comb=`76.5%`, z=`+4.13`, P_gene=`13.9%`, P_name=`72.3%`
- **Gene Normalization**: `53` Approved HGNC genes matched out of `53` input tokens (100% matched)
- **Branch Agreement & Weights**: `SAME_DOMAIN_AGREE` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.28`, `raw_l1_margin = +0.51`, `max_centroid_cos = 0.406`, `go_modal_share = 0.45`, `go_pairwise_jaccard = 0.0270`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9733709` Cardiogenesis (Jaccard = `0.111`, Overlap Coef = `0.296`, Shared = `8` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TBXT, BMP4, SOX1, FAM:T-box transcription factors, MIXL1, GATA4`

#### 2.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.328 | 0.111 (8) | Developmental Biology | L1 | +4.28 / 13.9% |
| 2 | `R-HSA-9823730` | Formation of definitive endoderm | 0.297 | 0.095 (6) | Developmental Biology > Gastrulation | L2 | +5.03 / 28.0% |
| 3 | `R-HSA-9754189` | Germ layer formation at gastrulation | 0.292 | 0.094 (6) | Developmental Biology > Gastrulation | L2 | +5.03 / 28.0% |
| 4 | `R-HSA-9827857` | Specification of primordial germ cells | 0.289 | 0.083 (5) | Reproduction | L1 | +1.45 / 1.0% |
| 5 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.257 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +2.12 / 1.2% |
| 6 | `R-HSA-2892245` | POU5F1 (OCT4), SOX2, NANOG repress genes related to differentiation | 0.249 | 0.057 (3) | Developmental Biology | L1 | +4.28 / 13.9% |
| 7 | `R-HSA-9834899` | Specification of the neural plate border | 0.247 | 0.061 (4) | Developmental Biology > Gastrulation | L2 | +5.03 / 28.0% |
| 8 | `R-HSA-9823739` | Formation of the anterior neural plate | 0.244 | 0.085 (5) | Developmental Biology > Gastrulation | L2 | +5.03 / 28.0% |
| 9 | `R-HSA-9758920` | Formation of lateral plate mesoderm | 0.214 | 0.036 (2) | Developmental Biology > Gastrulation | L2 | +5.03 / 28.0% |
| 10 | `R-HSA-9832991` | Formation of the posterior neural plate | 0.211 | 0.050 (3) | Developmental Biology > Gastrulation | L2 | +5.03 / 28.0% |

#### 2.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Developmental Biology > Gastrulation | L2 | +5.03 | 28.0% | — | `R-HSA-9823730` Formation of definitive endoderm (0.297) |
| 2 | Developmental Biology | L1 | +4.28 | 13.9% | **YES** | `R-HSA-9733709` Cardiogenesis (0.328) |
| 3 | Muscle contraction | L1 | +3.08 | 4.6% | — | `R-HSA-390522` Striated Muscle Contraction (0.199) |
| 4 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.44 | 3.3% | — | `R-HSA-2428933` SHC-related events triggered by IGF1R (0.183) |
| 5 | Metabolism of proteins | L1 | +2.55 | 2.8% | — | `R-HSA-400511` Synthesis, secretion, and inactivation of Glucose-dependent Insulinotropic Polypeptide (GIP) (0.210) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.76 | 1.2% | — | `R-HSA-9669921` KIT mutants bind TKIs (0.163) |
| 7 | Developmental Biology > Developmental Cell Lineages | L2 | +2.12 | 1.2% | — | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.257) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.24 | 1.1% | — | `R-HSA-2219530` Constitutive Signaling by Aberrant PI3K in Cancer (0.179) |
| 9 | Reproduction | L1 | +1.45 | 1.0% | — | `R-HSA-9827857` Specification of primordial germ cells (0.289) |
| 10 | Signal Transduction > Signaling by TGFB family members | L2 | +1.33 | 0.9% | — | `R-HSA-201451` Signaling by BMP (0.181) |

#### 2.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.812 | 0.111 (8) | Developmental Biology | L1 | +4.09 / 72.3% |
| 2 | `R-HSA-525793` | Myogenesis | 0.727 | 0.025 (2) | Developmental Biology | L1 | +4.09 / 72.3% |
| 3 | `R-HSA-9761174` | Formation of intermediate mesoderm | 0.722 | 0.034 (2) | Developmental Biology > Gastrulation | L2 | +2.68 / 4.4% |
| 4 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.699 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +3.54 / 36.5% |
| 5 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.685 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.54 / 36.5% |
| 6 | `R-HSA-9938206` | Developmental Lineage of Mammary Stem Cells | 0.674 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.54 / 36.5% |
| 7 | `R-HSA-9796292` | Formation of axial mesoderm | 0.673 | 0.031 (2) | Developmental Biology > Gastrulation | L2 | +2.68 / 4.4% |
| 8 | `R-HSA-9758920` | Formation of lateral plate mesoderm | 0.673 | 0.036 (2) | Developmental Biology > Gastrulation | L2 | +2.68 / 4.4% |
| 9 | `R-HSA-9927432` | Developmental Lineage of Mammary Gland Myoepithelial Cells | 0.672 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.54 / 36.5% |
| 10 | `R-HSA-9981148` | Developmental Lineage of Pancreatic Endocrine Mid Progenitor Cells | 0.670 | 0.012 (1) | Developmental Biology > Developmental Cell Lineages | L2 | +3.54 / 36.5% |

#### 2.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Developmental Biology | L1 | +4.09 | 72.3% | **YES** | `R-HSA-9733709` Cardiogenesis (0.812) |
| 2 | Developmental Biology > Developmental Cell Lineages | L2 | +3.54 | 36.5% | — | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.699) |
| 3 | Developmental Biology > Gastrulation | L2 | +2.68 | 4.4% | — | `R-HSA-9761174` Formation of intermediate mesoderm (0.722) |
| 4 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +2.00 | 2.6% | — | `R-HSA-9733458` Induction of Cell-Cell Fusion (0.600) |
| 5 | Signal Transduction > Signaling by TGFB family members | L2 | +1.66 | 1.3% | — | `R-HSA-201451` Signaling by BMP (0.612) |
| 6 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.58 | 1.1% | — | `R-HSA-139910` Activation of BMF and translocation to mitochondria (0.601) |
| 7 | Metabolism of proteins | L1 | +1.70 | 1.0% | — | `R-HSA-2022377` Metabolism of Angiotensinogen to Angiotensins (0.511) |
| 8 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.30 | 0.8% | — | `R-HSA-209563` Axonal growth stimulation (0.499) |
| 9 | Signal Transduction > Signaling by NOTCH | L2 | +1.35 | 0.5% | — | `R-HSA-1912399` Pre-NOTCH Processing in the Endoplasmic Reticulum (0.505) |
| 10 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.13 | 0.4% | — | `R-HSA-2559582` Senescence-Associated Secretory Phenotype (SASP) (0.523) |

#### 2.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.709 | 0.111 (8) | Developmental Biology | L1 | +4.13 / 76.5% |
| 2 | `R-HSA-9761174` | Formation of intermediate mesoderm | 0.606 | 0.034 (2) | Developmental Biology > Gastrulation | L2 | +3.18 / 13.5% |
| 3 | `R-HSA-525793` | Myogenesis | 0.606 | 0.025 (2) | Developmental Biology | L1 | +4.13 / 76.5% |
| 4 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.605 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +3.23 / 26.2% |
| 5 | `R-HSA-9758920` | Formation of lateral plate mesoderm | 0.575 | 0.036 (2) | Developmental Biology > Gastrulation | L2 | +3.18 / 13.5% |
| 6 | `R-HSA-9796292` | Formation of axial mesoderm | 0.564 | 0.031 (2) | Developmental Biology > Gastrulation | L2 | +3.18 / 13.5% |
| 7 | `R-HSA-9823730` | Formation of definitive endoderm | 0.562 | 0.095 (6) | Developmental Biology > Gastrulation | L2 | +3.18 / 13.5% |
| 8 | `R-HSA-9834899` | Specification of the neural plate border | 0.556 | 0.061 (4) | Developmental Biology > Gastrulation | L2 | +3.18 / 13.5% |
| 9 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.555 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.23 / 26.2% |
| 10 | `R-HSA-9938206` | Developmental Lineage of Mammary Stem Cells | 0.550 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.23 / 26.2% |

#### 2.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Developmental Biology | L1 | +4.13 | 76.5% | **YES** | `R-HSA-9733709` Cardiogenesis (0.709) |
| 2 | Developmental Biology > Developmental Cell Lineages | L2 | +3.23 | 26.2% | — | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.605) |
| 3 | Developmental Biology > Gastrulation | L2 | +3.18 | 13.5% | — | `R-HSA-9761174` Formation of intermediate mesoderm (0.606) |
| 4 | Metabolism of proteins | L1 | +1.88 | 1.5% | — | `R-HSA-2022377` Metabolism of Angiotensinogen to Angiotensins (0.420) |
| 5 | Signal Transduction > Signaling by TGFB family members | L2 | +1.59 | 1.3% | — | `R-HSA-201451` Signaling by BMP (0.520) |
| 6 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.44 | 1.1% | — | `R-HSA-9733458` Induction of Cell-Cell Fusion (0.476) |
| 7 | Muscle contraction | L1 | +1.59 | 0.7% | — | `R-HSA-390522` Striated Muscle Contraction (0.460) |
| 8 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.14 | 0.5% | — | `R-HSA-139910` Activation of BMF and translocation to mitochondria (0.478) |
| 9 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.06 | 0.5% | — | `R-HSA-209563` Axonal growth stimulation (0.402) |
| 10 | Extracellular matrix organization | L1 | +1.32 | 0.5% | — | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.494) |

---

### Pathway 3: Vitamin B12 metabolism

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.072` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Compartments**: `DISCARDED` (top tentative: `Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors`, Combined Path z = `+4.69`, P_fit = `96.7%`)
- **Gene Normalization**: `54` Approved HGNC genes matched out of `54` input tokens (100% matched)
- **Branch Agreement & Weights**: `EXACT_AGREE` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.67`, `raw_l1_margin = -0.61`, `max_centroid_cos = 0.306`, `go_modal_share = 0.20`, `go_pairwise_jaccard = 0.0148`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9759218` Cobalamin (Cbl) metabolism (Jaccard = `0.070`, Overlap Coef = `0.571`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TCN1, MMAB, LRP2, MTHFR, SHMT2, FAM:Flavoproteins`

#### 3.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-8964026` | Chylomicron clearance | 0.270 | 0.054 (3) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +2.69 / 3.3% |
| 2 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.261 | 0.068 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +1.19 / 0.7% |
| 3 | `R-HSA-8964011` | HDL clearance | 0.254 | 0.054 (3) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +2.69 / 3.3% |
| 4 | `R-HSA-5682113` | Defective ABCA1 causes TGD | 0.254 | 0.037 (2) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | -0.96 / 0.1% |
| 5 | `R-HSA-6783783` | Interleukin-10 signaling | 0.249 | 0.063 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.25 / 1.9% |
| 6 | `R-HSA-448706` | Interleukin-1 processing | 0.249 | 0.068 (4) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.25 / 1.9% |
| 7 | `R-HSA-381426` | Regulation of Insulin-like Growth Factor (IGF) transport and uptake by Insulin-like Growth Factor Binding Proteins (IGFBPs) | 0.248 | 0.053 (9) | Metabolism of proteins | L1 | +1.99 / 1.4% |
| 8 | `R-HSA-3000471` | Scavenging by Class B Receptors | 0.240 | 0.067 (4) | Vesicle-mediated transport | L1 | +1.95 / 1.4% |
| 9 | `R-HSA-9936686` | Aggregated β-amyloid interacts with fibrinogen | 0.239 | 0.055 (3) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | +0.50 / 0.5% |
| 10 | `R-HSA-2168880` | Scavenging of heme from plasma | 0.236 | 0.063 (4) | Vesicle-mediated transport | L1 | +1.95 / 1.4% |

#### 3.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +2.94 | 3.5% | — | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.223) |
| 2 | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +2.69 | 3.3% | — | `R-HSA-8964026` Chylomicron clearance (0.270) |
| 3 | Hemostasis | L1 | +2.40 | 2.1% | — | `R-HSA-9769733` Fibrin formation (0.214) |
| 4 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.25 | 1.9% | — | `R-HSA-6783783` Interleukin-10 signaling (0.249) |
| 5 | Immune System > Innate Immune System | L2 | +1.98 | 1.6% | — | `R-HSA-5660668` CLEC7A/inflammasome pathway (0.220) |
| 6 | Metabolism of proteins | L1 | +1.99 | 1.4% | — | `R-HSA-381426` Regulation of Insulin-like Growth Factor (IGF) transport and uptake by Insulin-like Growth Factor Binding Proteins (IGFBPs) (0.248) |
| 7 | Metabolism > Metabolism of amino acids and derivatives | L2 | +1.97 | 1.4% | — | `R-HSA-1614603` Cysteine formation from homocysteine (0.207) |
| 8 | Vesicle-mediated transport | L1 | +1.95 | 1.4% | — | `R-HSA-3000471` Scavenging by Class B Receptors (0.240) |
| 9 | Disease > Diseases of metabolism > Defects in vitamin and cofactor metabolism > Defects in cobalamin (B12) metabolism | L4 | +1.06 | 1.2% | — | `R-HSA-3359467` Defective MTRR causes HMAE (0.200) |
| 10 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.56 | 1.1% | — | `R-HSA-9707616` Heme signaling (0.156) |

#### 3.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9759218` | Cobalamin (Cbl) metabolism | 0.938 | 0.070 (4) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 2 | `R-HSA-9758881` | Uptake of dietary cobalamins into enterocytes | 0.857 | 0.049 (3) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 3 | `R-HSA-196819` | Vitamin B1 (thiamin) metabolism | 0.855 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 4 | `R-HSA-196757` | Metabolism of folate and pterines | 0.815 | 0.029 (2) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 5 | `R-HSA-196780` | Biotin transport and metabolism | 0.807 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 6 | `R-HSA-196843` | Vitamin B2 (riboflavin) metabolism | 0.801 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 7 | `R-HSA-6806664` | Metabolism of vitamin K | 0.741 | 0.000 (0) | Metabolism | L1 | +1.34 / 0.5% |
| 8 | `R-HSA-196807` | Nicotinate metabolism | 0.736 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 9 | `R-HSA-196836` | Vitamin C (ascorbate) metabolism | 0.720 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |
| 10 | `R-HSA-947581` | Molybdenum cofactor biosynthesis | 0.707 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 / 98.8% |

#### 3.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.19 | 98.8% | — | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.938) |
| 2 | Metabolism > Metabolism of amino acids and derivatives | L2 | +3.19 | 19.0% | — | `R-HSA-2408550` Metabolism of ingested H2SeO4 and H2SeO3 into H2Se (0.703) |
| 3 | Metabolism > Biological oxidations > Phase I - Functionalization of compounds | L3 | +2.09 | 1.2% | — | `R-HSA-211916` Vitamins (0.613) |
| 4 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives | L2 | +1.98 | 0.6% | — | `R-HSA-9033807` ABO blood group biosynthesis (0.567) |
| 5 | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.10 | 0.5% | — | `R-HSA-437239` Recycling pathway of L1 (0.472) |
| 6 | Metabolism | L1 | +1.34 | 0.5% | — | `R-HSA-6806664` Metabolism of vitamin K (0.741) |
| 7 | Metabolism > Aerobic respiration and respiratory electron transport | L2 | +1.94 | 0.5% | — | `R-HSA-9854311` Maturation of TCA enzymes and regulation of TCA cycle (0.632) |
| 8 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives > Glycosaminoglycan metabolism | L3 | +1.79 | 0.5% | — | `R-HSA-174362` Transport and metabolism of PAPS (0.583) |
| 9 | Transport of small molecules > SLC-mediated transmembrane transport | L2 | +1.14 | 0.4% | — | `R-HSA-433692` Proton-coupled monocarboxylate transport (0.566) |
| 10 | Metabolism > Metabolism of lipids > Fatty acid metabolism | L3 | +1.32 | 0.4% | — | `R-HSA-2046105` Linoleic acid (LA) metabolism (0.629) |

#### 3.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9759218` | Cobalamin (Cbl) metabolism | 0.778 | 0.070 (4) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |
| 2 | `R-HSA-9758881` | Uptake of dietary cobalamins into enterocytes | 0.699 | 0.049 (3) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |
| 3 | `R-HSA-196819` | Vitamin B1 (thiamin) metabolism | 0.666 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |
| 4 | `R-HSA-196757` | Metabolism of folate and pterines | 0.656 | 0.029 (2) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |
| 5 | `R-HSA-196780` | Biotin transport and metabolism | 0.631 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |
| 6 | `R-HSA-196843` | Vitamin B2 (riboflavin) metabolism | 0.627 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |
| 7 | `R-HSA-6806664` | Metabolism of vitamin K | 0.579 | 0.000 (0) | Metabolism | L1 | +1.07 / 0.3% |
| 8 | `R-HSA-196807` | Nicotinate metabolism | 0.578 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |
| 9 | `R-HSA-9927020` | Heme assimilation | 0.575 | 0.031 (2) | Disease | L1 | +1.00 / 0.3% |
| 10 | `R-HSA-196836` | Vitamin C (ascorbate) metabolism | 0.566 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 96.7% |

#### 3.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 | 96.7% | — | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.778) |
| 2 | Metabolism > Metabolism of amino acids and derivatives | L2 | +2.91 | 14.6% | — | `R-HSA-2408550` Metabolism of ingested H2SeO4 and H2SeO3 into H2Se (0.552) |
| 3 | Metabolism > Biological oxidations > Phase I - Functionalization of compounds | L3 | +1.67 | 0.7% | — | `R-HSA-211916` Vitamins (0.478) |
| 4 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives | L2 | +1.65 | 0.4% | — | `R-HSA-9033807` ABO blood group biosynthesis (0.441) |
| 5 | Metabolism > Aerobic respiration and respiratory electron transport | L2 | +1.64 | 0.4% | — | `R-HSA-9854311` Maturation of TCA enzymes and regulation of TCA cycle (0.494) |
| 6 | Metabolism > Metabolism of lipids > Fatty acid metabolism | L3 | +1.21 | 0.4% | — | `R-HSA-2046106` alpha-linolenic acid (ALA) metabolism (0.492) |
| 7 | Metabolism | L1 | +1.07 | 0.3% | — | `R-HSA-6806664` Metabolism of vitamin K (0.579) |
| 8 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives > Glycosaminoglycan metabolism | L3 | +1.44 | 0.3% | — | `R-HSA-174362` Transport and metabolism of PAPS (0.454) |
| 9 | Developmental Biology > Nervous system development > Axon guidance | L3 | +0.82 | 0.3% | — | `R-HSA-437239` Recycling pathway of L1 (0.377) |
| 10 | Transport of small molecules > SLC-mediated transmembrane transport | L2 | +0.94 | 0.3% | — | `R-HSA-433692` Proton-coupled monocarboxylate transport (0.443) |

---

### Pathway 4: Kleefstra syndrome

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.980` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Chromatin organization`** (`L1`, **`Gene-Driven`**) — P_comb=`7.2%`, z=`+2.79`, P_gene=`67.6%`, P_name=`0.9%`
- **Gene Normalization**: `29` Approved HGNC genes matched out of `29` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.16`, `raw_l1_margin = -0.16`, `max_centroid_cos = 0.523`, `go_modal_share = 0.52`, `go_pairwise_jaccard = 0.1171`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (Jaccard = `0.286`, Overlap Coef = `0.480`, Shared = `12` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `ACTL6A, SMARCC1, SMARCD1, FAM:BAF complex subunits, SMARCA2, GO_F:GO:0140658`

#### 4.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9934037` | Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) | 0.559 | 0.286 (12) | Chromatin organization | L1 | +7.46 / 67.6% |
| 2 | `R-HSA-9933939` | Formation of the polybromo-BAF (pBAF) complex | 0.536 | 0.237 (9) | Chromatin organization | L1 | +7.46 / 67.6% |
| 3 | `R-HSA-9933946` | Formation of the embryonic stem cell BAF (esBAF) complex | 0.515 | 0.231 (9) | Chromatin organization | L1 | +7.46 / 67.6% |
| 4 | `R-HSA-9933937` | Formation of the canonical BAF (cBAF) complex | 0.513 | 0.205 (8) | Chromatin organization | L1 | +7.46 / 67.6% |
| 5 | `R-HSA-9933947` | Formation of the non-canonical BAF (ncBAF) complex | 0.501 | 0.211 (8) | Chromatin organization | L1 | +7.46 / 67.6% |
| 6 | `R-HSA-8939243` | RUNX1 interacts with co-factors whose precise effect on RUNX1 targets is not known | 0.475 | 0.218 (12) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.94 / 2.8% |
| 7 | `R-HSA-3214858` | RMTs methylate histone arginines | 0.451 | 0.138 (13) | Chromatin organization | L1 | +7.46 / 67.6% |
| 8 | `R-HSA-9845323` | Regulation of endogenous retroelements by Piwi-interacting RNAs (piRNAs) | 0.412 | 0.115 (13) | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +3.46 / 6.0% |
| 9 | `R-HSA-9824585` | Regulation of MITF-M-dependent genes involved in pigmentation | 0.400 | 0.183 (11) | Developmental Biology | L1 | +3.21 / 4.3% |
| 10 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.368 | 0.133 (4) | Disease | L1 | +2.34 / 2.0% |

#### 4.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Chromatin organization | L1 | +7.46 | 67.6% | **YES** | `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (0.559) |
| 2 | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +3.46 | 6.0% | — | `R-HSA-9845323` Regulation of endogenous retroelements by Piwi-interacting RNAs (piRNAs) (0.412) |
| 3 | Developmental Biology | L1 | +3.21 | 4.3% | — | `R-HSA-9824585` Regulation of MITF-M-dependent genes involved in pigmentation (0.400) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.94 | 2.8% | — | `R-HSA-8939243` RUNX1 interacts with co-factors whose precise effect on RUNX1 targets is not known (0.475) |
| 5 | Disease | L1 | +2.34 | 2.0% | — | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.368) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.89 | 0.7% | — | `R-HSA-6804760` Regulation of TP53 Activity through Methylation (0.136) |
| 7 | Circadian clock | L1 | +1.09 | 0.7% | — | `R-HSA-9933387` RORA,B,C and NR1D1 (REV-ERBA) regulate gene expression (0.208) |
| 8 | Metabolism of proteins > Post-translational protein modification | L2 | +0.63 | 0.5% | — | `R-HSA-5689603` UCH proteinases (0.240) |
| 9 | Organelle biogenesis and maintenance | L1 | +0.64 | 0.4% | — | `R-HSA-2151201` Transcriptional activation of mitochondrial biogenesis (0.152) |
| 10 | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +0.54 | 0.4% | — | `R-HSA-9918442` Defective visual phototransduction due to LRAT loss of function (0.009) |

#### 4.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.620 | 0.133 (4) | Disease | L1 | +1.78 / 1.6% |
| 2 | `R-HSA-9670615` | Defective Inhibition of DNA Recombination at Telomere Due to ATRX Mutations | 0.614 | 0.000 (0) | Disease | L1 | +1.78 / 1.6% |
| 3 | `R-HSA-5467337` | APC truncation mutants have impaired AXIN binding | 0.611 | 0.000 (0) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.59 / 0.5% |
| 4 | `R-HSA-9687136` | Aberrant regulation of mitotic exit in cancer due to RB1 defects | 0.608 | 0.000 (0) | Disease | L1 | +1.78 / 1.6% |
| 5 | `R-HSA-5602415` | UNC93B1 deficiency - HSE | 0.601 | 0.000 (0) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.07 / 1.8% |
| 6 | `R-HSA-9661070` | Defective translocation of RB1 mutants to the nucleus | 0.596 | 0.000 (0) | Disease | L1 | +1.78 / 1.6% |
| 7 | `R-HSA-5603027` | IKBKG deficiency causes anhidrotic ectodermal dysplasia with immunodeficiency (EDA-ID) (via TLR) | 0.589 | 0.000 (0) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.07 / 1.8% |
| 8 | `R-HSA-9918449` | Defective visual phototransduction due to STRA6 loss of function | 0.588 | 0.000 (0) | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +1.36 / 0.3% |
| 9 | `R-HSA-9763198` | Impaired BRCA2 binding to SEM1 (DSS1) | 0.587 | 0.000 (0) | Disease > Diseases of DNA repair | L2 | +2.02 / 1.2% |
| 10 | `R-HSA-9670613` | Defective Inhibition of DNA Recombination at Telomere Due to DAXX Mutations | 0.584 | 0.000 (0) | Disease | L1 | +1.78 / 1.6% |

#### 4.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.34 | 5.4% | — | `R-HSA-5619052` Defective SLC9A9 causes autism 16 (AUTS16) (0.570) |
| 2 | Cell Cycle > Cell Cycle, Mitotic > M Phase | L3 | +1.71 | 2.1% | — | `R-HSA-2467813` Separation of Sister Chromatids (0.539) |
| 3 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.07 | 1.8% | — | `R-HSA-5602415` UNC93B1 deficiency - HSE (0.601) |
| 4 | Disease | L1 | +1.78 | 1.6% | — | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.620) |
| 5 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.87 | 1.3% | — | `R-HSA-2033515` t(4;14) translocations of FGFR3 (0.525) |
| 6 | Disease > Diseases of DNA repair | L2 | +2.02 | 1.2% | — | `R-HSA-9763198` Impaired BRCA2 binding to SEM1 (DSS1) (0.587) |
| 7 | Chromatin organization | L1 | +1.55 | 0.9% | **YES** | `R-HSA-9933946` Formation of the embryonic stem cell BAF (esBAF) complex (0.490) |
| 8 | Programmed Cell Death > Apoptosis | L2 | +1.23 | 0.8% | — | `R-HSA-352238` Breakdown of the nuclear lamina (0.503) |
| 9 | Disease > Diseases of metabolism | L2 | +1.80 | 0.6% | — | `R-HSA-5083636` Defective GALNT12 causes CRCS1 (0.555) |
| 10 | Disease > Diseases of metabolism > Diseases of glycosylation > Diseases associated with glycosylation precursor biosynthesis | L4 | +1.55 | 0.5% | — | `R-HSA-4755609` Defective DHDDS causes RP59 (0.548) |

#### 4.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.567 | 0.133 (4) | Disease | L1 | +1.90 / 2.1% |
| 2 | `R-HSA-9670615` | Defective Inhibition of DNA Recombination at Telomere Due to ATRX Mutations | 0.499 | 0.000 (0) | Disease | L1 | +1.90 / 2.1% |
| 3 | `R-HSA-9933946` | Formation of the embryonic stem cell BAF (esBAF) complex | 0.495 | 0.231 (9) | Chromatin organization | L1 | +2.79 / 7.2% |
| 4 | `R-HSA-5467337` | APC truncation mutants have impaired AXIN binding | 0.488 | 0.000 (0) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.29 / 0.3% |
| 5 | `R-HSA-9687136` | Aberrant regulation of mitotic exit in cancer due to RB1 defects | 0.488 | 0.000 (0) | Disease | L1 | +1.90 / 2.1% |
| 6 | `R-HSA-9934037` | Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) | 0.487 | 0.286 (12) | Chromatin organization | L1 | +2.79 / 7.2% |
| 7 | `R-HSA-9661070` | Defective translocation of RB1 mutants to the nucleus | 0.478 | 0.000 (0) | Disease | L1 | +1.90 / 2.1% |
| 8 | `R-HSA-5602415` | UNC93B1 deficiency - HSE | 0.475 | 0.000 (0) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.67 / 1.1% |
| 9 | `R-HSA-9670613` | Defective Inhibition of DNA Recombination at Telomere Due to DAXX Mutations | 0.475 | 0.000 (0) | Disease | L1 | +1.90 / 2.1% |
| 10 | `R-HSA-9933937` | Formation of the canonical BAF (cBAF) complex | 0.474 | 0.205 (8) | Chromatin organization | L1 | +2.79 / 7.2% |

#### 4.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Chromatin organization | L1 | +2.79 | 7.2% | **YES** | `R-HSA-9933946` Formation of the embryonic stem cell BAF (esBAF) complex (0.495) |
| 2 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.85 | 2.5% | — | `R-HSA-5619052` Defective SLC9A9 causes autism 16 (AUTS16) (0.450) |
| 3 | Disease | L1 | +1.90 | 2.1% | — | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.567) |
| 4 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.67 | 1.1% | — | `R-HSA-5602415` UNC93B1 deficiency - HSE (0.475) |
| 5 | Cell Cycle > Cell Cycle, Mitotic > M Phase | L3 | +1.26 | 1.0% | — | `R-HSA-2299718` Condensation of Prophase Chromosomes (0.444) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.53 | 0.8% | — | `R-HSA-2033515` t(4;14) translocations of FGFR3 (0.415) |
| 7 | Disease > Diseases of DNA repair | L2 | +1.64 | 0.8% | — | `R-HSA-9763198` Impaired BRCA2 binding to SEM1 (DSS1) (0.467) |
| 8 | Programmed Cell Death > Apoptosis | L2 | +0.93 | 0.5% | — | `R-HSA-352238` Breakdown of the nuclear lamina (0.401) |
| 9 | Disease > Diseases of metabolism | L2 | +1.46 | 0.4% | — | `R-HSA-5083636` Defective GALNT12 causes CRCS1 (0.442) |
| 10 | Disease > Diseases of metabolism > Diseases of glycosylation > Diseases associated with glycosylation precursor biosynthesis | L4 | +1.25 | 0.4% | — | `R-HSA-4755609` Defective DHDDS causes RP59 (0.433) |

---

### Pathway 5: 4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.808` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Adaptive M=10 Compartments (`2`)**:
  - `[1]` **`Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway`** (`L3`, **`Name-Driven`**) — P_comb=`20.1%`, z=`+2.81`, P_gene=`0.2%`, P_name=`47.7%`
  - `[2]` **`Signal Transduction`** (`L1`, **`Gene-Driven`**) — P_comb=`1.5%`, z=`+2.14`, P_gene=`62.9%`, P_name=`0.1%`
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_SPLIT_RESCUED` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.08`, `raw_l1_margin = -0.21`, `max_centroid_cos = 0.318`, `go_modal_share = 0.44`, `go_pairwise_jaccard = 0.0367`
- **Redundancy Check**: **`OVERLAP_MODERATE`** — nearest Reactome pathway: `R-HSA-9842640` Signaling by LTK in cancer (Jaccard = `0.231`, Overlap Coef = `0.857`, Shared = `6` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TSC1, TSC2, MAP2K2, MAP2K1, EIF4EBP1, RAF1`

#### 5.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9842640` | Signaling by LTK in cancer | 0.467 | 0.231 (6) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.83 / 1.6% |
| 2 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.449 | 0.192 (5) | Signal Transduction | L1 | +6.64 / 62.9% |
| 3 | `R-HSA-9652169` | Signaling by MAP2K mutants | 0.430 | 0.160 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +2.42 / 1.7% |
| 4 | `R-HSA-389357` | CD28 dependent PI3K/Akt signaling | 0.412 | 0.174 (8) | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +1.95 / 1.6% |
| 5 | `R-HSA-165181` | Inhibition of TSC complex formation by AKT (PKB) | 0.389 | 0.111 (3) | Signal Transduction | L1 | +6.64 / 62.9% |
| 6 | `R-HSA-9927354` | Co-stimulation by ICOS | 0.376 | 0.200 (6) | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +1.95 / 1.6% |
| 7 | `R-HSA-170968` | Frs2-mediated activation | 0.313 | 0.121 (4) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +0.85 / 0.5% |
| 8 | `R-HSA-912631` | Regulation of signaling by CBL | 0.306 | 0.146 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.73 / 1.2% |
| 9 | `R-HSA-9027276` | Erythropoietin activates Phosphoinositide-3-kinase (PI3K) | 0.292 | 0.121 (4) | Signal Transduction | L1 | +6.64 / 62.9% |
| 10 | `R-HSA-198203` | PI3K/AKT activation | 0.292 | 0.133 (4) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +0.85 / 0.5% |

#### 5.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction | L1 | +6.64 | 62.9% | **YES** | `R-HSA-5674499` Negative feedback regulation of MAPK pathway (0.449) |
| 2 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +2.42 | 1.7% | — | `R-HSA-9652169` Signaling by MAP2K mutants (0.430) |
| 3 | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +1.95 | 1.6% | — | `R-HSA-389357` CD28 dependent PI3K/Akt signaling (0.412) |
| 4 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.83 | 1.6% | — | `R-HSA-9842640` Signaling by LTK in cancer (0.467) |
| 5 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.73 | 1.2% | — | `R-HSA-912631` Regulation of signaling by CBL (0.306) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.83 | 0.8% | — | `R-HSA-9670439` Signaling by phosphorylated juxtamembrane, extracellular and kinase domain KIT mutants (0.227) |
| 7 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.19 | 0.8% | — | `R-HSA-5628897` TP53 Regulates Metabolic Genes (0.235) |
| 8 | Cellular responses to stimuli > Cellular responses to stress | L2 | +0.99 | 0.7% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.193) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.59 | 0.6% | — | `R-HSA-1839117` Signaling by cytosolic FGFR1 fusion mutants (0.162) |
| 10 | Cellular responses to stimuli | L1 | +0.79 | 0.6% | — | `R-HSA-9856530` High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells (0.239) |

#### 5.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9945556` | Transcriptional regulation of multiciliogenesis | 0.765 | 0.000 (0) | Organelle biogenesis and maintenance | L1 | +1.31 / 0.4% |
| 2 | `R-HSA-69895` | Transcriptional  activation of  cell cycle inhibitor p21 | 0.719 | 0.000 (0) | Cell Cycle | L1 | +0.42 / 0.0% |
| 3 | `R-HSA-1362277` | Transcription of E2F targets under negative control by DREAM complex | 0.709 | 0.000 (0) | Cell Cycle > Cell Cycle, Mitotic | L2 | +1.47 / 1.1% |
| 4 | `R-HSA-8869496` | TFAP2A acts as a transcriptional repressor during retinoic acid induced cell differentiation | 0.698 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.56 / 47.7% |
| 5 | `R-HSA-8953750` | Transcriptional Regulation by E2F6 | 0.696 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.56 / 47.7% |
| 6 | `R-HSA-450385` | Butyrate Response Factor 1 (BRF1) binds and destabilizes mRNA | 0.687 | 0.024 (1) | Metabolism of RNA | L1 | +0.43 / 0.0% |
| 7 | `R-HSA-9617828` | FOXO-mediated transcription of cell cycle genes | 0.682 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.56 / 47.7% |
| 8 | `R-HSA-9825892` | Regulation of MITF-M-dependent genes involved in cell cycle and proliferation | 0.680 | 0.000 (0) | Developmental Biology | L1 | +2.41 / 4.6% |
| 9 | `R-HSA-8941332` | RUNX2 regulates genes involved in cell migration | 0.679 | 0.031 (1) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.56 / 47.7% |
| 10 | `R-HSA-5660489` | MTF1 activates gene expression | 0.679 | 0.000 (0) | Cellular responses to stimuli | L1 | +0.95 / 0.2% |

#### 5.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.56 | 47.7% | **YES** | `R-HSA-8869496` TFAP2A acts as a transcriptional repressor during retinoic acid induced cell differentiation (0.698) |
| 2 | Developmental Biology | L1 | +2.41 | 4.6% | — | `R-HSA-9825892` Regulation of MITF-M-dependent genes involved in cell cycle and proliferation (0.680) |
| 3 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.04 | 3.0% | — | `R-HSA-1234158` Regulation of gene expression by Hypoxia-inducible Factor (0.636) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.88 | 2.0% | — | `R-HSA-6803211` TP53 Regulates Transcription of Death Receptors and Ligands (0.610) |
| 5 | Cell Cycle > Cell Cycle, Mitotic | L2 | +1.47 | 1.1% | — | `R-HSA-1362277` Transcription of E2F targets under negative control by DREAM complex (0.709) |
| 6 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.50 | 1.0% | — | `R-HSA-9018519` Estrogen-dependent gene expression (0.652) |
| 7 | Sensory Perception | L1 | +1.58 | 0.7% | — | `R-HSA-2453902` The canonical retinoid cycle in rods (twilight vision) (0.502) |
| 8 | Cell-Cell communication > Cell junction organization > Cell-cell junction organization > Adherens junctions interactions | L4 | +1.36 | 0.4% | — | `R-HSA-9764725` Negative Regulation of CDH1 Gene Transcription (0.594) |
| 9 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.52 | 0.4% | — | `R-HSA-8877330` RUNX1 and FOXP3 control the development of regulatory T lymphocytes (Tregs) (0.676) |
| 10 | Signal Transduction > Signaling by TGFB family members | L2 | +1.20 | 0.4% | — | `R-HSA-2173795` Downregulation of SMAD2/3:SMAD4 transcriptional activity (0.649) |

#### 5.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9945556` | Transcriptional regulation of multiciliogenesis | 0.609 | 0.000 (0) | Organelle biogenesis and maintenance | L1 | +0.92 / 0.2% |
| 2 | `R-HSA-69895` | Transcriptional  activation of  cell cycle inhibitor p21 | 0.573 | 0.000 (0) | Cell Cycle | L1 | +0.22 / 0.0% |
| 3 | `R-HSA-8941332` | RUNX2 regulates genes involved in cell migration | 0.572 | 0.031 (1) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.81 / 20.1% |
| 4 | `R-HSA-9614399` | Regulation of localization of FOXO transcription factors | 0.568 | 0.029 (1) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.81 / 20.1% |
| 5 | `R-HSA-1362277` | Transcription of E2F targets under negative control by DREAM complex | 0.564 | 0.000 (0) | Cell Cycle > Cell Cycle, Mitotic | L2 | +0.96 / 0.5% |
| 6 | `R-HSA-450385` | Butyrate Response Factor 1 (BRF1) binds and destabilizes mRNA | 0.564 | 0.024 (1) | Metabolism of RNA | L1 | +0.41 / 0.1% |
| 7 | `R-HSA-8869496` | TFAP2A acts as a transcriptional repressor during retinoic acid induced cell differentiation | 0.555 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.81 / 20.1% |
| 8 | `R-HSA-8953750` | Transcriptional Regulation by E2F6 | 0.554 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.81 / 20.1% |
| 9 | `R-HSA-9617828` | FOXO-mediated transcription of cell cycle genes | 0.548 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.81 / 20.1% |
| 10 | `R-HSA-9614657` | FOXO-mediated transcription of cell death genes | 0.546 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.81 / 20.1% |

#### 5.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.81 | 20.1% | **YES** | `R-HSA-8941332` RUNX2 regulates genes involved in cell migration (0.572) |
| 2 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.82 | 2.2% | — | `R-HSA-1234158` Regulation of gene expression by Hypoxia-inducible Factor (0.508) |
| 3 | Developmental Biology | L1 | +1.82 | 2.0% | — | `R-HSA-9825892` Regulation of MITF-M-dependent genes involved in cell cycle and proliferation (0.544) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.52 | 1.8% | — | `R-HSA-6804759` Regulation of TP53 Activity through Association with Co-factors (0.498) |
| 5 | Signal Transduction | L1 | +2.14 | 1.5% | **YES** | `R-HSA-5635851` GLI proteins bind promoters of Hh responsive genes to promote transcription (0.500) |
| 6 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.37 | 0.8% | — | `R-HSA-9018519` Estrogen-dependent gene expression (0.527) |
| 7 | Cell Cycle > Cell Cycle, Mitotic | L2 | +0.96 | 0.5% | — | `R-HSA-1362277` Transcription of E2F targets under negative control by DREAM complex (0.564) |
| 8 | Sensory Perception | L1 | +1.20 | 0.4% | — | `R-HSA-2453902` The canonical retinoid cycle in rods (twilight vision) (0.398) |
| 9 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.07 | 0.4% | — | `R-HSA-8877330` RUNX1 and FOXP3 control the development of regulatory T lymphocytes (Tregs) (0.538) |
| 10 | Signal Transduction > Signaling by TGFB family members | L2 | +1.11 | 0.3% | — | `R-HSA-2173795` Downregulation of SMAD2/3:SMAD4 transcriptional activity (0.534) |

---

### Pathway 6: Hypothesized pathways in pathogenesis of cardiovascular disease

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.538` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Disease > Diseases of signal transduction by growth factor receptors and second messengers`** (`L2`, **`Gene-Driven`**) — P_comb=`13.4%`, z=`+2.92`, P_gene=`28.3%`, P_name=`4.7%`
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.19`, `raw_l1_margin = -0.53`, `max_centroid_cos = 0.437`, `go_modal_share = 0.32`, `go_pairwise_jaccard = 0.0276`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-3304356` SMAD2/3 Phosphorylation Motif Mutants in Cancer (Jaccard = `0.148`, Overlap Coef = `0.667`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TGFBR2, SMAD2, TGFBR1, SMAD4, SMAD3, FAM:SMAD family`

#### 6.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-3656532` | TGFBR1 KD Mutants in Cancer | 0.426 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.56 / 28.3% |
| 2 | `R-HSA-3304356` | SMAD2/3 Phosphorylation Motif Mutants in Cancer | 0.426 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.56 / 28.3% |
| 3 | `R-HSA-3311021` | SMAD4 MH2 Domain Mutants in Cancer | 0.405 | 0.120 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.56 / 28.3% |
| 4 | `R-HSA-3315487` | SMAD2/3 MH2 Domain Mutants in Cancer | 0.405 | 0.120 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.56 / 28.3% |
| 5 | `R-HSA-3645790` | TGFBR2 Kinase Domain Mutants in Cancer | 0.324 | 0.077 (2) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.56 / 28.3% |
| 6 | `R-HSA-9839389` | TGFBR3 regulates TGF-beta signaling | 0.314 | 0.100 (3) | Signal Transduction > Signaling by TGFB family members | L2 | +3.88 / 14.5% |
| 7 | `R-HSA-3656535` | TGFBR1 LBD Mutants in Cancer | 0.300 | 0.074 (2) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.56 / 28.3% |
| 8 | `R-HSA-2173796` | SMAD2/SMAD3:SMAD4 heterotrimer regulates transcription | 0.293 | 0.109 (6) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.59 / 9.3% |
| 9 | `R-HSA-2129379` | Molecules associated with elastic fibres | 0.288 | 0.088 (5) | Extracellular matrix organization | L1 | +1.07 / 0.8% |
| 10 | `R-HSA-8952158` | RUNX3 regulates BCL2L11 (BIM) transcription | 0.288 | 0.071 (2) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.59 / 9.3% |

#### 6.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.56 | 28.3% | **YES** | `R-HSA-3304356` SMAD2/3 Phosphorylation Motif Mutants in Cancer (0.426) |
| 2 | Signal Transduction > Signaling by TGFB family members | L2 | +3.88 | 14.5% | — | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.314) |
| 3 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.59 | 9.3% | — | `R-HSA-2173796` SMAD2/SMAD3:SMAD4 heterotrimer regulates transcription (0.293) |
| 4 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.55 | 1.1% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.271) |
| 5 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.30 | 0.9% | — | `R-HSA-430116` GP1b-IX-V activation signalling (0.159) |
| 6 | Hemostasis | L1 | +1.15 | 0.8% | — | `R-HSA-210993` Tie2 Signaling (0.158) |
| 7 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +1.15 | 0.8% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.271) |
| 8 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 7/8 (TLR7/8) Cascade | L4 | +1.15 | 0.8% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.271) |
| 9 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +1.13 | 0.8% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.271) |
| 10 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +1.03 | 0.8% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.271) |

#### 6.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-432142` | Platelet sensitization by LDL | 0.575 | 0.024 (1) | Hemostasis | L1 | +2.92 / 14.7% |
| 2 | `R-HSA-9860927` | Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells | 0.552 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.52 / 0.7% |
| 3 | `R-HSA-8964041` | LDL remodeling | 0.532 | 0.000 (0) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +0.80 / 0.2% |
| 4 | `R-HSA-9845620` | Enhanced binding of GP1BA variant to VWF multimer:collagen | 0.531 | 0.000 (0) | Disease | L1 | +0.99 / 0.2% |
| 5 | `R-HSA-5619068` | Defective SLC2A10 causes arterial tortuosity syndrome (ATS) | 0.525 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.41 / 2.8% |
| 6 | `R-HSA-5682294` | Defective ABCA12 causes ARCI4B | 0.513 | 0.000 (0) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +2.11 / 1.0% |
| 7 | `R-HSA-5678420` | Defective ABCC9 causes CMD10, ATFB12 and Cantu syndrome | 0.512 | 0.000 (0) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +2.11 / 1.0% |
| 8 | `R-HSA-5619060` | Defective CP causes aceruloplasminemia (ACERULOP) | 0.508 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.41 / 2.8% |
| 9 | `R-HSA-9936686` | Aggregated β-amyloid interacts with fibrinogen | 0.502 | 0.000 (0) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | +0.46 / 0.0% |
| 10 | `R-HSA-75892` | Platelet Adhesion to exposed collagen | 0.501 | 0.000 (0) | Hemostasis | L1 | +2.92 / 14.7% |

#### 6.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Hemostasis | L1 | +2.92 | 14.7% | — | `R-HSA-432142` Platelet sensitization by LDL (0.575) |
| 2 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.51 | 7.6% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.455) |
| 3 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.48 | 4.7% | **YES** | `R-HSA-9673768` Signaling by membrane-tethered fusions of PDGFRA or PDGFRB (0.399) |
| 4 | Drug ADME | L1 | +2.27 | 3.7% | — | `R-HSA-9754706` Atorvastatin ADME (0.481) |
| 5 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.41 | 2.8% | — | `R-HSA-5619068` Defective SLC2A10 causes arterial tortuosity syndrome (ATS) (0.525) |
| 6 | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +2.11 | 1.0% | — | `R-HSA-5682294` Defective ABCA12 causes ARCI4B (0.513) |
| 7 | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +1.78 | 0.9% | — | `R-HSA-6809583` Retinoid metabolism disease events (0.445) |
| 8 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.84 | 0.7% | — | `R-HSA-9818032` NFE2L2 regulating MDR associated enzymes (0.448) |
| 9 | Cellular responses to stimuli | L1 | +1.52 | 0.7% | — | `R-HSA-9860927` Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells (0.552) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.57 | 0.6% | — | `R-HSA-5339717` Signaling by LRP5 mutants (0.457) |

#### 6.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-432142` | Platelet sensitization by LDL | 0.472 | 0.024 (1) | Hemostasis | L1 | +2.54 / 9.5% |
| 2 | `R-HSA-9860927` | Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells | 0.452 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.08 / 0.4% |
| 3 | `R-HSA-2129379` | Molecules associated with elastic fibres | 0.443 | 0.088 (5) | Extracellular matrix organization | L1 | +0.59 / 0.1% |
| 4 | `R-HSA-9845620` | Enhanced binding of GP1BA variant to VWF multimer:collagen | 0.431 | 0.000 (0) | Disease | L1 | +0.54 / 0.1% |
| 5 | `R-HSA-8964041` | LDL remodeling | 0.422 | 0.000 (0) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +0.44 / 0.1% |
| 6 | `R-HSA-5619068` | Defective SLC2A10 causes arterial tortuosity syndrome (ATS) | 0.416 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.85 / 1.3% |
| 7 | `R-HSA-75892` | Platelet Adhesion to exposed collagen | 0.408 | 0.000 (0) | Hemostasis | L1 | +2.54 / 9.5% |
| 8 | `R-HSA-9856530` | High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells | 0.407 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.08 / 0.4% |
| 9 | `R-HSA-9936686` | Aggregated β-amyloid interacts with fibrinogen | 0.407 | 0.000 (0) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | +0.38 / 0.0% |
| 10 | `R-HSA-9769743` | Amplification and propagation of coagulation cascade | 0.405 | 0.000 (0) | Hemostasis | L1 | +2.54 / 9.5% |

#### 6.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.92 | 13.4% | **YES** | `R-HSA-3656532` TGFBR1 KD Mutants in Cancer (0.390) |
| 2 | Hemostasis | L1 | +2.54 | 9.5% | — | `R-HSA-432142` Platelet sensitization by LDL (0.472) |
| 3 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.96 | 3.6% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.389) |
| 4 | Drug ADME | L1 | +1.71 | 1.7% | — | `R-HSA-9754706` Atorvastatin ADME (0.380) |
| 5 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.85 | 1.3% | — | `R-HSA-5619068` Defective SLC2A10 causes arterial tortuosity syndrome (ATS) (0.416) |
| 6 | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +1.68 | 0.7% | — | `R-HSA-5678420` Defective ABCC9 causes CMD10, ATFB12 and Cantu syndrome (0.405) |
| 7 | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +1.50 | 0.6% | — | `R-HSA-6809583` Retinoid metabolism disease events (0.352) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.57 | 0.5% | — | `R-HSA-5339717` Signaling by LRP5 mutants (0.365) |
| 9 | Cellular responses to stimuli | L1 | +1.08 | 0.4% | — | `R-HSA-9860927` Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells (0.452) |
| 10 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.26 | 0.3% | — | `R-HSA-9818032` NFE2L2 regulating MDR associated enzymes (0.359) |

---

### Pathway 7: Photodynamic therapy induced AP 1 survival signaling

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.364` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Cellular responses to stimuli > Cellular responses to stress`** (`L2`, **`Fused`**) — P_comb=`3.1%`, z=`+1.91`, P_gene=`1.5%`, P_name=`3.2%`
- **Gene Normalization**: `51` Approved HGNC genes matched out of `51` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.50`, `raw_l1_margin = -0.13`, `max_centroid_cos = 0.357`, `go_modal_share = 0.35`, `go_pairwise_jaccard = 0.0319`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-450341` Activation of the AP-1 family of transcription factors (Jaccard = `0.109`, Overlap Coef = `0.600`, Shared = `6` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `BID, FAM:BCL2 homology region 3 (BH3) only, BMF, MAPK8, BAK1, BCL2L11`

#### 7.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-450341` | Activation of the AP-1 family of transcription factors | 0.333 | 0.109 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.84 / 5.7% |
| 2 | `R-HSA-111453` | BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members | 0.324 | 0.091 (5) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 / 10.2% |
| 3 | `R-HSA-6785807` | Interleukin-4 and Interleukin-13 signaling | 0.316 | 0.089 (13) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.84 / 5.7% |
| 4 | `R-HSA-3371378` | Regulation by c-FLIP | 0.315 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.81 / 1.0% |
| 5 | `R-HSA-69416` | Dimerization of procaspase-8 | 0.315 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.81 / 1.0% |
| 6 | `R-HSA-5218900` | CASP8 activity is inhibited | 0.315 | 0.088 (5) | Programmed Cell Death | L1 | +1.46 / 1.0% |
| 7 | `R-HSA-111452` | Activation and oligomerization of BAK protein | 0.286 | 0.039 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 / 10.2% |
| 8 | `R-HSA-114294` | Activation, translocation and oligomerization of BAX | 0.280 | 0.039 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 / 10.2% |
| 9 | `R-HSA-2559580` | Oxidative Stress Induced Senescence | 0.279 | 0.073 (12) | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.85 / 1.5% |
| 10 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.275 | 0.087 (6) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +0.96 / 0.7% |

#### 7.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +3.96 | 10.2% | — | `R-HSA-111453` BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members (0.324) |
| 2 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.84 | 5.7% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.333) |
| 3 | Disease | L1 | +2.70 | 3.7% | — | `R-HSA-9661069` Defective binding of RB1 mutants to E2F1,(E2F2, E2F3) (0.200) |
| 4 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +2.08 | 2.7% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.333) |
| 5 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 7/8 (TLR7/8) Cascade | L4 | +2.08 | 2.7% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.333) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.15 | 2.2% | — | `R-HSA-6803204` TP53 Regulates Transcription of Genes Involved in Cytochrome C Release (0.217) |
| 7 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +1.77 | 2.1% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.333) |
| 8 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +1.80 | 1.7% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.333) |
| 9 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.85 | 1.5% | **YES** | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.279) |
| 10 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 3 (TLR3) Cascade | L4 | +1.68 | 1.4% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.333) |

#### 7.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-211736` | Stimulation of the cell death response by PAK-2p34 | 0.684 | 0.000 (0) | Programmed Cell Death > Apoptosis | L2 | +1.11 / 0.3% |
| 2 | `R-HSA-2485179` | Activation of the phototransduction cascade | 0.682 | 0.000 (0) | Sensory Perception | L1 | +1.49 / 0.9% |
| 3 | `R-HSA-2514859` | Inactivation, recovery and regulation of the phototransduction cascade | 0.680 | 0.000 (0) | Sensory Perception | L1 | +1.49 / 0.9% |
| 4 | `R-HSA-111448` | Activation of NOXA and translocation to mitochondria | 0.666 | 0.018 (1) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.54 / 1.0% |
| 5 | `R-HSA-209560` | NF-kB is activated and signals survival | 0.656 | 0.016 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +2.02 / 2.3% |
| 6 | `R-HSA-8854521` | Interaction between PHLDA1 and AURKA | 0.656 | 0.000 (0) | Cell Cycle > Cell Cycle, Mitotic > Mitotic G2-G2/M phases | L3 | +0.16 / 0.0% |
| 7 | `R-HSA-2562578` | TRIF-mediated programmed cell death | 0.655 | 0.000 (0) | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +0.80 / 0.1% |
| 8 | `R-HSA-205025` | NADE modulates death signalling | 0.651 | 0.000 (0) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +2.02 / 2.3% |
| 9 | `R-HSA-111446` | Activation of BIM and translocation to mitochondria | 0.646 | 0.038 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.54 / 1.0% |
| 10 | `R-HSA-6811558` | PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling | 0.645 | 0.031 (5) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.63 / 0.6% |

#### 7.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.57 | 9.5% | — | `R-HSA-186763` Downstream signal transduction (0.622) |
| 2 | Immune System > Adaptive Immune System | L2 | +2.00 | 3.9% | — | `R-HSA-202433` Generation of second messenger molecules (0.598) |
| 3 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.93 | 3.2% | **YES** | `R-HSA-9840373` Cellular response to mitochondrial stress (0.641) |
| 4 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +2.02 | 2.3% | — | `R-HSA-209560` NF-kB is activated and signals survival (0.656) |
| 5 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.54 | 1.0% | — | `R-HSA-111448` Activation of NOXA and translocation to mitochondria (0.666) |
| 6 | Signal Transduction | L1 | +1.55 | 1.0% | — | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.642) |
| 7 | Sensory Perception | L1 | +1.49 | 0.9% | — | `R-HSA-2485179` Activation of the phototransduction cascade (0.682) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.68 | 0.7% | — | `R-HSA-170984` ARMS-mediated activation (0.628) |
| 9 | Cellular responses to stimuli | L1 | +1.35 | 0.6% | — | `R-HSA-9860927` Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells (0.534) |
| 10 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +1.18 | 0.6% | — | `R-HSA-1222541` Cell redox homeostasis (0.642) |

#### 7.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-111448` | Activation of NOXA and translocation to mitochondria | 0.558 | 0.018 (1) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.06 / 2.6% |
| 2 | `R-HSA-3371378` | Regulation by c-FLIP | 0.557 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.26 / 0.4% |
| 3 | `R-HSA-5357786` | TNFR1-induced proapoptotic signaling | 0.556 | 0.041 (3) | Signal Transduction | L1 | +1.58 / 1.2% |
| 4 | `R-HSA-111453` | BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members | 0.552 | 0.091 (5) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.06 / 2.6% |
| 5 | `R-HSA-211736` | Stimulation of the cell death response by PAK-2p34 | 0.550 | 0.000 (0) | Programmed Cell Death > Apoptosis | L2 | +1.26 / 0.4% |
| 6 | `R-HSA-209560` | NF-kB is activated and signals survival | 0.549 | 0.016 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.84 / 1.8% |
| 7 | `R-HSA-111446` | Activation of BIM and translocation to mitochondria | 0.549 | 0.038 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.06 / 2.6% |
| 8 | `R-HSA-6811558` | PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling | 0.544 | 0.031 (5) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.32 / 0.4% |
| 9 | `R-HSA-6803204` | TP53 Regulates Transcription of Genes Involved in Cytochrome C Release | 0.542 | 0.044 (3) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +0.32 / 0.1% |
| 10 | `R-HSA-2514859` | Inactivation, recovery and regulation of the phototransduction cascade | 0.542 | 0.000 (0) | Sensory Perception | L1 | +1.18 / 0.5% |

#### 7.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.91 | 3.1% | **YES** | `R-HSA-9707616` Heme signaling (0.514) |
| 2 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +1.87 | 2.9% | — | `R-HSA-186763` Downstream signal transduction (0.517) |
| 3 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.06 | 2.6% | — | `R-HSA-111448` Activation of NOXA and translocation to mitochondria (0.558) |
| 4 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.84 | 1.8% | — | `R-HSA-209560` NF-kB is activated and signals survival (0.549) |
| 5 | Immune System > Adaptive Immune System | L2 | +1.51 | 1.6% | — | `R-HSA-202433` Generation of second messenger molecules (0.483) |
| 6 | Signal Transduction | L1 | +1.58 | 1.2% | — | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.556) |
| 7 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.50 | 0.7% | — | `R-HSA-170984` ARMS-mediated activation (0.508) |
| 8 | Sensory Perception | L1 | +1.18 | 0.5% | — | `R-HSA-2514859` Inactivation, recovery and regulation of the phototransduction cascade (0.542) |
| 9 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +1.05 | 0.4% | — | `R-HSA-1222541` Cell redox homeostasis (0.505) |
| 10 | Programmed Cell Death > Apoptosis | L2 | +1.26 | 0.4% | — | `R-HSA-3371378` Regulation by c-FLIP (0.557) |

---

### Pathway 8: S1P receptor signal transduction

- **Decision**: **`FIT_CONFIDENT`** | **Fitness Score**: `0.945` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Adaptive M=10 Compartments (`1`)**:
  - `[1]` **`Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors)`** (`L4`, **`Fused`**) — P_comb=`11.8%`, z=`+2.77`, P_gene=`5.4%`, P_name=`8.3%`
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `SAME_DOMAIN_AGREE` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.68`, `raw_l1_margin = +0.59`, `max_centroid_cos = 0.229`, `go_modal_share = 0.60`, `go_pairwise_jaccard = 0.0502`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-211163` AKT-mediated inactivation of FOXO1A (Jaccard = `0.115`, Overlap Coef = `0.750`, Shared = `3` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `GO_F:GO:0004930, GO_P:GO:0007186, GO_P:GO:0007200, GO_P:GO:0007189, GO_P:GO:0007193, S1PR2`

#### 8.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-211163` | AKT-mediated inactivation of FOXO1A | 0.321 | 0.115 (3) | Developmental Biology | L1 | +1.69 / 1.2% |
| 2 | `R-HSA-434316` | Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion | 0.298 | 0.100 (3) | Metabolism > Integration of energy metabolism | L2 | +2.55 / 3.0% |
| 3 | `R-HSA-165181` | Inhibition of TSC complex formation by AKT (PKB) | 0.289 | 0.111 (3) | Signal Transduction | L1 | +1.84 / 1.3% |
| 4 | `R-HSA-399997` | Acetylcholine regulates insulin secretion | 0.280 | 0.094 (3) | Metabolism > Integration of energy metabolism | L2 | +2.55 / 3.0% |
| 5 | `R-HSA-419408` | Lysosphingolipid and LPA receptors | 0.262 | 0.114 (4) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.76 / 5.4% |
| 6 | `R-HSA-8941332` | RUNX2 regulates genes involved in cell migration | 0.257 | 0.100 (3) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +0.01 / 0.3% |
| 7 | `R-HSA-418217` | G beta:gamma signalling through PLC beta | 0.248 | 0.071 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.12 / 2.7% |
| 8 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.244 | 0.114 (5) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.63 / 0.8% |
| 9 | `R-HSA-500657` | Presynaptic function of Kainate receptors | 0.235 | 0.070 (3) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +2.08 / 2.0% |
| 10 | `R-HSA-198693` | AKT phosphorylates targets in the nucleus | 0.232 | 0.097 (3) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.41 / 0.6% |

#### 8.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.76 | 5.4% | **YES** | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.262) |
| 2 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +3.10 | 3.2% | — | `R-HSA-202670` ERKs are inactivated (0.183) |
| 3 | Metabolism > Integration of energy metabolism | L2 | +2.55 | 3.0% | — | `R-HSA-434316` Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion (0.298) |
| 4 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.12 | 2.7% | — | `R-HSA-418217` G beta:gamma signalling through PLC beta (0.248) |
| 5 | Metabolism > Metabolism of lipids | L2 | +2.24 | 2.2% | — | `R-HSA-1660661` Sphingolipid de novo biosynthesis (0.151) |
| 6 | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +2.08 | 2.0% | — | `R-HSA-500657` Presynaptic function of Kainate receptors (0.235) |
| 7 | Signal Transduction | L1 | +1.84 | 1.3% | — | `R-HSA-165181` Inhibition of TSC complex formation by AKT (PKB) (0.289) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.03 | 1.2% | — | `R-HSA-1358803` Downregulation of ERBB2:ERBB3 signaling (0.223) |
| 9 | Developmental Biology | L1 | +1.69 | 1.2% | — | `R-HSA-211163` AKT-mediated inactivation of FOXO1A (0.321) |
| 10 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.63 | 0.8% | — | `R-HSA-9634638` Estrogen-dependent nuclear events downstream of ESR-membrane signaling (0.244) |

#### 8.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5654219` | Phospholipase C-mediated cascade: FGFR1 | 0.703 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 / 9.3% |
| 2 | `R-HSA-9634597` | GPER1 signaling | 0.697 | 0.045 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.13 / 1.5% |
| 3 | `R-HSA-1170546` | Prolactin receptor signaling | 0.679 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +0.62 / 0.2% |
| 4 | `R-HSA-193681` | Ceramide signalling | 0.673 | 0.037 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.11 / 0.1% |
| 5 | `R-HSA-167021` | PLC-gamma1 signalling | 0.659 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.01 / 1.3% |
| 6 | `R-HSA-879415` | Advanced glycosylation endproduct receptor signaling | 0.654 | 0.056 (2) | Immune System > Innate Immune System | L2 | +0.35 / 0.1% |
| 7 | `R-HSA-5654689` | PI-3K cascade:FGFR1 | 0.650 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 / 9.3% |
| 8 | `R-HSA-165160` | PDE3B signalling | 0.640 | 0.038 (1) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.56 / 9.6% |
| 9 | `R-HSA-428930` | Thromboxane signalling through TP receptor | 0.640 | 0.000 (0) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.64 / 2.6% |
| 10 | `R-HSA-190374` | FGFR1c and Klotho ligand binding and activation | 0.634 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 / 9.3% |

#### 8.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.56 | 9.6% | — | `R-HSA-165160` PDE3B signalling (0.640) |
| 2 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 | 9.3% | — | `R-HSA-5654219` Phospholipase C-mediated cascade: FGFR1 (0.703) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.51 | 8.3% | **YES** | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.625) |
| 4 | Metabolism > Metabolism of lipids | L2 | +1.70 | 3.7% | — | `R-HSA-1660499` Synthesis of PIPs at the plasma membrane (0.587) |
| 5 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.64 | 2.6% | — | `R-HSA-428930` Thromboxane signalling through TP receptor (0.640) |
| 6 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.13 | 1.5% | — | `R-HSA-9634597` GPER1 signaling (0.697) |
| 7 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.01 | 1.3% | — | `R-HSA-167021` PLC-gamma1 signalling (0.659) |
| 8 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.86 | 0.9% | — | `R-HSA-111957` Cam-PDE 1 activation (0.530) |
| 9 | Metabolism of RNA | L1 | +1.35 | 0.8% | — | `R-HSA-450604` KSRP (KHSRP) binds and destabilizes mRNA (0.471) |
| 10 | DNA Repair > DNA Double-Strand Break Repair | L2 | +1.03 | 0.7% | — | `R-HSA-5685938` HDR through Single Strand Annealing (SSA) (0.375) |

#### 8.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9634597` | GPER1 signaling | 0.587 | 0.045 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.34 / 2.4% |
| 2 | `R-HSA-5654219` | Phospholipase C-mediated cascade: FGFR1 | 0.568 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.51 / 6.4% |
| 3 | `R-HSA-193681` | Ceramide signalling | 0.560 | 0.037 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.06 / 0.1% |
| 4 | `R-HSA-434316` | Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion | 0.552 | 0.100 (3) | Metabolism > Integration of energy metabolism | L2 | +1.41 / 0.8% |
| 5 | `R-HSA-419408` | Lysosphingolipid and LPA receptors | 0.548 | 0.114 (4) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.77 / 11.8% |
| 6 | `R-HSA-1170546` | Prolactin receptor signaling | 0.543 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +0.58 / 0.2% |
| 7 | `R-HSA-879415` | Advanced glycosylation endproduct receptor signaling | 0.542 | 0.056 (2) | Immune System > Innate Immune System | L2 | +0.26 / 0.1% |
| 8 | `R-HSA-418217` | G beta:gamma signalling through PLC beta | 0.539 | 0.071 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.34 / 2.4% |
| 9 | `R-HSA-167021` | PLC-gamma1 signalling | 0.537 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.24 / 2.1% |
| 10 | `R-HSA-165160` | PDE3B signalling | 0.537 | 0.038 (1) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.44 / 7.7% |

#### 8.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.77 | 11.8% | **YES** | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.548) |
| 2 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.44 | 7.7% | — | `R-HSA-165160` PDE3B signalling (0.537) |
| 3 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.51 | 6.4% | — | `R-HSA-5654219` Phospholipase C-mediated cascade: FGFR1 (0.568) |
| 4 | Metabolism > Metabolism of lipids | L2 | +1.81 | 3.9% | — | `R-HSA-1660499` Synthesis of PIPs at the plasma membrane (0.482) |
| 5 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.34 | 2.4% | — | `R-HSA-9634597` GPER1 signaling (0.587) |
| 6 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.24 | 2.1% | — | `R-HSA-167021` PLC-gamma1 signalling (0.537) |
| 7 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.16 | 1.1% | — | `R-HSA-428930` Thromboxane signalling through TP receptor (0.524) |
| 8 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.76 | 0.9% | — | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.445) |
| 9 | Signal Transduction | L1 | +1.41 | 0.8% | — | `R-HSA-5626978` TNFR1-mediated ceramide production (0.477) |
| 10 | Metabolism > Integration of energy metabolism | L2 | +1.41 | 0.8% | — | `R-HSA-434316` Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion (0.552) |

---

### Pathway 9: Cardiomyocyte signaling converging on titin

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.128` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Compartments**: `DISCARDED` (top tentative: `Muscle contraction`, Combined Path z = `+3.34`, P_fit = `29.0%`)
- **Gene Normalization**: `33` Approved HGNC genes matched out of `33` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.62`, `raw_l1_margin = -0.26`, `max_centroid_cos = 0.240`, `go_modal_share = 0.24`, `go_pairwise_jaccard = 0.0171`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-5674499` Negative feedback regulation of MAPK pathway (Jaccard = `0.114`, Overlap Coef = `0.667`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `MAP2K2, MAP2K1, RAF1, PRKACG, PRKACB, PRKG2`

#### 9.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.333 | 0.114 (4) | Signal Transduction | L1 | +4.05 / 7.7% |
| 2 | `R-HSA-9652169` | Signaling by MAP2K mutants | 0.309 | 0.088 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.24 / 0.8% |
| 3 | `R-HSA-9010642` | ROBO receptors bind AKAP5 | 0.287 | 0.105 (4) | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.94 / 1.4% |
| 4 | `R-HSA-163358` | PKA-mediated phosphorylation of key metabolic factors | 0.268 | 0.086 (3) | Metabolism > Integration of energy metabolism | L2 | +1.88 / 1.4% |
| 5 | `R-HSA-442720` | CREB1 phosphorylation through the activation of Adenylate Cyclase | 0.260 | 0.093 (4) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | -0.03 / 0.3% |
| 6 | `R-HSA-164378` | PKA activation in glucagon signalling | 0.238 | 0.087 (4) | Metabolism > Integration of energy metabolism | L2 | +1.88 / 1.4% |
| 7 | `R-HSA-163615` | PKA activation | 0.235 | 0.082 (4) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.12 / 1.0% |
| 8 | `R-HSA-392517` | Rap1 signalling | 0.231 | 0.089 (4) | Immune System > Adaptive Immune System | L2 | -0.28 / 0.2% |
| 9 | `R-HSA-170968` | Frs2-mediated activation | 0.225 | 0.071 (3) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +0.48 / 0.3% |
| 10 | `R-HSA-5621575` | CD209 (DC-SIGN) signaling | 0.217 | 0.080 (4) | Immune System > Innate Immune System | L2 | -0.62 / 0.2% |

#### 9.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction | L1 | +4.05 | 7.7% | — | `R-HSA-5674499` Negative feedback regulation of MAPK pathway (0.333) |
| 2 | Muscle contraction | L1 | +3.97 | 7.2% | — | `R-HSA-390522` Striated Muscle Contraction (0.166) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.39 | 3.8% | — | `R-HSA-390696` Adrenoceptors (0.205) |
| 4 | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.94 | 1.4% | — | `R-HSA-9010642` ROBO receptors bind AKAP5 (0.287) |
| 5 | Metabolism > Integration of energy metabolism | L2 | +1.88 | 1.4% | — | `R-HSA-163358` PKA-mediated phosphorylation of key metabolic factors (0.268) |
| 6 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.12 | 1.0% | — | `R-HSA-163615` PKA activation (0.235) |
| 7 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +1.62 | 0.9% | — | `R-HSA-9768919` NPAS4 regulates expression of target genes (0.161) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.24 | 0.8% | — | `R-HSA-9652169` Signaling by MAP2K mutants (0.309) |
| 9 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.53 | 0.7% | — | `R-HSA-163615` PKA activation (0.235) |
| 10 | Metabolism > Metabolism of lipids | L2 | +1.00 | 0.6% | — | `R-HSA-163560` Triglyceride catabolism (0.145) |

#### 9.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-390522` | Striated Muscle Contraction | 0.712 | 0.030 (2) | Muscle contraction | L1 | +3.17 / 22.7% |
| 2 | `R-HSA-5576890` | Phase 3 - rapid repolarisation | 0.654 | 0.000 (0) | Muscle contraction | L1 | +3.17 / 22.7% |
| 3 | `R-HSA-9931530` | Phosphorylation and nuclear translocation of the CRY:PER:kinase complex | 0.633 | 0.000 (0) | Circadian clock | L1 | +2.05 / 2.1% |
| 4 | `R-HSA-9913351` | Formation of the dystrophin-glycoprotein complex (DGC) | 0.633 | 0.000 (0) | Extracellular matrix organization | L1 | +1.56 / 0.7% |
| 5 | `R-HSA-5576892` | Phase 0 - rapid depolarisation | 0.619 | 0.015 (1) | Muscle contraction | L1 | +3.17 / 22.7% |
| 6 | `R-HSA-9733709` | Cardiogenesis | 0.613 | 0.017 (1) | Developmental Biology | L1 | +1.71 / 1.0% |
| 7 | `R-HSA-191650` | Regulation of gap junction activity | 0.609 | 0.000 (0) | Vesicle-mediated transport > Membrane Trafficking | L2 | +0.13 / 0.0% |
| 8 | `R-HSA-525793` | Myogenesis | 0.608 | 0.000 (0) | Developmental Biology | L1 | +1.71 / 1.0% |
| 9 | `R-HSA-445095` | Interaction between L1 and Ankyrins | 0.601 | 0.000 (0) | Developmental Biology > Nervous system development > Axon guidance | L3 | -0.05 / 0.0% |
| 10 | `R-HSA-445355` | Smooth Muscle Contraction | 0.600 | 0.013 (1) | Muscle contraction | L1 | +3.17 / 22.7% |

#### 9.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Muscle contraction | L1 | +3.17 | 22.7% | — | `R-HSA-390522` Striated Muscle Contraction (0.712) |
| 2 | Circadian clock | L1 | +2.05 | 2.1% | — | `R-HSA-9931530` Phosphorylation and nuclear translocation of the CRY:PER:kinase complex (0.633) |
| 3 | Signal Transduction > Signaling by TGFB family members | L2 | +1.46 | 1.4% | — | `R-HSA-2473224` Antagonism of Activin by Follistatin (0.579) |
| 4 | Cellular responses to stimuli | L1 | +1.82 | 1.2% | — | `R-HSA-9856532` Mechanical load activates signaling by PIEZO1 and integrins in osteocytes (0.599) |
| 5 | Neuronal System | L1 | +1.80 | 1.2% | — | `R-HSA-112303` Electric Transmission Across Gap Junctions (0.591) |
| 6 | Hemostasis | L1 | +1.78 | 1.1% | — | `R-HSA-418457` cGMP effects (0.569) |
| 7 | Developmental Biology | L1 | +1.71 | 1.0% | — | `R-HSA-9733709` Cardiogenesis (0.613) |
| 8 | Extracellular matrix organization | L1 | +1.56 | 0.7% | — | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.633) |
| 9 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.44 | 0.6% | — | `R-HSA-9818035` NFE2L2 regulating ER-stress associated genes (0.509) |
| 10 | Cell Cycle | L1 | +1.38 | 0.4% | — | `R-HSA-349425` Autodegradation of the E3 ubiquitin ligase COP1 (0.457) |

#### 9.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-390522` | Striated Muscle Contraction | 0.593 | 0.030 (2) | Muscle contraction | L1 | +3.34 / 29.0% |
| 2 | `R-HSA-5576890` | Phase 3 - rapid repolarisation | 0.518 | 0.000 (0) | Muscle contraction | L1 | +3.34 / 29.0% |
| 3 | `R-HSA-9913351` | Formation of the dystrophin-glycoprotein complex (DGC) | 0.507 | 0.000 (0) | Extracellular matrix organization | L1 | +1.19 / 0.4% |
| 4 | `R-HSA-9931530` | Phosphorylation and nuclear translocation of the CRY:PER:kinase complex | 0.506 | 0.000 (0) | Circadian clock | L1 | +1.42 / 0.8% |
| 5 | `R-HSA-5576892` | Phase 0 - rapid depolarisation | 0.501 | 0.015 (1) | Muscle contraction | L1 | +3.34 / 29.0% |
| 6 | `R-HSA-9733709` | Cardiogenesis | 0.499 | 0.017 (1) | Developmental Biology | L1 | +1.28 / 0.5% |
| 7 | `R-HSA-445355` | Smooth Muscle Contraction | 0.497 | 0.013 (1) | Muscle contraction | L1 | +3.34 / 29.0% |
| 8 | `R-HSA-525793` | Myogenesis | 0.494 | 0.000 (0) | Developmental Biology | L1 | +1.28 / 0.5% |
| 9 | `R-HSA-191650` | Regulation of gap junction activity | 0.484 | 0.000 (0) | Vesicle-mediated transport > Membrane Trafficking | L2 | -0.04 / 0.0% |
| 10 | `R-HSA-445095` | Interaction between L1 and Ankyrins | 0.480 | 0.000 (0) | Developmental Biology > Nervous system development > Axon guidance | L3 | +0.39 / 0.0% |

#### 9.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Muscle contraction | L1 | +3.34 | 29.0% | — | `R-HSA-390522` Striated Muscle Contraction (0.593) |
| 2 | Signal Transduction > Signaling by TGFB family members | L2 | +1.34 | 0.9% | — | `R-HSA-2473224` Antagonism of Activin by Follistatin (0.456) |
| 3 | Circadian clock | L1 | +1.42 | 0.8% | — | `R-HSA-9931530` Phosphorylation and nuclear translocation of the CRY:PER:kinase complex (0.506) |
| 4 | Cellular responses to stimuli | L1 | +1.50 | 0.8% | — | `R-HSA-9856532` Mechanical load activates signaling by PIEZO1 and integrins in osteocytes (0.479) |
| 5 | Neuronal System | L1 | +1.44 | 0.7% | — | `R-HSA-112303` Electric Transmission Across Gap Junctions (0.465) |
| 6 | Developmental Biology | L1 | +1.28 | 0.5% | — | `R-HSA-9733709` Cardiogenesis (0.499) |
| 7 | Hemostasis | L1 | +1.10 | 0.4% | — | `R-HSA-418457` cGMP effects (0.460) |
| 8 | Extracellular matrix organization | L1 | +1.19 | 0.4% | — | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.507) |
| 9 | Cell-Cell communication | L1 | +1.19 | 0.4% | — | `R-HSA-446343` Localization of the PINCH-ILK-PARVIN complex to focal adhesions (0.421) |
| 10 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +1.04 | 0.3% | — | `R-HSA-2032785` YAP1- and WWTR1 (TAZ)-stimulated gene expression (0.434) |

---

### Pathway 10: Corticotropin releasing hormone signaling

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.103` (cutoffs: `UNFITTABLE < 0.301`, `FIT_CONFIDENT >= 0.737`)
- **Assigned Compartments**: `DISCARDED` (top tentative: `Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors)`, Combined Path z = `+2.58`, P_fit = `11.4%`)
- **Gene Normalization**: `93` Approved HGNC genes matched out of `93` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.57`, `raw_l1_margin = -0.33`, `max_centroid_cos = 0.305`, `go_modal_share = 0.42`, `go_pairwise_jaccard = 0.0262`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-418597` G alpha (z) signalling events (Jaccard = `0.093`, Overlap Coef = `0.250`, Shared = `12` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `HSD3B1, HSD3B2, STAR, NCOA2, POMC, FAM:Short chain dehydrogenase/reductase superfamily`

#### 10.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.271 | 0.073 (8) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.77 / 1.1% |
| 2 | `R-HSA-418597` | G alpha (z) signalling events | 0.263 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +0.39 / 0.2% |
| 3 | `R-HSA-450341` | Activation of the AP-1 family of transcription factors | 0.261 | 0.062 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.23 / 2.0% |
| 4 | `R-HSA-456926` | Thrombin signalling through proteinase activated receptors (PARs) | 0.248 | 0.087 (10) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.31 / 1.0% |
| 5 | `R-HSA-2871796` | FCERI mediated MAPK activation | 0.247 | 0.059 (7) | Immune System > Innate Immune System | L2 | +2.32 / 2.3% |
| 6 | `R-HSA-9856530` | High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells | 0.235 | 0.065 (10) | Cellular responses to stimuli | L1 | +1.52 / 1.0% |
| 7 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.233 | 0.053 (5) | Signal Transduction | L1 | +0.61 / 0.4% |
| 8 | `R-HSA-6785807` | Interleukin-4 and Interleukin-13 signaling | 0.230 | 0.047 (9) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.23 / 2.0% |
| 9 | `R-HSA-9656223` | Signaling by RAF1 mutants | 0.228 | 0.071 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | -0.02 / 0.3% |
| 10 | `R-HSA-9649948` | Signaling downstream of RAS mutants | 0.227 | 0.069 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | -0.02 / 0.3% |

#### 10.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +2.58 | 4.1% | — | `R-HSA-194002` Glucocorticoid biosynthesis (0.211) |
| 2 | Immune System > Innate Immune System | L2 | +2.32 | 2.3% | — | `R-HSA-2871796` FCERI mediated MAPK activation (0.247) |
| 3 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.23 | 2.0% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.261) |
| 4 | Signal Transduction > Signaling by TGFB family members | L2 | +1.80 | 1.1% | — | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.170) |
| 5 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.77 | 1.1% | — | `R-HSA-9634638` Estrogen-dependent nuclear events downstream of ESR-membrane signaling (0.271) |
| 6 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.53 | 1.0% | — | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.177) |
| 7 | Cellular responses to stimuli | L1 | +1.52 | 1.0% | — | `R-HSA-9856530` High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells (0.235) |
| 8 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.31 | 1.0% | — | `R-HSA-456926` Thrombin signalling through proteinase activated receptors (PARs) (0.248) |
| 9 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +1.68 | 0.9% | — | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.261) |
| 10 | Metabolism > Integration of energy metabolism | L2 | +1.38 | 0.9% | — | `R-HSA-399997` Acetylcholine regulates insulin secretion (0.183) |

#### 10.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-982772` | Growth hormone receptor signaling | 0.752 | 0.017 (2) | Immune System > Cytokine Signaling in Immune system | L2 | +2.34 / 5.5% |
| 2 | `R-HSA-170670` | Adenylate cyclase inhibitory pathway | 0.748 | 0.019 (2) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +0.76 / 0.1% |
| 3 | `R-HSA-1170546` | Prolactin receptor signaling | 0.731 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +2.34 / 5.5% |
| 4 | `R-HSA-9634597` | GPER1 signaling | 0.713 | 0.062 (8) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 / 18.2% |
| 5 | `R-HSA-170660` | Adenylate cyclase activating pathway | 0.712 | 0.000 (0) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 / 18.2% |
| 6 | `R-HSA-442720` | CREB1 phosphorylation through the activation of Adenylate Cyclase | 0.704 | 0.009 (1) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +1.54 / 1.4% |
| 7 | `R-HSA-181429` | Serotonin Neurotransmitter Release Cycle | 0.696 | 0.000 (0) | Neuronal System > Transmission across Chemical Synapses | L2 | +1.11 / 0.4% |
| 8 | `R-HSA-418597` | G alpha (z) signalling events | 0.685 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 / 18.2% |
| 9 | `R-HSA-416482` | G alpha (12/13) signalling events | 0.683 | 0.030 (5) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 / 18.2% |
| 10 | `R-HSA-181430` | Norepinephrine Neurotransmitter Release Cycle | 0.681 | 0.000 (0) | Neuronal System > Transmission across Chemical Synapses | L2 | +1.11 / 0.4% |

#### 10.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.19 | 26.6% | — | `R-HSA-389397` Orexin and neuropeptides FF and QRFP bind to their respective receptors (0.679) |
| 2 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +3.00 | 18.2% | — | `R-HSA-170670` Adenylate cyclase inhibitory pathway (0.748) |
| 3 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.77 | 10.6% | — | `R-HSA-199920` CREB phosphorylation (0.670) |
| 4 | Immune System > Cytokine Signaling in Immune system | L2 | +2.34 | 5.5% | — | `R-HSA-982772` Growth hormone receptor signaling (0.752) |
| 5 | Signal Transduction | L1 | +2.12 | 4.0% | — | `R-HSA-166208` mTORC1-mediated signalling (0.660) |
| 6 | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +1.54 | 1.4% | — | `R-HSA-442720` CREB1 phosphorylation through the activation of Adenylate Cyclase (0.704) |
| 7 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.36 | 1.1% | — | `R-HSA-9639288` Amino acids regulate mTORC1 (0.602) |
| 8 | Circadian clock | L1 | +1.31 | 0.6% | — | `R-HSA-1368108` BMAL1:CLOCK,NPAS2 activates circadian expression (0.557) |
| 9 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.39 | 0.5% | — | `R-HSA-199920` CREB phosphorylation (0.670) |
| 10 | Neuronal System > Transmission across Chemical Synapses | L2 | +1.11 | 0.4% | — | `R-HSA-181429` Serotonin Neurotransmitter Release Cycle (0.696) |

#### 10.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-982772` | Growth hormone receptor signaling | 0.623 | 0.017 (2) | Immune System > Cytokine Signaling in Immune system | L2 | +1.95 / 2.8% |
| 2 | `R-HSA-170670` | Adenylate cyclase inhibitory pathway | 0.619 | 0.019 (2) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +0.56 / 0.1% |
| 3 | `R-HSA-9634597` | GPER1 signaling | 0.606 | 0.062 (8) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.45 / 8.0% |
| 4 | `R-HSA-418597` | G alpha (z) signalling events | 0.596 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.45 / 8.0% |
| 5 | `R-HSA-1170546` | Prolactin receptor signaling | 0.594 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +1.95 / 2.8% |
| 6 | `R-HSA-442720` | CREB1 phosphorylation through the activation of Adenylate Cyclase | 0.575 | 0.009 (1) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +1.05 / 0.6% |
| 7 | `R-HSA-170660` | Adenylate cyclase activating pathway | 0.574 | 0.000 (0) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.45 / 8.0% |
| 8 | `R-HSA-416482` | G alpha (12/13) signalling events | 0.571 | 0.030 (5) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.45 / 8.0% |
| 9 | `R-HSA-193993` | Mineralocorticoid biosynthesis | 0.563 | 0.031 (3) | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +0.93 / 0.2% |
| 10 | `R-HSA-181429` | Serotonin Neurotransmitter Release Cycle | 0.556 | 0.000 (0) | Neuronal System > Transmission across Chemical Synapses | L2 | +0.83 / 0.3% |

#### 10.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|:---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.58 | 11.4% | — | `R-HSA-389397` Orexin and neuropeptides FF and QRFP bind to their respective receptors (0.545) |
| 2 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.65 | 10.0% | — | `R-HSA-199920` CREB phosphorylation (0.550) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.45 | 8.0% | — | `R-HSA-170670` Adenylate cyclase inhibitory pathway (0.619) |
| 4 | Immune System > Cytokine Signaling in Immune system | L2 | +1.95 | 2.8% | — | `R-HSA-982772` Growth hormone receptor signaling (0.623) |
| 5 | Signal Transduction | L1 | +1.80 | 2.4% | — | `R-HSA-166208` mTORC1-mediated signalling (0.534) |
| 6 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.40 | 1.1% | — | `R-HSA-9639288` Amino acids regulate mTORC1 (0.485) |
| 7 | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +1.05 | 0.6% | — | `R-HSA-442720` CREB1 phosphorylation through the activation of Adenylate Cyclase (0.575) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.28 | 0.5% | — | `R-HSA-199920` CREB phosphorylation (0.550) |
| 9 | Metabolism > Integration of energy metabolism | L2 | +1.09 | 0.4% | — | `R-HSA-400042` Adrenaline,noradrenaline inhibits insulin secretion (0.546) |
| 10 | Circadian clock | L1 | +0.92 | 0.3% | — | `R-HSA-1368108` BMAL1:CLOCK,NPAS2 activates circadian expression (0.461) |

---

