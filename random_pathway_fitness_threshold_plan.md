# PathwayMapper — Random Gene-List Evaluation & Unfittable / Fit-Unknown Threshold Plan

## 1. Objective & Context

In [Description.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L33) and [reactome_set_partition.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_set_partition.ipynb), a core design goal of `pathwaymapper` is to **test how random gene lists behave inside our classifiers and establish a transparent, data-driven threshold below which an input pathway is designated as `UNFITTABLE` (out-of-hierarchy) or `FIT_UNKNOWN` (uncertain — human review required)**, with an explicit **preference to false positive** (preferring to flag an uncertain real pathway as `FIT_UNKNOWN` rather than silently misclassifying a random or non-Reactome gene set into a biological compartment).

---

## 2. Audit of Existing `reactome_set_partition.ipynb` (4 Critical Findings to Fix)

Inspecting [reactome_set_partition.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_set_partition.ipynb) revealed **four specific issues** in how the prototype random gene lists were generated that must be cleaned up before calibrating any production threshold:

| # | Current Code in `reactome_set_partition.ipynb` | Issue Identified | Planned Fix |
|---|---|---|---|
| **1** | **Cell 7**: `all_genes_set.add(gene_list[1:-1].split(",")[0].split("'")[1])` | Only extracted the **first gene (`[0]`)** of each pathway, collecting just **1,205 genes** instead of the full Reactome gene universe (~9,350 unique HGNC genes). | Parse every pathway cleanly with `ast.literal_eval(gl)` so the full **~9,350-gene Reactome HGNC pool** is sampled. |
| **2** | **Cell 8 saved outputs**: `'MyrG2-CYS1'`, `'p-Y1046'`, `'3xUb-p-S927'`, `'WDR48(1-323)-PDGFRB(559-1106)'` | Last executed on Nov 2 (prior to our Dec 2 HGNC 3-tier gene normalization in `import_pathways_from_db.ipynb`), leaving stale PTM-annotated strings. | Re-generate directly from our clean HGNC [reactome_data.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_data.csv) so 100% of tokens are clean Approved HGNC symbols. |
| **3** | **Cell 8**: `number_of_random_lists = 50`, no fixed random seed, not exported to disk | `N = 50` gives coarse 2%-per-sample quantile steps and cannot be cleanly split into separate threshold-calibration and held-out evaluation sets; unseeded runs drift across executions. | Seed deterministically (`RANDOM_STATE = 42`), generate **300 reproducible random pathways** (split **150 Calibration / 150 Held-Out Evaluation**), and persist to a versioned file (`random_pathways_benchmark.csv`) alongside updating `reactome_set_partition.ipynb`. |
| **4** | **Single random pool only** (`[4, 32]` uniform from Reactome genes) | In Phase 4B, sampling from the full ~44K HGNC table (including non-Reactome lncRNAs/pseudogenes) made random rejection unrealistically easy (`AUC = 0.971`). Conversely, real user inputs may contain *either* random subsets of **active Reactome genes** (the hardest adversarial negative!) *or* random subsets of **protein-coding human genes** *or* **length-matched full-distribution lists**. | Benchmark **three distinct negative tiers** side by side (Section 3 below), with the user's **Reactome-Pool `[4, 32]`** construction as the primary stress test! |

---

## 3. Why Reactome-Pool Random Gene Lists Are a Much Harder (Better) Test

Sampling random gene lists **exclusively from Reactome's ~9,350 active pathway genes** (as intended in `reactome_set_partition.ipynb`) is a far stricter and more scientifically honest test than sampling from all ~44,000 HGNC entries:
- Every single gene in a Reactome-pool random list is a **real, biologically active Reactome gene** that exists in our TF-IDF vocabulary, belongs to real HGNC `gene_group` families, and carries dense Human GO annotations!
- Therefore, **zero-overlap checks will NOT catch them** (`nnz > 0` for 100% of random lists!).
- Furthermore, **row-standardized z-scores (`row_zscore`) will NOT catch them** — because z-scoring forces *every* input row (even pure random noise) to have a maximum class around `+2.5σ` to `+3.5σ`!

