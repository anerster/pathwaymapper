---
tags:
  - AI_course
  - pathwaymapper
  - experiments
---

# PathwayMapper — Accuracy Improvement Experimental Plan

## 1. Context & Current Baselines (Clean HGNC `gene_list` Only)

Across four classifier notebooks trained solely on cleaned HGNC `gene_list` tokens ([train_set.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/train_set.csv) → [test_set.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/test_set.csv), no `pathway_name` used, explicit `Unmatched (Zero Gene Overlap)` safeguard on the 16 zero-overlap test pathways):

| Notebook | Best Model | `agg_level_1` Acc | `agg_level_1` WF1 | `agg_level_1` Top-5 | `agg_level_4` Acc | `agg_level_4` Seen Acc | `agg_level_4` WF1 | `agg_level_4` Top-5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [tfidf_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/tfidf_classifier.ipynb) | `knn` / `centroid` | 43.6% | 0.434 | 77.0% | 27.4% | 32.7% | 0.260 | 45.6% |
| [bm25_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/bm25_classifier.ipynb) | `knn` | 46.3% | 0.459 | 77.3% | 27.1% | 32.4% | 0.253 | 45.9% |
| [mlp_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/mlp_classifier.ipynb) | 3-layer / 4-layer MLP + Softmax | 48.2% / 43.6% | 0.460 / 0.433 | 75.5% / 69.0% | 25.8% / 19.5% | 30.9% / 23.3% | 0.246 / 0.179 | 35.3% / 28.9% |
| [linearsvc_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/linearsvc_classifier.ipynb) | `LinearSVC` (`standard` / `balanced`) | **50.3%** | **0.492** | **83.1%** | **32.5%** | **38.9%** | **0.306** | **49.2%** |

### Root Causes Limiting Pure Lexical Gene-List Accuracy
1. **Zero biological similarity between distinct genes**: In raw gene TF-IDF space, paralogs and functionally linked genes (`COL1A1` vs. `COL1A2`, `OR1D4` vs. `OR1E3`) are completely orthogonal unless they co-occur in the same training pathway. Sixteen test pathways share zero genes with the training vocabulary.
2. **Irreducible `Disease` domain overlap**: After HGNC normalization, Reactome `Disease` pathways use the exact same HGNC gene symbols as the corresponding healthy biological pathways (`Metabolism`, `Signal Transduction`, `Immune System`, `Transport of small molecules`), creating an irreducible ambiguity from gene lists alone.
3. **Flat classification ignores Reactome tree structure**: Predicting `agg_level_4` (538 classes, median 2 training pathways/class) treats sibling compartments under the same `level_1`/`level_2`/`level_3` ancestor as unrelated.
4. **High-dimensional sparsity drives neural-network overfitting**: Raw 8,990-dimensional sparse inputs with ~1,700 pathways give deep MLPs >2.3M parameters (+41% to +73% Train–Val gap).

---

## 2. Experimental Design

All experiments remain strictly **gene-list only** (no `pathway_name`), **transparent**, **reproducible**, and **non-black-box-LLM** per [Description.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md). Both experiments will be implemented and executed in a single reproducible notebook: `accuracy_experiments.ipynb`.

### Experiment 1 — Local Biological & Structural Improvements (Zero External Downloads)
Uses only existing workspace files ([train_set.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/train_set.csv), [test_set.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/test_set.csv), and [hgnc_complete_set.txt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/hgnc_complete_set.txt)):

- **1A. HGNC Gene Family (`gene_group`) Feature Enrichment**
  - Map each HGNC gene in `gene_list` to its curated `gene_group` entries from `hgnc_complete_set.txt` (e.g., *Solute carriers*, *Collagens*, *Olfactory receptors*, *Histones*).
  - Build a stacked L2-normalized feature matrix `[TF-IDF(HGNC genes) | w_fam · TF-IDF(HGNC gene_group)]` and evaluate `LinearSVC` at `agg_level_1`, `agg_level_2`, and `agg_level_4`.
  - *Hypothesis*: Pathways with disjoint members of the same protein family will match via shared `gene_group` tokens, reducing zero-overlap pathways and lifting Top-1 / Top-5 accuracy.

- **1B. Impact of Excluding the `Disease` Domain (`level_1_name != "Disease"`)**
  - Filter out Reactome `Disease` pathways from train and test to evaluate pure biological-process mapping (28 normal biological domains at `agg_level_1`, and corresponding sub-compartments at `agg_level_2` and `agg_level_4`).
  - *Hypothesis*: Removing `Disease` pathways eliminates the largest irreducible gene-list ambiguity (`Disease ↔ Metabolism / Signal Transduction / Immune System`), substantially increasing accuracy and Macro F1.

- **1C. Hierarchical Multi-Level Scoring at `agg_level_4`**
  - Train `LinearSVC` models at `agg_level_1`, `agg_level_2`, `agg_level_3`, and `agg_level_4` and combine standardized decision margins along each candidate's full hierarchy path:
    $$S_{\text{hier}}(c_4) = w_1 \tilde{S}_1(\text{anc}_1(c_4)) + w_2 \tilde{S}_2(\text{anc}_2(c_4)) + w_3 \tilde{S}_3(\text{anc}_3(c_4)) + w_4 \tilde{S}_4(c_4)$$
  - *Hypothesis*: Incorporating ancestor confidence reduces cross-branch errors and boosts `agg_level_4` Top-1, Top-3, and Top-5 accuracy (evaluated both with and without `Disease`).

