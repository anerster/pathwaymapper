---
description: PathwayMapper project guardrails, environment conventions, and ML calibration invariants.
---

# PathwayMapper Project Rules

## Scientific & Data Boundaries
- **No generative black-box LLMs** in the mapping pipeline; keep all scoring deterministic and auditable.
- **Strict branch separation:** Score `gene_list` (Branch 1) and `pathway_name` (Branch 2) independently before late fusion.
- **Licensing:** Never use KEGG bulk downloads for training or validation; use **WikiPathways (CC0 1.0)** for external validation.
- **Git hygiene:** Keep `models/pathwaymapper_bundle.joblib`, `raw pathway data/`, `slide_decks/preview_pngs*/`, and LibreOffice `.~lock.*#` files untracked.

## Runtime & ML Invariants
- **Python environment:** Run project scripts, tests (`python tests/test_multilabel.py`), notebooks, and CLI via `/home/aner/.venvs/pathwaymapper/bin/python` (Python 3.13).
- **Offline HuggingFace loading:** Set `HF_HUB_OFFLINE=1` (or `local_files_only=True`) when loading `SapBERT` so runs do not stall on hub checks.
- **PyTorch + joblib deadlock prevention (Linux):** Never combine `torch` with `loky`/multiprocessing in the same process. Encode SapBERT embeddings first, then run `OneVsRestClassifier(LinearSVC)` inside `with joblib.parallel_backend("threading", n_jobs=-1):`.
- **Calibration parity:** Production Branch 1 and Branch 2 `LinearSVC` models use `C=1.0, dual="auto", max_iter=3000, random_state=42` (**unbalanced**, `class_weight=None`). Changing `class_weight` invalidates `models/multilabel_config.json` (2D Platt) and `models/fitness_thresholds.json`.
- **Report templates:** Keep metric/cutoff descriptions in `src/pathwaymapper/report.py` mode-agnostic (standard vs. `--strict` and gene-only vs. dual-branch cutoffs differ). After editing report rendering, run `tests/test_multilabel.py` and visually inspect regenerated PDF pages via `pdftoppm`.

## Workspace Storage
- This repository lives on a Google Drive FUSE mount (`/home/aner/GoogleDrive`). If filesystem commands fail with `Input/output error`, stop immediately and ask the user to remount Google Drive rather than retrying in a loop.
