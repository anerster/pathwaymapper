# PathwayMapper — Automated Reactome Hierarchy Mapping Report

- **Generated**: 2026-12-06 14:50
- **Input CSV**: `/home/aner/GoogleDrive/Obsidianer2/AI engineer course/pathwaymapper/reports/wikipathways_10_sample.csv`
- **Architecture**: Transparent Dual-Branch Late Fusion (Branch 1: HGNC + `gene_group` + Human GO `LinearSVC` Path Fusion | Branch 2: `SapBERT` + Epoch-6 PK-LoRA `LinearSVC` Path Fusion | Zero black-box LLMs)
- **Fitness Gate Mode**: `STANDARD (95% cal. random TPR)` calibrated on Tier-1 Reactome-Pool random gene lists (`models/fitness_thresholds.json`)

---

## 1. Executive Summary

| Metric | Count | Share |
|---|---:|---:|
| **Total Input Pathways** | 10 | 100.0% |
| **Fitted — Confident (`FIT_CONFIDENT`)** | 2 | 20.0% |
| **Fitted — Uncertain / Review (`FIT_UNKNOWN`)** | 5 | 50.0% |
| **Discarded — Out-of-Hierarchy (`UNFITTABLE`)** | 3 | 30.0% |
| Missing / Unannotated `pathway_name` (Gene-Only Fallback) | 0 | 0.0% |
| Redundancy Alerts (`REDUNDANT_HIGH` / `OVERLAP_MODERATE`) | 0 / 1 | 10.0% |

### Summary Table — All Input Pathways

| # | Input Pathway Name | Genes (HGNC) | Fitness Status | Fitness Score | Branch Agreement | Redundancy | Fitted Adaptive M=10 Compartment | Combined Fit Prob | Weights (G / N) |
|---:|---|---:|---|---:|---|---|---|---:|---|
| 1 | Lung pathology of COVID 19 | 20/20 | **FIT_UNKNOWN** | 0.990 | BRANCH_CONFLICT | UNIQUE (J=0.16) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | 48.1% | 0.21 / 0.79 |
| 2 | Cardiac progenitor differentiation | 53/53 | **FIT_CONFIDENT** | 0.978 | SAME_DOMAIN_AGREE | UNIQUE (J=0.11) | Developmental Biology | 69.6% | 0.21 / 0.79 |
| 3 | Vitamin B12 metabolism | 54/54 | **UNFITTABLE** | 0.057 | EXACT_AGREE | UNIQUE (J=0.07) | DISCARDED (top tentative: Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors) | 95.8% | 0.22 / 0.78 |
| 4 | Kleefstra syndrome | 29/29 | **FIT_UNKNOWN** | 0.992 | BRANCH_CONFLICT | UNIQUE (J=0.29) | Chromatin organization | 10.1% | 0.21 / 0.79 |
| 5 | 4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression | 25/25 | **FIT_UNKNOWN** | 0.834 | BRANCH_CONFLICT | **OVERLAP_MODERATE** (J=0.23) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | 45.1% | 0.21 / 0.79 |
| 6 | Hypothesized pathways in pathogenesis of cardiovascular disease | 25/25 | **FIT_UNKNOWN** | 0.464 | BRANCH_CONFLICT | UNIQUE (J=0.15) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | 21.1% | 0.21 / 0.79 |
| 7 | Photodynamic therapy induced AP 1 survival signaling | 51/51 | **FIT_UNKNOWN** | 0.313 | BRANCH_CONFLICT | UNIQUE (J=0.11) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | 5.9% | 0.21 / 0.79 |
| 8 | S1P receptor signal transduction | 25/25 | **FIT_CONFIDENT** | 0.949 | SAME_DOMAIN_AGREE | UNIQUE (J=0.12) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | 17.7% | 0.21 / 0.79 |
| 9 | Cardiomyocyte signaling converging on titin | 33/33 | **UNFITTABLE** | 0.115 | BRANCH_CONFLICT | UNIQUE (J=0.11) | DISCARDED (top tentative: Muscle contraction) | 60.0% | 0.22 / 0.78 |
| 10 | Corticotropin releasing hormone signaling | 93/93 | **UNFITTABLE** | 0.057 | BRANCH_CONFLICT | UNIQUE (J=0.09) | DISCARDED (top tentative: Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins) | 18.8% | 0.21 / 0.79 |

### Mapped Level-1 Reactome Domain Distribution (Fitted Pathways)

| Reactome Level-1 Domain | Fitted Pathways |
|---|---:|
| Disease | 2 |
| Developmental Biology | 1 |
| Chromatin organization | 1 |
| Gene expression (Transcription) | 1 |
| Programmed Cell Death | 1 |
| Signal Transduction | 1 |

---

## 2. Detailed Per-Pathway Profiles (Top-10 Per Branch + Adaptive M=10 Compartment Fitting)

### Pathway 1: Lung pathology of COVID 19

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.990` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections` (Combined Path z = `+3.46`, Calibrated Fit Prob = `48.1%`)
- **Gene Normalization**: `20` Approved HGNC genes matched out of `20` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.03`, `raw_l1_margin = +0.20`, `max_centroid_cos = 0.379`, `go_modal_share = 0.60`, `go_pairwise_jaccard = 0.0870`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-918233` TRAF3-dependent IRF activation pathway (Jaccard = `0.156`, Overlap Coef = `0.294`, Shared = `5` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `STING1, TLR7, TLR8, TBK1, NFKB1, IRF3`

#### 1.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-6783783` | Interleukin-10 signaling | 0.387 | 0.117 (7) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +3.02 / 4.3% |
| 2 | `R-HSA-448706` | Interleukin-1 processing | 0.340 | 0.115 (3) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +3.02 / 4.3% |
| 3 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.333 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.82 / 1.5% |
| 4 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.328 | 0.098 (4) | Developmental Biology > Developmental Cell Lineages | L2 | +1.14 / 0.8% |
| 5 | `R-HSA-918233` | TRAF3-dependent IRF activation pathway | 0.317 | 0.156 (5) | Immune System > Innate Immune System | L2 | +5.78 / 45.7% |
| 6 | `R-HSA-3249367` | STAT6-mediated induction of chemokines | 0.289 | 0.095 (2) | Immune System > Innate Immune System | L2 | +5.78 / 45.7% |
| 7 | `R-HSA-9960525` | CASP5-mediated substrate cleavage | 0.289 | 0.087 (2) | Immune System > Innate Immune System | L2 | +5.78 / 45.7% |
| 8 | `R-HSA-9960519` | CASP4-mediated substrate cleavage | 0.288 | 0.087 (2) | Immune System > Innate Immune System | L2 | +5.78 / 45.7% |
| 9 | `R-HSA-5660668` | CLEC7A/inflammasome pathway | 0.284 | 0.083 (2) | Immune System > Innate Immune System | L2 | +5.78 / 45.7% |
| 10 | `R-HSA-5602410` | TLR3 deficiency - HSE | 0.278 | 0.050 (1) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.63 / 3.0% |

#### 1.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Immune System > Innate Immune System | L2 | +5.78 | 45.7% | `R-HSA-918233` TRAF3-dependent IRF activation pathway (0.317) |
| 2 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +3.02 | 4.3% | `R-HSA-6783783` Interleukin-10 signaling (0.387) |
| 3 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +2.85 | 3.7% | `R-HSA-1679131` Trafficking and processing of endosomal TLR (0.229) |
| 4 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.63 | 3.0% | `R-HSA-5602410` TLR3 deficiency - HSE (0.278) |
| 5 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 7/8 (TLR7/8) Cascade | L4 | +2.15 | 2.0% | `R-HSA-975110` TRAF6 mediated IRF7 activation in TLR7/8 or 9 signaling (0.187) |
| 6 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 9 (TLR9) Cascade | L4 | +2.15 | 2.0% | `R-HSA-975110` TRAF6 mediated IRF7 activation in TLR7/8 or 9 signaling (0.187) |
| 7 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 3 (TLR3) Cascade | L4 | +1.98 | 1.7% | `R-HSA-9828211` Regulation of TBK1, IKKε-mediated activation of IRF3, IRF7 upon TLR3 ligation (0.228) |
| 8 | Disease > Infectious disease > Viral Infection Pathways | L3 | +1.87 | 1.6% | `R-HSA-9920588` Dengue virus activates/modulates innate and adaptive immune responses (0.212) |
| 9 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.82 | 1.5% | `R-HSA-9692916` SARS-CoV-1 activates/modulates innate immune responses (0.333) |
| 10 | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +1.66 | 1.3% | `R-HSA-9824878` Regulation of TBK1, IKKε (IKBKE)-mediated activation of IRF3, IRF7 (0.163) |

#### 1.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9754560` | SARS-CoV-2 modulates autophagy | 0.739 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |
| 2 | `R-HSA-9705671` | SARS-CoV-2 activates/modulates innate and adaptive immune responses | 0.704 | 0.055 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |
| 3 | `R-HSA-9833109` | Evasion by RSV of host interferon responses | 0.701 | 0.080 (4) | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.57 / 26.5% |
| 4 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.693 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |
| 5 | `R-HSA-9692913` | SARS-CoV-1-mediated effects on programmed cell death | 0.683 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |
| 6 | `R-HSA-168277` | Influenza Virus Induced Apoptosis | 0.680 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +3.09 / 8.8% |
| 7 | `R-HSA-9754678` | SARS-CoV-2 modulates host translation machinery | 0.671 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |
| 8 | `R-HSA-9735871` | SARS-CoV-1 targets host intracellular signalling and regulatory pathways | 0.671 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |
| 9 | `R-HSA-9679191` | Potential therapeutics for SARS | 0.670 | 0.017 (2) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |
| 10 | `R-HSA-9755779` | SARS-CoV-2 targets host intracellular signalling and regulatory pathways | 0.665 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 / 56.7% |

#### 1.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.91 | 56.7% | `R-HSA-9754560` SARS-CoV-2 modulates autophagy (0.739) |
| 2 | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.57 | 26.5% | `R-HSA-9833109` Evasion by RSV of host interferon responses (0.701) |
| 3 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +3.09 | 8.8% | `R-HSA-168277` Influenza Virus Induced Apoptosis (0.680) |
| 4 | Disease > Infectious disease > Viral Infection Pathways > HIV Infection | L4 | +2.43 | 2.0% | `R-HSA-180534` Vpu mediated degradation of CD4 (0.490) |
| 5 | Disease > Infectious disease > Bacterial Infection Pathways > Uptake and actions of bacterial toxins | L4 | +2.21 | 1.2% | `R-HSA-8942233` Intestinal infectious diseases (0.491) |
| 6 | Disease > Diseases of metabolism | L2 | +2.13 | 1.0% | `R-HSA-9956551` OTC leader sequence variants cause OTC deficiency (0.463) |
| 7 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +2.08 | 0.9% | `R-HSA-9639775` Antimicrobial action and antimicrobial resistance in Mtb (0.500) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.02 | 0.8% | `R-HSA-5658034` HHAT G278V doesn't palmitoylate Hh-Np (0.494) |
| 9 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.60 | 0.3% | `R-HSA-5619045` Defective SLC34A2 causes pulmonary alveolar microlithiasis (PALM) (0.509) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by ERBB2 in Cancer | L3 | +1.43 | 0.2% | `R-HSA-9665250` Resistance of ERBB2 KD mutants to AEE788 (0.456) |

#### 1.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9692916` | SARS-CoV-1 activates/modulates innate immune responses | 0.617 | 0.138 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |
| 2 | `R-HSA-9705671` | SARS-CoV-2 activates/modulates innate and adaptive immune responses | 0.605 | 0.055 (8) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |
| 3 | `R-HSA-9833109` | Evasion by RSV of host interferon responses | 0.597 | 0.080 (4) | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.21 / 26.7% |
| 4 | `R-HSA-9754560` | SARS-CoV-2 modulates autophagy | 0.586 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |
| 5 | `R-HSA-9679191` | Potential therapeutics for SARS | 0.555 | 0.017 (2) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |
| 6 | `R-HSA-9692913` | SARS-CoV-1-mediated effects on programmed cell death | 0.549 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |
| 7 | `R-HSA-168277` | Influenza Virus Induced Apoptosis | 0.545 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.70 / 10.0% |
| 8 | `R-HSA-9735871` | SARS-CoV-1 targets host intracellular signalling and regulatory pathways | 0.540 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |
| 9 | `R-HSA-9755779` | SARS-CoV-2 targets host intracellular signalling and regulatory pathways | 0.533 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |
| 10 | `R-HSA-9754678` | SARS-CoV-2 modulates host translation machinery | 0.533 | 0.000 (0) | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 / 48.1% |

#### 1.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +3.46 | 48.1% | `R-HSA-9692916` SARS-CoV-1 activates/modulates innate immune responses (0.617) |
| 2 | Disease > Infectious disease > Viral Infection Pathways | L3 | +3.21 | 26.7% | `R-HSA-9833109` Evasion by RSV of host interferon responses (0.597) |
| 3 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +2.70 | 10.0% | `R-HSA-168277` Influenza Virus Induced Apoptosis (0.545) |
| 4 | Disease > Infectious disease > Viral Infection Pathways > HIV Infection | L4 | +2.18 | 3.1% | `R-HSA-180534` Vpu mediated degradation of CD4 (0.393) |
| 5 | Disease > Infectious disease > Bacterial Infection Pathways > Uptake and actions of bacterial toxins | L4 | +1.87 | 1.8% | `R-HSA-8942233` Intestinal infectious diseases (0.389) |
| 6 | Disease > Infectious disease > Bacterial Infection Pathways > Infection with Mycobacterium tuberculosis | L4 | +1.80 | 1.5% | `R-HSA-9639775` Antimicrobial action and antimicrobial resistance in Mtb (0.394) |
| 7 | Disease > Diseases of metabolism | L2 | +1.75 | 1.5% | `R-HSA-9956551` OTC leader sequence variants cause OTC deficiency (0.365) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.58 | 1.2% | `R-HSA-5658034` HHAT G278V doesn't palmitoylate Hh-Np (0.392) |
| 9 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.39 | 0.3% | `R-HSA-9824856` Defective regulation of TLR7 by endogenous ligand (0.420) |
| 10 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.22 | 0.5% | `R-HSA-5619045` Defective SLC34A2 causes pulmonary alveolar microlithiasis (PALM) (0.402) |

---

### Pathway 2: Cardiac progenitor differentiation

- **Decision**: **`FIT_CONFIDENT`** | **Fitness Score**: `0.978` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `Developmental Biology` (Combined Path z = `+4.16`, Calibrated Fit Prob = `69.6%`)
- **Gene Normalization**: `53` Approved HGNC genes matched out of `53` input tokens (100% matched)
- **Branch Agreement & Weights**: `SAME_DOMAIN_AGREE` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.28`, `raw_l1_margin = +0.51`, `max_centroid_cos = 0.406`, `go_modal_share = 0.45`, `go_pairwise_jaccard = 0.0270`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9733709` Cardiogenesis (Jaccard = `0.111`, Overlap Coef = `0.296`, Shared = `8` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `SOX2, NANOG, NODAL, POU5F1, FAM:Basic helix-loop-helix proteins, MESP1`

#### 2.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.328 | 0.111 (8) | Developmental Biology | L1 | +4.25 / 14.3% |
| 2 | `R-HSA-9823730` | Formation of definitive endoderm | 0.297 | 0.095 (6) | Developmental Biology > Gastrulation | L2 | +5.01 / 27.6% |
| 3 | `R-HSA-9754189` | Germ layer formation at gastrulation | 0.292 | 0.094 (6) | Developmental Biology > Gastrulation | L2 | +5.01 / 27.6% |
| 4 | `R-HSA-9827857` | Specification of primordial germ cells | 0.289 | 0.083 (5) | Reproduction | L1 | +1.43 / 1.3% |
| 5 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.257 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +2.11 / 2.3% |
| 6 | `R-HSA-2892245` | POU5F1 (OCT4), SOX2, NANOG repress genes related to differentiation | 0.249 | 0.057 (3) | Developmental Biology | L1 | +4.25 / 14.3% |
| 7 | `R-HSA-9834899` | Specification of the neural plate border | 0.247 | 0.061 (4) | Developmental Biology > Gastrulation | L2 | +5.01 / 27.6% |
| 8 | `R-HSA-9823739` | Formation of the anterior neural plate | 0.244 | 0.085 (5) | Developmental Biology > Gastrulation | L2 | +5.01 / 27.6% |
| 9 | `R-HSA-9758920` | Formation of lateral plate mesoderm | 0.214 | 0.036 (2) | Developmental Biology > Gastrulation | L2 | +5.01 / 27.6% |
| 10 | `R-HSA-9832991` | Formation of the posterior neural plate | 0.211 | 0.050 (3) | Developmental Biology > Gastrulation | L2 | +5.01 / 27.6% |

#### 2.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Developmental Biology > Gastrulation | L2 | +5.01 | 27.6% | `R-HSA-9823730` Formation of definitive endoderm (0.297) |
| 2 | Developmental Biology | L1 | +4.25 | 14.3% | `R-HSA-9733709` Cardiogenesis (0.328) |
| 3 | Muscle contraction | L1 | +3.06 | 5.1% | `R-HSA-390522` Striated Muscle Contraction (0.199) |
| 4 | Metabolism of proteins | L1 | +2.53 | 3.2% | `R-HSA-400511` Synthesis, secretion, and inactivation of Glucose-dependent Insulinotropic Polypeptide (GIP) (0.210) |
| 5 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.42 | 3.0% | `R-HSA-2428933` SHC-related events triggered by IGF1R (0.183) |
| 6 | Developmental Biology > Developmental Cell Lineages | L2 | +2.11 | 2.3% | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.257) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.75 | 1.7% | `R-HSA-9669921` KIT mutants bind TKIs (0.163) |
| 8 | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.61 | 1.5% | `R-HSA-445144` Signal transduction by L1 (0.112) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.44 | 1.3% | `R-HSA-5339717` Signaling by LRP5 mutants (0.123) |
| 10 | Reproduction | L1 | +1.43 | 1.3% | `R-HSA-9827857` Specification of primordial germ cells (0.289) |

#### 2.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.812 | 0.111 (8) | Developmental Biology | L1 | +4.13 / 72.9% |
| 2 | `R-HSA-525793` | Myogenesis | 0.727 | 0.025 (2) | Developmental Biology | L1 | +4.13 / 72.9% |
| 3 | `R-HSA-9761174` | Formation of intermediate mesoderm | 0.722 | 0.034 (2) | Developmental Biology > Gastrulation | L2 | +2.70 / 2.8% |
| 4 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.699 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +3.58 / 20.9% |
| 5 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.685 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.58 / 20.9% |
| 6 | `R-HSA-9938206` | Developmental Lineage of Mammary Stem Cells | 0.674 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.58 / 20.9% |
| 7 | `R-HSA-9796292` | Formation of axial mesoderm | 0.673 | 0.031 (2) | Developmental Biology > Gastrulation | L2 | +2.70 / 2.8% |
| 8 | `R-HSA-9758920` | Formation of lateral plate mesoderm | 0.673 | 0.036 (2) | Developmental Biology > Gastrulation | L2 | +2.70 / 2.8% |
| 9 | `R-HSA-9927432` | Developmental Lineage of Mammary Gland Myoepithelial Cells | 0.672 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.58 / 20.9% |
| 10 | `R-HSA-9981148` | Developmental Lineage of Pancreatic Endocrine Mid Progenitor Cells | 0.670 | 0.012 (1) | Developmental Biology > Developmental Cell Lineages | L2 | +3.58 / 20.9% |

#### 2.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Developmental Biology | L1 | +4.13 | 72.9% | `R-HSA-9733709` Cardiogenesis (0.812) |
| 2 | Developmental Biology > Developmental Cell Lineages | L2 | +3.58 | 20.9% | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.699) |
| 3 | Developmental Biology > Gastrulation | L2 | +2.70 | 2.8% | `R-HSA-9761174` Formation of intermediate mesoderm (0.722) |
| 4 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +2.00 | 0.6% | `R-HSA-9733458` Induction of Cell-Cell Fusion (0.600) |
| 5 | Signal Transduction > Signaling by TGFB family members | L2 | +1.73 | 0.3% | `R-HSA-201451` Signaling by BMP (0.612) |
| 6 | Metabolism of proteins | L1 | +1.70 | 0.3% | `R-HSA-2022377` Metabolism of Angiotensinogen to Angiotensins (0.511) |
| 7 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.58 | 0.2% | `R-HSA-139910` Activation of BMF and translocation to mitochondria (0.601) |
| 8 | Disease > Infectious disease > Viral Infection Pathways > Influenza Infection | L4 | +1.36 | 0.1% | `R-HSA-168302` Budding (0.464) |
| 9 | Extracellular matrix organization | L1 | +1.36 | 0.1% | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.606) |
| 10 | Signal Transduction > Signaling by NOTCH | L2 | +1.35 | 0.1% | `R-HSA-1912399` Pre-NOTCH Processing in the Endoplasmic Reticulum (0.505) |