---

### Experiment 2 — Gene Ontology (GO) Biological Enrichment & Regularized MLP Revisit
Adds curated human **Gene Ontology** annotations (cached locally in `raw pathway data/goa_human.gaf.gz`):

- **2A. Human Gene Ontology (GO) Feature Matrix**
  - Map every HGNC gene in a pathway to its curated human GO terms across **Biological Process (P)**, **Molecular Function (F)**, and **Cellular Component (C)** (excluding negative `NOT` qualifiers).
  - Represent each pathway as a sparse TF-IDF vector over its aggregated GO terms, and test:
    1. `GO terms` alone (`LinearSVC`)
    2. Combined **`HGNC genes + HGNC gene_group + GO terms`** (`LinearSVC`) at `agg_level_1`, `agg_level_2`, and `agg_level_4`
    3. Combined features + **Hierarchical Multi-Level Scoring** at `agg_level_4`
    4. Combined features **without `Disease`** (biological-process mapping ceiling)
  - *Hypothesis*: GO annotations bridge disjoint gene sets that perform the same biological function, cutting zero-overlap failures dramatically and improving accuracy across both `agg_level_1` and `agg_level_4`.

- **2B. Revisit Regularized MLP + Softmax on Compact Biological Embeddings**
  - Compress the enriched `[HGNC genes + gene_group + GO terms]` matrix via `TruncatedSVD` (e.g., 256 dense biological components) and train a compact, regularized **2-layer MLP + Softmax** (`(128, 64)`, stronger L2 regularization) monitored by `OverfittingTracker`.
  - *Hypothesis*: Moving from 8,990 raw sparse strings (~2.4M params) to compact GO-enriched biological features (~50K params) will significantly reduce the overfitting gap and improve MLP generalization over the previous 4-layer raw-gene MLP (`43.6%` at `agg_level_1`, `19.5%` at `agg_level_4`).

---

## 3. Evaluation Protocol & Success Criteria

Every experiment variant is evaluated on the exact same held-out [test_set.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/test_set.csv) split using:
- **Primary metrics**: Accuracy (All & Seen labels), Weighted F1, Macro F1, Top-3 Accuracy, Top-5 Accuracy
- **Detailed confusion statistics**: TP, FP, FN, TN, Weighted Precision, Sensitivity (Recall), Specificity, FPR, FNR
- **Overfitting diagnostics**: Inner Train vs. Validation accuracy & Generalization Gap (`train_acc - val_acc`)
- **Zero-overlap tracking**: Number of test pathways with zero feature overlap after enrichment

---

## 4. Observed Results

All experiments were executed end-to-end with **0 errors** in [accuracy_experiments.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/accuracy_experiments.ipynb) using [hgnc_complete_set.txt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/hgnc_complete_set.txt) (89.2% train / 93.1% test gene-family coverage) and [goa_human.gaf.gz](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/goa_human.gaf.gz) (904,944 curated positive human GO annotations; 96.1% train / 97.5% test gene coverage).

### 4.1 `agg_level_1` Results (29 All Domains vs. 28 No-Disease Domains)

| Scope | Experiment / Model | N | Zero Overlap | Accuracy | Weighted F1 | Macro F1 | Top-3 Acc | Top-5 Acc | Val Acc | Train–Val Gap |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All Domains (29) | Baseline: HGNC Genes (`LinearSVC`) | 326 | 16 | 50.31% | 0.4904 | 0.3428 | 74.85% | 82.82% | 59.53% | +38.2% |
| All Domains (29) | Exp 1A: Genes + HGNC GeneGroup (`LinearSVC`) | 326 | 3 | 55.52% | 0.5308 | 0.3767 | 80.67% | 87.42% | 63.42% | +34.2% |
| All Domains (29) | Exp 2A-1: GO Terms Only (`LinearSVC`) | 326 | 3 | **59.20%** | **0.5703** | **0.4111** | 83.44% | 89.26% | **67.70%** | **+28.9%** |
| All Domains (29) | Exp 2A-2: Genes + GeneGroup + GO (`LinearSVC`) | 326 | **1** | **59.20%** | 0.5660 | 0.4018 | **84.66%** | **89.57%** | **67.70%** | +29.7% |
| All Domains (29) | Exp 2B: Compact Bio-MLP (`SVD-256 → 128 → 64 → Softmax`, 43K params) | 326 | **1** | 54.91% | 0.5236 | 0.2943 | 80.37% | 86.20% | **67.70%** | **+28.6%** |
| No Disease (28) | Exp 1B: Genes Only (`LinearSVC`) | 245 | 10 | 54.29% | 0.5273 | 0.3812 | 77.55% | 82.86% | 63.69% | +35.0% |
| No Disease (28) | Exp 1A+1B: Genes + GeneGroup (`LinearSVC`) | 245 | 1 | 58.78% | 0.5602 | 0.4188 | 83.67% | 88.98% | 67.04% | +31.7% |
| No Disease (28) | Exp 2A+1B: Genes + GeneGroup + GO (`LinearSVC`) | 245 | **0** | **61.22%** | **0.5851** | **0.4335** | **84.90%** | **91.02%** | 69.27% | +29.4% |
| No Disease (28) | Exp 2B: Compact Bio-MLP (No Disease, 43K params) | 245 | **0** | **61.22%** | 0.5824 | 0.3688 | 82.04% | 87.76% | **69.83%** | **+28.8%** |

