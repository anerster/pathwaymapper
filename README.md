# PathwayMapper

**Transparent, reproducible, non-black-box-LLM mapping of biological pathways onto the human Reactome hierarchy.**

PathwayMapper maps curated pathways from external databases (e.g., WikiPathways) or novel unannotated gene lists (e.g., RNA-seq modules / DEG clusters) onto Reactome's **Adaptive `M=10` Hierarchy** (123 balanced compartments across depths `L1–L4`) using two strictly independent, inspectable branches:

1. **Branch 1 — Pathway Composition (`gene_list` only)**: 3-tier Approved HGNC gene normalization + HGNC `gene_group` gene-family enrichment + Human Gene Ontology (GO) annotations → multi-level `LinearSVC` + **Hierarchical Path Margin Fusion**.
2. **Branch 2 — Pathway Semantics (`pathway_name` only, optional)**: Biomedical **`SapBERT`** (`cambridgeltl/SapBERT-from-PubMedBERT-fulltext`) adapted with a lightweight **PK-Batched Contrastive LoRA** adapter (layers 8–11, `r=8`, 98K trainable params = 0.09%) → multi-level `LinearSVC` + **Hierarchical Path Margin Fusion** + Zero-Shot hierarchy-text alignment. Automatically bypassed (`w_gene = 1.0`) when `pathway_name` is empty or generic.

Both branches are combined via **transparent late fusion** alongside an **exact Gene-Set Jaccard Redundancy Filter** and a **length-aware 3-tier Biological Fitness Gate** (`FIT_CONFIDENT` / `FIT_UNKNOWN` / `UNFITTABLE`) calibrated on active-Reactome random gene lists — leaving every piece of evidence transparent so the researcher retains the final decision.

---

## Architecture Overview

```mermaid
flowchart TD
    IN["Input 2-Column CSV: (pathway_name [optional], gene_list)"] --> NORM["3-Tier HGNC Gene Normalization\n+ HGNC gene_group + Human GO Enrichment"]
    IN --> NAME_CHK{"Informative pathway_name?"}

    NORM --> JACC["Redundancy Filter\n(Exact Gene-Set Jaccard & Overlap Coef vs. Reactome)"]
    NORM --> B1["Branch 1 (gene_list)\nBio-Enriched LinearSVC + Hierarchical Path Fusion"]

    NAME_CHK -- Yes --> B2["Branch 2 (pathway_name)\nSapBERT + Epoch-6 PK-LoRA + Hierarchical Path Fusion"]
    NAME_CHK -- "Empty / Generic" --> BYPASS["Branch 2 Inactive (w_gene = 1.0, w_name = 0.0)"]

    B1 --> FUSE["Confidence-Gated Dynamic Late Fusion\n+ Calibrated Softmax Posteriors + Agreement Audit"]
    B2 --> FUSE
    BYPASS --> FUSE

    NORM --> COH["Internal GO-BP Biological Coherence\n(Modal Share + Pairwise GO Jaccard)"]
    FUSE --> GATE["3-Tier Length-Aware Fitness Gate\nFIT_CONFIDENT | FIT_UNKNOWN | UNFITTABLE"]
    COH --> GATE
    JACC --> GATE

    GATE --> OUT["Structured Report: Markdown (.md), Landscape PDF (.pdf), Summary CSV (.csv)\nExecutive Summary + Per-Pathway Top-10 Pathways & Adaptive M=10 Compartments"]
```

---

## Key Methodological Innovations

- **Adaptive Hierarchy Depth (`M = 10`)**: Cutting Reactome at a fixed deep level (`agg_level_4`) yields 569 sparse classes (median 3 pathways/class). `Adaptive M=10` walks upward from `level_4` to `level_1` and stops at the deepest compartment containing at least `10` unique human pathways, producing **123 balanced compartments** across depths `L1–L4` with **0 singletons** and **100% seen test classes**.
- **Hierarchical Path Margin Fusion**: Fits separate `LinearSVC` classifiers at `agg_level_1`, `agg_level_2`, `agg_level_3`, and `Adaptive M=10` leaves, standardizes margins row-wise across depths, and computes a depth-normalized weighted average along each candidate's Reactome ancestor path.
- **PK-Batched Contrastive Bi-Encoder LoRA**: Fine-tunes only the top 4 transformer layers (`8–11`, `query`/`value`) of `SapBERT` using class-balanced PK-batching (`0.45 * MultiPosInfoNCE(pathway ↔ hierarchy_text) + 0.55 * SupCon(siblings)`), boosting Zero-Shot alignment by **`+27.8%`** (`agg_level_1`) and non-Disease exact accuracy by **`+2.97%`** while shrinking the train–val generalization gap (`+13.1% → +8.4%`).
- **Length-Aware Biological Fitness Gate**: Combines absolute Branch 1 margins (`raw_leaf_margin`, `raw_l1_margin`), centroid cosine (`max_centroid_cos`), `max_jaccard`, classifier-independent **Internal GO-BP Coherence** (`go_modal_share`, `go_pairwise_jaccard`), `log(1 + n_genes)`, and name-neutral cross-branch domain consistency (`l1_consistency ∈ {-1, 0, +1}`). Calibrated strictly on **Tier-1 Reactome-Pool `[4, 32]`** random gene lists (100% active Reactome genes).

