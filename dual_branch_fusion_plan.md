# PathwayMapper — Phase 4 Plan: Transparent Dual-Branch Score Fusion, Redundancy & OOD Detection

## 1. Objective & Alignment with `Description.md`

We have independently built, validated, and documented both classification branches on the **exact same `Adaptive M=10` Reactome hierarchy (123 compartments, 0 singletons)** and **exact same leak-free Stratified Pathway Split (`1,762` train pairs / `327` test pairs, `0` `pathway_id` overlap, `100.0%` seen test compartments)**:

| Branch | Input Modality (Strictly Isolated) | Best Model Architecture | `agg_level_1` (29) Acc / WF1 | `Adaptive M=10` (123) Exact Acc | `Adaptive M=10` Top-5 Acc | `Adaptive M=10` `hF1` (Tree) | `Adaptive M=10` `Level1_Acc` | No-Disease `M=10` Exact Acc / `hF1` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **Branch 1** ([hierarchical_adaptive_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/hierarchical_adaptive_classifier.ipynb)) | `gene_list` only (HGNC symbols + HGNC `gene_group` + Human GO) | Bio-Enriched `LinearSVC` + Hierarchical Path Margin Fusion | 61.16% (L1 via M=10) | 54.13% | 81.35% | 0.6095 | 61.16% | 60.59% / 0.7130 |
| **Branch 2** ([pathway_name_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/pathway_name_classifier.ipynb)) | `pathway_name` only (0 genes) | `SapBERT` + PK-Batched Contrastive LoRA (Ep 6) + Hierarchical Path Margin Fusion | **86.25% / 0.8555** (98.1% Top-5) | **72.78%** | **90.21%** | **0.8369** | **86.85%** | **72.46% / 0.8158** |
| **Branch 2 (Keyword-Masked Stress Test)** | `pathway_name` with compartment keywords masked | `SapBERT` + PK-LoRA + Path Fusion | — | 64.83% | 84.71% | 0.7539 | 79.82% | — |

**Phase 4** brings both branches together into the complete **transparent, reproducible, non-black-box-LLM RAG mapping system** specified in [Description.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md):
1. **Strict Late Fusion (No Raw Feature Concatenation)**: Branch 1 (`gene_list`) and Branch 2 (`pathway_name`) always remain separate scorers producing inspectable, calibrated scores $S_{\text{gene}}(x, c)$ and $S_{\text{name}}(x, c)$ before combination ([Description.md L35–L37](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L35-L37)).
2. **Transparent Combined Score**: Benchmark simple weighted formulas vs. confidence-gated dynamic weighting vs. a tiny interpretable meta-combiner (`LogisticRegression` / compact shared MLP) ([Description.md L63](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L63)).
3. **Graceful Missing-Name / Cross-Database Handling**: Automatically fall back to `gene_list` ($\alpha = 1.0$) when a pathway is unannotated or has a generic ID (e.g., `"RNAseq_Module_14"`), and lean on molecular genes when terminology diverges across databases (KEGG / WikiPathways / client data).
4. **Redundancy Detection (Jaccard Filter)** & **Out-of-Hierarchy ("Random / Unmapped") Detection** with *"preference to false positive"* ([Description.md L32–L33, L52, L55, L62](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L32-L33)).
5. **Human-in-the-Loop Decision Report**: Output a structured report per pathway exposing both branches' evidence, agreement/conflict flags, redundancy alerts, and OOD status — leaving the final decision to the researcher ([Description.md L38–L39](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L38-L39)).

---

## 2. Phase 4 Architecture Overview