### 4.2 `agg_level_2` Results (132 Training Classes)

| Scope | Experiment / Model | N | Zero Overlap | Accuracy | Seen Acc | Weighted F1 | Macro F1 | Top-3 Acc | Top-5 Acc | Val Acc |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All Domains (29) | Baseline: HGNC Genes (`LinearSVC`) | 327 | 16 | 46.18% | 48.71% | 0.4208 | **0.2958** | 61.77% | 67.58% | 50.72% |
| All Domains (29) | Exp 1A: Genes + HGNC GeneGroup (`LinearSVC`) | 327 | 3 | 48.01% | 50.65% | 0.4254 | 0.2918 | 68.20% | 74.62% | 51.45% |
| All Domains (29) | Exp 2A-1: GO Terms Only (`LinearSVC`) | 327 | 3 | **51.38%** | **54.19%** | **0.4458** | 0.2717 | **72.78%** | **78.29%** | **56.88%** |
| All Domains (29) | Exp 2A-2: Genes + GeneGroup + GO (`LinearSVC`) | 327 | **1** | 50.76% | 53.55% | 0.4453 | 0.2937 | **72.78%** | **78.29%** | 56.52% |
| All Domains (29) | Exp 2B: Compact Bio-MLP (50K params) | 327 | **1** | 45.26% | 47.74% | 0.3943 | 0.2027 | 61.16% | 69.42% | 55.43% |
| No Disease (28) | Exp 2A+1B: Genes + GeneGroup + GO (`LinearSVC`) | 246 | **0** | 50.81% | **54.59%** | 0.4268 | 0.2835 | 69.92% | 76.83% | **63.27%** |

### 4.3 `agg_level_4` Results (538 Training Classes)

| Scope | Experiment / Model | N | Zero Overlap | Accuracy | Seen Acc | TP | Weighted F1 | Macro F1 | Top-3 Acc | Top-5 Acc |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All Domains (29) | Baseline: HGNC Genes (`LinearSVC`) | 329 | 16 | 32.52% | 38.91% | 107 | 0.3018 | 0.1914 | 44.98% | 49.24% |
| All Domains (29) | Exp 1A: Genes + HGNC GeneGroup (`LinearSVC`) | 329 | 3 | 34.95% | 41.82% | 115 | 0.3196 | 0.1987 | 48.63% | 52.28% |
| All Domains (29) | Exp 1C: Genes + GeneGroup + Hierarchical | 329 | 3 | 35.26% | 42.18% | 116 | 0.3173 | 0.1965 | 46.50% | 51.37% |
| All Domains (29) | Exp 2A-1: GO Terms Only (`LinearSVC`) | 329 | 3 | 36.47% | 43.64% | 120 | 0.3317 | 0.2074 | **51.37%** | **56.84%** |
| All Domains (29) | Exp 2A-2: Genes + GeneGroup + GO (`LinearSVC`) | 329 | **1** | 36.78% | 44.00% | 121 | 0.3369 | 0.2050 | 50.46% | 56.53% |
| All Domains (29) | **Exp 2A-3: Genes + GeneGroup + GO + Hierarchical** | 329 | **1** | **37.99%** | **45.45%** | **125** | **0.3414** | **0.2084** | 50.15% | 55.62% |
| All Domains (29) | Exp 2B: Compact Bio-MLP (76K params) | 329 | **1** | 32.22% | 38.55% | 106 | 0.2885 | 0.1883 | 44.98% | 49.54% |
| No Disease (28) | Exp 1B: Genes Only (`LinearSVC`) | 248 | 10 | 30.24% | 37.88% | 75 | 0.2855 | 0.1809 | 41.13% | 46.77% |
| No Disease (28) | Exp 2A+1B+1C: Genes + GeneGroup + GO + Hierarchical | 248 | **0** | 33.47% | 41.92% | 83 | 0.3175 | 0.2035 | 45.97% | 51.61% |

### 4.4 Key Conclusions
1. **Biological enrichment was the biggest breakthrough**: Adding HGNC `gene_group` (+5.2% at `agg_level_1`) and curated human **Gene Ontology** terms (+8.9% total at `agg_level_1`, **50.3% → 59.2%**, Top-5 **82.8% → 89.6%**) slashed zero-overlap test pathways from **16 → 1** (and **0** without `Disease`) and cut the Train–Val generalization gap by ~9 percentage points.
2. **Hierarchical multi-level scoring boosted `agg_level_4` to a new high**: Combining `agg_level_1`–`agg_level_4` margins with `Genes + GeneGroup + GO` pushed `agg_level_4` accuracy to **38.0%** (**45.5%** on seen labels, **55.6%–56.8% Top-5** across 538 classes — up from **27.4%** TF-IDF and **32.5%** baseline `LinearSVC`).
3. **Removing `Disease` lifts `agg_level_1` biological-domain mapping to 61.2% Top-1 / 91.0% Top-5** (with >75%–83% recall on `Metabolism`, `Immune System`, `Cell Cycle`, `DNA Repair`, `Signal Transduction`, and `Programmed Cell Death`), while `agg_level_4` without `Disease` is slightly lower only because `Disease` contains several large, easy-to-group sub-compartments (e.g., *SLC transporter disorders*).
4. **Compact Biological MLP completely cured validation-loss explosion**: Compressing `[Genes + GeneGroup + GO]` via `TruncatedSVD(256)` into a regularized 2-layer MLP (`43K` params vs. `2.36M`) eliminated validation-loss rebound (`val_loss` settled flat at `1.32` All / `1.13` No-Disease), jumped MLP accuracy from **43.6% → 54.9%** (All 29) and **61.2%** (No-Disease, tying `LinearSVC`!), and lifted MLP `agg_level_4` accuracy from **19.5% → 32.2%** (+12.7%).