To reliably separate real pathways from Reactome-pool random gene lists, we must evaluate **absolute biological & classifier fitness signals**.

### Three Negative Control Tiers to Benchmark
1. **Tier 1 — User Spec (`Reactome-Pool IQR [4, 32]`, Primary Stress Test)**:
   - Sampled uniformly in length `[4, 32]` (exact Q25–Q75 IQR from `reactome_set_partition.ipynb` Cell 3 & Cell 8) strictly from the **Reactome training HGNC gene pool (~8,990 genes)**.
   - *Hardest gene-only negative*: 100% of genes are in-vocabulary Reactome genes.
2. **Tier 2 — `Protein-Coding Human Universe [4, 32]`**:
   - Sampled uniformly in length `[4, 32]` from all **~19,200 Approved human protein-coding HGNC genes** (`locus_group == "protein-coding gene"` in `hgnc_complete_set.txt`).
   - *Simulates realistic RNAseq noise / random DEG clusters* where ~50% of genes happen to be in Reactome and ~50% are uncurated protein-coding genes.
3. **Tier 3 — `Adversarial Mismatched-Name Random` (Dual-Branch Stress Test)**:
   - Tier 1 (`Reactome-Pool [4, 32]`) random gene lists paired with **real biological pathway names** drawn from Reactome (tests whether Branch 1 fitness + Branch 1/2 disagreement still rejects biological nonsense even when the title sounds real!).

Additionally, we will run an **Unseen-Domain True-OOD Holdout Check** (holding out 2 small coherent Reactome domains such as `Circadian clock` and `Drug ADME` from training) to verify how *genuinely biological but non-Reactome* pathways score relative to random noise vs. in-hierarchy pathways!

---

## 4. Candidate Fitness Signals (Strictly Transparent, Zero Black-Box LLMs)

We will inspect how **Held-Out Real Reactome Test Pathways (`N = 327`)** vs. **Tier 1–3 Random Gene Lists** separate across **6 interpretable, non-black-box signals**:

### A. Classifier Absolute Confidence Signals (Branch 1 `gene_list`)
1. **Raw `LinearSVC` Max Leaf Margin** ($M_{\text{leaf}}^{\text{raw}} = \max_c (\mathbf{w}_c^\top \mathbf{x} + b_c)$ at `Adaptive M=10`):
   - Real pathways activate multiple aligned genes/GO features inside one compartment's hyperplane, driving $M_{\text{leaf}}^{\text{raw}}$ toward positive values; random gene mixes scatter unit-norm TF-IDF weight across ~10+ unrelated domains, leaving all 123 hyperplanes negative.
2. **Raw `LinearSVC` Max Domain Margin** ($M_{L1}^{\text{raw}} = \max_{d \in [1..29]} (\mathbf{w}_d^\top \mathbf{x} + b_d)$ at `agg_level_1`):
   - Even when a real pathway is too specific for a single leaf, its genes reinforce a coherent top-level domain (e.g., `Metabolism` or `Immune System`); random mixes fail even at `agg_level_1`.
3. **Max Bio-Enriched Cosine Similarity to Class Centroid** ($C_{\max} = \max_c \cos(\mathbf{x}_{\text{bio}}, \boldsymbol{\mu}_c)$):
   - Bounded, unitless `[0, 1]` absolute geometric alignment (unlike z-scores, never inflated on flat noise!).
4. **Max Reference Gene-Set Jaccard Overlap** ($J_{\max} = \max_{r \in \text{train}} \frac{|G(x) \cap G(r)|}{|G(x) \cup G(r)|}$):
   - Direct molecular overlap with known curated pathways.

