---
tags:
  - AI_course
  - pathwaymapper
  - pathway_name
  - bert
  - lora
---

# PathwayMapper — Pathway-Name Classifier Plan (Biomedical BERT Encoder + LoRA)

## 1. Goal & Architectural Alignment

Per [Description.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L34-L38), `pathwaymapper` scores **gene composition** and **pathway name semantics** in **two strictly separate, transparent branches** before producing an optional combined score (falling back gracefully to the gene-list branch whenever an external/proprietary pathway lacks a meaningful name):

- **Branch 1 (Completed)**: Gene-list classifier (`HGNC genes + HGNC gene_group + Human GO` → `LinearSVC` + **Hierarchical Path Margin Fusion** on Adaptive Hierarchy Depth `M=10` & `agg_level_1`–`agg_level_4`).
- **Branch 2 (This Plan)**: Pathway-name semantic classifier using a **biomedically aware BERT-style encoder**, optionally adapted with **LoRA**, fed into the **exact same classification & Hierarchical Path Margin Fusion pipeline** on the **exact same stratified splits** so both branches align 1-to-1 per `pathway_id`.

---

## 2. Data & Hardware Profile (Key Constraints Shaping the Plan)

| Property | Observed Value | Design Implication |
|---|---|---|
| **Hardware** | 16-core Intel i7-1260P, 38 GB RAM, **no NVIDIA GPU** | Install CPU-only PyTorch (`--index-url https://download.pytorch.org/whl/cpu`, ~200 MB vs. 2.5 GB CUDA); keep encoder ≤ 110M params and LoRA targeted to top transformer layers. |
| **Sample count** | 2,018 unique `pathway_id`s (2,010 unique names, 0 nulls) | Small dataset → strong overfitting risk if fine-tuning full BERT; **frozen embeddings first**, then **low-rank LoRA (`r=8`)** with `OverfittingTracker`. |
| **Name length** | Median **5 words** (37 chars), P95 **10 words**, Max **19 words** | Use `max_length = 48` tokens (instead of 512) → **~114× faster** self-attention on CPU (~10s to embed all 2,018 names; ~1–3 min for LoRA!). |
| **Domain vocabulary** | Dense biomedical acronyms & nomenclature (`Defective FMO3 causes TMAU`, `NFE2L2 regulating TCA cycle genes`, `SUMOylation of DNA methylation proteins`) | General-English BERT tokenizers fragment gene/biomedical acronyms badly; **PubMed/UMLS-trained encoders** retain domain tokenization and semantics. |

---

## 3. Recommended Encoders (Suggestions & Trade-Offs)

> [!IMPORTANT]
> **Critical NLP pitfall to avoid**: Raw Masked-LM encoders (base `PubMedBERT`, `BioBERT`) were pre-trained to predict masked tokens, **not** sentence similarity. Their raw `[CLS]` or mean-pooled vectors are anisotropic and underperform as frozen embedders compared to **contrastively aligned biomedical encoders**.

### Recommended 3-Model Benchmark (Fast → Most Biologically Specialized)

1. **`cambridgeltl/SapBERT-from-PubMedBERT-fulltext` *(Top Recommendation — Biomedical Entity/Ontology Specialist)***
   - **What it is**: `PubMedBERT` (110M params) contrastively fine-tuned on **4M+ UMLS biomedical ontology synonyms** via Self-Alignment Pretraining.
   - **Why it fits `pathwaymapper` best**: Reactome pathway names (median 5 words) are closer to **biomedical ontology concepts** than long paragraphs. SapBERT natively knows that *"TMAU"*, *"Flavin-containing monooxygenase 3"*, *"apoptosis"*, and *"programmed cell death"* belong together — even when external databases (KEGG, WikiPathways, GO) phrase the same pathway differently!
   - **Pooling**: `[CLS]` token (native SapBERT convention) → 768-dim L2-normalized vector.