---

## 5. Experiment 3 — Adaptive Hierarchy Depth, Stratified Splitting & Hierarchical Multi-Level Scoring

Implemented and executed end-to-end with **0 errors** in [hierarchical_adaptive_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/hierarchical_adaptive_classifier.ipynb) using [reactome_data.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_data.csv) (`2,136` rows / `2,018` unique HGNC `pathway_id`s) with enriched `[HGNC genes + HGNC gene_group + Human GO]` features.

### 5.1 Controlled Ablation (Isolating Each Structural Gain, All 29 Domains)

| Step | Classes | N | Accuracy | Seen Acc | Weighted F1 | Macro F1 | Top-3 Acc | Top-5 Acc | hF1 | Level-1 Acc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Raw `agg_level_4` \| Orig Split \| Genes Only (Flat) | 538 | 377 | 28.65% | 33.86% | 0.2623 | 0.1851 | 40.85% | 45.09% | 0.4081 | 46.42% |
| 2. Raw `agg_level_4` \| Orig Split \| + Bio Features (Flat) | 538 | 377 | 32.36% | 38.24% | 0.2903 | 0.1969 | 45.36% | 51.99% | 0.4382 | 50.93% |
| 2b. Raw `agg_level_4` \| Orig Split \| + Bio + Path Fusion | 538 | 377 | 34.75% | 41.07% | 0.3073 | 0.2101 | 45.62% | 50.93% | 0.4890 | 55.17% |
| 3. Adaptive `M=10` \| Orig Split \| + Bio (Flat) | 123 | 362 | 46.69% | 46.69% | 0.4420 | 0.4131 | 67.13% | 72.38% | 0.5326 | 56.08% |
| 3b. Adaptive `M=10` \| Orig Split \| + Bio + Path Fusion | 123 | 362 | 47.24% | 47.24% | 0.4467 | 0.4220 | 62.98% | 70.44% | 0.5587 | 58.01% |
| 4. Adaptive `M=10` \| **Stratified Split** \| + Bio (Flat) | 123 | 327 | 53.82% | 53.82% | 0.5064 | 0.4916 | **75.23%** | **81.35%** | 0.6080 | 60.55% |
| 5. Adaptive `M=10` \| Stratified \| + Bio + **Path Fusion** | 123 | 327 | **54.13%** | **54.13%** | **0.5123** | **0.4927** | 70.95% | 76.76% | **0.6095** | **61.16%** |
| 5b. Adaptive `M=10` \| Stratified \| + Bio + Top-3 Cascade | 123 | 327 | 53.82% | 53.82% | 0.5092 | 0.4893 | 70.34% | 75.23% | 0.6071 | **61.16%** |
| 5c. Adaptive `M=10` \| Stratified \| Compact Bio-MLP (Softmax) | 123 | 327 | 49.85% | 49.85% | 0.4664 | 0.4288 | 64.22% | 72.78% | 0.5879 | 60.55% |

### 5.2 Adaptive Depth Sweep (`min_size = 5, 10, 15`, Stratified Split, `0` `pathway_id` Overlap, `100%` Seen Labels)

| Scope | `min_size` | Classes | Mean Depth | Best Method | Exact Acc | Weighted F1 | Macro F1 | Best Top-5 Acc | hF1 | Level-1 Acc |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| All Domains (29) | 5 | 233 | 3.20 | Hierarchical Path Fusion | **55.06%** | 0.4866 | 0.4588 | 76.79% (Flat) | 0.6337 | 66.67% |
| All Domains (29) | 10 | 123 | 2.56 | Hierarchical Path Fusion | **54.13%** | 0.5123 | 0.4927 | 81.35% (Flat) | 0.6095 | 61.16% |
| All Domains (29) | 15 | 82 | 2.25 | Hierarchical Path Fusion / Top-3 Cascade | **58.20%** | **0.5586** | **0.4957** | **85.53%** (Flat) | **0.6696** | **66.88%** |
| No Disease (28) | 5 | 183 | 3.00 | Hierarchical Path Fusion / Top-3 Cascade | **53.25%** | 0.4674 | 0.4673 | 78.46% (Flat) | 0.6613 | 67.89% |
| No Disease (28) | 10 | 94 | 2.29 | Flat `LinearSVC` / Path Fusion | **60.59%** | 0.5709 | **0.5306** | **88.56%** (Flat) | **0.7130** | 72.46% |
| No Disease (28) | 15 | 63 | 1.99 | Flat `LinearSVC` / Top-3 Cascade | **61.99%** | **0.5848** | 0.5089 | 85.97% (Flat) | 0.7022 | **73.76%** |

