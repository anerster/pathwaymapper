# PathwayMapper (Version 2)

**Transparent, reproducible, non-black-box-LLM mapping of biological pathways onto the human Reactome hierarchy.**

PathwayMapper maps curated pathways from external databases (e.g., WikiPathways) or novel unannotated gene lists (e.g., RNA-seq modules / DEG clusters) onto Reactome's **Adaptive `M=10` Hierarchy** (123 balanced compartments across depths `L1–L4`) with **native multi-label output** (supporting pathways that span multiple biological branches) using two strictly independent, inspectable branches:

1. **Branch 1 — Pathway Composition (`gene_list` only)**: 3-tier Approved HGNC gene normalization + **same-space STRING v12.0 Physical PPI random-walk diffusion (`score >= 850`, `α = 0.35`)** + HGNC `gene_group` gene-family enrichment + Human Gene Ontology (GO) annotations → unique-pathway multi-label `OneVsRestClassifier(LinearSVC)` + **Hierarchical Path Margin Fusion** + **Prototype Centroid Cosine Blend (`w = 0.20`)**.
2. **Branch 2 — Pathway Semantics (`pathway_name` only, optional)**: Hybrid within-branch ensemble combining **`0.70 SapBERT`** (`cambridgeltl/SapBERT-from-PubMedBERT-fulltext`) adapted with a lightweight **PK-Batched Contrastive LoRA** adapter (layers 8–11, `r=8`, 98K trainable params = 0.09%) + **`0.30 Word(1–2)/Char-WB(3–5) TF-IDF`** (`0.85/0.15` at `L1`) → unique-pathway multi-label `OneVsRestClassifier(LinearSVC)` + **Hierarchical Path Margin Fusion**. Automatically bypassed (`w_gene = 1.0`) when `pathway_name` is empty or generic.

Both branches are combined via **transparent dynamic late fusion** with **monotonic 5-fold inner-OOF 2D Platt sigmoid calibration** (`[z_path, raw_leaf_margin]`, `a1 >= 0, a2 >= 0`) and **High-Confidence Distinct-Branch Split Rescue**, alongside an **exact Gene-Set Jaccard Redundancy Filter**, a **length-aware 3-tier Biological Fitness Gate** (`FIT_CONFIDENT` / `FIT_UNKNOWN` / `UNFITTABLE`, **`0.9933` ROC-AUC**), and **automatic Sub-Module Decomposition** (deterministic STRING physical PPI `>= 700` Louvain clustering) for `UNFITTABLE` broad multi-system gene lists — leaving every piece of evidence transparent so the researcher retains the final decision.

---

## Architecture Overview

```mermaid
flowchart TD
    IN["Input 2-Column CSV: (pathway_name [optional], gene_list)"] --> NORM["3-Tier HGNC Gene Normalization\n+ HGNC gene_group + Human GO Enrichment"]
    IN --> NAME_CHK{"Informative pathway_name?"}

    NORM --> JACC["Redundancy Filter\n(Exact Gene-Set Jaccard & Overlap Coef vs. Reactome)"]
    NORM --> B1["Branch 1 (gene_list)\nSame-Space STRING PPI>=850 + Bio LinearSVC + Prototype Centroid"]

    NAME_CHK -- Yes --> B2["Branch 2 (pathway_name)\n0.70 SapBERT PK-LoRA + 0.30 Word/Char-WB TF-IDF + Path Fusion"]
    NAME_CHK -- "Empty / Generic" --> BYPASS["Branch 2 Inactive (w_gene = 1.0, w_name = 0.0)"]

    B1 --> FUSE["Confidence-Gated Dynamic Late Fusion\n+ Monotonic 2D Platt Calibration & Distinct-Branch Split Rescue"]
    B2 --> FUSE
    BYPASS --> FUSE

    NORM --> COH["Internal GO-BP Biological Coherence\n(Modal Share + Pairwise GO Jaccard)"]
    FUSE --> GATE["3-Tier Length-Aware Fitness Gate (0.9933 ROC-AUC)\nFIT_CONFIDENT | FIT_UNKNOWN | UNFITTABLE"]
    COH --> GATE
    JACC --> GATE

    GATE -- "UNFITTABLE (>=12g)" --> DECOMP["Sub-Module Decomposition\n(STRING Physical PPI>=700 Louvain -> Branch 1)"]
    GATE --> OUT["Structured Report: Markdown (.md), Landscape PDF (.pdf), Summary CSV (.csv)\nExecutive Summary + Decomposed Sub-Modules + Per-Pathway Top-10 Profiles"]
    DECOMP --> OUT
```