#### 2.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9733709` | Cardiogenesis | 0.709 | 0.111 (8) | Developmental Biology | L1 | +4.16 / 69.6% |
| 2 | `R-HSA-9761174` | Formation of intermediate mesoderm | 0.606 | 0.034 (2) | Developmental Biology > Gastrulation | L2 | +3.19 / 6.2% |
| 3 | `R-HSA-525793` | Myogenesis | 0.606 | 0.025 (2) | Developmental Biology | L1 | +4.16 / 69.6% |
| 4 | `R-HSA-9937080` | Developmental Lineage of Multipotent Pancreatic Progenitor Cells | 0.605 | 0.076 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +3.26 / 17.5% |
| 5 | `R-HSA-9758920` | Formation of lateral plate mesoderm | 0.575 | 0.036 (2) | Developmental Biology > Gastrulation | L2 | +3.19 / 6.2% |
| 6 | `R-HSA-9796292` | Formation of axial mesoderm | 0.564 | 0.031 (2) | Developmental Biology > Gastrulation | L2 | +3.19 / 6.2% |
| 7 | `R-HSA-9823730` | Formation of definitive endoderm | 0.562 | 0.095 (6) | Developmental Biology > Gastrulation | L2 | +3.19 / 6.2% |
| 8 | `R-HSA-9834899` | Specification of the neural plate border | 0.556 | 0.061 (4) | Developmental Biology > Gastrulation | L2 | +3.19 / 6.2% |
| 9 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.555 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.26 / 17.5% |
| 10 | `R-HSA-9938206` | Developmental Lineage of Mammary Stem Cells | 0.550 | 0.000 (0) | Developmental Biology > Developmental Cell Lineages | L2 | +3.26 / 17.5% |

#### 2.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Developmental Biology | L1 | +4.16 | 69.6% | `R-HSA-9733709` Cardiogenesis (0.709) |
| 2 | Developmental Biology > Developmental Cell Lineages | L2 | +3.26 | 17.5% | `R-HSA-9937080` Developmental Lineage of Multipotent Pancreatic Progenitor Cells (0.605) |
| 3 | Developmental Biology > Gastrulation | L2 | +3.19 | 6.2% | `R-HSA-9761174` Formation of intermediate mesoderm (0.606) |
| 4 | Metabolism of proteins | L1 | +1.87 | 0.7% | `R-HSA-2022377` Metabolism of Angiotensinogen to Angiotensins (0.420) |
| 5 | Signal Transduction > Signaling by TGFB family members | L2 | +1.66 | 0.6% | `R-HSA-201451` Signaling by BMP (0.520) |
| 6 | Muscle contraction | L1 | +1.57 | 0.3% | `R-HSA-390522` Striated Muscle Contraction (0.460) |
| 7 | Disease > Infectious disease > Viral Infection Pathways > SARS-CoV Infections | L4 | +1.44 | 0.6% | `R-HSA-9733458` Induction of Cell-Cell Fusion (0.476) |
| 8 | Extracellular matrix organization | L1 | +1.33 | 0.3% | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.494) |
| 9 | Signal Transduction > Signaling by NOTCH | L2 | +1.19 | 0.2% | `R-HSA-1912399` Pre-NOTCH Processing in the Endoplasmic Reticulum (0.429) |
| 10 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.14 | 0.3% | `R-HSA-139910` Activation of BMF and translocation to mitochondria (0.478) |

---

### Pathway 3: Vitamin B12 metabolism

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.057` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `DISCARDED (top tentative: Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors)` (Combined Path z = `+4.69`, Calibrated Fit Prob = `95.8%`)
- **Gene Normalization**: `54` Approved HGNC genes matched out of `54` input tokens (100% matched)
- **Branch Agreement & Weights**: `EXACT_AGREE` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.68`, `raw_l1_margin = -0.65`, `max_centroid_cos = 0.306`, `go_modal_share = 0.20`, `go_pairwise_jaccard = 0.0148`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9759218` Cobalamin (Cbl) metabolism (Jaccard = `0.070`, Overlap Coef = `0.571`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TCN1, MMAB, LRP2, MTHFR, SHMT2, FAM:Flavoproteins`

#### 3.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-8964026` | Chylomicron clearance | 0.270 | 0.054 (3) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +2.66 / 5.3% |
| 2 | `R-HSA-9968734` | Differentiation of Circulating Monocytes | 0.261 | 0.068 (5) | Developmental Biology > Developmental Cell Lineages | L2 | +1.20 / 1.5% |
| 3 | `R-HSA-8964011` | HDL clearance | 0.254 | 0.054 (3) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +2.66 / 5.3% |
| 4 | `R-HSA-5682113` | Defective ABCA1 causes TGD | 0.254 | 0.037 (2) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | -0.77 / 0.3% |
| 5 | `R-HSA-6783783` | Interleukin-10 signaling | 0.249 | 0.063 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.32 / 4.0% |
| 6 | `R-HSA-448706` | Interleukin-1 processing | 0.249 | 0.068 (4) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.32 / 4.0% |
| 7 | `R-HSA-381426` | Regulation of Insulin-like Growth Factor (IGF) transport and uptake by Insulin-like Growth Factor Binding Proteins (IGFBPs) | 0.248 | 0.053 (9) | Metabolism of proteins | L1 | +1.98 / 3.0% |
| 8 | `R-HSA-3000471` | Scavenging by Class B Receptors | 0.240 | 0.067 (4) | Vesicle-mediated transport | L1 | +1.93 / 2.8% |
| 9 | `R-HSA-9936686` | Aggregated β-amyloid interacts with fibrinogen | 0.239 | 0.055 (3) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | +0.47 / 0.8% |
| 10 | `R-HSA-2168880` | Scavenging of heme from plasma | 0.236 | 0.063 (4) | Vesicle-mediated transport | L1 | +1.93 / 2.8% |