2. **`NeuML/pubmedbert-base-embeddings` *(or `pritamdeka/S-PubMedBert-MS-MARCO`) — Biomedical Sentence Retrieval Specialist***
   - **What it is**: `PubMedBERT` (110M params) fine-tuned with contrastive sentence-similarity / retrieval objectives over PubMed literature.
   - **Why test alongside SapBERT**: Better at multi-word relational phrases (*"Dengue virus modulates apoptosis"*, *"Biosynthesis of aspirin-triggered D-series resolvins"*) where verbs and causal phrasing matter.
   - **Pooling**: Mean pooling → 768-dim L2-normalized vector.

3. **`BAAI/bge-small-en-v1.5` *(33M params — Fast General-Domain Control)***
   - **Why include it**: Tiny, fast (~3s on CPU), strong general-English sentence embedder. Serves as a clean scientific control to **prove** how much domain-specific biomedical pre-training (SapBERT / PubMedBERT-embeddings) actually adds over a general embedder.

4. **Lexical Control Baseline: `TF-IDF (word 1–2 grams + char_wb 3–5 grams) + LinearSVC`**
   - Zero neural dependencies; provides the exact lexical ceiling (already ~73% at `agg_level_1`) so we can verify whether semantic embeddings genuinely add value — especially on **cross-word synonyms** and **external/paraphrased pathway names**.

---

## 4. Architecture & Classification Pipeline (Mirroring Branch 1)

```mermaid
flowchart LR
    A["pathway_name\n(e.g., 'Defective FMO3 causes TMAU')"] --> B["Biomedical Encoder\n(SapBERT / PubMedBERT-emb\nFrozen or LoRA-adapted)"]
    B --> C["L2-Normalized\n768-dim Embedding"]
    C --> D1["Flat LinearSVC\n(agg_level_1..4 & Adaptive M=10)"]
    C --> D2["Hierarchical Path\nMargin Fusion"]
    C --> D3["Cosine Retrieval +\nCompartment-Name Zero-Shot"]
    C --> D4["Compact 2-Layer MLP\n(768 -> 128 -> 64 -> Softmax)"]
    D2 --> E["Unified Evaluation Suite\n(Acc, WF1, MF1, Top-5, hF1, Level-1 Acc,\nOverfittingTracker, Confusion Matrices)"]
```

### Bonus Opportunity Unique to `pathway_name`: Compartment-Text Semantic Matching
Unlike gene lists, **Reactome's hierarchy compartments themselves have descriptive biological names** (e.g., `"Disease > Infectious disease > Viral Infection > HIV Infection"`).
- Using the same bi-encoder (SapBERT / PubMedBERT-embeddings), we can embed every target compartment's hierarchy path text and compute **zero-shot cosine similarity** between a query `pathway_name` and all candidate compartment descriptions.
- This can serve both as an **interpretable zero-shot baseline** (handling even 0-shot/unseen compartments!) and as an **auxiliary score** combined with the supervised `LinearSVC` margins.

---

## 5. LoRA Adaptation Strategy (How to Avoid Overfitting on ~1,700 Short Names)

With ~1,700 training pathways and 29–233 classes, standard full fine-tuning (110M params) will severely overfit in 2 epochs. **LoRA** is ideal *only if* we constrain capacity and choose the right training objective:

### Recommendation: Compare Two LoRA Objectives (Strictly After Frozen Baseline)

