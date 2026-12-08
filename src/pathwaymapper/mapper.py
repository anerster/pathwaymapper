"""Core Dual-Branch PathwayMapper v2.2 (Version 2) engine:
Branch 1 (HGNC + Families + GO + Same-Space STRING PPI>=850 + Prototype Centroid) +
Branch 2 (0.70 SapBERT PK-LoRA + 0.30 Word/Char-WB TF-IDF) +
Monotonic 2D Platt Calibration + Branch-Split Rescue + Length-Aware Fitness Gate + Sub-Module Decomposition.
"""

from __future__ import annotations

import ast
import json
import os
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import expit
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer, normalize
from sklearn.svm import LinearSVC

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from .preprocessing import (
    BioReferenceTables,
    build_adaptive_labels,
    identity_analyzer,
    is_informative_name,
    parse_gene_list,
)

BUNDLE_VERSION = "2.2"
W_BIO_FULL = {"genes": 1.0, "fam": 0.45, "go": 0.85}
PPI_ALPHA = 0.35
PPI_TOP_K = 15
W_CENT_B1 = 0.20
W_LEX_B2 = 0.30
W_LEX_L1 = 0.15
PATH_WEIGHTS = (0.25, 0.25, 0.25, 0.55)
DYNAMIC_GATE_PARAMS = (-1.311, -0.003, -0.041, -0.009)  # (b0, b1_dgene, b2_dname, b3_logG)
SAPBERT_ID = "cambridgeltl/SapBERT-from-PubMedBERT-fulltext"
MAX_LENGTH = 48
RANDOM_STATE = 42


def row_zscore(mat: np.ndarray) -> np.ndarray:
    return (mat - mat.mean(axis=1, keepdims=True)) / (mat.std(axis=1, keepdims=True) + 1e-8)


def margin_top1_top2(scores: np.ndarray) -> np.ndarray:
    part = np.partition(scores, -2, axis=1)
    return part[:, -1] - part[:, -2]


def is_ancestor_or_descendant(c_a: str, c_b: str) -> bool:
    """Return True if compartment A is an ancestor, descendant, or identical to compartment B."""
    ia, ib = ast.literal_eval(c_a), ast.literal_eval(c_b)
    m = min(len(ia), len(ib))
    return ia[:m] == ib[:m]


def fuse_hierarchy(
    leaf_z: np.ndarray,
    cls_arr: np.ndarray,
    anc_dict: dict[int, tuple[np.ndarray, dict[str, int]]],
    weights=PATH_WEIGHTS,
) -> np.ndarray:
    w1, w2, w3, wl = weights
    fused = np.zeros((leaf_z.shape[0], len(cls_arr)), dtype=np.float64)
    s1, m1 = anc_dict[1]
    s2, m2 = anc_dict[2]
    s3, m3 = anc_dict[3]
    for j, c_str in enumerate(cls_arr):
        ids = ast.literal_eval(c_str)
        depth = len(ids)
        num, den = wl * leaf_z[:, j], wl
        if depth >= 2 and str(ids[:1]) in m1:
            num = num + w1 * s1[:, m1[str(ids[:1])]]
            den += w1
        if depth >= 3 and str(ids[:2]) in m2:
            num = num + w2 * s2[:, m2[str(ids[:2])]]
            den += w2
        if depth >= 4 and str(ids[:3]) in m3:
            num = num + w3 * s3[:, m3[str(ids[:3])]]
            den += w3
        fused[:, j] = num / den
    return fused


def platt_2d_probs(z_path: np.ndarray, raw_leaf: np.ndarray, platt_cfg: dict[str, Any]) -> np.ndarray:
    """Independent per-compartment membership probability from calibrated 2D Platt sigmoid."""
    coef = platt_cfg["coef"]
    intercept = float(platt_cfg["intercept"])
    return expit(float(coef[0]) * z_path + float(coef[1]) * raw_leaf + intercept)


class _NameEncoderWrapper:
    """Lazy loader for SapBERT + saved Epoch-6 PK-LoRA adapter."""

    def __init__(self, adapter_dir: Path, base_model_id: str = SAPBERT_ID):
        self.adapter_dir = Path(adapter_dir)
        self.base_model_id = base_model_id
        self._tokenizer = None
        self._model = None
        self._device = None

    def _ensure_loaded(self) -> None:
        if self._model is not None:
            return
        import torch
        from transformers import AutoModel, AutoTokenizer
        from peft import PeftModel

        self._device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        try:
            self._tokenizer = AutoTokenizer.from_pretrained(self.base_model_id, local_files_only=True)
            base = AutoModel.from_pretrained(self.base_model_id, local_files_only=True).to(self._device)
        except OSError:
            self._tokenizer = AutoTokenizer.from_pretrained(self.base_model_id)
            base = AutoModel.from_pretrained(self.base_model_id).to(self._device)
        self._model = PeftModel.from_pretrained(base, self.adapter_dir).to(self._device)
        self._model.eval()

    def encode(self, texts: list[str], batch_size: int = 64) -> np.ndarray:
        if not texts:
            return np.empty((0, 768), dtype=np.float32)
        self._ensure_loaded()
        import torch
        import torch.nn.functional as F

        order = np.argsort([len(t) for t in texts])
        inv = np.argsort(order)
        st = [texts[i] for i in order]
        embs = []
        with torch.no_grad():
            for i in range(0, len(st), batch_size):
                enc = self._tokenizer(
                    st[i : i + batch_size],
                    padding=True,
                    truncation=True,
                    max_length=MAX_LENGTH,
                    return_tensors="pt",
                ).to(self._device)
                out = self._model(**enc)
                emb = F.normalize(out.last_hidden_state[:, 0], p=2, dim=1)
                embs.append(emb.cpu().numpy())
        return np.vstack(embs)[inv]