---

## Key Methodological Innovations

- **Adaptive Hierarchy Depth (`M = 10`)**: Cutting Reactome at a fixed deep level (`agg_level_4`) yields 569 sparse classes (median 3 pathways/class). `Adaptive M=10` walks upward from `level_4` to `level_1` and stops at the deepest compartment containing at least `10` unique human pathways, producing **123 balanced compartments** across depths `L1–L4` with **0 singletons** and **100% seen test classes**.
- **Hierarchical Path Margin Fusion**: Fits separate `LinearSVC` classifiers at `agg_level_1`, `agg_level_2`, `agg_level_3`, and `Adaptive M=10` leaves, standardizes margins row-wise across depths, and computes a depth-normalized weighted average along each candidate's Reactome ancestor path.
- **PK-Batched Contrastive Bi-Encoder LoRA**: Fine-tunes only the top 4 transformer layers (`8–11`, `query`/`value`) of `SapBERT` using class-balanced PK-batching (`0.45 * MultiPosInfoNCE(pathway ↔ hierarchy_text) + 0.55 * SupCon(siblings)`), boosting Zero-Shot alignment by **`+27.8%`** (`agg_level_1`) and non-Disease exact accuracy by **`+2.97%`** while shrinking the train–val generalization gap (`+13.1% → +8.4%`).
- **Version 2 Upgrades (`v2.2`)**: See [version2_upgrade_plan.md](version2_upgrade_plan.md) and [version2_experiments.ipynb](version2_experiments.ipynb) for the full leak-free ablation study (including both promoted winners and candidly abandoned candidates such as GO IC weighting, GO DAG propagation, Complex Portal, MONDO expansion, 8-feature meta-gate, and depth-stratified Platt):
  - **Same-Space STRING v12.0 Physical PPI Diffusion (`>= 850`, `α = 0.35`) + Prototype Centroid Blend (`w = 0.20`)**: Expands sparse gene sets into immediate physical signaling partners inside the exact HGNC TF-IDF vocabulary, lifting Branch 1 (`56.01% → 56.33%` M=10; `65.19% → 65.82%` L1; `50.32% → 50.63%` under 40% gene dropout).
  - **Branch 2 Hybrid Semantic + Lexical Ensemble (`0.70 SapBERT PK-LoRA + 0.30 Word/Char-WB TF-IDF`)**: Strictly within Branch 2; captures exact biomedical prefixes/substrings alongside UMLS semantics, lifting Branch 2 from `75.95% → 78.16%` (`+2.21%`) and Keyword-Masked from `66.77% → 69.30%` (`+2.53%`).
  - **Monotonic 5-Fold Inner-OOF 2D Platt (`a1 >= 0, a2 >= 0`)**: Prevents negative `raw_leaf` collinearity on random noise lists, boosting Dual-Branch Top-1 to **`82.28%` (`+2.22%`)** and Strict Multi-Label F1 to **`80.5%` (`+3.4%`, `-16 FP, -8 FN`)**.
  - **Sub-Module Decomposition for `UNFITTABLE` Broad Gene Lists**: Deterministic Louvain clustering over STRING physical PPI (`>= 700`, `min_size = 4`, `seed = 42`) recovers coherent sub-modules from broad external pathways (e.g., *Vitamin B12 metabolism* 54g → 4 modules; *CRH signaling* 93g → 6 modules incl. exact `CRH/CRHBP/CRHR1/CRHR2` GPCR core `P_gene = 54.5%`) with **`0 / 73 (0.0%)`** false sub-modules on Tier-1 Random lists (`>= 20` genes).
- **Length-Aware Biological Fitness Gate**: Combines absolute Branch 1 margins (`raw_leaf_margin`, `raw_l1_margin`), centroid cosine (`max_centroid_cos`), `max_jaccard`, classifier-independent **Internal GO-BP Coherence** (`go_modal_share`, `go_pairwise_jaccard`), `log(1 + n_genes)`, and set-aware cross-branch domain consistency (`l1_consistency ∈ {-1, 0, +1}`). Calibrated strictly on **Tier-1 Reactome-Pool `[4, 32]`** random gene lists (`0.9933` Dual / `0.9918` Gene-Only ROC-AUC).

---