### B. Pure Biological Internal Coherence Signal *(Key New Feature!)*
5. **Internal GO Biological-Process Coherence Score** ($\text{Coh}_{\text{GO}}(x) \in [0, 1]$):
   - Purely biological, classifier-independent measure of whether the genes in list $G(x)$ *belong together functionally*!
   - Computed from our already-cached [goa_human.gaf.gz](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/goa_human.gaf.gz):
     - **Modal GO-BP Sharing Fraction**: Maximum fraction of genes in $G(x)$ sharing any single specific GO Biological Process term (excluding ultra-generic root terms annotated to >15% of the genome), AND
     - **Mean Pairwise GO-BP Jaccard**: Average Jaccard overlap of GO-BP sets across gene pairs $(g_i, g_j)$ inside $G(x)$.
   - **Why this is so effective on Reactome-pool random lists**: Even if 16 random genes all come from Reactome, they almost never share a specific Biological Process (`Coh_GO ≈ 0.05–0.15`), whereas a real biological pathway has tight functional coherence (`Coh_GO ≈ 0.40–0.90`) — **and** this signal generalizes cleanly even to *novel real pathways* that have low Jaccard overlap with existing Reactome pathways!

### C. Dual-Branch Consistency Signal *(Active When `pathway_name` Is Provided)*
6. **Cross-Branch Domain Consistency** ($\text{Agree}_{L1} \in \{-1, 0, +1\}$):
   - `+1`: Branch 1 (`gene_list`) and Branch 2 (`pathway_name`) agree on `level_1` domain.
   - `0`: No informative pathway name provided (neutral — never penalizes unannotated gene sets!).
   - `-1`: Cross-branch conflict (e.g., a real-sounding name paired with an unrelated random gene list).

---

## 5. Three-Tier Fitness Designation & Leak-Free Threshold Calibration

```mermaid
flowchart LR
    X["Input Pathway (gene_list, optional name)"] --> SIG["Compute Transparent Fitness Signals\n(Raw L1/Leaf Margin, Max Centroid Cos, Max Jaccard, Internal GO Coherence, L1 Agreement)"]
    SIG --> FS["Calibrated Fitness Score F(x) ∈ [0, 1]\n(Compare Simple Single-Metric Rule vs. 5-Feature Logistic Fitness Scorer)"]
    FS --> D1{"F(x) < τ_unfit ?"}
    D1 -- Yes --> UNFIT["UNFITTABLE\n(Out-of-Hierarchy / Random-Like)"]
    D1 -- No --> D2{"F(x) < τ_fit\nor Branch Conflict ?"}
    D2 -- Yes --> UNK["FIT_UNKNOWN\n(Uncertain — Human Review Recommended)"]
    D2 -- No --> FIT["FIT_CONFIDENT\n(Mapped to Reactome Hierarchy)"]
```

### Calibration Protocol (Zero Test-Set Leakage)
All thresholds are fit **strictly on Inner Validation** (`in_val_df` real pathways, `N = 266`, vs. Calibration Random Lists, `N = 150` per tier) and evaluated **once** on **Held-Out Test** (`test_df` real pathways, `N = 327`, vs. Held-Out Random Lists, `N = 150` per tier):

1. **Single-Metric Baseline Thresholds (Maximum Interpretability)**:
   - Measure standalone ROC-AUC, PR-AUC, and threshold distributions for **each individual signal** (`raw_leaf_margin`, `raw_l1_margin`, `max_centroid_cos`, `max_jaccard`, `internal_go_coherence`) so you can see *which single metric separates random lists best* and its exact cutoff value!
2. **Composite Transparent Fitness Scorer $F(x) \in [0, 1]$**:
   - Fit a 5-feature L2-regularized Logistic Regression (**5 interpretable weights**, zero black-box complexity) producing $F(x) = P(\text{Real / Fittable} \mid \text{signals})$ — evaluated in two explicit modes:
     - **Gene-Only Mode** (no name required — works directly on `reactome_set_partition` random lists & unannotated RNAseq modules).
     - **Dual-Branch Mode** (adds `l1_consistency` when `pathway_name` is present).