---

## Verified Benchmark Results

All branch and fusion results below are evaluated on the **exact same leak-free Stratified Pathway Split** (`1,762` train pairs / `327` held-out test pairs, `0` `pathway_id` overlap, `100%` seen `Adaptive M=10` compartments).

### 1. Branch 1 vs. Branch 2 vs. Dual-Branch Late Fusion

| Target / Operating Regime | Branch 1 (`gene_list` only) | Branch 2 (`pathway_name` LoRA) | Best Dual-Branch Fusion | Gain over Best Single Branch |
|---|---:|---:|---:|---:|
| **`agg_level_1` (29 domains, `N=320`)** | 65.00% Acc | 86.25% Acc | **87.81% Acc / 0.869 WF1 (99.1% Top-5)** | **+1.56% Acc / +0.014 WF1** |
| **`Adaptive M=10` (123) — Full Curated** | 54.13% / 0.610 `hF1` | 72.78% / 0.837 `hF1` | **76.45% Acc / 0.746 WF1 / 0.853 `hF1`** | **+3.67% Acc / +0.044 WF1** |
| **`Adaptive M=10` — Keyword-Masked Names** | 54.13% / 0.610 `hF1` | 63.61% / 0.747 `hF1` | **70.64% Acc / 0.798 `hF1` / 82.9% L1** | **+7.03% Acc / +0.051 `hF1`** |
| **`Adaptive M=10` — Missing / Empty Name** | 54.13% / 0.610 `hF1` | *(inactive)* | **54.13% Acc / 0.610 `hF1`** *(auto fallback)* | Exact Branch 1 preservation |
| **`Adaptive M=10` — 40% Gene Dropout** | 52.29% / 0.577 `hF1` | 72.78% / 0.837 `hF1` | **77.06% Acc / 0.748 WF1 / 0.855 `hF1`** | **+4.28% Acc** |
| **No-Disease `Adaptive M=10` (28 domains)** | 50.42% / 0.579 `hF1` | 71.19% / 0.805 `hF1` | **74.58% Acc / 0.728 WF1 / 0.825 `hF1`** | **+3.39% Acc / +0.020 `hF1`** |

- **Branch Consensus Accuracy**: When Branch 1 and Branch 2 independently predict the same `Adaptive M=10` compartment (`EXACT_AGREE`, `47.1%` of test pathways), exact accuracy reaches **`96.1%`** (`0.97` `hF1`, `99.0%` Top-5).

### 2. Tier-1 Reactome-Pool Random Gene-List Fitness Gate (`N = 327` Real vs. `N = 150` Tier-1 Random `[4, 32]`)

| Scorer | ROC-AUC | PR-AUC (Random) | `tau_95` Random TPR / Real FPR | `tau_98` (`--strict`) Random TPR / Real FPR |
|---|---:|---:|---:|---:|
| Best Single Metric (`raw_leaf_margin < -0.49`) | 0.9459 | 0.8672 | 89.3% / 15.0% | — |
| **Gene-Only Length-Aware Fitness (7 features)** | **0.9895** | **0.9799** | 90.0% / **3.36%** (`τ=0.315`) | **95.3%** / **3.98%** (`τ=0.420`) |
| **Dual-Branch Length-Aware Fitness (8 features)** | **0.9904** | **0.9814** | **94.0%** / **2.75%** (`τ=0.289`) | **95.3%** / **4.28%** (`τ=0.490`) |

- Inside the Dual-Branch **`FIT_CONFIDENT`** tier (`55.1%` of held-out test pathways), mapping reaches **`90.0%` Exact Accuracy, `0.941` `hF1`, `96.7%` `Level1_Acc`, and `97.2%` Top-5**, while **`99.3%`** of mismatched-name Tier-1 random gene lists are flagged as `UNFITTABLE` (`94.0%`) or `FIT_UNKNOWN` (`5.3%`).