#### 3.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +2.95 | 6.8% | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.223) |
| 2 | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +2.66 | 5.3% | `R-HSA-8964026` Chylomicron clearance (0.270) |
| 3 | Hemostasis | L1 | +2.36 | 4.1% | `R-HSA-9769733` Fibrin formation (0.214) |
| 4 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.32 | 4.0% | `R-HSA-6783783` Interleukin-10 signaling (0.249) |
| 5 | Immune System > Innate Immune System | L2 | +2.01 | 3.1% | `R-HSA-5660668` CLEC7A/inflammasome pathway (0.220) |
| 6 | Metabolism of proteins | L1 | +1.98 | 3.0% | `R-HSA-381426` Regulation of Insulin-like Growth Factor (IGF) transport and uptake by Insulin-like Growth Factor Binding Proteins (IGFBPs) (0.248) |
| 7 | Metabolism > Metabolism of amino acids and derivatives | L2 | +1.94 | 2.9% | `R-HSA-1614603` Cysteine formation from homocysteine (0.207) |
| 8 | Vesicle-mediated transport | L1 | +1.93 | 2.8% | `R-HSA-3000471` Scavenging by Class B Receptors (0.240) |
| 9 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.57 | 2.1% | `R-HSA-9707616` Heme signaling (0.156) |
| 10 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.54 | 2.0% | `R-HSA-114608` Platelet degranulation (0.231) |

#### 3.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9759218` | Cobalamin (Cbl) metabolism | 0.938 | 0.070 (4) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 2 | `R-HSA-9758881` | Uptake of dietary cobalamins into enterocytes | 0.857 | 0.049 (3) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 3 | `R-HSA-196819` | Vitamin B1 (thiamin) metabolism | 0.855 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 4 | `R-HSA-196757` | Metabolism of folate and pterines | 0.815 | 0.029 (2) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 5 | `R-HSA-196780` | Biotin transport and metabolism | 0.807 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 6 | `R-HSA-196843` | Vitamin B2 (riboflavin) metabolism | 0.801 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 7 | `R-HSA-6806664` | Metabolism of vitamin K | 0.741 | 0.000 (0) | Metabolism | L1 | +1.32 / 0.0% |
| 8 | `R-HSA-196807` | Nicotinate metabolism | 0.736 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 9 | `R-HSA-196836` | Vitamin C (ascorbate) metabolism | 0.720 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |
| 10 | `R-HSA-947581` | Molybdenum cofactor biosynthesis | 0.707 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 / 98.5% |

#### 3.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +5.20 | 98.5% | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.938) |
| 2 | Metabolism > Metabolism of amino acids and derivatives | L2 | +3.17 | 1.0% | `R-HSA-2408550` Metabolism of ingested H2SeO4 and H2SeO3 into H2Se (0.703) |
| 3 | Metabolism > Biological oxidations > Phase I - Functionalization of compounds | L3 | +2.07 | 0.1% | `R-HSA-211916` Vitamins (0.613) |
| 4 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives | L2 | +1.96 | 0.1% | `R-HSA-9033807` ABO blood group biosynthesis (0.567) |
| 5 | Metabolism > Aerobic respiration and respiratory electron transport | L2 | +1.92 | 0.1% | `R-HSA-9854311` Maturation of TCA enzymes and regulation of TCA cycle (0.632) |
| 6 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives > Glycosaminoglycan metabolism | L3 | +1.77 | 0.0% | `R-HSA-174362` Transport and metabolism of PAPS (0.583) |
| 7 | Metabolism > Integration of energy metabolism | L2 | +1.63 | 0.0% | `R-HSA-163767` PP2A-mediated dephosphorylation of key metabolic factors (0.488) |
| 8 | Metabolism | L1 | +1.32 | 0.0% | `R-HSA-6806664` Metabolism of vitamin K (0.741) |
| 9 | Metabolism > Metabolism of lipids > Fatty acid metabolism | L3 | +1.29 | 0.0% | `R-HSA-2046105` Linoleic acid (LA) metabolism (0.629) |
| 10 | Circadian clock | L1 | +1.18 | 0.0% | `R-HSA-9932298` Degradation of CRY and PER proteins (0.450) |

#### 3.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9759218` | Cobalamin (Cbl) metabolism | 0.778 | 0.070 (4) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |
| 2 | `R-HSA-9758881` | Uptake of dietary cobalamins into enterocytes | 0.699 | 0.049 (3) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |
| 3 | `R-HSA-196819` | Vitamin B1 (thiamin) metabolism | 0.666 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |
| 4 | `R-HSA-196757` | Metabolism of folate and pterines | 0.656 | 0.029 (2) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |
| 5 | `R-HSA-196780` | Biotin transport and metabolism | 0.631 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |
| 6 | `R-HSA-196843` | Vitamin B2 (riboflavin) metabolism | 0.627 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |
| 7 | `R-HSA-6806664` | Metabolism of vitamin K | 0.579 | 0.000 (0) | Metabolism | L1 | +1.01 / 0.1% |
| 8 | `R-HSA-196807` | Nicotinate metabolism | 0.578 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |
| 9 | `R-HSA-9927020` | Heme assimilation | 0.575 | 0.031 (2) | Disease | L1 | +0.98 / 0.0% |
| 10 | `R-HSA-196836` | Vitamin C (ascorbate) metabolism | 0.566 | 0.000 (0) | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 / 95.8% |

#### 3.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Metabolism > Metabolism of vitamins and cofactors > Metabolism of water-soluble vitamins and cofactors | L3 | +4.69 | 95.8% | `R-HSA-9759218` Cobalamin (Cbl) metabolism (0.778) |
| 2 | Metabolism > Metabolism of amino acids and derivatives | L2 | +2.90 | 2.2% | `R-HSA-2408550` Metabolism of ingested H2SeO4 and H2SeO3 into H2Se (0.552) |
| 3 | Metabolism > Biological oxidations > Phase I - Functionalization of compounds | L3 | +1.65 | 0.2% | `R-HSA-211916` Vitamins (0.478) |
| 4 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives | L2 | +1.62 | 0.2% | `R-HSA-9033807` ABO blood group biosynthesis (0.441) |
| 5 | Metabolism > Aerobic respiration and respiratory electron transport | L2 | +1.61 | 0.2% | `R-HSA-9854311` Maturation of TCA enzymes and regulation of TCA cycle (0.494) |
| 6 | Metabolism > Metabolism of carbohydrates and carbohydrate derivatives > Glycosaminoglycan metabolism | L3 | +1.42 | 0.1% | `R-HSA-174362` Transport and metabolism of PAPS (0.454) |
| 7 | Metabolism > Integration of energy metabolism | L2 | +1.34 | 0.1% | `R-HSA-163767` PP2A-mediated dephosphorylation of key metabolic factors (0.384) |
| 8 | Metabolism > Metabolism of lipids > Fatty acid metabolism | L3 | +1.18 | 0.1% | `R-HSA-2046106` alpha-linolenic acid (ALA) metabolism (0.492) |
| 9 | Vesicle-mediated transport | L1 | +1.07 | 0.0% | `R-HSA-2168880` Scavenging of heme from plasma (0.528) |
| 10 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.06 | 0.0% | `R-HSA-912631` Regulation of signaling by CBL (0.396) |

---

### Pathway 4: Kleefstra syndrome

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.992` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `Chromatin organization` (Combined Path z = `+2.79`, Calibrated Fit Prob = `10.1%`)
- **Gene Normalization**: `29` Approved HGNC genes matched out of `29` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.16`, `raw_l1_margin = -0.16`, `max_centroid_cos = 0.523`, `go_modal_share = 0.52`, `go_pairwise_jaccard = 0.1171`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (Jaccard = `0.286`, Overlap Coef = `0.480`, Shared = `12` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `ACTL6A, SMARCD1, SMARCC1, FAM:BAF complex subunits, SMARCA2, GO_F:GO:0140658`

#### 4.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9934037` | Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) | 0.559 | 0.286 (12) | Chromatin organization | L1 | +7.48 / 78.9% |
| 2 | `R-HSA-9933939` | Formation of the polybromo-BAF (pBAF) complex | 0.536 | 0.237 (9) | Chromatin organization | L1 | +7.48 / 78.9% |
| 3 | `R-HSA-9933946` | Formation of the embryonic stem cell BAF (esBAF) complex | 0.515 | 0.231 (9) | Chromatin organization | L1 | +7.48 / 78.9% |
| 4 | `R-HSA-9933937` | Formation of the canonical BAF (cBAF) complex | 0.513 | 0.205 (8) | Chromatin organization | L1 | +7.48 / 78.9% |
| 5 | `R-HSA-9933947` | Formation of the non-canonical BAF (ncBAF) complex | 0.501 | 0.211 (8) | Chromatin organization | L1 | +7.48 / 78.9% |
| 6 | `R-HSA-8939243` | RUNX1 interacts with co-factors whose precise effect on RUNX1 targets is not known | 0.475 | 0.218 (12) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.99 / 1.6% |
| 7 | `R-HSA-3214858` | RMTs methylate histone arginines | 0.451 | 0.138 (13) | Chromatin organization | L1 | +7.48 / 78.9% |
| 8 | `R-HSA-9845323` | Regulation of endogenous retroelements by Piwi-interacting RNAs (piRNAs) | 0.412 | 0.115 (13) | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +3.48 / 2.5% |
| 9 | `R-HSA-9824585` | Regulation of MITF-M-dependent genes involved in pigmentation | 0.400 | 0.183 (11) | Developmental Biology | L1 | +3.19 / 2.0% |
| 10 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.368 | 0.133 (4) | Disease | L1 | +2.32 / 0.9% |

#### 4.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Chromatin organization | L1 | +7.48 | 78.9% | `R-HSA-9934037` Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) (0.559) |
| 2 | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +3.48 | 2.5% | `R-HSA-9845323` Regulation of endogenous retroelements by Piwi-interacting RNAs (piRNAs) (0.412) |
| 3 | Developmental Biology | L1 | +3.19 | 2.0% | `R-HSA-9824585` Regulation of MITF-M-dependent genes involved in pigmentation (0.400) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.99 | 1.6% | `R-HSA-8939243` RUNX1 interacts with co-factors whose precise effect on RUNX1 targets is not known (0.475) |
| 5 | Disease | L1 | +2.32 | 0.9% | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.368) |
| 6 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.93 | 0.7% | `R-HSA-6804760` Regulation of TP53 Activity through Methylation (0.136) |
| 7 | Circadian clock | L1 | +1.06 | 0.3% | `R-HSA-9933387` RORA,B,C and NR1D1 (REV-ERBA) regulate gene expression (0.208) |
| 8 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +1.06 | 0.3% | `R-HSA-8953750` Transcriptional Regulation by E2F6 (0.143) |
| 9 | Organelle biogenesis and maintenance | L1 | +0.61 | 0.2% | `R-HSA-2151201` Transcriptional activation of mitochondrial biogenesis (0.152) |
| 10 | Metabolism of proteins > Post-translational protein modification | L2 | +0.60 | 0.2% | `R-HSA-5689603` UCH proteinases (0.240) |

#### 4.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.620 | 0.133 (4) | Disease | L1 | +1.78 / 5.0% |
| 2 | `R-HSA-9670615` | Defective Inhibition of DNA Recombination at Telomere Due to ATRX Mutations | 0.614 | 0.000 (0) | Disease | L1 | +1.78 / 5.0% |
| 3 | `R-HSA-5467337` | APC truncation mutants have impaired AXIN binding | 0.611 | 0.000 (0) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.60 / 3.4% |
| 4 | `R-HSA-9687136` | Aberrant regulation of mitotic exit in cancer due to RB1 defects | 0.608 | 0.000 (0) | Disease | L1 | +1.78 / 5.0% |
| 5 | `R-HSA-5602415` | UNC93B1 deficiency - HSE | 0.601 | 0.000 (0) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.08 / 9.9% |
| 6 | `R-HSA-9661070` | Defective translocation of RB1 mutants to the nucleus | 0.596 | 0.000 (0) | Disease | L1 | +1.78 / 5.0% |
| 7 | `R-HSA-5603027` | IKBKG deficiency causes anhidrotic ectodermal dysplasia with immunodeficiency (EDA-ID) (via TLR) | 0.589 | 0.000 (0) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.08 / 9.9% |
| 8 | `R-HSA-9918449` | Defective visual phototransduction due to STRA6 loss of function | 0.588 | 0.000 (0) | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +1.36 / 1.9% |
| 9 | `R-HSA-9763198` | Impaired BRCA2 binding to SEM1 (DSS1) | 0.587 | 0.000 (0) | Disease > Diseases of DNA repair | L2 | +2.03 / 8.8% |
| 10 | `R-HSA-9670613` | Defective Inhibition of DNA Recombination at Telomere Due to DAXX Mutations | 0.584 | 0.000 (0) | Disease | L1 | +1.78 / 5.0% |