## Verified Benchmark Results

All branch and fusion results below are evaluated on the **exact same leak-free Stratified Pathway Split** (`2,018` unique human Reactome pathways → `1,702` train / `316` held-out test unique pathways; `0` `pathway_id` overlap, `100%` seen `Adaptive M=10` compartments).

### 1. Branch 1 (`gene_list`) Apples-to-Apples Baselines (`Adaptive M=10`, 123 Classes, `N = 316`)

| Branch 1 Method (`gene_list` only) | Top-1 Any-Hit | Top-5 Any-Hit | Tree `hF1` |
|---|---:|---:|---:|
| **Hypergeometric ORA (Fisher's Exact)** *(classical baseline)* | 38.61% | 62.34% | 0.4709 |
| **TF-IDF Gene kNN** *(lexical only)* | 43.35% | 62.03% | 0.5080 |
| **Compact Bio-MLP** *(SVD-256, 43K params)* | 49.85% | 72.78% | 0.5879 |
| **Raw HGNC LinearSVC OvR** *(no GO / families)* | 51.27% | 70.57% | 0.5838 |
| **Bio-Enriched LinearSVC OvR + Path Fusion (v1)** | 56.01% (+17.4% vs. ORA) | 81.65% | 0.6230 |
| **Version 2: + Same-Space STRING PPI>=850 + Prototype Centroid** | **56.33%** (+17.7% vs. ORA) | **81.33%** | **0.6252** |

### 2. Branch 1 vs. Branch 2 vs. Dual-Branch Late Fusion (Version 2 `v2.2`, `N = 316`)

| Target / Operating Regime | Branch 1 (`gene_list` v2) | Branch 2 (`pathway_name` Hybrid v2) | Dual-Branch Late Fusion (v2) | Gain over v1 Fusion |
|---|---:|---:|---:|---:|
| **`agg_level_1` (29 domains)** | 65.82% | 87.66% | **89.56% Acc (99.4% Top-5)** | **+0.32% Top-5** |
| **`Adaptive M=10` (123) — Full Curated** | 56.33% | 78.16% | **82.28% Acc / 0.865 `hF1`** | **+2.22%** (`80.06% → 82.28%`) |
| **`Adaptive M=10` — Keyword-Masked Names** | 56.33% | 69.30% | **76.58% Acc / 0.817 `hF1`** | **+3.48%** (`73.10% → 76.58%`) |
| **`Adaptive M=10` — Missing / Empty Name** | 56.33% | *(inactive)* | **56.33% Acc** *(auto fallback)* | **+0.32%** |
| **`Adaptive M=10` — 40% Gene Dropout** | 50.63% | 78.16% | **81.96% Acc** | **+1.58%** (`80.38% → 81.96%`) |
| **No-Disease `Adaptive M=10` (28 domains)** | 57.96% | 77.43% | **80.97% Acc** | **+3.09%** (`77.88% → 80.97%`) |

- **Branch Consensus Accuracy**: When Branch 1 and Branch 2 independently predict the same `Adaptive M=10` compartment (`n = 168`), exact accuracy reaches **`94.64%`**.
- **Low-Overlap Generalization Audit**: On the `n = 84` (`26.6%`) held-out test pathways whose maximum gene-set Jaccard overlap against any training pathway is `< 0.20`, Version 2 Dual-Branch Fusion reaches **`78.57%` Top-1 Any-Hit** (`+1.19%` over v1's `77.38%`).

### 3. Native Multi-Label OvR & Split Rescue Modes (Version 2 `v2.2`, `N = 316` Unique / `327` Pairs)

| Mode (Monotonic 2D Platt `[z_path, raw_leaf]`, `a1, a2 >= 0`) | Top-1 | Prec | Rec | Micro-F1 | Tree `hF1` | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Branch 1 (`gene_list` v2, `tau=0.35`)** | 56.3% | 56.4% | 55.4% | 55.9% | 0.625 | 181 | 140 | 146 |
| **Branch 2 (`name` Hybrid v2, `tau=0.40`)** | 78.2% | 77.0% | 76.8% | 76.9% | 0.851 | 251 | 75 | 76 |
| **Combined Top-1 (`--single-label`)** | **82.3%** | **82.3%** | 79.5% | **80.9%** | **0.865** | 260 | **56** | 67 |
| **Combined Multi-Label (Strict `tau=0.40`)** | **82.3%** | 80.2% | 80.7% | 80.5% | 0.864 | 264 | 65 | 63 |
| **Combined + Split Rescue (Default CLI)** | **82.3%** | 73.4% | **81.0%** | 77.0% | 0.828 | **265** | 96 | **62** |

### 4. Tier-1 Reactome-Pool Random Gene-List Fitness Gate (Version 2 `v2.2`, `N = 316` Real vs. `N = 150` Random)

- Calibrated in `models/fitness_thresholds.json` (`2.2_ppi_hybrid_ovr`): **`0.9918` ROC-AUC** (Gene-Only, `93.3%` random rejected, `1.3%` `FIT_CONFIDENT`) and **`0.9933` ROC-AUC** (Dual-Branch, **`95.3%`** mismatched random rejected as `UNFITTABLE` and **`0.0%`** misclassified as `FIT_CONFIDENT`, at `3.48%` real FPR).
- Inside the Dual-Branch **`FIT_CONFIDENT`** tier (`n = 188`, `59.5%` of held-out test pathways), mapping reaches **`89.4%` Top-1 Any-Hit, `0.929` `hF1`, `96.3%` `Level1_Acc`, and `97.3%` Top-5**.
- **Sub-Module Decomposition Safety (`UNFITTABLE` broad sets)**: **`0 / 73 (0.0%)`** Tier-1 random gene lists (`>= 20` genes) produced any spurious sub-module, while real broad WikiPathways diagrams cleanly decomposed (*Vitamin B12* 54g → 4 modules; *CRH signaling* 93g → 6 modules incl. exact 4-gene `CRH/CRHBP/CRHR1/CRHR2` GPCR core `Fit = 0.959, P_gene = 54.5%`).

### 5. External Cross-Database Validation (WikiPathways CC0 1.0, `N = 959` Human Pathways)
- Flagged **16 `REDUNDANT_HIGH`** and **88 `OVERLAP_MODERATE`** cross-database duplicates with Reactome (e.g., `WP4506` *Tyrosine metabolism and related disorders* ↔ Reactome *Tyrosine catabolism*, `J = 1.00`; `WP477` *Cytoplasmic ribosomal proteins* ↔ Reactome *Peptide chain elongation*, `J = 0.835`).
- Distributed cleanly across fitness tiers: **`33.6%` (`322`) `FIT_CONFIDENT`**, **`48.0%` (`460`) `FIT_UNKNOWN`**, and **`18.5%` (`177`) `UNFITTABLE`**.
- Predicted multiplicity: **`90.3%`** (`866`) 1-label, **`9.5%`** (`91`) 2-label, **`0.2%`** (`2`) 3-label (`mean cardinality = 1.10`).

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
Official open-license reference annotation files (`>15 MB` total) are excluded from git; download them once into `raw pathway data/`:

```bash
mkdir -p "raw pathway data"
curl -L -o "raw pathway data/hgnc_complete_set.txt" \
  "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
curl -L -o "raw pathway data/goa_human.gaf.gz" \
  "https://current.geneontology.org/annotations/goa_human.gaf.gz"

# Version 2: STRING v12.0 Human Physical PPI (CC BY 4.0) — enables same-space PPI diffusion & sub-module decomposition
curl -L -o "raw pathway data/9606.protein.info.v12.0.txt.gz" \
  "https://stringdb-downloads.org/download/protein.info.v12.0/9606.protein.info.v12.0.txt.gz"
curl -L -o "raw pathway data/9606.protein.physical.links.v12.0.txt.gz" \
  "https://stringdb-downloads.org/download/protein.physical.links.v12.0/9606.protein.physical.links.v12.0.txt.gz"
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

# 5. Stricter 98%-cal-TPR unfittable threshold & custom Top-K (default: 5)
pathwaymapper my_pathways.csv --strict --top-k 10 --pdf

# 6. Native multi-label & decomposition controls
pathwaymapper my_pathways.csv --max-labels 2 --label-threshold 0.45 --pdf
pathwaymapper my_pathways.csv --no-branch-rescue --pdf     # strict fused probability only
pathwaymapper my_pathways.csv --no-decompose --pdf         # disable STRING PPI sub-module decomposition on UNFITTABLE sets
pathwaymapper my_pathways.csv --single-label --pdf         # force strict Top-1 output
```

### What Every Report Contains
1. **Executive Summary**: KPI counts (`FIT_CONFIDENT`, `FIT_UNKNOWN`, `MULTI-LABEL`, `UNFITTABLE`, decomposed sub-module counts, empty-name count, redundancy alerts), full summary table showing all assigned compartments with provenance tags (`[Gene+Name]`, `[Gene-Driven]`, `[Name-Driven]`), mapped Reactome Level-1 domain distribution, and a compact **Metric & Parameter Guide**.
2. **Per-Pathway Detailed Profiles**:
   - Decision & Fitness Score, **Assigned Adaptive `M=10` Compartments (`1..K`)** with per-branch monotonic 2D Platt probabilities, HGNC normalization stats, biological fit signals, exact Gene-Set Jaccard redundancy check, dynamic branch weights (`w_gene / w_name`), and top Branch 1 supporting genes / HGNC families / GO terms.
   - **Decomposed Coherent Sub-Modules (`UNFITTABLE` broad sets `>= 12` genes)**: Automatically extracts physical protein communities via STRING v12.0 (`>= 700`) Louvain clustering and maps each coherent sub-module via Branch 1 + the Gene-Only Fitness Gate.
   - **Top-5 Most Similar Reactome Pathways** and **Top-5 `Adaptive M=10` Compartments** (configurable via `--top-k`) separately for **Branch 1 (`gene_list`)**, **Branch 2 (`pathway_name`)**, and **Combined Dual-Branch**, with **per-column score heatmap shading** (`Fitness`, `Bio-Cos` / `Name Cos` / `Comb. Sim`, `Jaccard`, `Path z`, `P_fit`, `M=10 Fit`) and color-coded branch headers in the Landscape PDF.

See sample outputs generated from 10 random human WikiPathways (CC0 1.0):
- **Version 2 (`v2.2`) Native Multi-Label + Sub-Module Decomposition**: [Markdown](reports/wikipathways_10_sample_report_v2.md) | [Landscape PDF](reports/wikipathways_10_sample_report_v2.pdf) | [Summary CSV](reports/wikipathways_10_sample_summary_v2.csv)
- **v1 Single-Label Baseline**: [Markdown](reports/wikipathways_10_sample_report.md) | [Landscape PDF](reports/wikipathways_10_sample_report.pdf) | [Summary CSV](reports/wikipathways_10_sample_summary.csv)
- **Project Slide Deck (v4 — Version 2, EGM-Audited)**: [PowerPoint / Google Slides (.pptx)](slide_decks/PathwayMapper_Project_Deck_v4.pptx) | [Presentation PDF](slide_decks/PathwayMapper_Project_Deck_v4.pdf)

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
│   ├── multilabel_config.json                # Calibrated v2.2 monotonic 2D Platt sigmoid & split-rescue config
│   └── fitness_thresholds.json               # Calibrated v2.2 Tier-1 length-aware fitness cutoffs
├── tests/
│   └── test_multilabel.py                    # Automated Version 2 multi-label, sub-module decomposition & CLI tests
├── reports/                                  # Sample WikiPathways CC0 reports (v1 & Version 2 .md, .pdf, .csv)
├── slide_decks/                              # Project presentation decks (v1–v4 .pptx, .pdf, benchmark & plot scripts)
├── version2_upgrade_plan.md                  # Version 2 scientific plan, open data sources & observed ablation log
├── version2_experiments.ipynb                # Version 2 leak-free ablation lab (PPI, Hybrid B2, Monotonic Platt, Louvain)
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
├── random_pathway_fitness_threshold_plan.md  # Fitness threshold calibration methodology & observed results
└── multilabel_mapping_plan.md                # v2 Native Multi-Label OvR methodology & v1-vs-v2 benchmarks
```

---

## Data Sources & Licensing

- **Reactome**: [reactome.org](https://reactome.org/) — CC BY 4.0
- **HGNC**: [genenames.org](https://www.genenames.org/) — CC0 1.0 Public Domain
- **Gene Ontology (Human GAF)**: [geneontology.org](https://geneontology.org/) — CC BY 4.0
- **STRING v12.0 (Human Physical PPI)**: [string-db.org](https://string-db.org/) — CC BY 4.0
- **WikiPathways (External Cross-DB Validation)**: [wikipathways.org](https://www.wikipathways.org/) — CC0 1.0 Universal Public Domain *(KEGG was intentionally excluded due to bulk-download licensing restrictions)*
- **Base Biomedical Encoder**: `cambridgeltl/SapBERT-from-PubMedBERT-fulltext` (MIT License)