### 5.3 Key Takeaways from Experiment 3
1. **Adaptive Depth + Stratified Splitting delivered a massive jump over flat `agg_level_4`**: Exact accuracy nearly **doubled** from **28.7%** (raw `agg_level_4`, 538 classes) to **55.1%** (`M=5`, 233 classes, mean depth 3.20) and **58.2%** (`M=15`, 82 classes, `hF1 = 0.670`), with **0 `pathway_id` leakage** and **100% seen test compartments**.
2. **Deep, well-populated branches are actually the *easiest* to classify**: Inside Adaptive `M=10`, **Depth-4 pathways achieved 63.1% exact accuracy (81.5% Top-5)** and **Depth-3 pathways achieved 59.4% exact accuracy (83.3% Top-5)** — outperforming residual Depth-1 orphan pathways (44.9%) because well-populated specific sub-compartments have cohesive biological signatures.
3. **Hierarchical Path Margin Fusion consistently boosts Top-1 Exact Accuracy, `hF1`, and Rolled-up `level_1` Accuracy** across all 29-domain settings (`+2.4%` on raw `agg_level_4`, `+1.6%` exact / `+0.031 hF1` / `+2.6% Level-1 Acc` at `M=15`, and `+3.3%` at No-Disease `M=5`), while Flat `LinearSVC` remains slightly stronger for Top-5 candidate recall (since parent gating narrows diversity in slots 2–5).
4. **Biological-only mapping (No `Disease`) reaches 62.0% exact adaptive accuracy (63–94 compartments), 88.6% Top-5, 0.713 Hierarchical F1, and 73.8% Rolled-up `level_1` Accuracy** using strictly clean HGNC gene lists + curated HGNC/GO annotations.


---

## 6. Technical Methodology & Architecture Guide

This section documents the exact mechanics behind every change implemented across [import_pathways_from_db.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/import_pathways_from_db.ipynb), [accuracy_experiments.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/accuracy_experiments.ipynb), and [hierarchical_adaptive_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/hierarchical_adaptive_classifier.ipynb).

### 6.1 End-to-End Pipeline Overview

```mermaid
flowchart TD
    A["Raw Reactome PE Table\n(NCBI2Reactome_PE_Pathway.csv)"] --> B["3-Tier HGNC Normalization\n(18,099 raw tokens -> 11,679 HGNC symbols)"]
    B --> C["Adaptive Hierarchy Depth\n(min_size=M, max_depth=4, 0 singletons)"]
    C --> D["Leak-Free Stratified Pathway Split\n(0 pathway_id overlap, 100% seen classes)"]
    D --> E["Multi-Modal Biological TF-IDF\n[HGNC Genes | 0.45*GeneGroup | 0.85*Human GO]"]
    E --> F1["LinearSVC at agg_level_1, 2, 3"]
    E --> F2["LinearSVC at adaptive_label"]
    E --> F3["SVD-256 -> Compact Bio-MLP (Softmax)"]
    F1 --> G["Row-wise Z-Score Standardization"]
    F2 --> G
    G --> H["Hierarchical Path Margin Fusion\n(Depth-Normalized Weighted Ancestor Sum)"]
    H --> I["Optional Top-K Parent Cascade\n(Gate to Top-K level_1 Domains)"]
    H --> J["Standard + Ontology Evaluation\n(Acc, WF1, Top-5, hPrec, hRec, hF1, Level-1 Acc)"]
    I --> J
```

---

### 6.2 HGNC Gene Normalization ([import_pathways_from_db.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/import_pathways_from_db.ipynb))

- **Problem**: 42.1% of rows in `NCBI2Reactome_PE_Pathway.csv` contained Reactome Physical Entity (PE) strings decorated with post-translational modifications, cleavage coordinates, mutation labels, or legacy aliases (e.g., `p-T195-ORC6`, `AcC-NAT2`, `C4B(1454-1744)`, `VE-cadherin`, `p14ARF`, `BCL2L11(1-131)-BRAF(397-766) fusion`). Treating them as raw strings fragmented identical genes and mismatched plain HGNC gene lists supplied by real-world RNA-seq users.
- **3-Tier Resolution** (inserted at Cell 11, preserving raw strings in `Reactome_PE_Name_raw` and updating `Reactome_PE_Name` in-place):
  1. **Tier 1 (97.71% of rows)**: Authoritative `NCBI_Gene_ID → approved HGNC symbol` lookup via [hgnc_complete_set.txt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/hgnc_complete_set.txt).
  2. **Tier 2 (1.78% of rows)**: HGNC previous/alias symbol match + [ReactomePathways.gmt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/ReactomePathways.gmt) pathway-level match (primarily viral/bacterial genes in host-pathogen pathways).
  3. **Tier 3 (0.50% of rows)**: Deterministic regex cleanup stripping HTML tags, `[compartment]`, `(coords)`, and known PTM prefixes.

---

### 6.3 Multi-Modal Biological Feature Enrichment

Pure bag-of-genes matching assigns **zero similarity** to two pathways containing distinct paralogs or interacting proteins (e.g., `COL1A1` vs. `COL1A2`). To bridge disjoint gene lists using strictly **curated, transparent bioinformatics databases** (no black-box LLMs), each pathway's `gene_list` is expanded into three independently L2-normalized TF-IDF blocks (fit strictly on unique training `pathway_id`s):

1. **`X_genes` (Exact HGNC Symbols)**: `TfidfVectorizer(analyzer=identity, sublinear_tf=False, norm="l2")` — preserves exact gene identity (`~8,990` features).
2. **`X_fam` (HGNC `gene_group`)**: Maps each gene to its curated protein family from [hgnc_complete_set.txt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/hgnc_complete_set.txt) (89.2% train / 93.1% test gene coverage; `~1,786` family tokens), using `sublinear_tf=True` ($1 + \ln(\text{tf})$) so a pathway with 20 members of one family doesn't overwhelm smaller co-occurring families.
3. **`X_go` (Human Gene Ontology — BP / MF / CC)**: Maps each gene to all positive curated human GO annotations in [goa_human.gaf.gz](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/goa_human.gaf.gz) (excluding `NOT` qualifiers; 96.1% train / 97.5% test gene coverage; `~13,326` GO terms with `min_df=2` and `sublinear_tf=True`).