```mermaid
flowchart TD
    IN["Input Pathway: (pathway_name [optional], gene_list)"] --> HGNC["HGNC 3-Tier Gene Normalization + GO / gene_group Enrichment"]
    IN --> NAME_CHK{"Meaningful pathway_name present?"}

    HGNC --> JACC["Redundancy Filter (Exact & Near-Duplicate Jaccard vs. Reactome DB)"]
    HGNC --> B1["Branch 1: Bio-Enriched LinearSVC + Hierarchical Path Margin Fusion"]

    NAME_CHK -- Yes --> B2["Branch 2: SapBERT + Saved PK-LoRA (Ep 6) + Hierarchical Path Margin Fusion + Zero-Shot"]
    NAME_CHK -- "No / Generic ID" --> FALLBACK["Branch 2 Inactive (w_name = 0.0, w_gene = 1.0)"]

    B1 --> CAL["Score Calibration (Row Z-Score + Temp-Scaled Probabilities + Margin Certainty)"]
    B2 --> CAL
    FALLBACK --> CAL

    CAL --> FUSE["Transparent Late-Fusion Combiner (Static / Margin-Gated / Shared Meta-Combiner)"]
    CAL --> AGREE["Branch Agreement & Conflict Auditor"]
    FUSE --> OOD["Out-of-Hierarchy / Random Pathway Gate (Tuned on 5% Random Benchmark)"]
    JACC --> RPT["Structured User Decision-Support Report (Top-3 + Evidence + Flags)"]
    AGREE --> RPT
    OOD --> RPT
```

---

## 3. Step-by-Step Plan

### Phase 4A — Complementarity Audit & Dual-Branch Score Fusion

#### Step 1: Branch Complementarity & Oracle Upper-Bound Audit
Before fitting any combiner, run a diagnostic on the held-out test set (`Adaptive M=10`, `N = 327`, plus `agg_level_1`, `N = 320`) quantifying how Branch 1 and Branch 2 interact:
- Partition every test pathway into a 2×2 outcome grid:
  1. **Both Correct** (high-confidence consensus)
  2. **Gene-Only Correct** (Branch 1 rescues ambiguous/short/masked names)
  3. **Name-Only Correct** (Branch 2 rescues sparse/shared-hub gene lists)
  4. **Both Wrong** (irreducible errors or multi-compartment ambiguity — check if true label is in combined Top-3 / Top-5!)
- Compute the **Oracle Routing Ceiling** ($\max(\mathbb{I}[\hat{y}_{\text{gene}} = y], \mathbb{I}[\hat{y}_{\text{name}} = y])$) and the **Per-Domain Complementarity Breakdown** (e.g., does `gene_list` dominate in `Metabolism` / `Transport` / `Signal Transduction` while `pathway_name` dominates in `Disease` / `Immune System`?).
- Measure **Agreement-Conditioned Accuracy**: verify how accurate predictions are when `Branch 1 Top-1 == Branch 2 Top-1` (expected >92–95%!) vs. `Same Level-1 Domain` vs. `Cross-Domain Conflict`.

#### Step 2: Score Calibration & Four Transparent Fusion Methods
Every fusion parameter is fit **strictly on an internal 85/15 stratified validation split inside `train_df`** (zero test-set leakage!). Because Branch 1 and Branch 2 already output row-standardized hierarchical path scores $\tilde{S}_{\text{gene}}(x, c)$ and $\tilde{S}_{\text{name}}(x, c)$ across the exact same 123 adaptive classes (and 29 `agg_level_1` domains), we benchmark four transparent combiners side by side:

1. **Method 1 — Static Linear Path-Margin Fusion (Baseline Combiner)**
   $$S_{\text{lin}}(x, c) = \alpha \, \tilde{S}_{\text{gene}}(x, c) + (1 - \alpha) \, \tilde{S}_{\text{name}}(x, c)$$
   - Sweep $\alpha \in \{0.00, 0.05, \dots, 1.00\}$ on inner validation (maximizing `Weighted F1` / `hF1`), plotting the full **$\alpha$-sweep curve** from pure Branch 2 ($\alpha=0$) to pure Branch 1 ($\alpha=1$).
   - **Transparency**: Single global weight $\alpha$; deterministic linear sum.