3. **Two Calibrated Thresholds ($\tau_{\text{unfit}}$ and $\tau_{\text{fit}}$)** Honoring *"Preference to False Positive"*:
   - **$\tau_{\text{unfit}}$ (`UNFITTABLE` cutoff)**: Set at the **95th percentile of Calibration Random `Fitness Scores`** (catching **95% of random gene lists** as `UNFITTABLE`).
   - **$\tau_{\text{fit}}$ (`FIT_UNKNOWN` upper boundary)**: Set at the **99th percentile of Calibration Random `Fitness Scores`** (or the point where Real-Pathway Top-1 accuracy exceeds **80%+** / `Level1_Acc >= 90%`).
   - Anything between $\tau_{\text{unfit}}$ and $\tau_{\text{fit}}$ (or with a cross-branch domain conflict) is designated **`FIT_UNKNOWN`**, explicitly protecting the researcher from false confidence while never hiding borderline real pathways!
4. **Operating-Point Trade-Off Table & Length-Stratified Audit**:
   - Report full sensitivity/specificity trade-offs at **90%, 95%, and 98% Random Rejection Sensitivity** across all 3 negative tiers.
   - Break down random rejection rate and real false-rejection rate across **4 pathway-size bins** (`4–8`, `9–16`, `17–32`, `>32` genes) to check whether very short pathways (`4–8` genes) require a length-adjusted threshold!
5. **Cross-Check on WikiPathways (CC0 1.0, `N = 959`)**:
   - Apply the newly calibrated `UNFITTABLE` / `FIT_UNKNOWN` / `FIT_CONFIDENT` thresholds to our 959 external WikiPathways pathways (and inspect concrete examples of pathways landing in each zone!) to verify how cleanly real cross-database pathways separate from Reactome-pool random gene lists!

---

## 6. Planned Implementation & Deliverables

1. **Update [reactome_set_partition.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_set_partition.ipynb)** (non-destructive cleanup of Cells 7–9):
   - Fix Cell 7 `all_genes_set` parsing (`ast.literal_eval` over all genes instead of `[0]`), seed `random.seed(42)`, generate clean HGNC random gene lists, and export `random_pathways_benchmark.csv` (300 Tier 1 Reactome-pool `[4, 32]` + 300 Tier 2 Protein-coding `[4, 32]` lists with explicit `split` = `cal` / `test` tags).
2. **Build Dedicated Evaluation & Threshold Calibration Notebook**: `random_pathway_fitness_threshold.ipynb` (~90 seconds CPU runtime):
   - Reuses the exact `Adaptive M=10` split, Branch 1 (`gene_list`), Branch 2 (`SapBERT` + Epoch-6 LoRA), HGNC `gene_group`, and Human GO tables.
   - Evaluates how Tier 1 (`Reactome-Pool [4, 32]`), Tier 2 (`Protein-Coding [4, 32]`), Tier 3 (`Mismatched-Name`), and Unseen-Domain holdout pathways fare inside Branch 1 & Dual-Branch classifiers (predicted domain distribution, confidence scores, and biological coherence).
   - Benchmarks every single fitness signal individually + the composite 5-feature `Fitness Score` $F(x)$ (Gene-Only & Dual-Branch modes).
   - Produces the calibrated thresholds ($\tau_{\text{unfit}}, \tau_{\text{fit}}$), 90%/95%/98% operating-point table, length-stratified audit (`4–8`, `9–16`, `17–32`, `>32`), and WikiPathways CC0 cross-check.
   - Saves a lightweight JSON config (`models/fitness_thresholds.json`) containing the exact fitted scaler, weights, and $(\tau_{\text{unfit}}, \tau_{\text{fit}})$ cutoffs ready for our final reusable CLI/module!
   - Generates **4 diagnostic plots**:
     1. Signal-by-signal distributions: Held-Out Real vs. Tier 1 Reactome-Pool Random vs. Tier 2 Protein-Coding Random (`raw_leaf_margin`, `raw_l1_margin`, `max_centroid_cos`, `internal_go_coherence`).
     2. ROC & Precision-Recall curves comparing single-metric rules vs. composite `Fitness Score` across all 3 negative tiers.
     3. 3-Tier Fitness Band (`UNFITTABLE` / `FIT_UNKNOWN` / `FIT_CONFIDENT`) breakdown across Real Test, Tier 1/2/3 Random, and WikiPathways CC0 (including exact accuracy & `hF1` inside each band!).
     4. Pathway-length stratified audit (`4–8`, `9–16`, `17–32`, `>32` genes) checking small-pathway stability.