The three blocks are weighted and re-normalized into a single unit-length sparse pathway vector:

$$\mathbf{x}_{\text{bio}} = \frac{\big[\, 1.0\,\mathbf{x}_{\text{genes}} \;\big|\; 0.45\,\mathbf{x}_{\text{fam}} \;\big|\; 0.85\,\mathbf{x}_{\text{go}} \,\big]}{\big\|\big[\, 1.0\,\mathbf{x}_{\text{genes}} \;\big|\; 0.45\,\mathbf{x}_{\text{fam}} \;\big|\; 0.85\,\mathbf{x}_{\text{go}} \,\big]\big\|_2}$$

- **Why independent L2-normalization before concatenation matters**: A pathway has ~12 genes but ~150+ GO annotations. Without normalizing each block to unit L2 norm first, the GO block would numerically drown out exact gene matches. Weighting (`1.0 / 0.45 / 0.85`) lets exact genes remain the sharpest signal while GO and gene families rescue low-overlap pathways (cutting zero-overlap test pathways from **16 → 1** overall and **0** without `Disease`).

---

### 6.4 Adaptive Hierarchy Depth (`build_adaptive_labels`)

- **Problem**: Fixed depth `agg_level_4` creates `538–591` classes where the median compartment contains only **2 pathways**, leaving many single-pathway leaves impossible to learn or split cleanly.
- **Algorithm (`min_size = M`, `max_depth = 4`)**:
  1. Count unique `pathway_id`s in every compartment at depths `d = 1, 2, 3, 4`.
  2. Assign each pathway to its **deepest** compartment (`d <= 4`) whose total unique pathway count is $\ge M$ (defaulting to `d = 1` if even `level_1` has $< M$ pathways).
  3. **Residual-parent collapse**: If a well-populated child breaks off at depth `d`, the leftover pathways remaining at its parent `d - 1` can drop below $M$. The algorithm iteratively walks any residual group with count $< M$ up one level (`d -> d - 1`, stopping at `d = 1`) until stable.
- **Result**: Eliminates all singleton classes (`min_size >= 2` across all `M = 5, 10, 15`), preserving full depth-3/4 resolution on rich biological branches (where accuracy reaches **59%–63%**) while rolling sparse orphan branches safely up to their parent.

---

### 6.5 Leak-Free Stratified Pathway Splitting (`stratified_pathway_split`)

- **Problem**: Random `pathway_id` splitting left **16.4% of `agg_level_4` test rows (54/329)** belonging to classes absent from `train_set.csv`, capping maximum possible accuracy at 83.6%.
- **Algorithm**:
  1. Group rows strictly by `pathway_id` (so multi-hierarchy pathways never appear in both train and test).
  2. Process adaptive compartments from **rarest to largest**.
  3. For each compartment $c$ with $n_c \ge 2$ unique pathways, allocate `target_test = max(1, round(0.15 * n_c))` pathways to test while **always keeping at least 1 pathway in train** (respecting any prior assignment of shared multi-hierarchy pathways).
- **Verified Invariants**: `len(train_pids & test_pids) == 0` (**zero data leakage**) and `set(test_labels) <= set(train_labels)` (**100.0% seen test compartments**).

---

### 6.6 Hierarchical Path Margin Fusion (`HierarchicalPathLinearSVC`)

#### Intuition
A flat classifier trained on `adaptive_label` (or `agg_level_4`) treats all compartments as completely unrelated buckets: predicting a sibling compartment in the same Reactome branch is treated identically to predicting a completely unrelated domain. **Hierarchical Path Margin Fusion** exploits the Reactome tree by letting ancestor classifiers (`agg_level_1`, `agg_level_2`, `agg_level_3`) vote alongside the leaf classifier along every candidate's full ancestry path.

#### Step-by-Step Mechanics

1. **Train Level-Specific `LinearSVC` Models**:
   Fit separate L2-regularized One-vs-Rest `LinearSVC` classifiers on the same training split at:
   - `agg_level_1` (29 top-level domains)
   - `agg_level_2` (~132 sub-domains)
   - `agg_level_3` (~335 mid-level compartments)
   - `target_label` (the `adaptive_label` or `agg_level_4` leaves)

2. **Extract Raw SVM Decision Margins**:
   For a test pathway $\mathbf{x}$, each level-$d$ `LinearSVC` produces a vector of signed decision margins $S_d(\mathbf{x}, c) = \mathbf{w}_{d,c}^\top \mathbf{x} + b_{d,c}$ across all classes $c$ at depth $d$ (positive = inside the hyperplane for class $c$, negative = outside).

3. **Row-Wise Z-Score Standardization (Cross-Depth Calibration)**:
   Raw SVM margins are **not directly comparable across levels** — a 29-class SVM and a 538-class SVM have different mean negative offsets and spreads because One-vs-Rest negatives outnumber positives 28:1 vs. 537:1. For each test pathway $\mathbf{x}$ and each depth $d$, we standardize margins across that row:

   $$\tilde{S}_d(\mathbf{x}, c) = \frac{S_d(\mathbf{x}, c) - \mu_d(\mathbf{x})}{\sigma_d(\mathbf{x}) + \varepsilon}$$

   Now $\tilde{S}_d(\mathbf{x}, c) = +3.5$ means *"class $c$ sits 3.5 standard deviations above the average class at depth $d$ for this pathway"* — putting all depths on a common unitless scale.