#### 4.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.31 | 16.5% | `R-HSA-5619052` Defective SLC9A9 causes autism 16 (AUTS16) (0.570) |
| 2 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +2.08 | 9.9% | `R-HSA-5602415` UNC93B1 deficiency - HSE (0.601) |
| 3 | Disease > Diseases of DNA repair | L2 | +2.03 | 8.8% | `R-HSA-9763198` Impaired BRCA2 binding to SEM1 (DSS1) (0.587) |
| 4 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.88 | 6.3% | `R-HSA-2033515` t(4;14) translocations of FGFR3 (0.525) |
| 5 | Disease > Diseases of metabolism | L2 | +1.80 | 5.3% | `R-HSA-5083636` Defective GALNT12 causes CRCS1 (0.555) |
| 6 | Disease | L1 | +1.78 | 5.0% | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.620) |
| 7 | Cell Cycle > Cell Cycle, Mitotic > M Phase | L3 | +1.73 | 4.5% | `R-HSA-2467813` Separation of Sister Chromatids (0.539) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.60 | 3.4% | `R-HSA-5467337` APC truncation mutants have impaired AXIN binding (0.611) |
| 9 | Chromatin organization | L1 | +1.54 | 2.9% | `R-HSA-9933946` Formation of the embryonic stem cell BAF (esBAF) complex (0.490) |
| 10 | Disease > Diseases of metabolism > Diseases of glycosylation > Diseases associated with glycosylation precursor biosynthesis | L4 | +1.53 | 2.9% | `R-HSA-4755609` Defective DHDDS causes RP59 (0.548) |

#### 4.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9944997` | Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome | 0.567 | 0.133 (4) | Disease | L1 | +1.89 / 6.1% |
| 2 | `R-HSA-9670615` | Defective Inhibition of DNA Recombination at Telomere Due to ATRX Mutations | 0.499 | 0.000 (0) | Disease | L1 | +1.89 / 6.1% |
| 3 | `R-HSA-9933946` | Formation of the embryonic stem cell BAF (esBAF) complex | 0.495 | 0.231 (9) | Chromatin organization | L1 | +2.79 / 10.1% |
| 4 | `R-HSA-5467337` | APC truncation mutants have impaired AXIN binding | 0.489 | 0.000 (0) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.29 / 3.0% |
| 5 | `R-HSA-9687136` | Aberrant regulation of mitotic exit in cancer due to RB1 defects | 0.488 | 0.000 (0) | Disease | L1 | +1.89 / 6.1% |
| 6 | `R-HSA-9934037` | Formation of neuronal progenitor and neuronal BAF (npBAF and nBAF) | 0.487 | 0.286 (12) | Chromatin organization | L1 | +2.79 / 10.1% |
| 7 | `R-HSA-9661070` | Defective translocation of RB1 mutants to the nucleus | 0.478 | 0.000 (0) | Disease | L1 | +1.89 / 6.1% |
| 8 | `R-HSA-5602415` | UNC93B1 deficiency - HSE | 0.476 | 0.000 (0) | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.67 / 7.1% |
| 9 | `R-HSA-9670613` | Defective Inhibition of DNA Recombination at Telomere Due to DAXX Mutations | 0.476 | 0.000 (0) | Disease | L1 | +1.89 / 6.1% |
| 10 | `R-HSA-9933937` | Formation of the canonical BAF (cBAF) complex | 0.474 | 0.205 (8) | Chromatin organization | L1 | +2.79 / 10.1% |

#### 4.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Chromatin organization | L1 | +2.79 | 10.1% | `R-HSA-9933946` Formation of the embryonic stem cell BAF (esBAF) complex (0.495) |
| 2 | Disease | L1 | +1.89 | 6.1% | `R-HSA-9944997` Loss of Function of KMT2D in MLL4 Complex Formation in Kabuki Syndrome (0.567) |
| 3 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.82 | 10.3% | `R-HSA-5619052` Defective SLC9A9 causes autism 16 (AUTS16) (0.450) |
| 4 | Disease > Diseases of Immune System > Diseases associated with the TLR signaling cascade | L3 | +1.67 | 7.1% | `R-HSA-5602415` UNC93B1 deficiency - HSE (0.476) |
| 5 | Disease > Diseases of DNA repair | L2 | +1.64 | 6.5% | `R-HSA-9763198` Impaired BRCA2 binding to SEM1 (DSS1) (0.467) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.53 | 5.0% | `R-HSA-2033515` t(4;14) translocations of FGFR3 (0.416) |
| 7 | Disease > Diseases of metabolism | L2 | +1.45 | 4.3% | `R-HSA-5083636` Defective GALNT12 causes CRCS1 (0.442) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.29 | 3.0% | `R-HSA-5467337` APC truncation mutants have impaired AXIN binding (0.489) |
| 9 | Cell Cycle > Cell Cycle, Mitotic > M Phase | L3 | +1.29 | 3.4% | `R-HSA-2299718` Condensation of Prophase Chromosomes (0.444) |
| 10 | Disease > Diseases of metabolism > Diseases of glycosylation > Diseases associated with glycosylation precursor biosynthesis | L4 | +1.23 | 2.6% | `R-HSA-4755609` Defective DHDDS causes RP59 (0.433) |

---

### Pathway 5: 4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.834` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway` (Combined Path z = `+2.79`, Calibrated Fit Prob = `45.1%`)
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.07`, `raw_l1_margin = -0.19`, `max_centroid_cos = 0.318`, `go_modal_share = 0.44`, `go_pairwise_jaccard = 0.0367`
- **Redundancy Check**: **`OVERLAP_MODERATE`** — nearest Reactome pathway: `R-HSA-9842640` Signaling by LTK in cancer (Jaccard = `0.231`, Overlap Coef = `0.857`, Shared = `6` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `MAPK3, MAPK1, GO_P:GO:0008286, GO_P:GO:0045595, FAM:Mitogen-activated protein kinase 3 and 1 (ERK1/2) family, GO_P:GO:0030097`

#### 5.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9842640` | Signaling by LTK in cancer | 0.467 | 0.231 (6) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.84 / 1.0% |
| 2 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.449 | 0.192 (5) | Signal Transduction | L1 | +6.80 / 70.2% |
| 3 | `R-HSA-9652169` | Signaling by MAP2K mutants | 0.430 | 0.160 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +2.46 / 1.7% |
| 4 | `R-HSA-389357` | CD28 dependent PI3K/Akt signaling | 0.412 | 0.174 (8) | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +1.96 / 1.1% |
| 5 | `R-HSA-165181` | Inhibition of TSC complex formation by AKT (PKB) | 0.389 | 0.111 (3) | Signal Transduction | L1 | +6.80 / 70.2% |
| 6 | `R-HSA-9927354` | Co-stimulation by ICOS | 0.376 | 0.200 (6) | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +1.96 / 1.1% |
| 7 | `R-HSA-170968` | Frs2-mediated activation | 0.313 | 0.121 (4) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +0.85 / 0.4% |
| 8 | `R-HSA-912631` | Regulation of signaling by CBL | 0.306 | 0.146 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +0.97 / 0.5% |
| 9 | `R-HSA-9027276` | Erythropoietin activates Phosphoinositide-3-kinase (PI3K) | 0.292 | 0.121 (4) | Signal Transduction | L1 | +6.80 / 70.2% |
| 10 | `R-HSA-198203` | PI3K/AKT activation | 0.292 | 0.133 (4) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +0.85 / 0.4% |

#### 5.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Signal Transduction | L1 | +6.80 | 70.2% | `R-HSA-5674499` Negative feedback regulation of MAPK pathway (0.449) |
| 2 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +2.46 | 1.7% | `R-HSA-9652169` Signaling by MAP2K mutants (0.430) |
| 3 | Immune System > Adaptive Immune System > Regulation of T cell activation by CD28 family | L3 | +1.96 | 1.1% | `R-HSA-389357` CD28 dependent PI3K/Akt signaling (0.412) |
| 4 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.87 | 1.0% | `R-HSA-9670439` Signaling by phosphorylated juxtamembrane, extracellular and kinase domain KIT mutants (0.227) |
| 5 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.84 | 1.0% | `R-HSA-9842640` Signaling by LTK in cancer (0.467) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.63 | 0.8% | `R-HSA-1839117` Signaling by cytosolic FGFR1 fusion mutants (0.162) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > FLT3 signaling in disease > Drug resistance of FLT3 mutants | L4 | +1.37 | 0.6% | `R-HSA-9702569` KW2449-resistant FLT3 mutants (0.033) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.33 | 0.6% | `R-HSA-5358747` CTNNB1 S33 mutants aren't phosphorylated (0.062) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by ERBB2 in Cancer | L3 | +1.33 | 0.6% | `R-HSA-9665348` Signaling by ERBB2 ECD mutants (0.204) |
| 10 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.19 | 0.6% | `R-HSA-5628897` TP53 Regulates Metabolic Genes (0.235) |

#### 5.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9945556` | Transcriptional regulation of multiciliogenesis | 0.765 | 0.000 (0) | Organelle biogenesis and maintenance | L1 | +1.30 / 0.4% |
| 2 | `R-HSA-69895` | Transcriptional  activation of  cell cycle inhibitor p21 | 0.719 | 0.000 (0) | Cell Cycle | L1 | +0.55 / 0.1% |
| 3 | `R-HSA-1362277` | Transcription of E2F targets under negative control by DREAM complex | 0.709 | 0.000 (0) | Cell Cycle > Cell Cycle, Mitotic | L2 | +1.59 / 0.8% |
| 4 | `R-HSA-8869496` | TFAP2A acts as a transcriptional repressor during retinoic acid induced cell differentiation | 0.698 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 / 64.4% |
| 5 | `R-HSA-8953750` | Transcriptional Regulation by E2F6 | 0.696 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 / 64.4% |
| 6 | `R-HSA-450385` | Butyrate Response Factor 1 (BRF1) binds and destabilizes mRNA | 0.687 | 0.024 (1) | Metabolism of RNA | L1 | +0.41 / 0.1% |
| 7 | `R-HSA-9617828` | FOXO-mediated transcription of cell cycle genes | 0.682 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 / 64.4% |
| 8 | `R-HSA-9825892` | Regulation of MITF-M-dependent genes involved in cell cycle and proliferation | 0.680 | 0.000 (0) | Developmental Biology | L1 | +2.39 / 4.9% |
| 9 | `R-HSA-8941332` | RUNX2 regulates genes involved in cell migration | 0.679 | 0.031 (1) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 / 64.4% |
| 10 | `R-HSA-5660489` | MTF1 activates gene expression | 0.679 | 0.000 (0) | Cellular responses to stimuli | L1 | +0.93 / 0.2% |

#### 5.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 | 64.4% | `R-HSA-8869496` TFAP2A acts as a transcriptional repressor during retinoic acid induced cell differentiation (0.698) |
| 2 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.84 | 13.6% | `R-HSA-6803211` TP53 Regulates Transcription of Death Receptors and Ligands (0.610) |
| 3 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.47 | 5.9% | `R-HSA-8877330` RUNX1 and FOXP3 control the development of regulatory T lymphocytes (Tregs) (0.676) |
| 4 | Developmental Biology | L1 | +2.39 | 4.9% | `R-HSA-9825892` Regulation of MITF-M-dependent genes involved in cell cycle and proliferation (0.680) |
| 5 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.07 | 2.4% | `R-HSA-1234158` Regulation of gene expression by Hypoxia-inducible Factor (0.636) |
| 6 | Cell Cycle > Cell Cycle, Mitotic | L2 | +1.59 | 0.8% | `R-HSA-1362277` Transcription of E2F targets under negative control by DREAM complex (0.709) |
| 7 | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +1.54 | 0.7% | `R-HSA-9841922` MLL4 and MLL3 complexes regulate expression of PPARG target genes in adipogenesis and hepatic steatosis (0.616) |
| 8 | Sensory Perception | L1 | +1.54 | 0.7% | `R-HSA-2453902` The canonical retinoid cycle in rods (twilight vision) (0.502) |
| 9 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.47 | 0.6% | `R-HSA-9018519` Estrogen-dependent gene expression (0.652) |
| 10 | Cell-Cell communication > Cell junction organization > Cell-cell junction organization > Adherens junctions interactions | L4 | +1.35 | 0.5% | `R-HSA-9764725` Negative Regulation of CDH1 Gene Transcription (0.594) |

#### 5.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9945556` | Transcriptional regulation of multiciliogenesis | 0.609 | 0.000 (0) | Organelle biogenesis and maintenance | L1 | +0.90 / 0.8% |
| 2 | `R-HSA-69895` | Transcriptional  activation of  cell cycle inhibitor p21 | 0.573 | 0.000 (0) | Cell Cycle | L1 | +0.34 / 0.2% |
| 3 | `R-HSA-8941332` | RUNX2 regulates genes involved in cell migration | 0.572 | 0.031 (1) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.79 / 45.1% |
| 4 | `R-HSA-9614399` | Regulation of localization of FOXO transcription factors | 0.568 | 0.029 (1) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.79 / 45.1% |
| 5 | `R-HSA-1362277` | Transcription of E2F targets under negative control by DREAM complex | 0.564 | 0.000 (0) | Cell Cycle > Cell Cycle, Mitotic | L2 | +1.06 / 1.2% |
| 6 | `R-HSA-450385` | Butyrate Response Factor 1 (BRF1) binds and destabilizes mRNA | 0.564 | 0.024 (1) | Metabolism of RNA | L1 | +0.40 / 0.2% |
| 7 | `R-HSA-8869496` | TFAP2A acts as a transcriptional repressor during retinoic acid induced cell differentiation | 0.555 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.79 / 45.1% |
| 8 | `R-HSA-8953750` | Transcriptional Regulation by E2F6 | 0.554 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.79 / 45.1% |
| 9 | `R-HSA-9617828` | FOXO-mediated transcription of cell cycle genes | 0.548 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.79 / 45.1% |
| 10 | `R-HSA-9614657` | FOXO-mediated transcription of cell death genes | 0.546 | 0.000 (0) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.79 / 45.1% |