1. **Option A — Contrastive / Bi-Encoder LoRA *(Recommended for RAG & Cross-Database Generalization)***
   - **Objective**: **Multiple Negatives Ranking Loss (InfoNCE / Supervised Contrastive Loss)** using positive pairs:
     - *(Pair Type 1 — Pathway-to-Hierarchy)*: `(pathway_name, "Level 1 > Level 2 > Level 3 > Adaptive Compartment Name")`
     - *(Pair Type 2 — Sibling Pathways)*: `(pathway_name_i, pathway_name_j)` sharing the same `adaptive_label` (with other pathways in the mini-batch as negatives)
   - **Why this is stronger than a classification head**:
     - One single LoRA adapter shapes the embedding space for **all hierarchy depths simultaneously** (`agg_level_1`–`agg_level_4` and `Adaptive M=10`)!
     - Works cleanly for **rare and unseen classes** (via compartment-name similarity).
     - After LoRA finishes, the adapted 768-dim embeddings plug directly into **LinearSVC + Hierarchical Path Margin Fusion** and **Cosine RAG retrieval** — keeping the downstream classifier 100% consistent with Branch 1!

2. **Option B — Classification-Head LoRA (Supervised Cross-Entropy)**
   - Attach a Softmax classification head on top of the LoRA-adapted encoder (`agg_level_1` or `Adaptive M=10`) with label smoothing (`0.1`) and class-weighted or standard Cross-Entropy loss.
   - Simpler to implement, but adapts the encoder to a single fixed depth and overfits faster on 123+ classes.

### CPU-Friendly LoRA Hyperparameters (`peft`)
- **Base model**: Winner of Phase 2 frozen benchmark (likely `SapBERT` or `pubmedbert-base-embeddings`).
- **Target modules**: `["query", "value"]` (or `["query", "key", "value"]`) **only in the top 4 transformer layers (`layers 8–11`)** — keeping lower layers (`0–7`) frozen preserves general biomedical terminology while reducing CPU backward-pass time by ~65% and cutting trainable weights to **~50K–100K parameters (~0.08% of base model)**!
- **Rank & regularization**: `r = 8`, `lora_alpha = 16`, `lora_dropout = 0.15`, weight decay `0.01`, `lr = 2e-4` with cosine decay + 10% warmup, `max_length = 48`, `batch_size = 32`, `epochs = 8–12`.
- **Overfitting control**: Reuse our singleton-safe 85/15 inner validation split + `OverfittingTracker` (tracking Train vs. Val loss & accuracy / retrieval Recall@1 every epoch, saving best checkpoint).

---

## 6. Phased Implementation Plan

### Phase 1 — Environment Setup (CPU-Only Stack)
- Add CPU PyTorch + HuggingFace stack cleanly into `/home/aner/.venvs/pathwaymapper` and `pyproject.toml`:
  - `torch` (CPU wheel), `transformers`, `peft` (and optionally `accelerate` / `safetensors`; `sentence-transformers` is optional since mean/`[CLS]` pooling takes ~10 lines of plain PyTorch and avoids heavy transitive dependencies).
- Cache downloaded HuggingFace model weights locally (standard `~/.cache/huggingface`) and save extracted pathway embeddings to `scratch/` or a local `.npz` cache so downstream classifier sweeps run in <2 seconds.

### Phase 2 — Frozen Encoder Benchmark Notebook (`pathway_name_classifier.ipynb`)
Evaluate on the **exact same splits** as Branch 1 (`agg_level_1`, `agg_level_4`, and **Stratified Adaptive `M=10`** — both All 29 Domains and No-Disease 28):
1. **Lexical Baseline**: Word + character-ngram `TF-IDF + LinearSVC` + Hierarchical Path Margin Fusion
2. **Zero-Shot Compartment-Name Baseline**: Cosine similarity between `SapBERT(pathway_name)` and `SapBERT(compartment_hierarchy_text)`
3. **Frozen Biomedical Encoders**:
   - `cambridgeltl/SapBERT-from-PubMedBERT-fulltext`
   - `NeuML/pubmedbert-base-embeddings`
   - `BAAI/bge-small-en-v1.5` (general-English control)
4. **Downstream Classifiers on Top of Each Frozen Embedding**:
   - Cosine Centroid / 1-NN Retrieval
   - `LinearSVC` (`standard` & `balanced`)
   - **Hierarchical Path Margin Fusion** (exact same `score_path_fusion` module from Branch 1!)
   - **Compact 2-layer MLP + Softmax** (`768 → 128 → 64 → Softmax` with `OverfittingTracker`)
