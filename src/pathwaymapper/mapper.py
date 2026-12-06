"""Core Dual-Branch PathwayMapper engine (Branch 1 gene_list + Branch 2 SapBERT/LoRA + Dynamic Fusion + Fitness Gate)."""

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
from scipy.special import expit, softmax
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize
from sklearn.svm import LinearSVC

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from .preprocessing import (
    BioReferenceTables,
    build_adaptive_labels,
    identity_analyzer,
    is_informative_name,
    parse_gene_list,
)

W_BIO_FULL = {"genes": 1.0, "fam": 0.45, "go": 0.85}
PATH_WEIGHTS = (0.25, 0.25, 0.25, 0.55)
# Phase 4 inner-val calibrated temperatures & dynamic-gate parameters
T_GENE_CAL = 1.160
T_NAME_CAL = 0.440
DYNAMIC_GATE_PARAMS = (-1.311, -0.003, -0.041, -0.009)  # (b0, b1_dgene, b2_dname, b3_logG)
SAPBERT_ID = "cambridgeltl/SapBERT-from-PubMedBERT-fulltext"
MAX_LENGTH = 48
RANDOM_STATE = 42


def row_zscore(mat: np.ndarray) -> np.ndarray:
    return (mat - mat.mean(axis=1, keepdims=True)) / (mat.std(axis=1, keepdims=True) + 1e-8)


def margin_top1_top2(scores: np.ndarray) -> np.ndarray:
    part = np.partition(scores, -2, axis=1)
    return part[:, -1] - part[:, -2]