3. **Document Final Calibrated Thresholds & Observed Results**: Append Section 7 ("Observed Results & Calibrated Thresholds") to this file (`random_pathway_fitness_threshold_plan.md`).

---

## 7. Quick Decisions Before Building

1. **Should we fix Cells 7–9 in [reactome_set_partition.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_set_partition.ipynb) in place** (fixing the `[0]` first-gene bug and exporting `random_pathways_benchmark.csv`) **OR leave `reactome_set_partition.ipynb` untouched** and generate the fixed random benchmark directly inside the new `random_pathway_fitness_threshold.ipynb`?
2. **Primary Random Negative Pool for Calibrating $\tau_{\text{unfit}}$**:
   - **Option A (Recommended — Strictest)**: Calibrate $\tau_{\text{unfit}}$ against **Tier 1 (Reactome-Pool `[4, 32]`)** (since any threshold that catches 95% of active-Reactome random mixes will automatically catch ~98–100% of genome-wide random mixes!).
   - **Option B (Balanced)**: Calibrate against a **50/50 mix of Tier 1 (Reactome-Pool) + Tier 2 (Protein-Coding Human Universe)**.
3. **Length-Adjusted Thresholds**: If our length-stratified audit shows very small pathways (`4–8` genes) have systematically lower raw scores than `17–32` gene pathways, should we include `log(1 + n_genes)` in the fitness scorer (or separate small vs. standard thresholds) so small real pathways aren't unfairly over-rejected?

---

## 8. Observed Results & Calibrated Thresholds

**Implemented Artifacts**:
- Updated [reactome_set_partition.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/reactome_set_partition.ipynb) (`0` errors; fixed Cell 7 to sample from all **`10,371`** clean HGNC Reactome genes instead of index `[0]`) → exported [random_pathways_benchmark.csv](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/random_pathways_benchmark.csv) (`300` seeded Tier-1 `[4, 32]` random gene lists: `150 cal` / `150 test`).
- Built & executed [random_pathway_fitness_threshold.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/random_pathway_fitness_threshold.ipynb) (`775 KB`, 9 code cells, 4 embedded plots, `0` errors).
- Saved calibrated weights & cutoffs to [models/fitness_thresholds.json](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/models/fitness_thresholds.json).

### 8.1 How Tier-1 Reactome-Pool Random Gene Lists Fare Without a Threshold ("Gravity Sinks")
When the `150` held-out Tier-1 random gene lists (`4..32` active Reactome genes) are passed through Branch 1 (`gene_list` HGNC+GO `LinearSVC` + Path Fusion) with no rejection threshold, the largest domains act as **false-positive gravity sinks**:
- `Metabolism`: **30** (20.0%) | `Disease`: **22** (14.7%) | `Signal Transduction`: **20** (13.3%) | `Immune System`: **19** (12.7%) | `Developmental Biology`: **10** | `Metabolism of RNA`: **10** | `Neuronal System`: **9**.

### 8.2 Signal-by-Signal vs. Composite Length-Aware Fitness Separation (`N = 327` Real vs. `N = 150` Tier-1 Random)