#### 5.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +2.79 | 45.1% | `R-HSA-8941332` RUNX2 regulates genes involved in cell migration (0.572) |
| 2 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.49 | 16.3% | `R-HSA-6804759` Regulation of TP53 Activity through Association with Co-factors (0.498) |
| 3 | Signal Transduction | L1 | +2.14 | 1.4% | `R-HSA-5635851` GLI proteins bind promoters of Hh responsive genes to promote transcription (0.500) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.04 | 7.3% | `R-HSA-8877330` RUNX1 and FOXP3 control the development of regulatory T lymphocytes (Tregs) (0.539) |
| 5 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.85 | 4.0% | `R-HSA-1234158` Regulation of gene expression by Hypoxia-inducible Factor (0.508) |
| 6 | Developmental Biology | L1 | +1.81 | 5.6% | `R-HSA-9825892` Regulation of MITF-M-dependent genes involved in cell cycle and proliferation (0.544) |
| 7 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.35 | 1.3% | `R-HSA-9018519` Estrogen-dependent gene expression (0.527) |
| 8 | Sensory Perception | L1 | +1.18 | 1.3% | `R-HSA-2453902` The canonical retinoid cycle in rods (twilight vision) (0.398) |
| 9 | Cell Cycle > Cell Cycle, Mitotic | L2 | +1.06 | 1.2% | `R-HSA-1362277` Transcription of E2F targets under negative control by DREAM complex (0.564) |
| 10 | Gene expression (Transcription) > Epigenetic regulation of gene expression | L2 | +1.04 | 1.1% | `R-HSA-9841922` MLL4 and MLL3 complexes regulate expression of PPARG target genes in adipogenesis and hepatic steatosis (0.497) |

---

### Pathway 6: Hypothesized pathways in pathogenesis of cardiovascular disease

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.464` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `Disease > Diseases of signal transduction by growth factor receptors and second messengers` (Combined Path z = `+3.01`, Calibrated Fit Prob = `21.1%`)
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.20`, `raw_l1_margin = -0.58`, `max_centroid_cos = 0.437`, `go_modal_share = 0.32`, `go_pairwise_jaccard = 0.0276`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-3304356` SMAD2/3 Phosphorylation Motif Mutants in Cancer (Jaccard = `0.148`, Overlap Coef = `0.667`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `TGFBR2, SMAD2, TGFBR1, SMAD4, SMAD3, FAM:SMAD family`

#### 6.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-3656532` | TGFBR1 KD Mutants in Cancer | 0.426 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.91 / 26.5% |
| 2 | `R-HSA-3304356` | SMAD2/3 Phosphorylation Motif Mutants in Cancer | 0.426 | 0.148 (4) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.91 / 26.5% |
| 3 | `R-HSA-3311021` | SMAD4 MH2 Domain Mutants in Cancer | 0.405 | 0.120 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.91 / 26.5% |
| 4 | `R-HSA-3315487` | SMAD2/3 MH2 Domain Mutants in Cancer | 0.405 | 0.120 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.91 / 26.5% |
| 5 | `R-HSA-3645790` | TGFBR2 Kinase Domain Mutants in Cancer | 0.324 | 0.077 (2) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.91 / 26.5% |
| 6 | `R-HSA-9839389` | TGFBR3 regulates TGF-beta signaling | 0.314 | 0.100 (3) | Signal Transduction > Signaling by TGFB family members | L2 | +3.84 / 10.5% |
| 7 | `R-HSA-3656535` | TGFBR1 LBD Mutants in Cancer | 0.300 | 0.074 (2) | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.91 / 26.5% |
| 8 | `R-HSA-2173796` | SMAD2/SMAD3:SMAD4 heterotrimer regulates transcription | 0.293 | 0.109 (6) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 / 8.0% |
| 9 | `R-HSA-2129379` | Molecules associated with elastic fibres | 0.288 | 0.088 (5) | Extracellular matrix organization | L1 | +1.25 / 1.1% |
| 10 | `R-HSA-8952158` | RUNX3 regulates BCL2L11 (BIM) transcription | 0.288 | 0.071 (2) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 / 8.0% |

#### 6.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +4.91 | 26.5% | `R-HSA-3304356` SMAD2/3 Phosphorylation Motif Mutants in Cancer (0.426) |
| 2 | Signal Transduction > Signaling by TGFB family members | L2 | +3.84 | 10.5% | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.314) |
| 3 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +3.52 | 8.0% | `R-HSA-2173796` SMAD2/SMAD3:SMAD4 heterotrimer regulates transcription (0.293) |
| 4 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +2.19 | 2.5% | `R-HSA-8939246` RUNX1 regulates transcription of genes involved in differentiation of myeloid cells (0.113) |
| 5 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.93 | 2.0% | `R-HSA-6804756` Regulation of TP53 Activity through Phosphorylation (0.070) |
| 6 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by KIT in disease | L3 | +1.92 | 2.0% | `R-HSA-9670439` Signaling by phosphorylated juxtamembrane, extracellular and kinase domain KIT mutants (0.076) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.92 | 2.0% | `R-HSA-9652169` Signaling by MAP2K mutants (0.198) |
| 8 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by ERBB2 in Cancer | L3 | +1.67 | 1.6% | `R-HSA-9665348` Signaling by ERBB2 ECD mutants (0.097) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.62 | 1.6% | `R-HSA-5358747` CTNNB1 S33 mutants aren't phosphorylated (0.052) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by FGFR in disease | L3 | +1.58 | 1.5% | `R-HSA-1839117` Signaling by cytosolic FGFR1 fusion mutants (0.065) |

#### 6.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-432142` | Platelet sensitization by LDL | 0.575 | 0.024 (1) | Hemostasis | L1 | +2.96 / 34.0% |
| 2 | `R-HSA-9860927` | Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells | 0.552 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.52 / 1.3% |
| 3 | `R-HSA-8964041` | LDL remodeling | 0.532 | 0.000 (0) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +0.78 / 0.2% |
| 4 | `R-HSA-9845620` | Enhanced binding of GP1BA variant to VWF multimer:collagen | 0.531 | 0.000 (0) | Disease | L1 | +0.97 / 0.4% |
| 5 | `R-HSA-5619068` | Defective SLC2A10 causes arterial tortuosity syndrome (ATS) | 0.525 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.45 / 10.6% |
| 6 | `R-HSA-5682294` | Defective ABCA12 causes ARCI4B | 0.513 | 0.000 (0) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +2.12 / 5.1% |
| 7 | `R-HSA-5678420` | Defective ABCC9 causes CMD10, ATFB12 and Cantu syndrome | 0.512 | 0.000 (0) | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +2.12 / 5.1% |
| 8 | `R-HSA-5619060` | Defective CP causes aceruloplasminemia (ACERULOP) | 0.508 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.45 / 10.6% |
| 9 | `R-HSA-9936686` | Aggregated β-amyloid interacts with fibrinogen | 0.502 | 0.000 (0) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | +0.44 / 0.1% |
| 10 | `R-HSA-75892` | Platelet Adhesion to exposed collagen | 0.501 | 0.000 (0) | Hemostasis | L1 | +2.96 / 34.0% |

#### 6.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Hemostasis | L1 | +2.96 | 34.0% | `R-HSA-432142` Platelet sensitization by LDL (0.575) |
| 2 | Cellular responses to stimuli > Cellular responses to stress | L2 | +2.57 | 14.1% | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.455) |
| 3 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +2.49 | 11.7% | `R-HSA-9673768` Signaling by membrane-tethered fusions of PDGFRA or PDGFRB (0.399) |
| 4 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +2.45 | 10.6% | `R-HSA-5619068` Defective SLC2A10 causes arterial tortuosity syndrome (ATS) (0.525) |
| 5 | Drug ADME | L1 | +2.27 | 7.2% | `R-HSA-9754706` Atorvastatin ADME (0.481) |
| 6 | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +2.12 | 5.1% | `R-HSA-5682294` Defective ABCA12 causes ARCI4B (0.513) |
| 7 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.85 | 2.7% | `R-HSA-9818032` NFE2L2 regulating MDR associated enzymes (0.448) |
| 8 | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +1.79 | 2.4% | `R-HSA-6809583` Retinoid metabolism disease events (0.445) |
| 9 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.57 | 1.4% | `R-HSA-5339717` Signaling by LRP5 mutants (0.457) |
| 10 | Cellular responses to stimuli | L1 | +1.52 | 1.3% | `R-HSA-9860927` Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells (0.552) |

#### 6.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-432142` | Platelet sensitization by LDL | 0.472 | 0.024 (1) | Hemostasis | L1 | +2.62 / 25.3% |
| 2 | `R-HSA-9860927` | Turbulent (oscillatory, disturbed) flow shear stress activates signaling by PIEZO1 and integrins in endothelial cells | 0.452 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.10 / 1.4% |
| 3 | `R-HSA-2129379` | Molecules associated with elastic fibres | 0.444 | 0.088 (5) | Extracellular matrix organization | L1 | +0.62 / 0.3% |
| 4 | `R-HSA-9845620` | Enhanced binding of GP1BA variant to VWF multimer:collagen | 0.431 | 0.000 (0) | Disease | L1 | +0.52 / 0.5% |
| 5 | `R-HSA-8964041` | LDL remodeling | 0.423 | 0.000 (0) | Transport of small molecules > Plasma lipoprotein assembly, remodeling, and clearance | L2 | +0.42 / 0.3% |
| 6 | `R-HSA-5619068` | Defective SLC2A10 causes arterial tortuosity syndrome (ATS) | 0.416 | 0.000 (0) | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.89 / 7.7% |
| 7 | `R-HSA-75892` | Platelet Adhesion to exposed collagen | 0.408 | 0.000 (0) | Hemostasis | L1 | +2.62 / 25.3% |
| 8 | `R-HSA-9856530` | High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells | 0.407 | 0.000 (0) | Cellular responses to stimuli | L1 | +1.10 / 1.4% |
| 9 | `R-HSA-9936686` | Aggregated β-amyloid interacts with fibrinogen | 0.407 | 0.000 (0) | Disease > Diseases of hemostasis > Defects of Coagulation cascade | L3 | +0.37 / 0.2% |
| 10 | `R-HSA-9769743` | Amplification and propagation of coagulation cascade | 0.405 | 0.000 (0) | Hemostasis | L1 | +2.62 / 25.3% |

#### 6.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +3.01 | 21.1% | `R-HSA-3656532` TGFBR1 KD Mutants in Cancer (0.390) |
| 2 | Hemostasis | L1 | +2.62 | 25.3% | `R-HSA-432142` Platelet sensitization by LDL (0.472) |
| 3 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.99 | 9.6% | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.389) |
| 4 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | L3 | +1.89 | 7.7% | `R-HSA-5619068` Defective SLC2A10 causes arterial tortuosity syndrome (ATS) (0.416) |
| 5 | Drug ADME | L1 | +1.72 | 5.5% | `R-HSA-9754706` Atorvastatin ADME (0.380) |
| 6 | Disease > Disorders of transmembrane transporters > ABC transporter disorders | L3 | +1.70 | 4.5% | `R-HSA-5678420` Defective ABCC9 causes CMD10, ATFB12 and Cantu syndrome (0.405) |
| 7 | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Signaling by WNT in cancer | L3 | +1.58 | 2.2% | `R-HSA-5339717` Signaling by LRP5 mutants (0.365) |
| 8 | Disease > Diseases of the neuronal system > Diseases associated with visual transduction | L3 | +1.52 | 2.7% | `R-HSA-6809583` Retinoid metabolism disease events (0.352) |
| 9 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.25 | 2.3% | `R-HSA-9818032` NFE2L2 regulating MDR associated enzymes (0.359) |
| 10 | Signal Transduction > Signaling by TGFB family members | L2 | +1.23 | 0.5% | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.355) |

---

### Pathway 7: Photodynamic therapy induced AP 1 survival signaling

- **Decision**: **`FIT_UNKNOWN`** | **Fitness Score**: `0.313` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis` (Combined Path z = `+2.11`, Calibrated Fit Prob = `5.9%`)
- **Gene Normalization**: `51` Approved HGNC genes matched out of `51` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.53`, `raw_l1_margin = -0.13`, `max_centroid_cos = 0.357`, `go_modal_share = 0.35`, `go_pairwise_jaccard = 0.0319`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-450341` Activation of the AP-1 family of transcription factors (Jaccard = `0.109`, Overlap Coef = `0.600`, Shared = `6` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `BID, FAM:BCL2 homology region 3 (BH3) only, BMF, MAPK8, BAK1, BCL2L11`

#### 7.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-450341` | Activation of the AP-1 family of transcription factors | 0.333 | 0.109 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.07 / 2.8% |
| 2 | `R-HSA-111453` | BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members | 0.324 | 0.091 (5) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +4.27 / 18.4% |
| 3 | `R-HSA-6785807` | Interleukin-4 and Interleukin-13 signaling | 0.316 | 0.089 (13) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.07 / 2.8% |
| 4 | `R-HSA-3371378` | Regulation by c-FLIP | 0.315 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.96 / 2.5% |
| 5 | `R-HSA-69416` | Dimerization of procaspase-8 | 0.315 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.96 / 2.5% |
| 6 | `R-HSA-5218900` | CASP8 activity is inhibited | 0.315 | 0.088 (5) | Programmed Cell Death | L1 | +1.83 / 2.3% |
| 7 | `R-HSA-111452` | Activation and oligomerization of BAK protein | 0.286 | 0.039 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +4.27 / 18.4% |
| 8 | `R-HSA-114294` | Activation, translocation and oligomerization of BAX | 0.280 | 0.039 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +4.27 / 18.4% |
| 9 | `R-HSA-2559580` | Oxidative Stress Induced Senescence | 0.279 | 0.073 (12) | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.93 / 2.4% |
| 10 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.275 | 0.087 (6) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.07 / 1.2% |