4. **Strict-Ancestor Path Summation with Depth Normalization**:
   Every adaptive candidate compartment $c$ has a known Reactome path $[r_1, \dots, r_L]$ of length $L \in \{1, 2, 3, 4\}$. Its fused hierarchical score combines its own target-classifier score $\tilde{S}_{\text{leaf}}(\mathbf{x}, c)$ with the scores of its **strict ancestors** ($d < L$, avoiding double-counting when the adaptive leaf itself stops at depth 1, 2, or 3):

   $$S_{\text{path}}(\mathbf{x}, c) = \frac{w_{\text{leaf}}\,\tilde{S}_{\text{leaf}}(\mathbf{x}, c) \;+\; \sum_{d=1}^{L-1} w_d\,\tilde{S}_d\!\big(\mathbf{x}, \text{anc}_d(c)\big)}{w_{\text{leaf}} \;+\; \sum_{d=1}^{L-1} w_d}$$

   - **Why dividing by the active weight sum (depth normalization) is critical**: In an adaptive tree, a depth-1 candidate only has 1 term ($w_{\text{leaf}}$) whereas a depth-4 candidate sums 4 terms ($w_{\text{leaf}} + w_1 + w_2 + w_3$). Dividing by the denominator ensures a weighted **average** z-score regardless of path length $L$, preventing deep branches from systematically outscoring or under-scoring shallow branches.

5. **Leak-Free Weight Tuning**:
   The path weights $(w_1, w_2, w_3, w_{\text{leaf}})$ are selected from a compact grid (e.g., `(0.15, 0.20, 0.25, 0.70)` up to `(0.45, 0.35, 0.25, 0.45)`) strictly on an **internal 85/15 stratified validation split inside `train_df`**. The held-out test set is never touched during weight selection.

#### Worked Example of Margin Fusion
Suppose a test pathway belongs to `[L4] HIV Infection` (`['Disease', 'Infectious disease', 'Viral Infection', 'HIV Infection']`), and two depth-4 candidates are nearly tied in the flat leaf classifier:
- **Candidate A (`HIV Infection`)**: flat z-score = `+2.8`, `level_1 (Disease)` = `+2.1`, `level_2 (Infectious disease)` = `+3.4`, `level_3 (Viral Infection)` = `+3.6`
- **Candidate B (`RNA Pol II Transcription`)**: flat z-score = `+2.9` (slightly higher flat score due to shared host transcription factors!), `level_1 (Gene expression)` = `-0.2`, `level_2 (Transcription)` = `-0.1`, `level_3 (RNA Pol II)` = `+0.4`

With weights $(w_1, w_2, w_3, w_{\text{leaf}}) = (0.25, 0.25, 0.25, 0.55)$ (sum = `1.30`):
- **Flat classifier** picks **B** (`+2.9 > +2.8`) → **Wrong** (lands in the wrong `level_1` domain too!).
- **Hierarchical Path Margin Fusion** computes:
  - $S_{\text{path}}(A) = \frac{0.55(2.8) + 0.25(2.1) + 0.25(3.4) + 0.25(3.6)}{1.30} = \frac{3.815}{1.30} = \mathbf{+2.93}$
  - $S_{\text{path}}(B) = \frac{0.55(2.9) + 0.25(-0.2) + 0.25(-0.1) + 0.25(0.4)}{1.30} = \frac{1.620}{1.30} = \mathbf{+1.25}$
- **Margin Fusion decisively picks A (`+2.93` vs. `+1.25`)** because all three ancestor classifiers agree with `HIV Infection` while rejecting `Gene expression`!

---

### 6.7 Top-K Parent-Gated Cascade (`TopKParentCascadeSVC`)

- **Mechanism**:
  1. Rank all 29 top-level domains using the `agg_level_1` classifier and retain the **Top-$K$ domains** (`K = 3`, which achieves **84.7%–84.9% recall** on enriched bio features).
  2. Mask out (set score $= -\infty$) every adaptive compartment whose root `level_1` is outside those Top-$K$ domains.
  3. Rank the remaining compartments using the Hierarchical Path Margin Fusion score $S_{\text{path}}(\mathbf{x}, c)$.
- **Observed Trade-off**: Matches or slightly improves Top-1 exact accuracy and `level_1` accuracy (e.g., **73.8% `level_1` accuracy** at No-Disease `M=15`), while slightly reducing Top-5 accuracy relative to flat `LinearSVC` because gating eliminates backup candidates from outside the Top-3 domains. In production, a **hybrid RAG setup** works best: use **Hierarchical Path Margin Fusion** for the #1 recommendation and **Flat `LinearSVC`** (or ungated Path Fusion) to populate broader Top-5 user suggestions.

---

### 6.8 Compact Biological MLP + `OverfittingTracker`