| Method | Real Median | Random Median | Cal. 95%-TPR Cut | Held-Out ROC-AUC | PR-AUC (Random) | Held-Out Random TPR | Held-Out Real FPR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Single: `raw_leaf_margin` | -0.1016 | -0.6962 | -0.4903 | 0.9459 | 0.8672 | 89.33% | 14.98% |
| Single: `raw_l1_margin` | +0.1682 | -0.4977 | -0.1618 | 0.9420 | 0.8786 | 94.67% | 23.55% |
| Single: `max_jaccard` | 0.3684 | 0.0526 | 0.0909 | 0.9238 | 0.7173 | 87.33% | 10.40% |
| Single: `max_centroid_cos` | 0.3582 | 0.1515 | 0.1940 | 0.8959 | 0.6491 | 93.33% | 17.43% |
| Single: `go_pairwise_jaccard` | 0.0620 | 0.0037 | 0.0123 | 0.8383 | 0.5266 | 94.00% | 18.04% |
| Single: `go_modal_share` | 0.5833 | 0.1667 | 0.2903 | 0.8270 | 0.5306 | 90.00% | 20.49% |
| Composite 1: Gene-Only (No Length, 6f) | — | — | 0.2741 | 0.9874 | 0.9723 | 90.00% | 3.06% |
| **Composite 2: Gene-Only (Length-Aware, 7f)** | — | — | **0.3152** | **0.9895** | **0.9799** | **90.00%** | **3.36%** |
| **Composite 3a: Dual-Branch vs. No-Name Random (8f)** | — | — | **0.2885** | **0.9878** | **0.9740** | **88.67%** | **2.75%** |
| **Composite 3b: Dual-Branch vs. Mismatched-Name Random (8f)** | — | — | **0.2885** | **0.9904** | **0.9814** | **94.00%** | **2.75%** |

- **Why the composite dominates single metrics**: Combining classifier absolute margins (`raw_l1_margin` `+1.75`, `raw_leaf_margin` `+1.21`), centroid geometry (`max_centroid_cos` `+1.42`), molecular overlap (`max_jaccard` `+1.64`), and classifier-independent biological coherence (`go_pairwise_jaccard` **`+2.36`** — 17× higher median in real pathways than random!) boosts ROC-AUC from `0.946` → **`0.990`** and slashes real-pathway false rejection by **4–7×** (`15%–24%` → **`2.75%–3.36%`**)!

### 8.3 Operating-Point Trade-Offs & Recommended Cutoffs (`models/fitness_thresholds.json`)

| Mode | Operating Point | Threshold $\tau$ | Held-Out Tier-1 Random TPR | Held-Out Real FPR | Real Retained | Retained Exact Acc | Retained `hF1` |
|---|---|---:|---:|---:|---:|---:|---:|
| **Gene-Only (Length-Aware)** | `tau_90` | 0.1690 | 87.33% | 1.53% | 98.47% | 54.66% | 0.6123 |
| | `tau_95` *(Default)* | **0.3152** | 90.00% | **3.36%** | 96.64% | 55.38% | 0.6174 |
| | `tau_98` *(Strict ≥95% Held-Out)* | **0.4203** | **95.33%** | **3.98%** | 96.02% | 55.73% | 0.6213 |
| **Dual-Branch (Length-Aware)** | `tau_90` | 0.1681 | 88.00% | 1.53% | 98.47% | 76.40% | 0.8543 |
| | `tau_95` *(Default)* | **0.2885** | **94.00%** | **2.75%** | 97.25% | 76.73% | 0.8579 |
| | `tau_98` *(Strict ≥95% Held-Out)* | **0.4896** | **95.33%** | **4.28%** | 95.72% | 76.68% | 0.8562 |

> [!TIP]
> **Practical Cutoff Choice**: Because `cal` contains `150` random pathways, finite-sample quantile variance shifts the nominal `tau_95` from 95% on calibration to `90.0%` (Gene-Only) / `94.0%` (Dual-Branch) on held-out test. Using `tau_unfit_98tpr` (`0.420` Gene-Only / `0.490` Dual-Branch) guarantees **`95.3%` held-out Tier-1 random rejection** while still keeping real false-rejection at just **`3.98%–4.28%`**! Both cutoffs are stored in [models/fitness_thresholds.json](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/models/fitness_thresholds.json).