#### 7.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +4.27 | 18.4% | `R-HSA-111453` BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members (0.324) |
| 2 | Disease | L1 | +3.28 | 7.8% | `R-HSA-9661069` Defective binding of RB1 mutants to E2F1,(E2F2, E2F3) (0.200) |
| 3 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +2.38 | 3.6% | `R-HSA-6803204` TP53 Regulates Transcription of Genes Involved in Cytochrome C Release (0.217) |
| 4 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +2.07 | 2.8% | `R-HSA-9818030` NFE2L2 regulating tumorigenic genes (0.228) |
| 5 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.07 | 2.8% | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.333) |
| 6 | Signal Transduction | L1 | +2.06 | 2.7% | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.237) |
| 7 | Programmed Cell Death > Apoptosis | L2 | +1.96 | 2.5% | `R-HSA-3371378` Regulation by c-FLIP (0.315) |
| 8 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.93 | 2.4% | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.279) |
| 9 | Programmed Cell Death | L1 | +1.83 | 2.3% | `R-HSA-5218900` CASP8 activity is inhibited (0.315) |
| 10 | Disease > Diseases of signal transduction by growth factor receptors and second messengers | L2 | +1.65 | 1.9% | `R-HSA-9702518` STAT5 activation downstream of FLT3 ITD mutants (0.178) |

#### 7.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-211736` | Stimulation of the cell death response by PAK-2p34 | 0.684 | 0.000 (0) | Programmed Cell Death > Apoptosis | L2 | +1.09 / 1.1% |
| 2 | `R-HSA-2485179` | Activation of the phototransduction cascade | 0.682 | 0.000 (0) | Sensory Perception | L1 | +1.48 / 2.7% |
| 3 | `R-HSA-2514859` | Inactivation, recovery and regulation of the phototransduction cascade | 0.680 | 0.000 (0) | Sensory Perception | L1 | +1.48 / 2.7% |
| 4 | `R-HSA-111448` | Activation of NOXA and translocation to mitochondria | 0.666 | 0.018 (1) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.53 / 3.0% |
| 5 | `R-HSA-209560` | NF-kB is activated and signals survival | 0.656 | 0.016 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.96 / 7.9% |
| 6 | `R-HSA-8854521` | Interaction between PHLDA1 and AURKA | 0.656 | 0.000 (0) | Cell Cycle > Cell Cycle, Mitotic > Mitotic G2-G2/M phases | L3 | +0.24 / 0.2% |
| 7 | `R-HSA-2562578` | TRIF-mediated programmed cell death | 0.655 | 0.000 (0) | Immune System > Innate Immune System > Toll-like Receptor Cascades > Toll Like Receptor 4 (TLR4) Cascade | L4 | +0.90 / 0.7% |
| 8 | `R-HSA-205025` | NADE modulates death signalling | 0.651 | 0.000 (0) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.96 / 7.9% |
| 9 | `R-HSA-111446` | Activation of BIM and translocation to mitochondria | 0.646 | 0.038 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.53 / 3.0% |
| 10 | `R-HSA-6811558` | PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling | 0.645 | 0.031 (5) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.65 / 3.9% |

#### 7.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.48 | 25.5% | `R-HSA-186763` Downstream signal transduction (0.622) |
| 2 | Immune System > Adaptive Immune System | L2 | +1.96 | 8.0% | `R-HSA-202433` Generation of second messenger molecules (0.598) |
| 3 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.96 | 7.9% | `R-HSA-209560` NF-kB is activated and signals survival (0.656) |
| 4 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.91 | 7.0% | `R-HSA-9840373` Cellular response to mitochondrial stress (0.641) |
| 5 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.73 | 4.7% | `R-HSA-170984` ARMS-mediated activation (0.628) |
| 6 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.65 | 3.9% | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.645) |
| 7 | Signal Transduction | L1 | +1.57 | 3.3% | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.642) |
| 8 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +1.53 | 3.0% | `R-HSA-111448` Activation of NOXA and translocation to mitochondria (0.666) |
| 9 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +1.50 | 2.8% | `R-HSA-8875513` MET interacts with TNS proteins (0.518) |
| 10 | Sensory Perception | L1 | +1.48 | 2.7% | `R-HSA-2485179` Activation of the phototransduction cascade (0.682) |

#### 7.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-111448` | Activation of NOXA and translocation to mitochondria | 0.559 | 0.018 (1) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.11 / 5.9% |
| 2 | `R-HSA-3371378` | Regulation by c-FLIP | 0.557 | 0.088 (5) | Programmed Cell Death > Apoptosis | L2 | +1.27 / 1.8% |
| 3 | `R-HSA-5357786` | TNFR1-induced proapoptotic signaling | 0.556 | 0.041 (3) | Signal Transduction | L1 | +1.68 / 4.3% |
| 4 | `R-HSA-111453` | BH3-only proteins associate with and inactivate anti-apoptotic BCL-2 members | 0.552 | 0.091 (5) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.11 / 5.9% |
| 5 | `R-HSA-211736` | Stimulation of the cell death response by PAK-2p34 | 0.550 | 0.000 (0) | Programmed Cell Death > Apoptosis | L2 | +1.27 / 1.8% |
| 6 | `R-HSA-209560` | NF-kB is activated and signals survival | 0.549 | 0.016 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.82 / 7.5% |
| 7 | `R-HSA-111446` | Activation of BIM and translocation to mitochondria | 0.549 | 0.038 (2) | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.11 / 5.9% |
| 8 | `R-HSA-6811558` | PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling | 0.544 | 0.031 (5) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.37 / 3.6% |
| 9 | `R-HSA-6803204` | TP53 Regulates Transcription of Genes Involved in Cytochrome C Release | 0.542 | 0.044 (3) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +0.40 / 0.2% |
| 10 | `R-HSA-2514859` | Inactivation, recovery and regulation of the phototransduction cascade | 0.542 | 0.000 (0) | Sensory Perception | L1 | +1.20 / 2.6% |

#### 7.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Programmed Cell Death > Apoptosis > Intrinsic Pathway for Apoptosis | L3 | +2.11 | 5.9% | `R-HSA-111448` Activation of NOXA and translocation to mitochondria (0.559) |
| 2 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.91 | 7.6% | `R-HSA-9707616` Heme signaling (0.514) |
| 3 | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.82 | 7.5% | `R-HSA-209560` NF-kB is activated and signals survival (0.549) |
| 4 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +1.78 | 12.8% | `R-HSA-186763` Downstream signal transduction (0.517) |
| 5 | Signal Transduction | L1 | +1.68 | 4.3% | `R-HSA-5357786` TNFR1-induced proapoptotic signaling (0.556) |
| 6 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.60 | 4.8% | `R-HSA-170984` ARMS-mediated activation (0.508) |
| 7 | Immune System > Adaptive Immune System | L2 | +1.48 | 5.6% | `R-HSA-202433` Generation of second messenger molecules (0.483) |
| 8 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.37 | 3.6% | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.544) |
| 9 | Programmed Cell Death > Apoptosis | L2 | +1.27 | 1.8% | `R-HSA-3371378` Regulation by c-FLIP (0.557) |
| 10 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.26 | 1.6% | `R-HSA-9818030` NFE2L2 regulating tumorigenic genes (0.473) |

---

### Pathway 8: S1P receptor signal transduction

- **Decision**: **`FIT_CONFIDENT`** | **Fitness Score**: `0.949` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors)` (Combined Path z = `+2.77`, Calibrated Fit Prob = `17.7%`)
- **Gene Normalization**: `25` Approved HGNC genes matched out of `25` input tokens (100% matched)
- **Branch Agreement & Weights**: `SAME_DOMAIN_AGREE` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.70`, `raw_l1_margin = +0.43`, `max_centroid_cos = 0.229`, `go_modal_share = 0.60`, `go_pairwise_jaccard = 0.0502`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-211163` AKT-mediated inactivation of FOXO1A (Jaccard = `0.115`, Overlap Coef = `0.750`, Shared = `3` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `GO_F:GO:0004930, GO_P:GO:0007186, GO_P:GO:0007200, GO_P:GO:0007189, GO_P:GO:0007193, S1PR3`

#### 8.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-211163` | AKT-mediated inactivation of FOXO1A | 0.321 | 0.115 (3) | Developmental Biology | L1 | +1.76 / 2.2% |
| 2 | `R-HSA-434316` | Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion | 0.298 | 0.100 (3) | Metabolism > Integration of energy metabolism | L2 | +2.53 / 4.3% |
| 3 | `R-HSA-165181` | Inhibition of TSC complex formation by AKT (PKB) | 0.289 | 0.111 (3) | Signal Transduction | L1 | +2.08 / 2.9% |
| 4 | `R-HSA-399997` | Acetylcholine regulates insulin secretion | 0.280 | 0.094 (3) | Metabolism > Integration of energy metabolism | L2 | +2.53 / 4.3% |
| 5 | `R-HSA-419408` | Lysosphingolipid and LPA receptors | 0.262 | 0.114 (4) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.73 / 12.1% |
| 6 | `R-HSA-8941332` | RUNX2 regulates genes involved in cell migration | 0.257 | 0.100 (3) | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | -0.07 / 0.5% |
| 7 | `R-HSA-418217` | G beta:gamma signalling through PLC beta | 0.248 | 0.071 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.60 / 4.6% |
| 8 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.244 | 0.114 (5) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.63 / 2.0% |
| 9 | `R-HSA-500657` | Presynaptic function of Kainate receptors | 0.235 | 0.070 (3) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +1.79 / 2.3% |
| 10 | `R-HSA-198693` | AKT phosphorylates targets in the nucleus | 0.232 | 0.097 (3) | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.54 / 1.8% |

#### 8.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.73 | 12.1% | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.262) |
| 2 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.92 | 6.0% | `R-HSA-202670` ERKs are inactivated (0.183) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.60 | 4.6% | `R-HSA-418217` G beta:gamma signalling through PLC beta (0.248) |
| 4 | Metabolism > Integration of energy metabolism | L2 | +2.53 | 4.3% | `R-HSA-434316` Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion (0.298) |
| 5 | Metabolism > Metabolism of lipids | L2 | +2.36 | 3.7% | `R-HSA-1660661` Sphingolipid de novo biosynthesis (0.151) |
| 6 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.10 | 3.0% | `R-HSA-1358803` Downregulation of ERBB2:ERBB3 signaling (0.223) |
| 7 | Signal Transduction | L1 | +2.08 | 2.9% | `R-HSA-165181` Inhibition of TSC complex formation by AKT (PKB) (0.289) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +1.81 | 2.3% | `R-HSA-8851907` MET activates PI3K/AKT signaling (0.073) |
| 9 | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +1.79 | 2.3% | `R-HSA-500657` Presynaptic function of Kainate receptors (0.235) |
| 10 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +1.77 | 2.2% | `R-HSA-1295596` Spry regulation of FGF signaling (0.147) |

#### 8.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5654219` | Phospholipase C-mediated cascade: FGFR1 | 0.703 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 / 24.7% |
| 2 | `R-HSA-9634597` | GPER1 signaling | 0.697 | 0.045 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.09 / 6.1% |
| 3 | `R-HSA-1170546` | Prolactin receptor signaling | 0.679 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +0.62 / 0.2% |
| 4 | `R-HSA-193681` | Ceramide signalling | 0.673 | 0.037 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.11 / 0.7% |
| 5 | `R-HSA-167021` | PLC-gamma1 signalling | 0.659 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.02 / 5.2% |
| 6 | `R-HSA-879415` | Advanced glycosylation endproduct receptor signaling | 0.654 | 0.056 (2) | Immune System > Innate Immune System | L2 | +0.37 / 0.1% |
| 7 | `R-HSA-5654689` | PI-3K cascade:FGFR1 | 0.650 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 / 24.7% |
| 8 | `R-HSA-165160` | PDE3B signalling | 0.640 | 0.038 (1) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.56 / 17.8% |
| 9 | `R-HSA-428930` | Thromboxane signalling through TP receptor | 0.640 | 0.000 (0) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.61 / 2.1% |
| 10 | `R-HSA-190374` | FGFR1c and Klotho ligand binding and activation | 0.634 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 / 24.7% |