- **Why the original 3/4-layer raw-gene MLP overfit**: Feeding 8,990 sparse gene columns into `(256, 128, 128, 64)` created **2.36M–2.40M parameters** for ~1,450 inner-train pathways (>1,600 params/pathway), causing validation Cross-Entropy loss to rebound sharply after epoch 3 (`2.11 → 3.17+`, `+41%` to `+73%` Train–Val gap).
- **Compact Biological MLP fix**:
  1. Fit `TruncatedSVD(n_components=256)` + `StandardScaler` strictly on the enriched `[Genes + GeneGroup + GO]` training matrix.
  2. Train a compact 2-layer ReLU MLP `(128, 64) → Softmax(C)` with strong L2 weight decay (`alpha=1.0`), reducing parameters **55×** (`2.36M → 43K` at `agg_level_1`, `~50K–76K` at deeper levels).
  3. Track epoch-by-epoch Train/Val loss & accuracy via `OverfittingTracker` and restore the best validation-accuracy checkpoint.
- **Result**: Completely eliminated validation-loss explosion (`val_loss` settled flat at `1.32` All / `1.13` No-Disease), lifting MLP accuracy by **+11.3% to +12.7%** (`agg_level_1`: **61.2%** No-Disease, tying `LinearSVC`; Adaptive `M=10`: **49.9%** exact / **58.8% hF1**).

---

### 6.9 Hierarchical Ontology Metrics (`hPrecision`, `hRecall`, `hF1`)

Standard flat accuracy scores an exact hit as `1` and **every** error as `0` — treating a prediction in the exact right `level_3` parent branch (wrong leaf sibling) as equally bad as predicting an unrelated biological domain.

Following standard hierarchical classification evaluation (Kiritchenko et al.), every predicted label $\hat{y}_i$ and true label $y_i$ is expanded to its set of Reactome ancestor nodes $\text{Anc}(\cdot)$ (from `level_1` down to the predicted/true node):

$$\text{hPrecision} = \frac{\sum_i \big|\text{Anc}(y_i) \cap \text{Anc}(\hat{y}_i)\big|}{\sum_i \big|\text{Anc}(\hat{y}_i)\big|}, \qquad \text{hRecall} = \frac{\sum_i \big|\text{Anc}(y_i) \cap \text{Anc}(\hat{y}_i)\big|}{\sum_i \big|\text{Anc}(y_i)\big|}, \qquad \text{hF1} = \frac{2 \cdot \text{hPrecision} \cdot \text{hRecall}}{\text{hPrecision} + \text{hRecall}}$$

- **Example**: If the true pathway is at `[L1, L2, L3, L4]` and the model predicts a sibling `[L1, L2, L3, L4']`, flat accuracy is `0.0`, whereas hierarchical overlap shares 3 of 4 ancestors (`hPrec = hRec = hF1 = 0.75`), accurately reflecting that the classifier placed the pathway into the right sub-branch of the ontology.

---

### 6.10 Workspace Artifacts Index

| File | Purpose |
|---|---|
| [import_pathways_from_db.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/import_pathways_from_db.ipynb) | Raw Reactome ingestion + **Cell 11 HGNC gene normalization** → generates [reactome_data.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_data.csv) |
| [hgnc_complete_set.txt](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/hgnc_complete_set.txt) | Official HGNC symbol, Entrez ID, alias, and `gene_group` family reference table |
| [goa_human.gaf.gz](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/goa_human.gaf.gz) | Official human Gene Ontology (BP/MF/CC) annotations (904,944 positive annotations) |
| [tfidf_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/tfidf_classifier.ipynb) | Baseline TF-IDF + Cosine Similarity (`centroid` / `knn`) sweep across `agg_level_1`–`agg_level_6` |
| [bm25_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/bm25_classifier.ipynb) | Baseline Okapi BM25 (`class_doc` / `knn`) sweep across `agg_level_1`–`agg_level_6` |
| [mlp_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/mlp_classifier.ipynb) | 4-Layer Raw-Gene MLP + Softmax with `OverfittingTracker` diagnostics |
| [linearsvc_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/linearsvc_classifier.ipynb) | Sparse `LinearSVC` (`standard` / `balanced`) + `C`-regularization curve across `agg_level_1`–`agg_level_6` |
| [accuracy_experiments.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/accuracy_experiments.ipynb) | Experiments 1 & 2: HGNC `gene_group`, No-Disease, Human GO enrichment & Compact Bio-MLP |
| [hierarchical_adaptive_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/hierarchical_adaptive_classifier.ipynb) | Experiment 3: Adaptive Hierarchy Depth (`M=5,10,15`), Stratified Splitting, Path Margin Fusion, Top-3 Cascade & `hF1` |
| [accuracy_improvement_plan.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/accuracy_improvement_plan.md) | Master experimental plan, observed results tables, and technical methodology documentation |


---

## 7. v2 Update — Native Multi-Label OvR Branch 1 (`hierarchical_adaptive_classifier.ipynb` Section 6)

Eliminating contradictory negative labels on Reactome's `41` multi-branch `Adaptive M=10` pathways via unique-pathway `OneVsRestClassifier(LinearSVC)` (`1,702` unique train / `316` unique test) + inner-val **2D Platt calibration (`[z_path, raw_leaf_margin]`)** improved Branch 1 across every metric:
- **Top-1 Any-Hit**: `54.13%` (v1 duplicated rows) → **`56.01%`** (`+1.88%`)
- **Multi-Label (`tau = 0.35`, `max_labels = 3`)**: **`0.5601` Sample-F1**, **`0.5538` Micro-F1**, **`0.6258` Multi-Label Tree `hF1`** (up from `0.6095`), average cardinality `1.02`, lifting Multi-Branch Recall (`|Y| >= 2`) from `16.7%` → **`22.2%`** (`0.286` → **`0.333` Multi-Branch F1**). See [multilabel_mapping_plan.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/multilabel_mapping_plan.md).