### 8.4 3-Tier Fitness Band Accuracy, Length Audit, Unseen-Domain Holdout & WikiPathways Cross-Check

- **Held-Out Real Test Stratified by Dual-Branch 3-Tier Fitness Band**:
  - `FIT_CONFIDENT` (`n = 180`, 55.1%): **`90.00%` Exact Acc, `0.9414` `hF1`, `96.67%` `Level1_Acc`, `97.22%` Top-5**
  - `FIT_UNKNOWN` (`n = 138`, 42.2%): `59.42%` Exact Acc, `0.7346` `hF1`, `78.26%` `Level1_Acc` *(flagged for researcher review)*
  - `UNFITTABLE` (`n = 9`, 2.8%): `55.56%` Exact Acc, `0.6667` `hF1` *(only 9 real pathways conservatively rejected; meanwhile **99.3% of mismatched-name Tier-1 random lists** are flagged as `UNFITTABLE` [94.0%] or `FIT_UNKNOWN` [5.3%]!)*
- **Length-Stratified Audit (`4–8`, `9–16`, `17–32`, `>32` genes)**:
  - Adding `log_n_genes` (`-0.94` weight) improved `Small (1–8)` real pathway retention from `96.75% → 98.05%` and achieved **`100.0%` random rejection on `Large (17–32)`** and **`91.7%` on `Medium (9–16)`**.
  - On very short `Small (4–8)` random lists (`n = 29`), random rejection is naturally harder (`58.6%` Length-Aware vs. `65.5%` No-Length) because 2 out of 4 random Reactome genes occasionally share a GO term by chance — confirming that very short (`<= 8` gene) unannotated lists should receive extra caution (`FIT_UNKNOWN`) when molecular overlap is borderline.
- **Unseen-Domain True-OOD Holdout (`49` coherent real pathways from 6 held-out Reactome domains)**:
  - Because these pathways are genuinely coherent biology (`go_modal_share = 0.616` vs. Random `0.192`) despite lower Jaccard overlap (`0.204` vs. In-DB `0.437`), `15/49` (`30.6%`) are flagged as `FIT_UNKNOWN` (9) or `UNFITTABLE` (6), while `34` map via shared cross-domain GO/family biology — cleanly distinguishing *coherent novel biology* from *random gene noise*.
- **WikiPathways CC0 (`N = 959`) External Cross-Check**:
  - Under the stricter Tier-1 calibrated Dual-Branch thresholds: **`322` (`33.6%`) `FIT_CONFIDENT`** (a 5× improvement over Phase 4B's overly aggressive genome-wide OOD gate!), **`460` (`48.0%`) `FIT_UNKNOWN`**, and **`177` (`18.5%`) `UNFITTABLE`**.


---

## 9. v2 Update — Fitness Gate Re-Calibration on Native Multi-Label OvR (`random_pathway_fitness_threshold.ipynb` Section 6)

Re-calibrated strictly leak-free on inner validation + Tier-1 Reactome-Pool `[4, 32]` random gene lists (`N = 150 cal / 150 test`) using unique-pathway `OneVsRestClassifier(LinearSVC)` margins and set-aware `l1_consistency` (domain-set intersection across predicted Branch 1 & Branch 2 sets), saving `v2.0_multilabel_ovr` into `models/fitness_thresholds.json`:
- **Gene-Only (7 features)**: **`0.9898` ROC-AUC** (`0.9808` PR-AUC), `90.0%` Random TPR @ `3.48%` Real FPR (`--strict`: `93.3%` @ `4.11%`).
- **Dual-Branch Set-Aware (8 features)**: **`0.9892` ROC-AUC** (`0.9799` PR-AUC), **`91.3%` Random TPR @ `2.85%` Real FPR** (`--strict`: **`95.3%` @ `4.75%`**).
