---
tags:
  - AI_course
  - pathwaymapper
  - multilabel
---

# PathwayMapper v2 — Native Multi-Label Mapping Architecture & Benchmarks

## 1. Root-Cause Diagnosis (Why v1 Single-Label Was Suboptimal)

Inspecting the clean HGNC human Reactome dataset ([reactome_data.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_data.csv), `2,018` unique pathways) exposed two structural limitations in v1:

1. **Contradictory Negative Labels in Training**:
   - `41` unique Reactome pathways (`2.0%`: `34` with 2 labels, `5` with 6 labels, `2` with 7 labels) natively belong to **multiple `Adaptive M=10` compartments**, and `21` span **2 distinct `agg_level_1` domains** (e.g., *Meiotic synapsis* ∈ `Cell Cycle` + `Reproduction`; *COPII-mediated vesicle transport* ∈ `Metabolism of proteins` + `Vesicle-mediated transport`; *Adenylate cyclase inhibitory pathway* ∈ `Neuronal System` + `Signal Transduction`).
   - In v1, repeating multi-branch pathways as separate rows inside multi-class `LinearSVC` simultaneously fed the same pathway as a **positive** example for Compartment A and a **negative** example for Compartment A (via its Compartment B row).
2. **Winner-Take-All `softmax` Competition at Inference**:
   - `softmax` forces probabilities across all 123 compartments to sum to `1.0`, mathematically preventing pathways spanning two biological domains (common in both Reactome and external WikiPathways/RNA-seq modules) from receiving high independent membership probabilities in both compartments.

---

## 2. Native Multi-Label Architecture (v2.0)

### 2.1 Unique-Pathway Multi-Label OvR Training
- Both Branch 1 (`gene_list`: HGNC + `gene_group` + Human GO) and Branch 2 (`pathway_name`: `SapBERT` + Epoch-6 PK-LoRA) are now trained strictly on **unique `pathway_id`s** (`N = 2,018` full bundle; `1,702` train / `316` test in stratified evaluation) using **`OneVsRestClassifier(LinearSVC)`** over binary `MultiLabelBinarizer` matrices $Y \in \{0, 1\}^{N \times C}$ at `agg_level_1`, `agg_level_2`, `agg_level_3`, and `Adaptive M=10`.
- **Result**: Zero contradictory negative labels during training, and multi-label centroids computed directly via `normalize(Y_leaf.T @ X_ref_bio)`.

### 2.2 Independent 2D Platt Sigmoid Calibration (`models/multilabel_config.json`)
Row-wise z-scoring (`z_path`) equalizes depth scales across the hierarchy but discards absolute SVM hyperplane margin magnitude. Calibrating a 2-parameter **2D Platt sigmoid** on **`[z_path, raw_leaf_margin]`** strictly on inner validation restores absolute scale while producing independent per-compartment probabilities $P(c \mid x) \in (0, 1)$:

$$P_{b}(c \mid x) = \sigma\!\big(a_{b,1}\,z_{\text{path},b}(x, c) + a_{b,2}\,\text{raw\_leaf}_b(x, c) + \beta_b\big)$$

Calibrated inner-validation parameters saved in [models/multilabel_config.json](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/models/multilabel_config.json):
- **Branch 1 (`gene_list`)**: `coef = [0.5469, 2.9999]`, `intercept = -2.8479`
- **Branch 2 (`pathway_name`)**: `coef = [1.0094, 4.0686]`, `intercept = -2.5883`
- **Combined Dual-Branch**: `coef = [1.1591, 4.1108]`, `intercept = -2.7566`

### 2.3 Assignment Rule & High-Confidence Distinct-Branch Split Rescue
For any pathway passing the Fitness Gate (`FIT_CONFIDENT` or `FIT_UNKNOWN`):
1. **Fused Multi-Label Selection**: Assign all compartments with $P_{\text{comb}}(c \mid x) \ge \tau_{\text{multi}}$ (default `0.40` dual-branch / `0.35` gene-only, capped at `max_labels = 3`, with a guaranteed Top-1 floor for fitted pathways).
2. **High-Confidence Distinct-Branch Split Rescue** *(enabled by default; disable with `--no-branch-rescue`)*: If Branch 1 (`gene_list`) and Branch 2 (`pathway_name`) independently achieve high confidence ($P_{\text{b1}}(c_1) \ge 0.50$ AND $P_{\text{b2}}(c_2) \ge 0.45$) in two **distinct, non-ancestor/descendant** compartments ($c_1 \neq c_2$), both compartments are assigned (up to `max_labels`) with explicit provenance tags (`[Gene+Name]`, `[Gene-Driven]`, `[Name-Driven]`, `[Fused]`) and agreement status `BRANCH_SPLIT_RESCUED`.
3. **Single-Label Override**: `--single-label` disables multi-label output and enforces strict Top-1 assignment.

### 2.4 Set-Aware Fitness Gate (`models/fitness_thresholds.json` v2.0)
- `l1_consistency` generalizes seamlessly to predicted domain sets (`+1.0` if Branch 1 and Branch 2 predicted `Level-1` domain sets intersect, `0.0` if unnamed, `-1.0` if disjoint), re-calibrated strictly leak-free on inner validation + Tier-1 Reactome-Pool `[4, 32]` random gene lists.