5. **Robustness / Anti-Leakage Check (Important!)**:
   - Reactome pathway names sometimes share literal words with their parent compartment name (e.g., *"Defective SLC6A14..."* under *"SLC transporter disorders"*).
   - Add a **Paraphrase / Masking Stress Test** (masking overlapping compartment keywords or testing on external KEGG/WikiPathways-style names if available) to see where **biomedical BERT genuinely outperforms lexical TF-IDF**!

### Phase 3 — Contrastive LoRA Fine-Tuning (`pathway_name_lora.ipynb` or Section in Same Notebook)
- Take the top frozen biomedical encoder from Phase 2.
- Fine-tune top-4-layer LoRA (`r=8`, `lora_dropout=0.15`) using **Contrastive Loss (Pathway ↔ Hierarchy Text + Sibling Pathways)** strictly on `train` pathways (monitored by `OverfittingTracker` on inner validation).
- Re-extract embeddings for train & test, re-run **Cosine Retrieval, `LinearSVC`, and Hierarchical Path Margin Fusion**, and measure the exact **Before-LoRA vs. After-LoRA** delta on:
  - Standard metrics (`Accuracy`, `Weighted F1`, `Macro F1`, `Top-3`, `Top-5`)
  - Ontology metrics (`hPrec`, `hRec`, `hF1`, `Level-1 Acc`)
  - Overfitting gap (`Train − Val` gap) & Zero-Shot Compartment-Name Alignment