2. **Method 2 — Confidence-Gated (Margin-Adaptive) Dynamic Fusion *(Recommended Core Method)***
   - Static $\alpha$ fails when one branch is confident and the other is uninformative (e.g., a 2-gene pathway vs. a rich 80-gene pathway, or a cryptic/masked name vs. a descriptive name).
   - Define each branch's **row certainty** via its Top-1 minus Top-2 margin gap:
     $$\Delta_{\text{gene}}(x) = \tilde{S}_{\text{gene}}(x, c_{(1)}) - \tilde{S}_{\text{gene}}(x, c_{(2)}), \qquad \Delta_{\text{name}}(x) = \tilde{S}_{\text{name}}(x, c_{(1)}) - \tilde{S}_{\text{name}}(x, c_{(2)})$$
   - Compute a per-pathway dynamic weight using a tiny 4-parameter logistic gate fit on inner validation:
     $$w_{\text{gene}}(x) = \sigma\!\Big(\beta_0 + \beta_1 \, \Delta_{\text{gene}}(x) - \beta_2 \, \Delta_{\text{name}}(x) + \beta_3 \, \log\!\big(1 + |G_{\text{HGNC}}(x)|\big)\Big)$$
     $$S_{\text{dyn}}(x, c) = w_{\text{gene}}(x) \, \tilde{S}_{\text{gene}}(x, c) + \big(1 - w_{\text{gene}}(x)\big) \, \tilde{S}_{\text{name}}(x, c)$$
   - Hard safety overrides:
     - If `pathway_name` is missing/empty/generic → force $w_{\text{gene}}(x) = 1.0$.
     - If `|G_HGNC(x)| == 0` (zero recognized genes) → force $w_{\text{gene}}(x) = 0.0$.
   - **Transparency**: For every pathway, the report prints the exact weights used (e.g., `w_gene = 0.62, w_name = 0.38`) and *why* (e.g., high gene-margin & 45 matched genes).

3. **Method 3 — Temperature-Calibrated Probability Fusion (Probabilistic Softmax)**
   - Fit scalar temperatures $T_g, T_n > 0$ on inner validation by minimizing multi-class negative log-likelihood (NLL):
     $$P_{\text{gene}}(c \mid x) = \text{softmax}\!\left(\frac{\tilde{S}_{\text{gene}}(x, \cdot)}{T_g}\right)_c, \qquad P_{\text{name}}(c \mid x) = \text{softmax}\!\left(\frac{\tilde{S}_{\text{name}}(x, \cdot)}{T_n}\right)_c$$
   - Combine via calibrated **Log-Linear (Product of Experts)** and **Linear Mixture** fusion:
     $$P_{\text{PoE}}(c \mid x) \propto P_{\text{gene}}(c \mid x)^{\alpha} \, P_{\text{name}}(c \mid x)^{1-\alpha}$$
   - **Why it helps**: Produces well-calibrated `[0, 1]` posterior probabilities (verified via Expected Calibration Error / Brier score) that directly power OOD thresholding and user-facing confidence percentages.

4. **Method 4 — Class-Agnostic Shared Meta-Combiner (`LogisticRegression` vs. Compact Shared MLP)** *(Directly evaluates `Description.md` L63: `"simple computation? MLP?"`)*
   - Instead of an overparameterized 123-class head, score every candidate `(pathway x, class c)` pair using a compact **8-feature interpretable evidence vector**:
     $$\phi(x, c) = \Big[\tilde{S}_{\text{gene}}^{\text{leaf}}(x,c),\; \tilde{S}_{\text{gene}}^{\text{path}}(x,c),\; \Delta_{\text{gene}}(x),\; \tilde{S}_{\text{name}}^{\text{leaf}}(x,c),\; \tilde{S}_{\text{name}}^{\text{path}}(x,c),\; \tilde{S}_{\text{name}}^{\text{ZS}}(x,c),\; \Delta_{\text{name}}(x),\; \log(1+|G(x)|)\Big]$$
   - Compare:
     - **Shared Logistic Meta-Combiner** (`8` weights + `1` bias = **9 parameters total** — zero overfitting, coefficients directly inspectable!).
     - **Compact Shared Meta-MLP** (`8 → 16 → 1`, ~160 parameters, ReLU + L2 weight decay + `OverfittingTracker`) to test whether nonlinear interactions (e.g., *"trust `Zero-Shot` + `Gene Path` when both exceed +2.0σ"*) beat linear fusion.