---

## 3. Verified v1 vs. v2 Benchmark Results

All results below were executed end-to-end with **0 errors** across the 4 updated notebooks on the leak-free stratified unique-pathway split (`1,702` unique train / `316` unique test, `7` multi-branch test pathways, `0` `pathway_id` leakage):

### 3.1 Held-Out Reactome `Adaptive M=10` (123 Compartments)

| Branch / Method | Top-1 Any-Hit | Subset Exact Acc | Sample-F1 | Micro-F1 | Multi-Label Tree `hF1` | Avg Cardinality | Multi-Branch Recall (`\|Y\|>=2`) | Multi-Branch F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| *v1 Branch 1 (Duplicated-Row Single-Label)* | *54.13%* | — | *0.5123 (WF1)* | — | *0.6095* | *1.00* | *—* | *—* |
| **v2 Branch 1 OvR Top-1 (Single)** | **56.01%** (+1.9%) | 55.06% | 0.5570 | 0.5505 | 0.6230 | 1.00 | 16.7% | 0.286 |
| **v2 Branch 1 OvR Multi-Label (`tau=0.35`)** | **56.01%** | 54.75% | **0.5601** | **0.5538** | **0.6258** | 1.02 | **22.2%** | **0.333** |
| *v1 Branch 2 (Duplicated-Row Single-Label)* | *72.78%* | — | *0.7022 (WF1)* | — | *0.8369* | *1.00* | *—* | *—* |
| **v2 Branch 2 OvR Top-1 (Single)** | **75.95%** (+3.2%) | 74.37% | 0.7542 | 0.7465 | **0.8397** | 1.00 | 27.8% | 0.476 |
| **v2 Branch 2 OvR Multi-Label (`tau=0.40`)** | **75.95%** | 70.25% | 0.7484 | 0.7380 | 0.8364 | 1.07 | **33.3%** | **0.524** |
| *v1 Dual-Branch Dynamic Late Fusion (Single)* | *75.54%* | — | *0.7337 (WF1)* | — | *0.8516* | *1.00* | *—* | *—* |
| **v2 Dual-Branch OvR Top-1 (Single)** | **80.06%** (+4.5%) | **78.48%** | **0.7954** | **0.7869** | **0.8658** | 1.00 | 27.8% | 0.476 |
| **v2 Dual-Branch Multi-Label (Strict `tau=0.40`)** | **80.06%** | 74.37% | 0.7855 | 0.7711 | 0.8559 | 1.07 | 33.3% | 0.486 |
| **v2 Dual-Branch Multi + Split Rescue (`0.40 / 0.50 / 0.45`)** | **80.06%** | 67.09% | 0.7691 | 0.7425 | 0.8271 | 1.19 | **38.9%** | **0.505** |

### 3.2 Tier-1 Random Gene-List Fitness Gate (v2 OvR Re-Calibration)

| Scorer (v2.0 OvR) | ROC-AUC | PR-AUC (Random) | `tau_95` Random TPR / Real FPR | `tau_98` (`--strict`) Random TPR / Real FPR |
|---|---:|---:|---:|---:|
| **Gene-Only Length-Aware (7 features)** | **0.9898** | **0.9808** | 90.0% / **3.48%** | 93.3% / **4.11%** |
| **Dual-Branch Set-Aware (8 features)** | **0.9892** | **0.9799** | **91.3%** / **2.85%** | **95.3%** / **4.75%** |

### 3.3 External Validation: WikiPathways CC0 (`N = 959`) & 10-Pathway Demo Comparison
- **Full WikiPathways CC0 (`N = 959`)**: `866` (`90.3%`) mapped cleanly to **1 compartment**, `91` (`9.5%`) mapped to **2 compartments**, `2` (`0.2%`) mapped to **3 compartments** (`mean cardinality = 1.10`).
- **10 Random WikiPathways Demo** ([wikipathways_10_sample_report_v2.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reports/wikipathways_10_sample_report_v2.md) / [PDF](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reports/wikipathways_10_sample_report_v2.pdf)):
  - **#1 *Lung pathology of COVID-19***: Upgraded from `BRANCH_CONFLICT` (1 forced label) → **`BRANCH_SPLIT_RESCUED` (2 compartments)**: `[1] Disease > ... > Viral Infection Pathways [Name-Driven]` + `[2] Immune System > Innate Immune System [Gene-Driven]`.
  - **#5 *Regulation of p27 expression***: Upgraded from `BRANCH_CONFLICT` → **`BRANCH_SPLIT_RESCUED` (2 compartments)**: `[1] Gene expression (Transcription) > ... > Generic Transcription Pathway [Name-Driven]` + `[2] Signal Transduction [Gene-Driven]` (while preserving the `OVERLAP_MODERATE J=0.231` alert).
  - **#2 *Cardiac progenitor*** (`FIT_CONFIDENT`, 1 label), **#8 *S1P receptor*** (`FIT_CONFIDENT`, 1 label, Depth-4 Class A GPCRs), **#4 *Kleefstra syndrome*** (`Chromatin organization [Gene-Driven]`, 1 label — weak eponym ignored), and **#3 *Vitamin B12*** / **#9 *Titin*** / **#10 *CRH*** (`UNFITTABLE`) all retained clean, crisp precision.