### 3. External Cross-Database Validation (WikiPathways CC0 1.0, `N = 959` Human Pathways)
- Flagged **16 `REDUNDANT_HIGH`** and **88 `OVERLAP_MODERATE`** cross-database duplicates with Reactome (e.g., `WP4506` *Tyrosine metabolism and related disorders* ↔ Reactome *Tyrosine catabolism*, `J = 1.00`; `WP477` *Cytoplasmic ribosomal proteins* ↔ Reactome *Peptide chain elongation*, `J = 0.835`).
- Distributed cleanly across fitness tiers: **`33.6%` (`322`) `FIT_CONFIDENT`**, **`48.0%` (`460`) `FIT_UNKNOWN`**, and **`18.5%` (`177`) `UNFITTABLE`**.

---

## Installation & Setup

### 1. Create Environment & Install Package
Requires **Python 3.13+**. For CPU-only machines, install CPU PyTorch first so `pip`/`uv` does not download multi-GB CUDA wheels:

```bash
uv venv .venv --python 3.13
source .venv/bin/activate

# Install CPU-only PyTorch + HuggingFace Transformers & PEFT
uv pip install torch --index-url https://download.pytorch.org/whl/cpu
uv pip install transformers peft accelerate safetensors joblib

# Install pathwaymapper in editable mode (also installs reportlab, scikit-learn, pandas, etc.)
uv pip install -e .
```

### 2. Download External Reference Annotation Files
Two large official reference annotation files (`>15 MB` each) are excluded from git; download them once into `raw pathway data/`:

```bash
mkdir -p "raw pathway data"
curl -L -o "raw pathway data/hgnc_complete_set.txt" \
  "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
curl -L -o "raw pathway data/goa_human.gaf.gz" \
  "https://current.geneontology.org/annotations/goa_human.gaf.gz"
```

### 3. Build the Local Cached Mapper Bundle (Once)
Fits Branch 1 and Branch 2 (using the committed Epoch-6 LoRA weights in `models/pathway_name_lora_adapter/`) on all 2,018 clean human Reactome pathways and caches `models/pathwaymapper_bundle.joblib` (~1–2 min on CPU; subsequent CLI runs load in ~2 seconds):

```bash
pathwaymapper --build-bundle
```

---

## CLI Usage

### Input CSV Format
Provide a 2-column CSV with headers **`pathway_name`** and **`gene_list`**:

```csv
pathway_name,gene_list
My complement module,"CFB, C5, C3, CFP, C6, C7, C8A, C9"
,"['TP53', 'BRCA1', 'BRCA2', 'ATM', 'CHEK2', 'RAD51', 'BARD1', 'PALB2']"
Glutathione metabolism,"2687, 2678, 2876, 2936, 290, 2938"
```

- **`pathway_name`** may be empty (`""`) or generic (`Module_01`) — triggers clean 100% fallback to Branch 1 (`gene_list`).
- **`gene_list`** supports Python list literals, comma/semicolon/pipe/whitespace-separated strings, legacy HGNC aliases, and NCBI Entrez Gene IDs (normalized automatically to Approved HGNC symbols).

### Commands

```bash
# 1. Default Markdown report (reports/<stem>_report.md)
pathwaymapper my_pathways.csv

# 2. Both Markdown and formatted Landscape A4 PDF
pathwaymapper my_pathways.csv --pdf

# 3. PDF only (auto-detected from .pdf extension)
pathwaymapper my_pathways.csv --output reports/my_report.pdf

# 4. Markdown + custom PDF + companion machine-readable summary CSV
pathwaymapper my_pathways.csv \
  --output reports/my_report.md \
  --pdf reports/my_report.pdf \
  --summary-csv reports/my_summary.csv

# 5. Stricter 98%-cal-TPR unfittable threshold & custom Top-K
pathwaymapper my_pathways.csv --strict --top-k 5 --pdf
```

### What Every Report Contains
1. **Executive Summary**: KPI counts (`FIT_CONFIDENT`, `FIT_UNKNOWN`, `UNFITTABLE`, empty-name count, redundancy alerts), full summary table across all input pathways, and mapped Reactome Level-1 domain distribution.
2. **Per-Pathway Detailed Profiles**:
   - Decision & Fitness Score, HGNC normalization stats, biological fit signals, exact Gene-Set Jaccard redundancy check, dynamic branch weights (`w_gene / w_name`), and top Branch 1 supporting genes / HGNC families / GO terms.
   - **Top-10 Most Similar Reactome Pathways** and **Top-10 `Adaptive M=10` Compartments** separately for **Branch 1 (`gene_list`)**, **Branch 2 (`pathway_name`)**, and **Combined Dual-Branch**, each annotated with its `M=10` compartment path, depth (`L1–L4`), path margin `z`, and calibrated fit probability.