#### Step 3: Four Real-World Operating Regime Stress Tests
Evaluate Branch 1 alone, Branch 2 alone, and all 4 Fusion methods across:
1. **Regime 1 — Full Curated Input**: Clean HGNC `gene_list` + Original `pathway_name` (All 29 domains & No-Disease 28 domains).
2. **Regime 2 — Cross-Database Terminology Mismatch (Keyword-Masked Names)**: Clean `gene_list` + Compartment-Keyword-Masked `pathway_name`. *(Tests whether adding Branch 1 lifts masked accuracy well above Branch 2's `64.83%`!)*
3. **Regime 3 — Unannotated / Proprietary Pathway (`Missing Name`)**: Clean `gene_list` + Empty/generic name (`"Custom_Module_01"`). *(Verifies automatic fallback to Branch 1 with zero degradation.)*
4. **Regime 4 — Incomplete Experimental Gene List (`40% Gene Dropout`)**: Randomly drop 40% of genes in test pathways + Original `pathway_name`. *(Simulates partial RNAseq signature coverage; verifies Branch 2 stabilizes accuracy.)*

---

### Phase 4B — Redundancy Filter, Out-of-Hierarchy (Random) Detector & User Report

#### Step 4: Jaccard Redundancy Filter (`Description.md` L32 & L55)
For every input pathway $x$ with normalized HGNC gene set $G(x)$:
- Compute exact **Jaccard similarity** against all training/reference Reactome pathways $r \in \mathcal{D}_{\text{ref}}$:
  $$J(x, r) = \frac{|G(x) \cap G(r)|}{|G(x) \cup G(r)|}$$
  plus **Containment / Overlap Coefficient** $\text{OC}(x, r) = \frac{|G(x) \cap G(r)|}{\min(|G(x)|, |G(r)|)}$ (catches subset/superset redundancies where a small curated sub-pathway is completely contained inside a larger pathway!).
- **Calibrate thresholds empirically** from the distribution of nearest-neighbor Jaccard similarities across the 1,702 unique training pathways (separating true multi-hierarchy duplicates vs. distinct sibling pathways vs. unrelated pathways):
  - `REDUNDANT_HIGH` (e.g., $J \ge 0.70$, or $J \ge 0.50$ AND `name_cosine >= 0.85`): *"Strong duplicate candidate — inspect before adding."*
  - `OVERLAP_MODERATE` (e.g., $0.45 \le J < 0.70$ or $\text{OC} \ge 0.85$): *"Substantial gene overlap / subset relationship."*
  - `UNIQUE` ($J < 0.45$): *"Novel composition relative to reference DB."*
- Always report the **Top-1 nearest reference pathway ID, name, Jaccard score, Overlap Coefficient, and exact count of shared genes** — directly solving `Description.md` Problem #5 (*"identical in composition but not in name"*).

#### Step 5: Out-of-Hierarchy ("Random / Unfit") Pathway Detection (`Description.md` L33, L52, L62)
To build and validate a data-driven rejection gate for pathways that **do not belong in Reactome**:
1. **Construct Realistic Synthetic Negative Benchmarks** (matching `Description.md` L52 & L136: ~5%–15% synthetic negatives strictly split into inner-val tuning set and held-out test set):
   - **Type A — Random Gene Sets (No Name / Generic Name)**: Sample random HGNC genes from the background human universe matching Reactome's empirical pathway size distribution (median ~14 genes, P10–P90 matched), paired with generic names (`"Random_GeneSet_001"`).
   - **Type B — Random Gene Sets + Conflicting/Nonsense Name**: Random gene set paired with either a scrambled biological title or a mismatched pathway name from a different domain (tests whether the **Branch Disagreement** signal catches biological nonsense even if the name looks plausible!).
   - **Type C — Real-Domain Holdout (True OOD Biology)**: Optionally hold out 1–2 small Reactome domains (e.g., `Circadian clock` or `Drug ADME`) in a dedicated ablation to verify whether genuinely *novel* unseen biological domains also trigger the OOD flag!
2. **OOD Confidence Score Features** (transparent & low-dimensional):
   - Max calibrated Branch 1 path z-score $\max_c \tilde{S}_{\text{gene}}(x, c)$ and Top-1 vs. Top-2 margin $\Delta_{\text{gene}}(x)$
   - Max gene-set Jaccard overlap $\max_r J(x, r)$ against the reference database
   - Max calibrated Branch 2 path z-score $\max_c \tilde{S}_{\text{name}}(x, c)$ & Zero-Shot max cosine similarity (when name is provided)
   - **Combined Top-1 calibrated probability** $P_{\text{comb}}(\hat{c}_1 \mid x)$ and **Branch Agreement indicator** (do Branch 1 and Branch 2 agree on `level_1` domain?)
3. **Threshold Tuning with *"Preference to False Positive"*** (`Description.md` L33):
   - Fit a simple threshold rule (and compare against a 4-feature logistic OOD detector) on inner validation targeting **$\ge 95\%$ Random-Pathway Rejection Sensitivity (TPR)** while monitoring the **False Positive Rate (FPR)** on real Reactome test pathways (i.e., real pathways conservatively routed to `LOW_CONFIDENCE_REVIEW` rather than silently misclassified).
   - Report full **ROC-AUC**, **PR-AUC**, and a **3-tier Decision Band** instead of a brittle binary cutoff:
     - `MAPPED_HIGH_CONFIDENCE`: Above OOD threshold & branches agree (or strong single-branch signal)
     - `REVIEW_UNCERTAIN`: Borderline score or cross-branch conflict (honoring *"preference to false positive"* + *"ultimate decision is left for the user"*)
     - `UNMAPPED_OUT_OF_HIERARCHY`: Below OOD threshold (likely random / non-Reactome biology)

#### Step 6: Transparent Per-Pathway Decision-Support Report
Generate an exportable report (both rich notebook display + clean `.csv` / `.md` / `.json` export for sample test + random + redundant pathways) with:
- **Input Summary**: Pathway ID/Name, raw gene count, normalized HGNC gene count, unmapped tokens.
- **Mapping Recommendation**: Top-3 Adaptive Reactome compartments (human-readable full hierarchy paths `Level 1 > Level 2 > ...`), combined calibrated confidence, and decision status (`MAPPED_HIGH_CONFIDENCE` / `REVIEW_UNCERTAIN` / `UNMAPPED_OUT_OF_HIERARCHY`).
- **Transparent Branch Breakdown**:
  - **Branch 1 (`gene_list`)**: Top-1 & Top-2 compartment predictions, path z-score, margin $\Delta_{\text{gene}}$, active weight $w_{\text{gene}}$, plus **top contributing genes / GO terms** from the `LinearSVC` positive weights!
  - **Branch 2 (`pathway_name`)**: Top-1 & Top-2 compartment predictions, path z-score, margin $\Delta_{\text{name}}$, Zero-Shot hierarchy cosine similarity, active weight $w_{\text{name}}$.
  - **Agreement Audit**: `EXACT_AGREE` / `SAME_DOMAIN_AGREE` / `BRANCH_CONFLICT`.
- **Redundancy Alert**: Status (`UNIQUE` / `OVERLAP_MODERATE` / `REDUNDANT_HIGH`), closest Reactome pathway ID & name, Jaccard similarity, Overlap Coefficient, and count of shared genes.

---

## 4. Proposed Notebook & Artifacts

- **Dedicated Notebook**: `dual_branch_fusion.ipynb`
  - Reuses cached assets directly (no retraining of LoRA required!):
    - [reactome_data.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_data.csv)
    - [hgnc_complete_set.txt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/hgnc_complete_set.txt) & [goa_human.gaf.gz](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/goa_human.gaf.gz)
    - Saved Epoch-6 LoRA adapter: [models/pathway_name_lora_adapter/](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/models/pathway_name_lora_adapter/adapter_config.json)
  - **Estimated CPU runtime**: ~2–3 minutes total (loads `SapBERT` + Epoch-6 LoRA once to encode pathway names in ~25s, fits Branch 1 & Branch 2 `LinearSVC` hierarchies in ~15s, runs all 4 fusion methods, 4 stress-test regimes, Jaccard redundancy audit, OOD random benchmark, and report export!).
- **Planned Visualizations** (4 figures):
  1. `fusion_complementarity_and_sweep.png`: 2×2 Branch Complementarity matrix + $\alpha$-sweep curve (`Exact Acc`, `hF1`, `Level1_Acc`, `Top-5`) on Original vs. Keyword-Masked regimes.
  2. `fusion_methods_and_regimes.png`: Side-by-side comparison of Branch 1, Branch 2, and all 4 Fusion methods across the 4 operating regimes (Full, Masked-Name, Missing-Name, 40% Gene Dropout).
  3. `fusion_ood_and_redundancy.png`: Real vs. Random OOD score distributions + ROC/PR curves with operating threshold + Jaccard redundancy distribution.
  4. `fusion_best_cm.png`: Final Dual-Branch `agg_level_1` Confusion Matrix + Agreement-Conditioned Accuracy bar chart (`EXACT_AGREE` vs. `SAME_DOMAIN` vs. `CONFLICT`).
- **Reusable Inference Module (Optional Follow-Up)**: Once validated in `dual_branch_fusion.ipynb`, extract the fitted pipeline into a clean Python package/CLI (`pathwaymapper/mapper.py`) that accepts any user CSV/GMT file and outputs the HTML/Markdown/CSV mapping report.

---

## 5. Questions & Decisions Before Implementation

1. **Scope to implement in `dual_branch_fusion.ipynb`**:
   - **Option A (Recommended — Full Phase 4A + 4B)**: Build the complete notebook covering Dual-Branch Fusion (all 4 combiners + 4 stress-test regimes) **and** the Jaccard Redundancy Filter + Random-Pathway OOD Detector + Sample Structured User Report in one cohesive ~3-minute notebook.
   - **Option B (Phase 4A only first)**: Build and evaluate only the Dual-Branch Score Fusion + Complementarity & Stress Tests first, then build Redundancy + OOD + Reporting in a separate Phase 5 notebook.
2. **OOD ("Random / Unfit") preference threshold**:
   - Should we calibrate the OOD gate to target **95% random-pathway detection sensitivity** (with a middle `REVIEW_UNCERTAIN` band honoring *"preference to false positive"*), or would you prefer an even stricter **98–99% sensitivity**?
3. **External cross-database validation (optional bonus)**:
   - Do you have (or want us to optionally download) a small sample of public **KEGG or WikiPathways** human pathways to test real cross-database mapping + redundancy detection in addition to Reactome held-out + masked tests?

---

## 6. Observed Results — Phase 4A + 4B (`dual_branch_fusion.ipynb`)

**Implementation**: [dual_branch_fusion.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/dual_branch_fusion.ipynb) (`841 KB`, 11 code cells, 4 embedded plots, 0 errors, ~2.5 min CPU runtime).
**External Cross-Database Benchmark**: [wikipathways-20261110-gmt-Homo_sapiens.gmt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/wikipathways-20261110-gmt-Homo_sapiens.gmt) (**CC0 1.0 Universal Public Domain**, `959` human pathways with $\ge 3$ HGNC-mapped genes; KEGG excluded due to restrictive bulk-download licensing).
**Exported User Reports**:
- [reports/phase4_sample_decision_report.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reports/phase4_sample_decision_report.md) (human-readable curation dossier)
- [reports/wikipathways_mapped_report.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reports/wikipathways_mapped_report.csv) (all `959` WikiPathways human pathways with separate branch scores, dynamic weights, agreement flags, Jaccard redundancy matches, and OOD status)

### 6.1 Branch Complementarity & Agreement Audit (Held-Out `Adaptive M=10`, `N = 327`, 0 Overlap)

| Regime | Both Correct | Gene-Only Rescue | Name-Only Rescue | Both Wrong | Oracle Ceiling | `EXACT_AGREE` Acc (`n`) |
|---|---:|---:|---:|---:|---:|---:|
| **Full Curated (Original Names)** | 148 (45.3%) | **29 (8.9%)** | 90 (27.5%) | 60 (18.3%) | **81.7%** | **96.10%** (`n=154`, 47.1%) |
| **Keyword-Masked Stress Test** | 128 (39.1%) | **49 (15.0%)** | 80 (24.5%) | 70 (21.4%) | **78.6%** | **95.52%** (`n=134`, 41.0%) |

### 6.2 Four Transparent Late-Fusion Combiners Across 4 Operating Regimes (`Adaptive M=10`, `N = 327`)

| Operating Regime | Model | Exact Acc | Weighted F1 | Macro F1 | Top-3 Acc | Top-5 Acc | `hF1` (Tree) | `Level1_Acc` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **1. Full Curated** | Branch 1 Only (`gene_list`) | 54.13% | 0.5123 | 0.4927 | 70.95% | 76.76% | 0.6095 | 61.16% |
| | Branch 2 Only (`pathway_name` LoRA) | 72.78% | 0.7022 | 0.7019 | 83.79% | 90.21% | 0.8369 | 86.85% |
| | Fusion 1: Static Linear ($\alpha = 0.10$) | 76.15% | 0.7422 | **0.7361** | 87.16% | 91.74% | **0.8530** | **88.38%** |
| | Fusion 2: Margin-Gated Dynamic | 75.54% | 0.7337 | 0.7177 | 88.69% | **92.66%** | 0.8516 | 87.46% |
| | Fusion 3: Calibrated Softmax PoE | 75.54% | 0.7351 | 0.7293 | 85.02% | 89.91% | 0.8488 | 87.77% |
| | Fusion 4a: Shared Meta-Logistic (9p) | 76.15% | 0.7373 | 0.7200 | 89.30% | 92.35% | 0.8327 | 85.63% |
| | **Fusion 4b: Shared Meta-MLP (160p)** | **76.45%** (+3.7%) | **0.7462** (+0.044) | 0.7307 | **89.60%** | 92.35% | 0.8519 | 86.85% |
| **2. Keyword-Masked Names** | Branch 1 Only (`gene_list`) | 54.13% | 0.5123 | 0.4927 | 70.95% | 76.76% | 0.6095 | 61.16% |
| | Branch 2 Only (`pathway_name` LoRA) | 63.61% | 0.6045 | 0.5914 | 75.23% | 84.71% | 0.7469 | 79.20% |
| | **Fusion 2: Margin-Gated Dynamic** | **70.64%** (+7.0%) | **0.6846** (+0.080) | **0.6554** | 85.63% | 89.30% | **0.7983** (+0.051) | **82.87%** (+3.7%) |
| | Fusion 4b: Shared Meta-MLP (160p) | 70.34% | 0.6802 | 0.6500 | **85.93%** | **90.83%** | 0.7907 | 81.65% |
| **3. Missing / Generic Name** | All Fusion Methods (auto fallback $w_{\text{gene}}=1.0$) | **54.13%** | **0.5123** | **0.4927** | **70.95%** | **76.76%** | **0.6095** | **61.16%** |
| **4. 40% Gene Dropout** | Branch 1 Only (`gene_list`) | 52.29% | 0.4932 | 0.4693 | 66.97% | 73.39% | 0.5769 | 58.72% |
| | Branch 2 Only (`pathway_name` LoRA) | 72.78% | 0.7022 | 0.7019 | 83.79% | 90.21% | 0.8369 | 86.85% |
| | **Fusion 2: Margin-Gated Dynamic** | 76.76% | 0.7444 | 0.7266 | 88.69% | **92.66%** | 0.8545 | 87.77% |
| | **Fusion 4a: Shared Meta-Logistic (9p)** | **77.06%** | **0.7475** | **0.7342** | 88.38% | 91.74% | 0.8462 | 86.54% |

### 6.3 `agg_level_1` (29 Reactome Domains, `N = 320`) & No-Disease `Adaptive M=10` (28 Domains, `N = 236`)

- **`agg_level_1` (29 Domains)**: Branch 1 `65.00%` | Branch 2 `86.25%` → **`Margin-Gated Dynamic Fusion` = `87.81%` Acc (+1.56%), `0.8690` WF1, `0.7325` Macro-F1, `98.44%` Top-3, `99.06%` Top-5**.
- **No-Disease `Adaptive M=10` (28 Domains)**: Branch 1 `50.42%` | Branch 2 `71.19%` → **`Static Linear Fusion` = `74.58%` Acc (+3.39%), `0.7278` WF1, `0.8246` `hF1`, `85.17%` `Level1_Acc`**.

### 6.4 Phase 4B — 95%-Sensitivity Out-of-Hierarchy (OOD) Gate & Redundancy Filter

- **OOD Logistic Gate (name-presence neutral: `[raw_b1_max_margin, b1_path_max_z, b1_margin, max_jaccard, l1_consistency]`, tuned on inner-val $\tau_{\text{reject}} = 0.976, \tau_{\text{review}} = 0.537$)**:
  - **All Random (Type A + Type B) vs. Real Test**: **ROC-AUC = `0.9643`**, PR-AUC = `0.9271`, Random TPR = **`94.5%`**, Real Rejected FPR = `11.01%`.
  - **Type A (Random Genes + Generic Name) vs. Real (No Name)**: **ROC-AUC = `0.9714`**, Random TPR = **`94.0%`**, Real Rejected FPR = `10.70%`.
  - **Type B (Random Genes + Mismatched Bio Name) vs. Real Test**: **ROC-AUC = `0.9642`**, Random TPR = **`95.0%`**, Real Rejected FPR = `11.01%`.
- **3-Tier Decision Band Performance on Held-Out Real Test (`N = 327`)**:
  - `MAPPED_HIGH_CONFIDENCE` (`n = 112`, 34.3%): **`91.96%` Exact Acc, `0.9681` `hF1`, `99.11%` Top-5, `100.0%` `Level1_Acc`!**
  - `REVIEW_UNCERTAIN` (`n = 179`, 54.7%): `67.04%` Exact Acc, `0.7813` `hF1`, `87.71%` Top-5 (conservatively routed for human review).
  - `UNMAPPED_OUT_OF_HIERARCHY` (`n = 36`, 11.0%): `66.67%` Exact Acc, `0.7730` `hF1` (conservative false-positive rejection honoring *"preference to false positive"*).

### 6.5 External Cross-Database Validation on WikiPathways (CC0 1.0, `N = 959` Human Pathways)

- **Redundancy Filter**: Detected **`16` `REDUNDANT_HIGH`** and **`88` `OVERLAP_MODERATE`** cross-database duplicates with Reactome (e.g., `WP4506` *"Tyrosine metabolism and related disorders"* ↔ Reactome *"Tyrosine catabolism"*, `J = 1.000`; `WP3391` *"SASP"* ↔ Reactome *"SASP"*, `J = 0.991`; `WP477` *"Cytoplasmic ribosomal proteins"* ↔ Reactome *"Peptide chain elongation"*, `J = 0.835`), while `855` pathways are compositionally `UNIQUE`.
- **Branch Agreement & Mapping Tiers**: `256` `EXACT_AGREE` + `142` `SAME_DOMAIN_AGREE` (`41.5%` domain-level consensus across two independent databases with different curation philosophies!), `62` `MAPPED_HIGH_CONFIDENCE`, `640` `REVIEW_UNCERTAIN`, `257` `UNMAPPED_OUT_OF_HIERARCHY` (pathways covering WikiPathways-specific toxicology/drug/disease biology absent from Reactome).


---

## 7. v2 Update — Native Multi-Label Fusion, 2D Platt Calibration & Branch-Split Rescue (`dual_branch_fusion.ipynb` Section 8)

Replacing duplicated-row multi-class SVMs and winner-take-all `softmax` with unique-pathway `OneVsRestClassifier(LinearSVC)` + inner-val **2D Platt sigmoid calibration** (`models/multilabel_config.json`) + **High-Confidence Distinct-Branch Split Rescue** (`tau_multi = 0.40`, `b1 >= 0.50`, `b2 >= 0.45`, `max_labels = 3`):
- **Held-Out Reactome (`N = 316` unique pathways, `7` multi-branch)**:
  - **Dual-Branch OvR Top-1 Any-Hit**: **`80.06%`** (`+4.52%` over v1 Dynamic `75.54%`), `Subset Exact = 78.48%`, `Sample-F1 = 0.7954`, **`ML_hF1 = 0.8658`**.
  - **Strict Multi-Label (`tau = 0.40`)**: `Sample-F1 = 0.7855`, `ML_hF1 = 0.8559`, `card = 1.07`, `Multi-Branch Recall = 33.3%`.
  - **Multi-Label + Distinct-Branch Split Rescue**: **`Multi-Branch Recall = 38.9%`**, **`Multi-Branch F1 = 0.505`**, `ML_hF1 = 0.8271`.
- **External WikiPathways CC0 (`N = 959`)**: `866` (`90.3%`) 1-label, `91` (`9.5%`) 2-label, `2` (`0.2%`) 3-label (`mean cardinality = 1.10`). See [multilabel_mapping_plan.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/multilabel_mapping_plan.md).