### Phase 4 — Transparent Dual-Branch Combination (Preview / Next Milestone)
Once Branch 1 (Gene-List Bio-Enriched `LinearSVC` + Path Fusion) and Branch 2 (Biomedical BERT + LoRA `pathway_name` + Path Fusion) are both evaluated independently on the **exact same `stratified_pathway_split`**:
- Combine their z-scored hierarchical path margins transparently:
  $$S_{\text{combined}}(\mathbf{x}, c) = \alpha \, S_{\text{gene}}(\mathbf{x}_{\text{genes}}, c) + (1 - \alpha) \, S_{\text{name}}(\mathbf{x}_{\text{name}}, c)$$
  (where $\alpha = 1.0$ automatically when a pathway has no meaningful name, and $\alpha$ can be tuned on validation or learned by a tiny 2-input combiner MLP — directly fulfilling [Description.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L36-L37) & [L63](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/Description.md#L63)!).

---

## 7. Key Decisions Needed Before Implementation

1. **Scope to build first**:
   - Start with **Phase 1 + Phase 2** (install CPU PyTorch/`transformers`, benchmark lexical TF-IDF + `SapBERT` + `pubmedbert-base-embeddings` + `bge-small` with Frozen `LinearSVC` + Hierarchical Path Margin Fusion), then add **Phase 3 (LoRA)** in a second step once we see how strong the frozen biomedical embeddings already are? Or build **Phase 1 + 2 + 3 (including Contrastive LoRA)** together?
2. **LoRA objective preference**:
   - **Contrastive / Bi-Encoder LoRA** (aligns pathway names to hierarchy text & sibling pathways; works across all depths + RAG cosine retrieval — *recommended*) vs. **Classification-Head LoRA** (Cross-Entropy on a single target level like `Adaptive M=10`).
3. **Target split**:
   - Evaluate on the exact **Stratified Adaptive `M=10` split** (123 compartments, 100% seen) + **`agg_level_1`** + **raw `agg_level_4`** so Branch 2 aligns directly with Branch 1 for Phase 4 fusion.

---

## 8. Observed Results — Phases 1, 2 & 3 (`pathway_name_classifier.ipynb`)

**Implementation**: [pathway_name_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/pathway_name_classifier.ipynb) (executed cleanly end-to-end: 10 code cells, 3 embedded plots, 0 errors).
**Saved LoRA Adapter**: [models/pathway_name_lora_adapter/](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/models/pathway_name_lora_adapter/adapter_config.json) (`387 KB` `adapter_model.safetensors`, Epoch 6).
**Environment**: CPU-only `torch==2.15.0+cpu`, `transformers==5.26.0`, `peft==0.22.0`, `accelerate==1.16.0`, `safetensors==0.8.0` in `/home/aner/.venvs/pathwaymapper` (12 CPU threads, `MAX_LENGTH=48`, length-sorted dynamic padding).
**Split Alignment**: Exact same **Adaptive Hierarchy Depth (`M=10`, 123 compartments)** and **Stratified Pathway Split** (`1,762` train pairs / `327` test pairs, `0` `pathway_id` overlap, `100.0%` seen test compartments) as Branch 1 ([hierarchical_adaptive_classifier.ipynb](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/hierarchical_adaptive_classifier.ipynb)).

### 8.1 Phase 2 & Phase 3 Benchmark — `agg_level_1` (29 Reactome Domains, `N = 320`)

| Encoder | Method | Accuracy | TP | FP/FN | Weighted Prec | Weighted F1 | Macro F1 | Top-3 Acc | Top-5 Acc |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lexical TF-IDF (`word+char`) | Cosine Centroid | 65.31% | 209 | 111 | 0.7250 | 0.6674 | 0.5846 | 81.88% | 89.06% |
| Lexical TF-IDF (`word+char`) | Flat `LinearSVC` | 81.25% | 260 | 60 | 0.8023 | 0.8026 | 0.6948 | 90.62% | 93.44% |
| `BGE-small` (General, 384d) | Zero-Shot (Label Text) | 22.50% | 72 | 248 | 0.5178 | 0.1936 | 0.2248 | 41.25% | 48.44% |
| `BGE-small` (General, 384d) | Cosine Centroid | 67.50% | 216 | 104 | 0.7199 | 0.6797 | 0.5912 | 85.31% | 91.25% |
| `BGE-small` (General, 384d) | Flat `LinearSVC` | 77.50% | 248 | 72 | 0.7499 | 0.7570 | 0.5613 | 92.19% | 95.00% |
| `PubMedBERT-Emb` (PubMed, 768d) | Zero-Shot (Label Text) | 32.50% | 104 | 216 | 0.5415 | 0.3159 | 0.2627 | 52.81% | 63.75% |
| `PubMedBERT-Emb` (PubMed, 768d) | Flat `LinearSVC` | 81.56% | 261 | 59 | 0.8076 | 0.8053 | 0.6607 | 93.44% | 97.50% |
| `SapBERT` (UMLS Bio, Frozen) | Zero-Shot (Label Text) | 24.38% | 78 | 242 | 0.4507 | 0.2453 | 0.2435 | 40.62% | 49.69% |
| `SapBERT` (UMLS Bio, Frozen) | Cosine Centroid | 70.00% | 224 | 96 | 0.7610 | 0.7138 | 0.6206 | 86.88% | 92.81% |
| `SapBERT` (UMLS Bio, Frozen) | Flat `LinearSVC` | 85.31% | 273 | 47 | 0.8476 | 0.8448 | **0.7332** | 94.69% | 96.25% |
| **`SapBERT + PK-LoRA` (Ep 6)** | **Zero-Shot (Label Text)** | **52.19%** | **167** | **153** | **0.7122** | **0.5638** | **0.4338** | **70.62%** | **80.31%** |
| **`SapBERT + PK-LoRA` (Ep 6)** | **Flat `LinearSVC`** | **86.25%** | **276** | **44** | **0.8571** | **0.8555** | 0.7192 | **95.62%** | **98.12%** |
| `SapBERT + PK-LoRA` (Ep 6) | Compact MLP (Softmax) | 80.31% | 257 | 63 | 0.7664 | 0.7809 | 0.4757 | 95.00% | 95.94% |

### 8.2 Phase 2 & Phase 3 Benchmark — `Adaptive M=10` (123 Compartments, `N = 327`)

| Encoder | Method | Exact Acc | Weighted F1 | Macro F1 | Top-3 Acc | Top-5 Acc | `hF1` (Tree) | `Level1_Acc` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| *Branch 1 Reference (`gene_list` only)* | *HGNC+GO Path Fusion* | *54.13%* | *0.5123* | *—* | *—* | *81.35%* | *0.6095* | *61.16%* |
| Lexical TF-IDF (`word+char`) | Hierarchical Path Fusion | 69.11% | 0.6599 | 0.6480 | 81.04% | 83.79% | 0.7717 | 80.73% |
| `BGE-small` (General) | Hierarchical Path Fusion | 67.28% | 0.6409 | 0.6327 | 81.96% | 86.24% | 0.7591 | 78.29% |
| `PubMedBERT-Emb` (PubMed) | Hierarchical Path Fusion | 71.56% | 0.6925 | 0.6871 | 83.49% | 88.99% | 0.8087 | 83.49% |
| `SapBERT` (Frozen) | Zero-Shot (Label Text) | 37.31% | 0.3144 | 0.3325 | 51.07% | 56.27% | 0.5485 | 62.08% |
| `SapBERT` (Frozen) | Flat `LinearSVC` | **72.78%** | **0.7061** | 0.7010 | **86.54%** | 89.91% | 0.8214 | 84.71% |
| `SapBERT` (Frozen) | Hierarchical Path Fusion | 72.48% | 0.7032 | 0.6973 | **86.54%** | 89.91% | 0.8295 | 86.24% |
| **`SapBERT + PK-LoRA` (Ep 6)** | **Zero-Shot (Label Text)** | **48.01%** | **0.4237** | **0.4508** | **65.75%** | **72.78%** | **0.6935** | **76.45%** |
| **`SapBERT + PK-LoRA` (Ep 6)** | **Hierarchical Path Fusion** | **72.78%** | 0.7022 | **0.7019** | 83.79% | **90.21%** | **0.8369** | **86.85%** |
| `SapBERT + PK-LoRA` (Ep 6) | Compact MLP (Softmax) | 63.30% | 0.6077 | 0.5938 | 79.20% | 86.24% | 0.7528 | 80.73% |

### 8.3 Anti-Leakage Keyword-Masked Stress Test (`Adaptive M=10`, `N = 327`, Path Fusion)

Replacing compartment-name keywords inside test `pathway_name`s with `[MASK]` tests genuine biomedical semantic understanding vs. literal string matching:

| Encoder | Masked Exact Acc | Masked Weighted F1 | Masked Top-5 | Masked `hF1` | Masked `Level1_Acc` |
|---|---:|---:|---:|---:|---:|
| Lexical TF-IDF (`word+char`) | 63.30% | 0.5957 | 80.43% | 0.7202 | 76.15% |
| `BGE-small` (General) | 54.43% | 0.5113 | 77.98% | 0.6367 | 66.06% |
| `SapBERT` (Frozen) | 64.22% | 0.6177 | 84.10% | 0.7413 | 78.59% |
| `PubMedBERT-Emb` (Frozen) | **65.44%** | **0.6276** | **84.71%** | 0.7412 | 78.29% |
| **`SapBERT + PK-LoRA` (Ep 6)** | 64.83% | 0.6179 | **84.71%** | **0.7539** | **79.82%** |

### 8.4 No-Disease `Adaptive M=10` (28 Non-Disease Domains, `N = 236`, Path Fusion)

| Model | Exact Acc | Weighted F1 | Macro F1 | Top-5 Acc | `hF1` | `Level1_Acc` |
|---|---:|---:|---:|---:|---:|---:|
| *Branch 1 Reference (`gene_list` only)* | *60.59%* | *—* | *—* | *—* | *0.7130* | *72.46%* |
| `SapBERT` (Frozen) | 69.49% | 0.6682 | 0.6781 | 88.14% | 0.7945 | 81.78% |
| **`SapBERT + PK-LoRA` (Ep 6)** | **72.46%** (+2.97%) | **0.6979** (+0.030) | **0.7090** (+0.031) | **88.98%** | **0.8158** (+0.021) | **83.47%** (+1.69%) |

### 8.5 Contrastive LoRA `OverfittingTracker` Diagnostics (`SapBERT`, layers 8–11 `query`/`value`, `r=8`, 98,304 trainable params = 0.090%)

- **PK-Batching (`P=12` classes × `K=3` sibling pathways per batch, encoding only `P=12` unique hierarchy strings per step)** with `0.45 * MultiPosInfoNCE(pathway ↔ hierarchy) + 0.55 * SupCon(siblings)` eliminated empty-positive batches and converged cleanly in `1,069s` (8 epochs on CPU).
- Inner validation contrastive loss fell monotonically (`3.8901 → 3.0804`), inner-val Zero-Shot rose (`0.3684 → 0.4887`), inner-val Centroid rose (`0.6729 → 0.6805`), inner-val `LinearSVC` peaked at `0.7293` (Ep 1) / `0.7180` (Ep 6), and the centroid train-val overfitting gap **shrank** from `+0.1305` (Frozen) to **`+0.0836`** (Restored Best Epoch 6, `composite = 0.6602`).

### 8.6 Key Takeaways for Phase 4 (Dual-Branch Fusion)
1. **Biomedical pretraining is essential**: General-English `BGE-small` underperforms even lexical TF-IDF under keyword masking (`54.4%` vs `63.3%`), whereas UMLS-aligned `SapBERT` + PK-LoRA dominates on every tree-aware and domain-level metric (`86.25%` `agg_level_1` Acc, `98.12%` Top-5, `0.8369` `hF1` on `Adaptive M=10`, `0.7539` masked `hF1`).
2. **Contrastive LoRA delivers its largest gains on Zero-Shot alignment (`+27.8%` on `agg_level_1`, `+10.7%` on `Adaptive M=10`) and non-Disease biological domains (`+2.97%` exact Acc, `+0.031` Macro-F1)** while reducing overfitting.
3. **Strong complementarity with Branch 1 (`gene_list`)**: On the exact same split, Branch 1 achieves `54.13%` exact Acc / `0.6095` `hF1` from pure molecular gene composition while Branch 2 achieves `72.78%` exact Acc / `0.8369` `hF1` from pure pathway nomenclature — ready for transparent **Phase 4 Dual-Branch Score Fusion**.


---

## 9. v2 Update — Native Multi-Label OvR Branch 2 (`pathway_name_classifier.ipynb` Section 7)

Reusing the saved **Epoch-6 PK-Batched Contrastive LoRA** adapter (`models/pathway_name_lora_adapter`) with unique-pathway `OneVsRestClassifier(LinearSVC)` + 2D Platt `[z_path, raw_leaf]` calibration improved Branch 2 on the leak-free split:
- **Top-1 Any-Hit**: `72.78%` (v1) → **`74.13%`–`75.95%`** (`+1.4%`–`+3.2%`), `ML_hF1 = 0.8397` (`fusion` split).
- **Multi-Label (`tau = 0.35–0.40`)**: Lifted Multi-Branch Recall (`|Y| >= 2`) to **`33.3%`** (`0.493–0.524` Multi-Branch F1) at compact average cardinality (`1.07`). See [multilabel_mapping_plan.md](file:///home/aner/GoogleDrive/Obsidianer2/AI%20engineer%20course/pathwaymapper/multilabel_mapping_plan.md).