class PathwayMapper:
    """Transparent Dual-Branch Native Multi-Label Reactome Pathway Mapper."""

    def __init__(self, bundle: dict[str, Any], bio_tables: BioReferenceTables, name_encoder: _NameEncoderWrapper):
        self.bundle = bundle
        self.bio = bio_tables
        self.name_encoder = name_encoder

    @classmethod
    def fit_from_workspace(
        cls,
        workspace_dir: Path,
        bundle_out_path: Path | None = None,
    ) -> "PathwayMapper":
        """Fit native multi-label OvR Branch 1 + Branch 2 on all 2,018 unique clean Reactome pathways."""
        ws = Path(workspace_dir)
        reactome_csv = ws / "reactome_data.csv"
        hgnc_path = ws / "raw pathway data" / "hgnc_complete_set.txt"
        goa_path = ws / "raw pathway data" / "goa_human.gaf.gz"
        adapter_dir = ws / "models" / "pathway_name_lora_adapter"
        thresh_path = ws / "models" / "fitness_thresholds.json"
        ml_cfg_path = ws / "models" / "multilabel_config.json"

        bio = BioReferenceTables(hgnc_path, goa_path)
        name_encoder = _NameEncoderWrapper(adapter_dir)

        df = pd.read_csv(reactome_csv).drop_duplicates(subset=["pathway_id", "agg_level_6"]).reset_index(drop=True)
        df["pathway_name"] = df["pathway_name"].astype(str).str.strip()
        df["genes"] = df["gene_list"].apply(ast.literal_eval)
        df["gene_groups"] = df["genes"].apply(bio.expand_gene_groups)
        df["go_terms"] = df["genes"].apply(bio.expand_go_terms)
        df["adapt_lbl"], df["adapt_depth"] = build_adaptive_labels(df, min_size=10, max_depth=4)

        id_to_name: dict[str, str] = {}
        for d in range(1, 7):
            for cid, cname in zip(df[f"level_{d}"], df[f"level_{d}_name"]):
                if pd.notna(cid) and pd.notna(cname):
                    id_to_name[str(cid)] = str(cname).strip()

        def to_hier_text(agg_str: str) -> str:
            return " > ".join(id_to_name.get(cid, cid) for cid in ast.literal_eval(agg_str))

        # Unique reference pathways (2,018) with ALL their true Adaptive M=10 compartments
        ref_u = df.drop_duplicates("pathway_id").reset_index(drop=True)
        pid_to_adapt_all = df.groupby("pathway_id")["adapt_lbl"].apply(lambda s: list(dict.fromkeys(s))).to_dict()

        def make_multilabel_Y(col: str) -> tuple[np.ndarray, np.ndarray]:
            grp = df.groupby("pathway_id")[col].apply(lambda s: sorted(set(s))).to_dict()
            mlb = MultiLabelBinarizer()
            Y = mlb.fit_transform([grp[p] for p in ref_u["pathway_id"]])
            return Y, mlb.classes_

        Y_leaf, classes = make_multilabel_Y("adapt_lbl")

        # --- Branch 1: Bio-Enriched TF-IDF + Same-Space STRING Physical PPI Diffusion (score >= 850) ---
        vec_gene = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=False, norm="l2").fit(ref_u["genes"])
        vec_fam = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=True, norm="l2").fit(ref_u["gene_groups"])
        vec_go = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=True, min_df=2, norm="l2").fit(ref_u["go_terms"])
        A_ppi850 = bio.build_ppi_diffusion_matrix(vec_gene.vocabulary_, min_score=850, top_k=PPI_TOP_K)

        G_ref = vec_gene.transform(ref_u["genes"])
        if A_ppi850 is not None and PPI_ALPHA > 0:
            G_ref = normalize(G_ref + PPI_ALPHA * (G_ref @ A_ppi850), norm="l2", axis=1)

        X_ref_bio = normalize(
            sparse.hstack(
                [
                    W_BIO_FULL["genes"] * G_ref,
                    W_BIO_FULL["fam"] * vec_fam.transform(ref_u["gene_groups"]),
                    W_BIO_FULL["go"] * vec_go.transform(ref_u["go_terms"]),
                ],
                format="csr",
            ),
            norm="l2",
            axis=1,
        )

        # --- Branch 2: Encode SapBERT BEFORE threading backend to avoid OpenMP/fork interaction ---
        ref_name_embs = name_encoder.encode(ref_u["pathway_name"].tolist()).astype(np.float32)
        comp_texts = [to_hier_text(c) for c in classes]
        comp_embs = name_encoder.encode(comp_texts).astype(np.float32)

        # Branch 2 Lexical TF-IDF (Word 1-2 + Char-WB 3-5) strictly within Branch 2
        vec_name_word = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=True).fit(ref_u["pathway_name"])
        vec_name_char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True, lowercase=True).fit(ref_u["pathway_name"])
        X_ref_lex = normalize(
            sparse.hstack(
                [vec_name_word.transform(ref_u["pathway_name"]), vec_name_char.transform(ref_u["pathway_name"])],
                format="csr",
            ),
            norm="l2",
            axis=1,
        )

        # --- Native Multi-Label OneVsRestClassifier(LinearSVC) on Unique Pathways (Zero Contradictory Negatives) ---
        with joblib.parallel_backend("threading", n_jobs=-1):
            b1_leaf = OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(X_ref_bio, Y_leaf)
            b2_leaf = OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(ref_name_embs, Y_leaf)
            b2_lex_leaf = OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(X_ref_lex, Y_leaf)

            b1_anc: dict[int, tuple[OneVsRestClassifier, np.ndarray]] = {}
            b2_anc: dict[int, tuple[OneVsRestClassifier, np.ndarray]] = {}
            b2_lex_anc: dict[int, tuple[OneVsRestClassifier, np.ndarray]] = {}
            for d in (1, 2, 3):
                Yd, cls_d = make_multilabel_Y(f"agg_level_{d}")
                b1_anc[d] = (
                    OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(X_ref_bio, Yd),
                    cls_d,
                )
                b2_anc[d] = (
                    OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(ref_name_embs, Yd),
                    cls_d,
                )
                b2_lex_anc[d] = (
                    OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(X_ref_lex, Yd),
                    cls_d,
                )

        # True multi-label class centroids (every positive compartment includes its multi-branch pathways)
        b1_centroids = normalize(sparse.csr_matrix(Y_leaf.T) @ X_ref_bio, norm="l2", axis=1)

        b1_feat_names = (
            list(vec_gene.get_feature_names_out())
            + list(vec_fam.get_feature_names_out())
            + list(vec_go.get_feature_names_out())
        )

        fitness_cfg = json.loads(thresh_path.read_text(encoding="utf-8"))
        multilabel_cfg = json.loads(ml_cfg_path.read_text(encoding="utf-8"))

        cls_to_idx = {c: i for i, c in enumerate(classes)}
        cls_to_ref_indices: dict[int, list[int]] = {i: [] for i in range(len(classes))}
        ref_primary_cls_idx = np.zeros(len(ref_u), dtype=int)
        ref_all_cls_indices: list[list[int]] = []
        for ri, pid in enumerate(ref_u["pathway_id"]):
            c_list = pid_to_adapt_all[pid]
            c_idxs = [cls_to_idx[c_str] for c_str in c_list]
            ref_primary_cls_idx[ri] = c_idxs[0]
            ref_all_cls_indices.append(c_idxs)
            for ci in c_idxs:
                cls_to_ref_indices[ci].append(ri)

        bundle = {
            "version": BUNDLE_VERSION,
            "classes": classes,
            "class_texts": comp_texts,
            "class_depths": [len(ast.literal_eval(c)) for c in classes],
            "class_l1_names": [id_to_name.get(ast.literal_eval(c)[0], ast.literal_eval(c)[0]) for c in classes],
            "id_to_name": id_to_name,
            "ref_pids": ref_u["pathway_id"].tolist(),
            "ref_names": ref_u["pathway_name"].tolist(),
            "ref_gene_sets": [set(gl) for gl in ref_u["genes"]],
            "ref_primary_cls_idx": ref_primary_cls_idx,
            "ref_all_cls_indices": ref_all_cls_indices,
            "cls_to_ref_indices": cls_to_ref_indices,
            "X_ref_bio": X_ref_bio,
            "A_ppi850": A_ppi850,
            "ppi_alpha": PPI_ALPHA,
            "w_cent_b1": W_CENT_B1,
            "w_lex_b2": W_LEX_B2,
            "w_lex_l1": W_LEX_L1,
            "ref_name_embs": ref_name_embs,
            "comp_embs": comp_embs,
            "vec_gene": vec_gene,
            "vec_fam": vec_fam,
            "vec_go": vec_go,
            "vec_name_word": vec_name_word,
            "vec_name_char": vec_name_char,
            "X_ref_lex": X_ref_lex,
            "b1_feat_names": b1_feat_names,
            "b1_leaf": b1_leaf,
            "b1_anc": b1_anc,
            "b1_centroids": b1_centroids,
            "b2_leaf": b2_leaf,
            "b2_anc": b2_anc,
            "b2_lex_leaf": b2_lex_leaf,
            "b2_lex_anc": b2_lex_anc,
            "fitness_cfg": fitness_cfg,
            "multilabel_cfg": multilabel_cfg,
        }
        if bundle_out_path is not None:
            Path(bundle_out_path).parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(bundle, bundle_out_path, compress=3)
        return cls(bundle, bio, name_encoder)

    @classmethod
    def load(cls, workspace_dir: Path, bundle_path: Path) -> "PathwayMapper":
        ws = Path(workspace_dir)
        bio = BioReferenceTables(
            ws / "raw pathway data" / "hgnc_complete_set.txt",
            ws / "raw pathway data" / "goa_human.gaf.gz",
        )
        name_encoder = _NameEncoderWrapper(ws / "models" / "pathway_name_lora_adapter")
        bundle = joblib.load(bundle_path)
        if bundle.get("version") != BUNDLE_VERSION:
            raise ValueError(
                f"Cached bundle version {bundle.get('version')!r} != expected {BUNDLE_VERSION!r}. "
                "Rebuild with `pathwaymapper --build-bundle` or `--refit`."
            )
        return cls(bundle, bio, name_encoder)

    def _explain_b1_row(self, x_row: sparse.csr_matrix, class_idx: int, top_k: int = 6) -> list[str]:
        if x_row.nnz == 0:
            return []
        est = self.bundle["b1_leaf"].estimators_[class_idx]
        coef = np.asarray(est.coef_).ravel()
        cols = x_row.indices
        contribs = x_row.data * coef[cols]
        order = np.argsort(-contribs)
        feat_names = self.bundle["b1_feat_names"]
        out = []
        for idx in order:
            if contribs[idx] <= 0:
                break
            out.append(feat_names[cols[idx]])
            if len(out) >= top_k:
                break
        return out

    def _compute_fitness_score(self, signals: dict[str, float], has_name: bool, strict: bool = False) -> tuple[float, str, float, float]:
        cfg = self.bundle["fitness_cfg"]
        scorer = cfg["dual_branch_length_aware"] if has_name else cfg["gene_only_length_aware"]
        x = np.array([signals[f] for f in scorer["features"]], dtype=float)
        z = (x - np.asarray(scorer["scaler_mean"], dtype=float)) / np.asarray(scorer["scaler_scale"], dtype=float)
        logit = float(np.dot(z, np.asarray(scorer["coef"], dtype=float)) + scorer["intercept"])
        score = float(expit(logit))
        tau_unfit = float(scorer["thresholds"]["tau_unfit_98tpr" if strict else "tau_unfit_95tpr"])
        tau_fit = float(scorer["thresholds"]["tau_fit_99tpr"])

        if score < tau_unfit:
            tier = "UNFITTABLE"
        elif score < tau_fit or (has_name and signals["l1_consistency"] < 0):
            tier = "FIT_UNKNOWN"
        else:
            tier = "FIT_CONFIDENT"
        return score, tier, tau_unfit, tau_fit

    def _score_branch1(self, clean_genes: list[list[str]]) -> dict[str, Any]:
        """Score a batch of normalized HGNC gene lists via Branch 1 v2 (STRING PPI>=850 + Prototype Centroid)."""
        b = self.bundle
        classes = b["classes"]
        ml_cfg = b["multilabel_cfg"]
        gene_groups = [self.bio.expand_gene_groups(gl) for gl in clean_genes]
        go_terms = [self.bio.expand_go_terms(gl) for gl in clean_genes]

        G = b["vec_gene"].transform(clean_genes)
        A_ppi = b.get("A_ppi850")
        ppi_alpha = float(b.get("ppi_alpha", PPI_ALPHA))
        if A_ppi is not None and ppi_alpha > 0:
            G = normalize(G + ppi_alpha * (G @ A_ppi), norm="l2", axis=1)

        X_bio = normalize(
            sparse.hstack(
                [
                    W_BIO_FULL["genes"] * G,
                    W_BIO_FULL["fam"] * b["vec_fam"].transform(gene_groups),
                    W_BIO_FULL["go"] * b["vec_go"].transform(go_terms),
                ],
                format="csr",
            ),
            norm="l2",
            axis=1,
        )
        zero_gene_mask = np.asarray(X_bio.getnnz(axis=1) == 0).ravel()
        b1_raw_leaf = b["b1_leaf"].decision_function(X_bio)
        b1_raw_l1 = b["b1_anc"][1][0].decision_function(X_bio)
        b1_z_leaf = row_zscore(b1_raw_leaf)
        b1_anc_scores = {
            d: (row_zscore(clf.decision_function(X_bio)), {c: i for i, c in enumerate(cls_d)})
            for d, (clf, cls_d) in b["b1_anc"].items()
        }
        b1_z_hier = row_zscore(fuse_hierarchy(b1_z_leaf, classes, b1_anc_scores))
        cent_sim_mat = cosine_similarity(X_bio, b["b1_centroids"])
        w_cent = float(b.get("w_cent_b1", W_CENT_B1))
        if w_cent > 0:
            b1_z_path = row_zscore((1.0 - w_cent) * b1_z_hier + w_cent * row_zscore(cent_sim_mat))
        else:
            b1_z_path = b1_z_hier
        if zero_gene_mask.any():
            b1_z_path[zero_gene_mask] = 0.0
            b1_raw_leaf[zero_gene_mask] = -1.5
        b1_margin = margin_top1_top2(b1_z_path)
        b1_probs = platt_2d_probs(b1_z_path, b1_raw_leaf, ml_cfg["branch1_platt"])
        if zero_gene_mask.any():
            b1_probs[zero_gene_mask] = 0.0
        b1_cent_cos = cent_sim_mat.max(axis=1)
        b1_ref_cos = cosine_similarity(X_bio, b["X_ref_bio"])
        return {
            "X_bio": X_bio,
            "zero_gene_mask": zero_gene_mask,
            "raw_leaf": b1_raw_leaf,
            "raw_l1": b1_raw_l1,
            "z_path": b1_z_path,
            "margin": b1_margin,
            "probs": b1_probs,
            "cent_cos": b1_cent_cos,
            "ref_cos": b1_ref_cos,
        }

    def map_csv(
        self,
        input_csv: Path,
        top_k: int = 10,
        strict: bool = False,
        multi_label: bool = True,
        max_labels: int | None = None,
        label_threshold: float | None = None,
        branch_split_rescue: bool | None = None,
        decompose_unfittable: bool = True,
    ) -> dict[str, Any]:
        """Map all pathways in a 2-column CSV (pathway_name, gene_list) and return structured multi-label results."""
        df = pd.read_csv(input_csv)
        cols_lower = {c.strip().lower(): c for c in df.columns}
        if "pathway_name" not in cols_lower or "gene_list" not in cols_lower:
            raise ValueError(
                f"Input CSV must contain columns 'pathway_name' and 'gene_list'. Found: {list(df.columns)}"
            )
        name_col = cols_lower["pathway_name"]
        gene_col = cols_lower["gene_list"]

        raw_names = df[name_col].tolist()
        raw_gene_lists = [parse_gene_list(v) for v in df[gene_col].tolist()]
        norm_results = [self.bio.normalize_genes(gl) for gl in raw_gene_lists]
        clean_genes = [r[0] for r in norm_results]
        unmapped_tokens = [r[1] for r in norm_results]

        has_name = np.array([is_informative_name(n) for n in raw_names], dtype=bool)
        clean_names = [str(n).strip() if hn else "" for n, hn in zip(raw_names, has_name)]
        n_rows = len(df)

        b = self.bundle
        ml_cfg = b["multilabel_cfg"]
        ml_def = ml_cfg["defaults"]
        eff_max_labels = 1 if not multi_label else int(max_labels if max_labels is not None else ml_def["max_labels"])
        eff_tau_comb = float(label_threshold if label_threshold is not None else ml_def["tau_multi_combined"])
        eff_tau_gene = float(label_threshold if label_threshold is not None else ml_def["tau_multi_gene_only"])
        eff_rescue = bool(ml_def["branch_split_rescue"] if branch_split_rescue is None else branch_split_rescue) and multi_label
        tau_b1_rescue = float(ml_def["tau_branch1_rescue"])
        tau_b2_rescue = float(ml_def["tau_branch2_rescue"])
        req_distinct = bool(ml_def.get("require_distinct_branches_for_rescue", True))

        classes = b["classes"]
        class_texts = b["class_texts"]
        class_depths = b["class_depths"]
        class_l1_names = b["class_l1_names"]
        ref_pids = b["ref_pids"]
        ref_names = b["ref_names"]
        ref_gene_sets = b["ref_gene_sets"]
        ref_primary_cls_idx = b["ref_primary_cls_idx"]

        # --- Branch 1 Scoring (gene_list v2: STRING PPI>=850 + Prototype Centroid) ---
        b1_out = self._score_branch1(clean_genes)
        X_bio = b1_out["X_bio"]
        zero_gene_mask = b1_out["zero_gene_mask"]
        b1_raw_leaf = b1_out["raw_leaf"]
        b1_raw_l1 = b1_out["raw_l1"]
        b1_z_path = b1_out["z_path"]
        b1_margin = b1_out["margin"]
        b1_probs = b1_out["probs"]
        b1_cent_cos = b1_out["cent_cos"]
        b1_ref_cos = b1_out["ref_cos"]

        # --- Branch 2 Scoring (pathway_name v2 Hybrid: 0.70 SapBERT PK-LoRA + 0.30 Word/Char-WB TF-IDF) ---
        b2_raw_leaf = np.full((n_rows, len(classes)), -1.5, dtype=np.float64)
        b2_z_path = np.zeros((n_rows, len(classes)), dtype=np.float64)
        b2_probs = np.zeros((n_rows, len(classes)), dtype=np.float64)
        b2_zs_raw = np.zeros((n_rows, len(classes)), dtype=np.float64)
        b2_margin = np.zeros(n_rows, dtype=np.float64)
        b2_ref_cos = np.zeros((n_rows, len(ref_pids)), dtype=np.float32)

        if has_name.any():
            v_idx = np.where(has_name)[0]
            valid_names = [clean_names[i] for i in v_idx]
            name_embs = self.name_encoder.encode(valid_names)
            raw_sap = b["b2_leaf"].decision_function(name_embs)
            b2_z_leaf_sap = row_zscore(raw_sap)
            b2_anc_sap = {
                d: (row_zscore(clf.decision_function(name_embs)), {c: i for i, c in enumerate(cls_d)})
                for d, (clf, cls_d) in b["b2_anc"].items()
            }
            zp_sap = row_zscore(fuse_hierarchy(b2_z_leaf_sap, classes, b2_anc_sap))
            sap_ref_cos = cosine_similarity(name_embs, b["ref_name_embs"])

            w_lex = float(b.get("w_lex_b2", W_LEX_B2))
            if "b2_lex_leaf" in b and w_lex > 0:
                X_lex = normalize(
                    sparse.hstack(
                        [b["vec_name_word"].transform(valid_names), b["vec_name_char"].transform(valid_names)],
                        format="csr",
                    ),
                    norm="l2",
                    axis=1,
                )
                raw_lex = b["b2_lex_leaf"].decision_function(X_lex)
                b2_z_leaf_lex = row_zscore(raw_lex)
                b2_anc_lex = {
                    d: (row_zscore(clf.decision_function(X_lex)), {c: i for i, c in enumerate(cls_d)})
                    for d, (clf, cls_d) in b["b2_lex_anc"].items()
                }
                zp_lex = row_zscore(fuse_hierarchy(b2_z_leaf_lex, classes, b2_anc_lex))
                zp2 = row_zscore((1.0 - w_lex) * zp_sap + w_lex * zp_lex)
                raw2 = (1.0 - w_lex) * raw_sap + w_lex * raw_lex
                lex_ref_cos = cosine_similarity(X_lex, b["X_ref_lex"])
                ref_cos2 = ((1.0 - w_lex) * sap_ref_cos + w_lex * lex_ref_cos).astype(np.float32)
            else:
                zp2 = zp_sap
                raw2 = raw_sap
                ref_cos2 = sap_ref_cos.astype(np.float32)

            b2_raw_leaf[v_idx] = raw2
            b2_z_path[v_idx] = zp2
            b2_probs[v_idx] = platt_2d_probs(zp2, raw2, ml_cfg["branch2_platt"])
            b2_zs_raw[v_idx] = cosine_similarity(name_embs, b["comp_embs"])
            b2_margin[v_idx] = margin_top1_top2(zp2)
            b2_ref_cos[v_idx] = ref_cos2

        # --- Combined Dynamic Late Fusion + Calibrated 2D Platt Membership Probabilities ---
        b0, gb1, gb2, gb3 = DYNAMIC_GATE_PARAMS
        glog = np.log1p(np.array([len(gl) for gl in clean_genes], dtype=float))
        w_gene = expit(b0 + gb1 * b1_margin - gb2 * b2_margin + gb3 * (glog - 2.5))
        w_gene = np.where(~has_name, 1.0, w_gene)
        w_gene = np.where(zero_gene_mask & has_name, 0.0, w_gene)
        w_name = 1.0 - w_gene

        comb_z_path = w_gene[:, None] * b1_z_path + w_name[:, None] * b2_z_path
        comb_raw_leaf = w_gene[:, None] * b1_raw_leaf + w_name[:, None] * b2_raw_leaf
        comb_probs = np.where(
            has_name[:, None],
            platt_2d_probs(comb_z_path, comb_raw_leaf, ml_cfg["combined_platt"]),
            b1_probs,
        )
        comb_ref_sim = w_gene[:, None] * b1_ref_cos + w_name[:, None] * b2_ref_cos

        # --- Per-Pathway Assembly ---
        pathway_records = []
        for i in range(n_rows):
            gl = clean_genes[i]
            gset = set(gl)
            hn = bool(has_name[i])

            # Exact gene-set Jaccard & Overlap Coefficient against all Reactome reference pathways
            n_g = len(gset)
            jacc_arr = np.zeros(len(ref_gene_sets), dtype=np.float32)
            oc_arr = np.zeros(len(ref_gene_sets), dtype=np.float32)
            shared_arr = np.zeros(len(ref_gene_sets), dtype=np.int32)
            if n_g > 0:
                for ri, rset in enumerate(ref_gene_sets):
                    inter = len(gset & rset)
                    if inter:
                        shared_arr[ri] = inter
                        jacc_arr[ri] = inter / (n_g + len(rset) - inter)
                        oc_arr[ri] = inter / min(n_g, len(rset))

            best_j_idx = int(np.argmax(jacc_arr))
            max_j = float(jacc_arr[best_j_idx])
            max_oc = float(oc_arr[best_j_idx])
            max_shared = int(shared_arr[best_j_idx])
            ref_name_sim_best = float(b2_ref_cos[i, best_j_idx]) if hn else 0.0
            if max_j >= 0.70 or (max_j >= 0.50 and ref_name_sim_best >= 0.85):
                red_status = "REDUNDANT_HIGH"
            elif max_j >= 0.45 or (max_oc >= 0.85 and max_shared >= 5):
                red_status = "OVERLAP_MODERATE"
            else:
                red_status = "UNIQUE"

            go_modal, go_pwj = self.bio.compute_internal_go_coherence(gl)

            # Branch 1 & Branch 2 predicted sets
            b1_order = np.argsort(-b1_probs[i])
            b1_top1 = int(b1_order[0])
            b1_set = [int(c) for c in b1_order if b1_probs[i, c] >= eff_tau_gene][:eff_max_labels] or [b1_top1]

            if hn:
                b2_order = np.argsort(-b2_probs[i])
                b2_top1 = int(b2_order[0])
                b2_set = [int(c) for c in b2_order if b2_probs[i, c] >= eff_tau_comb][:eff_max_labels] or [b2_top1]
            else:
                b2_top1 = -1
                b2_set = []

            # Combined native multi-label assignment (+ optional High-Confidence Distinct-Branch Split Rescue)
            comb_order = np.argsort(-comb_probs[i])
            comb_top1 = int(comb_order[0])
            tau_active = eff_tau_comb if hn else eff_tau_gene
            chosen_indices = [int(c) for c in comb_order if comb_probs[i, c] >= tau_active][:eff_max_labels]
            if not chosen_indices:
                chosen_indices = [comb_top1]

            rescued_split = False
            if eff_rescue and hn and b1_top1 != b2_top1:
                if b1_probs[i, b1_top1] >= tau_b1_rescue and b2_probs[i, b2_top1] >= tau_b2_rescue:
                    distinct_ok = (not req_distinct) or (not is_ancestor_or_descendant(classes[b1_top1], classes[b2_top1]))
                    if distinct_ok:
                        for cc in (b2_top1, b1_top1):
                            if cc not in chosen_indices and len(chosen_indices) < eff_max_labels:
                                chosen_indices.append(cc)
                        if b1_top1 in chosen_indices and b2_top1 in chosen_indices:
                            rescued_split = True

            # Set-aware branch agreement & domain consistency
            b1_l1_set = {class_l1_names[c] for c in b1_set}
            b2_l1_set = {class_l1_names[c] for c in b2_set} if hn else set()
            if not hn:
                agreement = "GENE_ONLY_NO_NAME"
                l1_cons = 0.0
            elif b1_top1 == b2_top1:
                agreement = "EXACT_AGREE"
                l1_cons = 1.0
            elif set(b1_set) & set(b2_set):
                agreement = "MULTI_SET_OVERLAP"
                l1_cons = 1.0
            elif b1_l1_set & b2_l1_set:
                agreement = "SAME_DOMAIN_AGREE"
                l1_cons = 1.0
            elif rescued_split:
                agreement = "BRANCH_SPLIT_RESCUED"
                l1_cons = -1.0
            else:
                agreement = "BRANCH_CONFLICT"
                l1_cons = -1.0

            signals = {
                "raw_leaf_margin": float(b1_raw_leaf[i].max()) if not zero_gene_mask[i] else -1.5,
                "raw_l1_margin": float(b1_raw_l1[i].max()) if not zero_gene_mask[i] else -1.5,
                "max_centroid_cos": float(b1_cent_cos[i]),
                "max_jaccard": max_j,
                "go_modal_share": go_modal,
                "go_pairwise_jaccard": go_pwj,
                "log_n_genes": float(np.log1p(n_g)),
                "l1_consistency": l1_cons,
            }
            fit_score, fit_tier, tau_unfit, tau_fit = self._compute_fitness_score(signals, has_name=hn, strict=strict)

            def _provenance(c_idx: int) -> str:
                if not hn:
                    return "Gene-Only"
                p1_v = float(b1_probs[i, c_idx])
                p2_v = float(b2_probs[i, c_idx])
                if (p1_v >= 0.25 and p2_v >= 0.25) or (c_idx == b1_top1 and c_idx == b2_top1):
                    return "Gene+Name"
                if p1_v >= 0.35 and p1_v > p2_v * 1.5:
                    return "Gene-Driven"
                if p2_v >= 0.35 and p2_v > p1_v * 1.5:
                    return "Name-Driven"
                if c_idx == b1_top1 and c_idx != b2_top1 and p1_v >= p2_v:
                    return "Gene-Driven"
                if c_idx == b2_top1 and c_idx != b1_top1 and p2_v > p1_v:
                    return "Name-Driven"
                return "Fused"

            assigned_list: list[dict[str, Any]] = []
            for rank_a, c_idx in enumerate(chosen_indices, start=1):
                assigned_list.append({
                    "rank": rank_a,
                    "compartment_id": classes[c_idx],
                    "compartment_path": class_texts[c_idx],
                    "depth": class_depths[c_idx],
                    "level1_domain": class_l1_names[c_idx],
                    "provenance": _provenance(c_idx),
                    "comb_prob": float(comb_probs[i, c_idx]),
                    "comb_z": float(comb_z_path[i, c_idx]),
                    "b1_prob": float(b1_probs[i, c_idx]),
                    "b2_prob": float(b2_probs[i, c_idx]) if hn else np.nan,
                })

            if fit_tier == "UNFITTABLE":
                assigned_str = f"DISCARDED (top tentative: {class_texts[comb_top1]})"
                eff_assigned = []
            else:
                eff_assigned = assigned_list
                if len(eff_assigned) == 1:
                    a0 = eff_assigned[0]
                    assigned_str = f"{a0['compartment_path']} [{a0['provenance']}]"
                else:
                    assigned_str = " ; ".join(
                        f"[{a['rank']}] {a['compartment_path']} [{a['provenance']}]"
                        for a in eff_assigned
                    )

            def build_top_compartments(z_vec: np.ndarray, p_vec: np.ndarray, sim_vec: np.ndarray) -> list[dict[str, Any]]:
                idxs = np.argsort(-p_vec)[:top_k]
                rows = []
                for rank, c_idx in enumerate(idxs, start=1):
                    c_idx = int(c_idx)
                    members = b["cls_to_ref_indices"][c_idx]
                    best_m = max(members, key=lambda ri: float(sim_vec[ri]))
                    rows.append({
                        "rank": rank,
                        "compartment_id": classes[c_idx],
                        "compartment_path": class_texts[c_idx],
                        "depth": class_depths[c_idx],
                        "level1_domain": class_l1_names[c_idx],
                        "path_z": float(z_vec[c_idx]),
                        "fit_prob": float(p_vec[c_idx]),
                        "nearest_ref_id": ref_pids[best_m],
                        "nearest_ref_name": ref_names[best_m],
                        "nearest_ref_sim": float(sim_vec[best_m]),
                        "is_assigned": (fit_tier != "UNFITTABLE") and (c_idx in chosen_indices),
                    })
                return rows

            def build_top_similar_pathways(sim_vec: np.ndarray, z_vec: np.ndarray, p_vec: np.ndarray) -> list[dict[str, Any]]:
                idxs = np.argsort(-sim_vec)[:top_k]
                rows = []
                for rank, ri in enumerate(idxs, start=1):
                    ri = int(ri)
                    c_idx = int(ref_primary_cls_idx[ri])
                    rows.append({
                        "rank": rank,
                        "ref_pathway_id": ref_pids[ri],
                        "ref_pathway_name": ref_names[ri],
                        "similarity": float(sim_vec[ri]),
                        "gene_jaccard": float(jacc_arr[ri]),
                        "shared_genes": int(shared_arr[ri]),
                        "m10_compartment": class_texts[c_idx],
                        "m10_depth": class_depths[c_idx],
                        "m10_fit_z": float(z_vec[c_idx]),
                        "m10_fit_prob": float(p_vec[c_idx]),
                    })
                return rows

            b1_top_comps = build_top_compartments(b1_z_path[i], b1_probs[i], b1_ref_cos[i])
            b1_top_pws = build_top_similar_pathways(b1_ref_cos[i], b1_z_path[i], b1_probs[i])

            if hn:
                b2_top_comps = build_top_compartments(b2_z_path[i], b2_probs[i], b2_ref_cos[i])
                b2_top_pws = build_top_similar_pathways(b2_ref_cos[i], b2_z_path[i], b2_probs[i])
            else:
                b2_top_comps = []
                b2_top_pws = []

            comb_top_comps = build_top_compartments(comb_z_path[i], comb_probs[i], comb_ref_sim[i])
            comb_top_pws = build_top_similar_pathways(comb_ref_sim[i], comb_z_path[i], comb_probs[i])

            # Optional Sub-Module Decomposition for UNFITTABLE broad gene sets (>= 12 HGNC genes)
            submodules: list[dict[str, Any]] = []
            if fit_tier == "UNFITTABLE" and decompose_unfittable and n_g >= 12:
                mods = self.bio.decompose_gene_set(gl, min_size=4, min_input_genes=12)
                if mods:
                    m_b1 = self._score_branch1(mods)
                    for mi, mg in enumerate(mods):
                        m_gset = set(mg)
                        m_ng = len(m_gset)
                        m_max_j = 0.0
                        for rset in ref_gene_sets:
                            inter = len(m_gset & rset)
                            if inter:
                                jv = inter / (m_ng + len(rset) - inter)
                                if jv > m_max_j:
                                    m_max_j = jv
                        m_go_modal, m_go_pwj = self.bio.compute_internal_go_coherence(mg)
                        m_signals = {
                            "raw_leaf_margin": float(m_b1["raw_leaf"][mi].max()) if not m_b1["zero_gene_mask"][mi] else -1.5,
                            "raw_l1_margin": float(m_b1["raw_l1"][mi].max()) if not m_b1["zero_gene_mask"][mi] else -1.5,
                            "max_centroid_cos": float(m_b1["cent_cos"][mi]),
                            "max_jaccard": float(m_max_j),
                            "go_modal_share": float(m_go_modal),
                            "go_pairwise_jaccard": float(m_go_pwj),
                            "log_n_genes": float(np.log1p(m_ng)),
                            "l1_consistency": 0.0,
                        }
                        m_fit_score, m_fit_tier, _, _ = self._compute_fitness_score(m_signals, has_name=False, strict=strict)
                        m_top1 = int(np.argmax(m_b1["probs"][mi]))
                        submodules.append({
                            "index": mi + 1,
                            "n_genes": m_ng,
                            "genes": mg,
                            "go_modal_share": float(m_go_modal),
                            "fitness_score": float(m_fit_score),
                            "fitness_tier": m_fit_tier,
                            "compartment_id": classes[m_top1],
                            "compartment_path": class_texts[m_top1],
                            "depth": class_depths[m_top1],
                            "level1_domain": class_l1_names[m_top1],
                            "p_gene": float(m_b1["probs"][mi, m_top1]),
                            "path_z": float(m_b1["z_path"][mi, m_top1]),
                        })

            pathway_records.append({
                "index": i + 1,
                "input_name": clean_names[i] if hn else "",
                "raw_name": "" if raw_names[i] is None or (isinstance(raw_names[i], float) and np.isnan(raw_names[i])) else str(raw_names[i]),
                "has_informative_name": hn,
                "raw_gene_count": len(raw_gene_lists[i]),
                "hgnc_gene_count": n_g,
                "unmapped_gene_count": len(unmapped_tokens[i]),
                "unmapped_sample": unmapped_tokens[i][:8],
                "fitness_tier": fit_tier,
                "fitness_score": fit_score,
                "tau_unfit": tau_unfit,
                "tau_fit": tau_fit,
                "agreement": agreement,
                "w_gene": float(w_gene[i]),
                "w_name": float(w_name[i]),
                "assigned_compartment": assigned_str,
                "assigned_compartments": eff_assigned,
                "tentative_compartments": assigned_list,
                "assigned_count": len(eff_assigned),
                "is_multi_label": len(eff_assigned) >= 2,
                "submodules": submodules,
                "top1_compartment_path": class_texts[comb_top1],
                "top1_level1_domain": class_l1_names[comb_top1],
                "top1_depth": class_depths[comb_top1],
                "top1_combined_z": float(comb_z_path[i, comb_top1]),
                "top1_combined_prob": float(comb_probs[i, comb_top1]),
                "b1_top1_compartment": class_texts[b1_top1],
                "b1_top1_z": float(b1_z_path[i, b1_top1]),
                "b1_top1_prob": float(b1_probs[i, b1_top1]),
                "b2_top1_compartment": class_texts[b2_top1] if hn else "(branch inactive)",
                "b2_top1_z": float(b2_z_path[i, b2_top1]) if hn else np.nan,
                "b2_top1_prob": float(b2_probs[i, b2_top1]) if hn else np.nan,
                "b2_zeroshot_cos": float(b2_zs_raw[i, comb_top1]) if hn else np.nan,
                "b1_supporting_features": self._explain_b1_row(X_bio[i], b1_top1, top_k=6),
                "signals": signals,
                "redundancy": {
                    "status": red_status,
                    "max_jaccard": max_j,
                    "max_overlap_coef": max_oc,
                    "shared_genes": max_shared,
                    "nearest_pid": ref_pids[best_j_idx] if max_shared > 0 else None,
                    "nearest_name": ref_names[best_j_idx] if max_shared > 0 else None,
                },
                "top10_gene_pathways": b1_top_pws,
                "top10_gene_compartments": b1_top_comps,
                "top10_name_pathways": b2_top_pws,
                "top10_name_compartments": b2_top_comps,
                "top10_combined_pathways": comb_top_pws,
                "top10_combined_compartments": comb_top_comps,
            })

        n_confident = sum(r["fitness_tier"] == "FIT_CONFIDENT" for r in pathway_records)
        n_unknown = sum(r["fitness_tier"] == "FIT_UNKNOWN" for r in pathway_records)
        n_discarded = sum(r["fitness_tier"] == "UNFITTABLE" for r in pathway_records)
        n_multi = sum(r["is_multi_label"] for r in pathway_records)
        n_decomposed = sum(len(r["submodules"]) > 0 for r in pathway_records)
        n_submodules = sum(len(r["submodules"]) for r in pathway_records)

        return {
            "version": BUNDLE_VERSION,
            "input_csv": str(input_csv),
            "top_k": top_k,
            "strict_mode": strict,
            "multi_label_mode": multi_label,
            "max_labels": eff_max_labels,
            "label_threshold": eff_tau_comb,
            "branch_split_rescue": eff_rescue,
            "decompose_unfittable": decompose_unfittable,
            "summary": {
                "total_pathways": n_rows,
                "fitted_confident": n_confident,
                "fitted_unknown_review": n_unknown,
                "fitted_total": n_confident + n_unknown,
                "multi_label_assigned": n_multi,
                "discarded_unfittable": n_discarded,
                "decomposed_unfittable_count": n_decomposed,
                "total_submodules_discovered": n_submodules,
                "missing_name_count": int((~has_name).sum()),
                "redundant_high_count": sum(r["redundancy"]["status"] == "REDUNDANT_HIGH" for r in pathway_records),
                "overlap_moderate_count": sum(r["redundancy"]["status"] == "OVERLAP_MODERATE" for r in pathway_records),
            },
            "pathways": pathway_records,
        }