#### 8.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.70 | 24.7% | `R-HSA-5654219` Phospholipase C-mediated cascade: FGFR1 (0.703) |
| 2 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.56 | 17.8% | `R-HSA-165160` PDE3B signalling (0.640) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.51 | 15.9% | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.625) |
| 4 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.09 | 6.1% | `R-HSA-9634597` GPER1 signaling (0.697) |
| 5 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.02 | 5.2% | `R-HSA-167021` PLC-gamma1 signalling (0.659) |
| 6 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.84 | 3.5% | `R-HSA-111957` Cam-PDE 1 activation (0.530) |
| 7 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +1.75 | 2.8% | `R-HSA-8875656` MET receptor recycling (0.628) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs | L3 | +1.73 | 2.7% | `R-HSA-9024909` BDNF activates NTRK2 (TRKB) signaling (0.509) |
| 9 | Metabolism > Metabolism of lipids | L2 | +1.67 | 2.4% | `R-HSA-1660499` Synthesis of PIPs at the plasma membrane (0.587) |
| 10 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.64 | 2.2% | `R-HSA-9634635` Estrogen-stimulated signaling through PRKCZ (0.540) |

#### 8.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9634597` | GPER1 signaling | 0.587 | 0.045 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.20 / 6.8% |
| 2 | `R-HSA-5654219` | Phospholipase C-mediated cascade: FGFR1 | 0.568 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.51 / 17.5% |
| 3 | `R-HSA-193681` | Ceramide signalling | 0.560 | 0.037 (1) | Signal Transduction > Death Receptor Signaling > p75 NTR receptor-mediated signalling | L3 | +1.07 / 0.9% |
| 4 | `R-HSA-434316` | Fatty Acids bound to GPR40 (FFAR1) regulate insulin secretion | 0.552 | 0.100 (3) | Metabolism > Integration of energy metabolism | L2 | +1.38 / 1.1% |
| 5 | `R-HSA-419408` | Lysosphingolipid and LPA receptors | 0.548 | 0.114 (4) | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.77 / 17.7% |
| 6 | `R-HSA-1170546` | Prolactin receptor signaling | 0.543 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +0.59 / 0.3% |
| 7 | `R-HSA-879415` | Advanced glycosylation endproduct receptor signaling | 0.542 | 0.056 (2) | Immune System > Innate Immune System | L2 | +0.29 / 0.2% |
| 8 | `R-HSA-418217` | G beta:gamma signalling through PLC beta | 0.539 | 0.071 (3) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.20 / 6.8% |
| 9 | `R-HSA-167021` | PLC-gamma1 signalling | 0.537 | 0.000 (0) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.21 / 6.4% |
| 10 | `R-HSA-165160` | PDE3B signalling | 0.537 | 0.038 (1) | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.46 / 14.3% |

#### 8.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.77 | 17.7% | `R-HSA-419408` Lysosphingolipid and LPA receptors (0.548) |
| 2 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by FGFR | L3 | +2.51 | 17.5% | `R-HSA-5654219` Phospholipase C-mediated cascade: FGFR1 (0.568) |
| 3 | Signal Transduction > Signaling by Receptor Tyrosine Kinases | L2 | +2.46 | 14.3% | `R-HSA-165160` PDE3B signalling (0.537) |
| 4 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +2.21 | 6.4% | `R-HSA-167021` PLC-gamma1 signalling (0.537) |
| 5 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.20 | 6.8% | `R-HSA-9634597` GPER1 signaling (0.587) |
| 6 | Metabolism > Metabolism of lipids | L2 | +1.82 | 3.1% | `R-HSA-1660499` Synthesis of PIPs at the plasma membrane (0.482) |
| 7 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.78 | 3.6% | `R-HSA-6811558` PI5P, PP2A and IER3 Regulate PI3K/AKT Signaling (0.445) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by MET | L3 | +1.76 | 3.2% | `R-HSA-8875656` MET receptor recycling (0.509) |
| 9 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs | L3 | +1.67 | 2.9% | `R-HSA-9024909` BDNF activates NTRK2 (TRKB) signaling (0.406) |
| 10 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.64 | 2.5% | `R-HSA-9634635` Estrogen-stimulated signaling through PRKCZ (0.459) |

---

### Pathway 9: Cardiomyocyte signaling converging on titin

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.115` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `DISCARDED (top tentative: Muscle contraction)` (Combined Path z = `+3.31`, Calibrated Fit Prob = `60.0%`)
- **Gene Normalization**: `33` Approved HGNC genes matched out of `33` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.22`, `w_name = 0.78`
- **Biological Fit Signals**: `raw_leaf_margin = -0.60`, `raw_l1_margin = -0.21`, `max_centroid_cos = 0.240`, `go_modal_share = 0.24`, `go_pairwise_jaccard = 0.0171`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-5674499` Negative feedback regulation of MAPK pathway (Jaccard = `0.114`, Overlap Coef = `0.667`, Shared = `4` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `NPR1, GUCY1B1, TCAP, TTN, GO_P:GO:0006936, CAMK2A`

#### 9.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.333 | 0.114 (4) | Signal Transduction | L1 | +4.10 / 15.4% |
| 2 | `R-HSA-9652169` | Signaling by MAP2K mutants | 0.309 | 0.088 (3) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | +1.22 / 1.3% |
| 3 | `R-HSA-9010642` | ROBO receptors bind AKAP5 | 0.287 | 0.105 (4) | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.89 / 2.3% |
| 4 | `R-HSA-163358` | PKA-mediated phosphorylation of key metabolic factors | 0.268 | 0.086 (3) | Metabolism > Integration of energy metabolism | L2 | +1.78 / 2.1% |
| 5 | `R-HSA-442720` | CREB1 phosphorylation through the activation of Adenylate Cyclase | 0.260 | 0.093 (4) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | -0.20 / 0.4% |
| 6 | `R-HSA-164378` | PKA activation in glucagon signalling | 0.238 | 0.087 (4) | Metabolism > Integration of energy metabolism | L2 | +1.78 / 2.1% |
| 7 | `R-HSA-163615` | PKA activation | 0.235 | 0.082 (4) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.25 / 3.1% |
| 8 | `R-HSA-392517` | Rap1 signalling | 0.231 | 0.089 (4) | Immune System > Adaptive Immune System | L2 | -0.30 / 0.3% |
| 9 | `R-HSA-170968` | Frs2-mediated activation | 0.225 | 0.071 (3) | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +0.74 / 0.8% |
| 10 | `R-HSA-5621575` | CD209 (DC-SIGN) signaling | 0.217 | 0.080 (4) | Immune System > Innate Immune System | L2 | -0.63 / 0.3% |

#### 9.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Signal Transduction | L1 | +4.10 | 15.4% | `R-HSA-5674499` Negative feedback regulation of MAPK pathway (0.333) |
| 2 | Muscle contraction | L1 | +3.84 | 12.2% | `R-HSA-390522` Striated Muscle Contraction (0.166) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.41 | 8.5% | `R-HSA-390696` Adrenoceptors (0.205) |
| 4 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.25 | 3.1% | `R-HSA-163615` PKA activation (0.235) |
| 5 | Developmental Biology > Nervous system development > Axon guidance | L3 | +1.89 | 2.3% | `R-HSA-9010642` ROBO receptors bind AKAP5 (0.287) |
| 6 | Metabolism > Integration of energy metabolism | L2 | +1.78 | 2.1% | `R-HSA-163358` PKA-mediated phosphorylation of key metabolic factors (0.268) |
| 7 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway | L3 | +1.61 | 1.8% | `R-HSA-9768919` NPAS4 regulates expression of target genes (0.161) |
| 8 | Signal Transduction > Intracellular signaling by second messengers | L2 | +1.56 | 1.7% | `R-HSA-163615` PKA activation (0.235) |
| 9 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional Regulation by TP53 | L4 | +1.36 | 1.4% | `R-HSA-6804757` Regulation of TP53 Degradation (0.115) |
| 10 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +1.30 | 1.4% | `R-HSA-8934593` Regulation of RUNX1 Expression and Activity (0.059) |

#### 9.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-390522` | Striated Muscle Contraction | 0.712 | 0.030 (2) | Muscle contraction | L1 | +3.16 / 64.6% |
| 2 | `R-HSA-5576890` | Phase 3 - rapid repolarisation | 0.654 | 0.000 (0) | Muscle contraction | L1 | +3.16 / 64.6% |
| 3 | `R-HSA-9931530` | Phosphorylation and nuclear translocation of the CRY:PER:kinase complex | 0.633 | 0.000 (0) | Circadian clock | L1 | +2.03 / 5.0% |
| 4 | `R-HSA-9913351` | Formation of the dystrophin-glycoprotein complex (DGC) | 0.633 | 0.000 (0) | Extracellular matrix organization | L1 | +1.56 / 1.7% |
| 5 | `R-HSA-5576892` | Phase 0 - rapid depolarisation | 0.619 | 0.015 (1) | Muscle contraction | L1 | +3.16 / 64.6% |
| 6 | `R-HSA-9733709` | Cardiogenesis | 0.613 | 0.017 (1) | Developmental Biology | L1 | +1.69 / 2.3% |
| 7 | `R-HSA-191650` | Regulation of gap junction activity | 0.609 | 0.000 (0) | Vesicle-mediated transport > Membrane Trafficking | L2 | +0.03 / 0.1% |
| 8 | `R-HSA-525793` | Myogenesis | 0.608 | 0.000 (0) | Developmental Biology | L1 | +1.69 / 2.3% |
| 9 | `R-HSA-445095` | Interaction between L1 and Ankyrins | 0.601 | 0.000 (0) | Developmental Biology > Nervous system development > Axon guidance | L3 | -0.11 / 0.0% |
| 10 | `R-HSA-445355` | Smooth Muscle Contraction | 0.600 | 0.013 (1) | Muscle contraction | L1 | +3.16 / 64.6% |

#### 9.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Muscle contraction | L1 | +3.16 | 64.6% | `R-HSA-390522` Striated Muscle Contraction (0.712) |
| 2 | Circadian clock | L1 | +2.03 | 5.0% | `R-HSA-9931530` Phosphorylation and nuclear translocation of the CRY:PER:kinase complex (0.633) |
| 3 | Cellular responses to stimuli | L1 | +1.81 | 3.0% | `R-HSA-9856532` Mechanical load activates signaling by PIEZO1 and integrins in osteocytes (0.599) |
| 4 | Neuronal System | L1 | +1.79 | 2.9% | `R-HSA-112303` Electric Transmission Across Gap Junctions (0.591) |
| 5 | Hemostasis | L1 | +1.75 | 2.6% | `R-HSA-418457` cGMP effects (0.569) |
| 6 | Developmental Biology | L1 | +1.69 | 2.3% | `R-HSA-9733709` Cardiogenesis (0.613) |
| 7 | Extracellular matrix organization | L1 | +1.56 | 1.7% | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.633) |
| 8 | Signal Transduction > Signaling by TGFB family members | L2 | +1.48 | 1.4% | `R-HSA-2473224` Antagonism of Activin by Follistatin (0.579) |
| 9 | Cellular responses to stimuli > Cellular responses to stress > Cellular response to chemical stress > KEAP1-NFE2L2 pathway | L4 | +1.42 | 1.3% | `R-HSA-9818035` NFE2L2 regulating ER-stress associated genes (0.509) |
| 10 | Cell Cycle | L1 | +1.40 | 1.2% | `R-HSA-349425` Autodegradation of the E3 ubiquitin ligase COP1 (0.457) |

#### 9.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-390522` | Striated Muscle Contraction | 0.593 | 0.030 (2) | Muscle contraction | L1 | +3.31 / 60.0% |
| 2 | `R-HSA-5576890` | Phase 3 - rapid repolarisation | 0.518 | 0.000 (0) | Muscle contraction | L1 | +3.31 / 60.0% |
| 3 | `R-HSA-9913351` | Formation of the dystrophin-glycoprotein complex (DGC) | 0.507 | 0.000 (0) | Extracellular matrix organization | L1 | +1.19 / 1.7% |
| 4 | `R-HSA-9931530` | Phosphorylation and nuclear translocation of the CRY:PER:kinase complex | 0.506 | 0.000 (0) | Circadian clock | L1 | +1.40 / 3.3% |
| 5 | `R-HSA-5576892` | Phase 0 - rapid depolarisation | 0.501 | 0.015 (1) | Muscle contraction | L1 | +3.31 / 60.0% |
| 6 | `R-HSA-9733709` | Cardiogenesis | 0.499 | 0.017 (1) | Developmental Biology | L1 | +1.26 / 2.0% |
| 7 | `R-HSA-445355` | Smooth Muscle Contraction | 0.497 | 0.013 (1) | Muscle contraction | L1 | +3.31 / 60.0% |
| 8 | `R-HSA-525793` | Myogenesis | 0.494 | 0.000 (0) | Developmental Biology | L1 | +1.26 / 2.0% |
| 9 | `R-HSA-191650` | Regulation of gap junction activity | 0.484 | 0.000 (0) | Vesicle-mediated transport > Membrane Trafficking | L2 | -0.11 / 0.1% |
| 10 | `R-HSA-445095` | Interaction between L1 and Ankyrins | 0.480 | 0.000 (0) | Developmental Biology > Nervous system development > Axon guidance | L3 | +0.33 / 0.1% |