See sample outputs generated from 10 random human WikiPathways (CC0 1.0):
- Markdown: [reports/wikipathways_10_sample_report.md](reports/wikipathways_10_sample_report.md)
- Landscape PDF: [reports/wikipathways_10_sample_report.pdf](reports/wikipathways_10_sample_report.pdf)
- Summary CSV: [reports/wikipathways_10_sample_summary.csv](reports/wikipathways_10_sample_summary.csv)

---

## Repository Structure

```text
pathwaymapper/
├── src/pathwaymapper/                        # Packaged Python library & CLI
│   ├── __init__.py
│   ├── cli.py                                # `pathwaymapper` CLI entry point
│   ├── mapper.py                             # Dual-branch scorer, dynamic fusion, redundancy & fitness gate
│   ├── preprocessing.py                      # 3-tier HGNC normalizer, GO/family enricher, Adaptive M=10
│   └── report.py                             # Markdown, Landscape PDF (reportlab) & summary CSV generators
├── models/
│   ├── pathway_name_lora_adapter/            # Trained Epoch-6 SapBERT PK-LoRA weights (387 KB)
│   └── fitness_thresholds.json               # Calibrated Tier-1 length-aware fitness weights & cutoffs
├── reports/                                  # Sample WikiPathways CC0 reports (.md, .pdf, .csv)
├── reactome_data.csv                         # Clean HGNC human Reactome dataset (2,136 rows / 2,018 pathways)
├── train_set.csv / test_set.csv              # Baseline partition datasets
├── random_pathways_benchmark.csv             # 300 seeded Tier-1 Reactome-Pool [4, 32] random lists (150 cal / 150 test)
├── import_pathways_from_db.ipynb             # Raw Reactome ingestion + 3-tier HGNC normalization
├── reactome_set_partition.ipynb              # Train/test partitioning & Tier-1 random benchmark generation
├── tfidf_classifier.ipynb                    # Branch 1 baseline: TF-IDF Cosine
├── bm25_classifier.ipynb                     # Branch 1 baseline: Okapi BM25
├── mlp_classifier.ipynb                      # Branch 1 baseline: 4-Layer MLP + OverfittingTracker
├── linearsvc_classifier.ipynb                # Branch 1 baseline: LinearSVC sweep
├── accuracy_experiments.ipynb                # Branch 1 bio-enrichment (HGNC gene_group + Human GO + Compact Bio-MLP)
├── hierarchical_adaptive_classifier.ipynb    # Branch 1 final: Adaptive M=10 + Stratified Split + Path Margin Fusion
├── pathway_name_classifier.ipynb             # Branch 2: Frozen biomedical encoders + PK-Batched Contrastive LoRA
├── dual_branch_fusion.ipynb                  # Phase 4: Dual-Branch Late Fusion, Redundancy, OOD & WikiPathways CC0
├── random_pathway_fitness_threshold.ipynb    # Tier-1 Random evaluation & length-aware fitness threshold calibration
├── Description.md                            # Original project specification & scientific background
├── accuracy_improvement_plan.md              # Branch 1 methodology & observed results
├── pathway_name_encoder_plan.md              # Branch 2 methodology & observed results
├── dual_branch_fusion_plan.md                # Phase 4 methodology & observed results
└── random_pathway_fitness_threshold_plan.md  # Fitness threshold calibration methodology & observed results
```

---

## Data Sources & Licensing

- **Reactome**: [reactome.org](https://reactome.org/) — CC BY 4.0
- **HGNC**: [genenames.org](https://www.genenames.org/) — CC0 1.0 Public Domain
- **Gene Ontology (Human GAF)**: [geneontology.org](https://geneontology.org/) — CC BY 4.0
- **WikiPathways (External Cross-DB Validation)**: [wikipathways.org](https://www.wikipathways.org/) — CC0 1.0 Universal Public Domain *(KEGG was intentionally excluded due to bulk-download licensing restrictions)*
- **Base Biomedical Encoder**: `cambridgeltl/SapBERT-from-PubMedBERT-fulltext` (MIT License)