def fuse_hierarchy(leaf_z: np.ndarray, cls_arr: np.ndarray, anc_dict: dict[int, tuple[np.ndarray, dict[str, int]]], weights=PATH_WEIGHTS) -> np.ndarray:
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
    """Transparent Dual-Branch Reactome Pathway Mapper with Fitness Gate, Redundancy Filter & Top-10 Retrieval."""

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
        """Fit Branch 1 + Branch 2 on the full clean Reactome Adaptive M=10 reference database and optionally cache."""
        ws = Path(workspace_dir)
        reactome_csv = ws / "reactome_data.csv"
        hgnc_path = ws / "raw pathway data" / "hgnc_complete_set.txt"
        goa_path = ws / "raw pathway data" / "goa_human.gaf.gz"
        adapter_dir = ws / "models" / "pathway_name_lora_adapter"
        thresh_path = ws / "models" / "fitness_thresholds.json"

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

        # Unique reference pathways (2,018) with their primary Adaptive M=10 compartment(s)
        ref_u = df.drop_duplicates("pathway_id").reset_index(drop=True)
        pid_to_adapt_all = df.groupby("pathway_id")["adapt_lbl"].apply(lambda s: list(dict.fromkeys(s))).to_dict()

        # --- Branch 1: Bio-Enriched TF-IDF + Hierarchical LinearSVC + Centroids ---
        vec_gene = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=False, norm="l2").fit(ref_u["genes"])
        vec_fam = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=True, norm="l2").fit(ref_u["gene_groups"])
        vec_go = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=True, min_df=2, norm="l2").fit(ref_u["go_terms"])

        def build_bio_mat(sub_df: pd.DataFrame) -> sparse.csr_matrix:
            mats = [
                W_BIO_FULL["genes"] * vec_gene.transform(sub_df["genes"]),
                W_BIO_FULL["fam"] * vec_fam.transform(sub_df["gene_groups"]),
                W_BIO_FULL["go"] * vec_go.transform(sub_df["go_terms"]),
            ]
            return normalize(sparse.hstack(mats, format="csr"), norm="l2", axis=1)

        X_ref_bio = build_bio_mat(ref_u)
        pid_idx = pd.Series(np.arange(len(ref_u)), index=ref_u["pathway_id"]).to_dict()

        tr_t = df.drop_duplicates(["pathway_id", "adapt_lbl"]).reset_index(drop=True)
        X_t_bio = X_ref_bio[[pid_idx[p] for p in tr_t["pathway_id"]]]
        y_t = tr_t["adapt_lbl"].to_numpy()

        b1_leaf = LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE).fit(X_t_bio, y_t)
        classes = b1_leaf.classes_
        inv = np.searchsorted(classes, y_t)
        M = sparse.csr_matrix((np.ones(len(y_t)), (inv, np.arange(len(y_t)))), shape=(len(classes), len(y_t)))
        b1_centroids = normalize(M @ X_t_bio, norm="l2", axis=1)

        b1_anc = {}
        for d in (1, 2, 3):
            lvl = f"agg_level_{d}"
            tr_d = df.drop_duplicates(["pathway_id", lvl]).reset_index(drop=True)
            Xd = X_ref_bio[[pid_idx[p] for p in tr_d["pathway_id"]]]
            b1_anc[d] = LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE).fit(Xd, tr_d[lvl].to_numpy())

        b1_feat_names = (
            list(vec_gene.get_feature_names_out())
            + list(vec_fam.get_feature_names_out())
            + list(vec_go.get_feature_names_out())
        )

        # --- Branch 2: SapBERT + Epoch-6 LoRA + Hierarchical LinearSVC + Zero-Shot ---
        ref_name_embs = name_encoder.encode(ref_u["pathway_name"].tolist()).astype(np.float32)
        comp_texts = [to_hier_text(c) for c in classes]
        comp_embs = name_encoder.encode(comp_texts).astype(np.float32)

        X_t_name = ref_name_embs[[pid_idx[p] for p in tr_t["pathway_id"]]]
        b2_leaf = LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE).fit(X_t_name, y_t)
        assert np.array_equal(b2_leaf.classes_, classes)

        b2_anc = {}
        for d in (1, 2, 3):
            lvl = f"agg_level_{d}"
            tr_d = df.drop_duplicates(["pathway_id", lvl]).reset_index(drop=True)
            Xd = ref_name_embs[[pid_idx[p] for p in tr_d["pathway_id"]]]
            b2_anc[d] = LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE).fit(Xd, tr_d[lvl].to_numpy())

        fitness_cfg = json.loads(thresh_path.read_text(encoding="utf-8"))

        # Map each class index -> reference pathway indices belonging to that class
        cls_to_idx = {c: i for i, c in enumerate(classes)}
        cls_to_ref_indices: dict[int, list[int]] = {i: [] for i in range(len(classes))}
        ref_primary_cls_idx = np.zeros(len(ref_u), dtype=int)
        for ri, pid in enumerate(ref_u["pathway_id"]):
            c_list = pid_to_adapt_all[pid]
            ref_primary_cls_idx[ri] = cls_to_idx[c_list[0]]
            for c_str in c_list:
                cls_to_ref_indices[cls_to_idx[c_str]].append(ri)

        bundle = {
            "version": "1.0",
            "classes": classes,
            "class_texts": comp_texts,
            "class_depths": [len(ast.literal_eval(c)) for c in classes],
            "class_l1_names": [id_to_name.get(ast.literal_eval(c)[0], ast.literal_eval(c)[0]) for c in classes],
            "id_to_name": id_to_name,
            "ref_pids": ref_u["pathway_id"].tolist(),
            "ref_names": ref_u["pathway_name"].tolist(),
            "ref_gene_sets": [set(gl) for gl in ref_u["genes"]],
            "ref_primary_cls_idx": ref_primary_cls_idx,
            "cls_to_ref_indices": cls_to_ref_indices,
            "X_ref_bio": X_ref_bio,
            "ref_name_embs": ref_name_embs,
            "comp_embs": comp_embs,
            "vec_gene": vec_gene,
            "vec_fam": vec_fam,
            "vec_go": vec_go,
            "b1_feat_names": b1_feat_names,
            "b1_leaf": b1_leaf,
            "b1_anc": b1_anc,
            "b1_centroids": b1_centroids,
            "b2_leaf": b2_leaf,
            "b2_anc": b2_anc,
            "fitness_cfg": fitness_cfg,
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
        return cls(bundle, bio, name_encoder)

    def _explain_b1_row(self, x_row: sparse.csr_matrix, class_idx: int, top_k: int = 6) -> list[str]:
        if x_row.nnz == 0:
            return []
        coef = self.bundle["b1_leaf"].coef_[class_idx]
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

    def map_csv(self, input_csv: Path, top_k: int = 10, strict: bool = False) -> dict[str, Any]:
        """Map all pathways in a 2-column CSV (pathway_name, gene_list) and return structured results."""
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
        gene_groups = [self.bio.expand_gene_groups(gl) for gl in clean_genes]
        go_terms = [self.bio.expand_go_terms(gl) for gl in clean_genes]

        has_name = np.array([is_informative_name(n) for n in raw_names], dtype=bool)
        clean_names = [str(n).strip() if hn else "" for n, hn in zip(raw_names, has_name)]
        n_rows = len(df)

        b = self.bundle
        classes = b["classes"]
        class_texts = b["class_texts"]
        class_depths = b["class_depths"]
        class_l1_names = b["class_l1_names"]
        ref_pids = b["ref_pids"]
        ref_names = b["ref_names"]
        ref_gene_sets = b["ref_gene_sets"]
        ref_primary_cls_idx = b["ref_primary_cls_idx"]

        # --- Branch 1 Scoring (gene_list) ---
        X_bio = normalize(
            sparse.hstack(
                [
                    W_BIO_FULL["genes"] * b["vec_gene"].transform(clean_genes),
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
        b1_raw_l1 = b["b1_anc"][1].decision_function(X_bio)
        b1_z_leaf = row_zscore(b1_raw_leaf)
        b1_anc_scores = {
            d: (row_zscore(clf.decision_function(X_bio)), {c: i for i, c in enumerate(clf.classes_)})
            for d, clf in b["b1_anc"].items()
        }
        b1_z_path = row_zscore(fuse_hierarchy(b1_z_leaf, classes, b1_anc_scores))
        if zero_gene_mask.any():
            b1_z_path[zero_gene_mask] = 0.0
        b1_margin = margin_top1_top2(b1_z_path)
        b1_probs = softmax(b1_z_path / T_GENE_CAL, axis=1)
        b1_cent_cos = cosine_similarity(X_bio, b["b1_centroids"]).max(axis=1)
        # Similarity to every individual Reactome reference pathway (Bio-Enriched Cosine)
        b1_ref_cos = cosine_similarity(X_bio, b["X_ref_bio"])

        # --- Branch 2 Scoring (pathway_name) ---
        b2_z_path = np.zeros((n_rows, len(classes)), dtype=np.float64)
        b2_probs = np.zeros((n_rows, len(classes)), dtype=np.float64)
        b2_zs_raw = np.zeros((n_rows, len(classes)), dtype=np.float64)
        b2_margin = np.zeros(n_rows, dtype=np.float64)
        b2_ref_cos = np.zeros((n_rows, len(ref_pids)), dtype=np.float32)

        if has_name.any():
            v_idx = np.where(has_name)[0]
            name_embs = self.name_encoder.encode([clean_names[i] for i in v_idx])
            b2_z_leaf = row_zscore(b["b2_leaf"].decision_function(name_embs))
            b2_anc_scores = {
                d: (row_zscore(clf.decision_function(name_embs)), {c: i for i, c in enumerate(clf.classes_)})
                for d, clf in b["b2_anc"].items()
            }
            zp2 = row_zscore(fuse_hierarchy(b2_z_leaf, classes, b2_anc_scores))
            b2_z_path[v_idx] = zp2
            b2_probs[v_idx] = softmax(zp2 / T_NAME_CAL, axis=1)
            b2_zs_raw[v_idx] = cosine_similarity(name_embs, b["comp_embs"])
            b2_margin[v_idx] = margin_top1_top2(zp2)
            b2_ref_cos[v_idx] = cosine_similarity(name_embs, b["ref_name_embs"])

        # --- Combined Dynamic Late Fusion ---
        b0, gb1, gb2, gb3 = DYNAMIC_GATE_PARAMS
        glog = np.log1p(np.array([len(gl) for gl in clean_genes], dtype=float))
        w_gene = expit(b0 + gb1 * b1_margin - gb2 * b2_margin + gb3 * (glog - 2.5))
        w_gene = np.where(~has_name, 1.0, w_gene)
        w_gene = np.where(zero_gene_mask & has_name, 0.0, w_gene)
        w_name = 1.0 - w_gene

        comb_z_path = w_gene[:, None] * b1_z_path + w_name[:, None] * b2_z_path
        # Calibrated combined posterior via log-linear PoE with the same dynamic weights
        log_p1 = np.log(b1_probs + 1e-12)
        log_p2 = np.log(np.where(has_name[:, None], b2_probs, 1.0 / len(classes)) + 1e-12)
        comb_probs = softmax(w_gene[:, None] * log_p1 + w_name[:, None] * log_p2, axis=1)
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

            b1_top1 = int(np.argmax(b1_z_path[i]))
            b2_top1 = int(np.argmax(b2_z_path[i])) if hn else -1
            comb_top1 = int(np.argmax(comb_z_path[i]))

            if not hn:
                agreement = "GENE_ONLY_NO_NAME"
                l1_cons = 0.0
            elif b1_top1 == b2_top1:
                agreement = "EXACT_AGREE"
                l1_cons = 1.0
            elif class_l1_names[b1_top1] == class_l1_names[b2_top1]:
                agreement = "SAME_DOMAIN_AGREE"
                l1_cons = 1.0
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

            def build_top_compartments(z_vec: np.ndarray, p_vec: np.ndarray, sim_vec: np.ndarray) -> list[dict[str, Any]]:
                idxs = np.argsort(-z_vec)[:top_k]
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
                "assigned_compartment": class_texts[comb_top1] if fit_tier != "UNFITTABLE" else f"DISCARDED (top tentative: {class_texts[comb_top1]})",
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
                "b1_supporting_features": self._explain_b1_row(X_bio[i], comb_top1, top_k=6),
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

        return {
            "input_csv": str(input_csv),
            "top_k": top_k,
            "strict_mode": strict,
            "summary": {
                "total_pathways": n_rows,
                "fitted_confident": n_confident,
                "fitted_unknown_review": n_unknown,
                "fitted_total": n_confident + n_unknown,
                "discarded_unfittable": n_discarded,
                "missing_name_count": int((~has_name).sum()),
                "redundant_high_count": sum(r["redundancy"]["status"] == "REDUNDANT_HIGH" for r in pathway_records),
                "overlap_moderate_count": sum(r["redundancy"]["status"] == "OVERLAP_MODERATE" for r in pathway_records),
            },
            "pathways": pathway_records,
        }