#### 9.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Muscle contraction | L1 | +3.31 | 60.0% | `R-HSA-390522` Striated Muscle Contraction (0.593) |
| 2 | Cellular responses to stimuli | L1 | +1.48 | 2.8% | `R-HSA-9856532` Mechanical load activates signaling by PIEZO1 and integrins in osteocytes (0.479) |
| 3 | Neuronal System | L1 | +1.42 | 2.6% | `R-HSA-112303` Electric Transmission Across Gap Junctions (0.465) |
| 4 | Circadian clock | L1 | +1.40 | 3.3% | `R-HSA-9931530` Phosphorylation and nuclear translocation of the CRY:PER:kinase complex (0.506) |
| 5 | Signal Transduction > Signaling by TGFB family members | L2 | +1.38 | 1.8% | `R-HSA-2473224` Antagonism of Activin by Follistatin (0.456) |
| 6 | Developmental Biology | L1 | +1.26 | 2.0% | `R-HSA-9733709` Cardiogenesis (0.499) |
| 7 | Extracellular matrix organization | L1 | +1.19 | 1.7% | `R-HSA-9913351` Formation of the dystrophin-glycoprotein complex (DGC) (0.507) |
| 8 | Cell-Cell communication | L1 | +1.16 | 1.3% | `R-HSA-446343` Localization of the PINCH-ILK-PARVIN complex to focal adhesions (0.421) |
| 9 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.10 | 1.1% | `R-HSA-3371568` Attenuation phase (0.430) |
| 10 | Gene expression (Transcription) > RNA Polymerase II Transcription > Generic Transcription Pathway > Transcriptional regulation by RUNX1 | L4 | +1.09 | 0.8% | `R-HSA-8939256` RUNX1 regulates transcription of genes involved in WNT signaling (0.373) |

---

### Pathway 10: Corticotropin releasing hormone signaling

- **Decision**: **`UNFITTABLE`** | **Fitness Score**: `0.057` (cutoffs: `UNFITTABLE < 0.289`, `FIT_CONFIDENT >= 0.890`)
- **Fitted Compartment (Adaptive M=10)**: `DISCARDED (top tentative: Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins)` (Combined Path z = `+2.58`, Calibrated Fit Prob = `18.8%`)
- **Gene Normalization**: `93` Approved HGNC genes matched out of `93` input tokens (100% matched)
- **Branch Agreement & Weights**: `BRANCH_CONFLICT` | `w_gene = 0.21`, `w_name = 0.79`
- **Biological Fit Signals**: `raw_leaf_margin = -0.57`, `raw_l1_margin = -0.38`, `max_centroid_cos = 0.305`, `go_modal_share = 0.42`, `go_pairwise_jaccard = 0.0262`
- **Redundancy Check**: **`UNIQUE`** — nearest Reactome pathway: `R-HSA-418597` G alpha (z) signalling events (Jaccard = `0.093`, Overlap Coef = `0.250`, Shared = `12` genes)
- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `FAM:Interleukins, IL18, MAPK8, IL2, FAM:Interleukin 1 family, NFKB1`

#### 10.1 Branch 1 (`gene_list`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Bio-Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-9634638` | Estrogen-dependent nuclear events downstream of ESR-membrane signaling | 0.271 | 0.073 (8) | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.75 / 2.6% |
| 2 | `R-HSA-418597` | G alpha (z) signalling events | 0.263 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +0.52 / 0.9% |
| 3 | `R-HSA-450341` | Activation of the AP-1 family of transcription factors | 0.261 | 0.062 (6) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.80 / 2.7% |
| 4 | `R-HSA-456926` | Thrombin signalling through proteinase activated receptors (PARs) | 0.248 | 0.087 (10) | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.46 / 2.0% |
| 5 | `R-HSA-2871796` | FCERI mediated MAPK activation | 0.247 | 0.059 (7) | Immune System > Innate Immune System | L2 | +2.40 / 4.5% |
| 6 | `R-HSA-9856530` | High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells | 0.235 | 0.065 (10) | Cellular responses to stimuli | L1 | +1.64 / 2.3% |
| 7 | `R-HSA-5674499` | Negative feedback regulation of MAPK pathway | 0.233 | 0.053 (5) | Signal Transduction | L1 | +0.75 / 1.1% |
| 8 | `R-HSA-6785807` | Interleukin-4 and Interleukin-13 signaling | 0.230 | 0.047 (9) | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.80 / 2.7% |
| 9 | `R-HSA-9656223` | Signaling by RAF1 mutants | 0.228 | 0.071 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | -0.04 / 0.5% |
| 10 | `R-HSA-9649948` | Signaling downstream of RAS mutants | 0.227 | 0.069 (9) | Disease > Diseases of signal transduction by growth factor receptors and second messengers > Oncogenic MAPK signaling | L3 | -0.04 / 0.5% |

#### 10.1b Branch 1 (`gene_list`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Bio-Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +2.70 | 5.8% | `R-HSA-194002` Glucocorticoid biosynthesis (0.211) |
| 2 | Immune System > Innate Immune System | L2 | +2.40 | 4.5% | `R-HSA-2871796` FCERI mediated MAPK activation (0.247) |
| 3 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +1.80 | 2.7% | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.261) |
| 4 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.75 | 2.6% | `R-HSA-9634638` Estrogen-dependent nuclear events downstream of ESR-membrane signaling (0.271) |
| 5 | Signal Transduction > Signaling by TGFB family members | L2 | +1.72 | 2.5% | `R-HSA-9839389` TGFBR3 regulates TGF-beta signaling (0.170) |
| 6 | Cellular responses to stimuli | L1 | +1.64 | 2.3% | `R-HSA-9856530` High laminar flow shear stress activates signaling by PIEZO1 and PECAM1:CDH5:KDR in endothelial cells (0.235) |
| 7 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.50 | 2.1% | `R-HSA-2559580` Oxidative Stress Induced Senescence (0.177) |
| 8 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +1.47 | 2.0% | `R-HSA-450341` Activation of the AP-1 family of transcription factors (0.261) |
| 9 | Metabolism > Integration of energy metabolism | L2 | +1.47 | 2.0% | `R-HSA-399997` Acetylcholine regulates insulin secretion (0.183) |
| 10 | Hemostasis > Platelet activation, signaling and aggregation | L2 | +1.46 | 2.0% | `R-HSA-456926` Thrombin signalling through proteinase activated receptors (PARs) (0.248) |

#### 10.2 Branch 2 (`pathway_name`) — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Name Cos Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-982772` | Growth hormone receptor signaling | 0.752 | 0.017 (2) | Immune System > Cytokine Signaling in Immune system | L2 | +2.36 / 6.6% |
| 2 | `R-HSA-170670` | Adenylate cyclase inhibitory pathway | 0.748 | 0.019 (2) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +0.68 / 0.1% |
| 3 | `R-HSA-1170546` | Prolactin receptor signaling | 0.731 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +2.36 / 6.6% |
| 4 | `R-HSA-9634597` | GPER1 signaling | 0.713 | 0.062 (8) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.84 / 19.7% |
| 5 | `R-HSA-170660` | Adenylate cyclase activating pathway | 0.712 | 0.000 (0) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.84 / 19.7% |
| 6 | `R-HSA-442720` | CREB1 phosphorylation through the activation of Adenylate Cyclase | 0.704 | 0.009 (1) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +1.43 / 0.8% |
| 7 | `R-HSA-181429` | Serotonin Neurotransmitter Release Cycle | 0.696 | 0.000 (0) | Neuronal System > Transmission across Chemical Synapses | L2 | +1.07 / 0.4% |
| 8 | `R-HSA-418597` | G alpha (z) signalling events | 0.685 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.84 / 19.7% |
| 9 | `R-HSA-416482` | G alpha (12/13) signalling events | 0.683 | 0.030 (5) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.84 / 19.7% |
| 10 | `R-HSA-181430` | Norepinephrine Neurotransmitter Release Cycle | 0.681 | 0.000 (0) | Neuronal System > Transmission across Chemical Synapses | L2 | +1.07 / 0.4% |

#### 10.2b Branch 2 (`pathway_name`) — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Name Cos) |
|---:|---|---:|---:|---:|---|
| 1 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +3.16 | 40.7% | `R-HSA-389397` Orexin and neuropeptides FF and QRFP bind to their respective receptors (0.679) |
| 2 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.84 | 19.7% | `R-HSA-170670` Adenylate cyclase inhibitory pathway (0.748) |
| 3 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.79 | 17.4% | `R-HSA-199920` CREB phosphorylation (0.670) |
| 4 | Immune System > Cytokine Signaling in Immune system | L2 | +2.36 | 6.6% | `R-HSA-982772` Growth hormone receptor signaling (0.752) |
| 5 | Signal Transduction | L1 | +2.17 | 4.3% | `R-HSA-166208` mTORC1-mediated signalling (0.660) |
| 6 | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +1.43 | 0.8% | `R-HSA-442720` CREB1 phosphorylation through the activation of Adenylate Cyclase (0.704) |
| 7 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.28 | 0.6% | `R-HSA-199920` CREB phosphorylation (0.670) |
| 8 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs | L3 | +1.25 | 0.5% | `R-HSA-9024909` BDNF activates NTRK2 (TRKB) signaling (0.578) |
| 9 | Circadian clock | L1 | +1.23 | 0.5% | `R-HSA-1368108` BMAL1:CLOCK,NPAS2 activates circadian expression (0.557) |
| 10 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.21 | 0.5% | `R-HSA-9639288` Amino acids regulate mTORC1 (0.602) |

#### 10.3 Combined Dual-Branch — Top-10 Most Similar Reactome Pathways & M=10 Fit

| Rank | Reactome Pathway ID | Reference Pathway Name | Combined Sim | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | `R-HSA-982772` | Growth hormone receptor signaling | 0.622 | 0.017 (2) | Immune System > Cytokine Signaling in Immune system | L2 | +1.97 / 6.9% |
| 2 | `R-HSA-170670` | Adenylate cyclase inhibitory pathway | 0.618 | 0.019 (2) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission | L3 | +0.48 / 0.3% |
| 3 | `R-HSA-9634597` | GPER1 signaling | 0.606 | 0.062 (8) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.35 / 16.4% |
| 4 | `R-HSA-418597` | G alpha (z) signalling events | 0.596 | 0.093 (12) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.35 / 16.4% |
| 5 | `R-HSA-1170546` | Prolactin receptor signaling | 0.593 | 0.000 (0) | Immune System > Cytokine Signaling in Immune system | L2 | +1.97 / 6.9% |
| 6 | `R-HSA-442720` | CREB1 phosphorylation through the activation of Adenylate Cyclase | 0.574 | 0.009 (1) | Neuronal System > Transmission across Chemical Synapses > Neurotransmitter receptors and postsynaptic signal transmission > Activation of NMDA receptors and postsynaptic events | L4 | +0.94 / 1.0% |
| 7 | `R-HSA-170660` | Adenylate cyclase activating pathway | 0.573 | 0.000 (0) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.35 / 16.4% |
| 8 | `R-HSA-416482` | G alpha (12/13) signalling events | 0.570 | 0.030 (5) | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.35 / 16.4% |
| 9 | `R-HSA-193993` | Mineralocorticoid biosynthesis | 0.563 | 0.031 (3) | Metabolism > Metabolism of lipids > Metabolism of steroids | L3 | +0.95 / 0.4% |
| 10 | `R-HSA-181429` | Serotonin Neurotransmitter Release Cycle | 0.556 | 0.000 (0) | Neuronal System > Transmission across Chemical Synapses | L2 | +0.80 / 0.6% |

#### 10.3b Combined Dual-Branch — Top-10 Adaptive M=10 Compartments

| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment (Comb. Sim) |
|---:|---|---:|---:|---:|---|
| 1 | Immune System > Cytokine Signaling in Immune system > Signaling by Interleukins | L3 | +2.58 | 18.8% | `R-HSA-199920` CREB phosphorylation (0.550) |
| 2 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | L4 | +2.55 | 27.8% | `R-HSA-389397` Orexin and neuropeptides FF and QRFP bind to their respective receptors (0.545) |
| 3 | Signal Transduction > Signaling by GPCR > GPCR downstream signalling | L3 | +2.35 | 16.4% | `R-HSA-170670` Adenylate cyclase inhibitory pathway (0.618) |
| 4 | Immune System > Cytokine Signaling in Immune system | L2 | +1.97 | 6.9% | `R-HSA-982772` Growth hormone receptor signaling (0.622) |
| 5 | Signal Transduction | L1 | +1.87 | 5.2% | `R-HSA-166208` mTORC1-mediated signalling (0.534) |
| 6 | Immune System > Innate Immune System | L2 | +1.39 | 1.1% | `R-HSA-9645460` Alpha-protein kinase 1 signaling pathway (0.518) |
| 7 | Cellular responses to stimuli > Cellular responses to stress | L2 | +1.27 | 1.0% | `R-HSA-9639288` Amino acids regulate mTORC1 (0.485) |
| 8 | Signal Transduction > Signaling by Nuclear Receptors | L2 | +1.24 | 0.9% | `R-HSA-9634635` Estrogen-stimulated signaling through PRKCZ (0.454) |
| 9 | Immune System > Innate Immune System > Toll-like Receptor Cascades | L3 | +1.21 | 0.9% | `R-HSA-199920` CREB phosphorylation (0.550) |
| 10 | Signal Transduction > Signaling by Receptor Tyrosine Kinases > Signaling by NTRKs > Signaling by NTRK1 (TRKA) | L4 | +1.20 | 1.1% | `R-HSA-199920` CREB phosphorylation (0.550) |

---

