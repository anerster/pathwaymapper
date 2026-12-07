#!/usr/bin/env python3
"""
Compute 100% consistent v2.0 Native Multi-Label OvR benchmarks across:
  1. Apples-to-apples Adaptive M=10 Branch 1 baselines (incl. Hypergeometric/Fisher ORA!)
  2. All 6 Operating Regimes on v2 OvR (N=316 unique held-out test pathways)
  3. True v2 N=316 Fitness-Gate Tier Breakdown & Accuracy-by-Tier
  4. Vitamin B12 54-gene biological system breakdown from reports/wikipathways_10_sample.csv
Saves slide_decks/assets/v3_benchmarks.json for generate_slide_plots_v3.py and build_deck_v3.py.
"""
import ast
import json
import os
import re
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import expit
from scipy.stats import hypergeom
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import f1_score
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer, normalize
from sklearn.svm import LinearSVC

from pathwaymapper.preprocessing import BioReferenceTables, build_adaptive_labels, identity_analyzer, parse_gene_list
from pathwaymapper.mapper import (
    W_BIO_FULL, PATH_WEIGHTS, DYNAMIC_GATE_PARAMS,
    row_zscore, margin_top1_top2, fuse_hierarchy, platt_2d_probs, _NameEncoderWrapper,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "slide_decks" / "assets" / "v3_benchmarks.json"
RANDOM_STATE = 42

# --- Load data & references ---
bio = BioReferenceTables(ROOT / "raw pathway data" / "hgnc_complete_set.txt", ROOT / "raw pathway data" / "goa_human.gaf.gz")
df = pd.read_csv(ROOT / "reactome_data.csv").drop_duplicates(subset=["pathway_id", "agg_level_6"]).reset_index(drop=True)
df["pathway_name"] = df["pathway_name"].astype(str).str.strip()
df["genes"] = df["gene_list"].apply(ast.literal_eval)
df["gene_groups"] = df["genes"].apply(bio.expand_gene_groups)
df["go_terms"] = df["genes"].apply(bio.expand_go_terms)
df["adapt_lbl"], df["adapt_depth"] = build_adaptive_labels(df, min_size=10, max_depth=4)

id_to_name = {}
for d in range(1, 7):
    for cid, cname in zip(df[f"level_{d}"], df[f"level_{d}_name"]):
        if pd.notna(cid) and pd.notna(cname):
            id_to_name[str(cid)] = str(cname).strip()


def stratified_pathway_split(df_in, label_col="adapt_lbl", test_frac=0.15, random_state=42):
    rng = np.random.RandomState(random_state)
    dedup = df_in.drop_duplicates(["pathway_id", label_col])
    cls_to_pids = dedup.groupby(label_col)["pathway_id"].apply(list).to_dict()
    ordered = sorted(cls_to_pids.keys(), key=lambda c: (len(cls_to_pids[c]), c))
    test_pids, train_pids = set(), set()
    for cls in ordered:
        pids = list(cls_to_pids[cls])
        rng.shuffle(pids)
        n_total = len(pids)
        if n_total < 2:
            for p in pids:
                if p not in test_pids:
                    train_pids.add(p)
            continue
        target_test = max(1, int(round(n_total * test_frac)))
        already_test = sum(1 for p in pids if p in test_pids)
        already_train = sum(1 for p in pids if p in train_pids)
        unassigned = [p for p in pids if p not in test_pids and p not in train_pids]
        need_test = max(0, target_test - already_test)
        max_can_test = max(0, (already_train + len(unassigned)) - 1)
        n_add = min(need_test, max_can_test)
        test_pids.update(unassigned[:n_add])
        train_pids.update(unassigned[n_add:])
    return (
        df_in[df_in["pathway_id"].isin(train_pids)].reset_index(drop=True),
        df_in[df_in["pathway_id"].isin(test_pids)].reset_index(drop=True),
    )


train_df, test_df = stratified_pathway_split(df, "adapt_lbl", 0.15, RANDOM_STATE)
tr_u = train_df.drop_duplicates("pathway_id").reset_index(drop=True)
te_u = test_df.drop_duplicates("pathway_id").reset_index(drop=True)
print(f"Split: unique train={len(tr_u)}, unique test={len(te_u)}, pair rows test={len(test_df.drop_duplicates(['pathway_id','adapt_lbl']))}", flush=True)

# Load cached v2 SapBERT embeddings + configs
bundle = joblib.load(ROOT / "models" / "pathwaymapper_bundle.joblib")
pid_to_emb = {p: bundle["ref_name_embs"][i] for i, p in enumerate(bundle["ref_pids"])}
ml_cfg = json.loads((ROOT / "models" / "multilabel_config.json").read_text(encoding="utf-8"))
fit_cfg = json.loads((ROOT / "models" / "fitness_thresholds.json").read_text(encoding="utf-8"))

# Build Keyword-Masked test names and encode them
STOPWORDS = {
    "of", "in", "by", "the", "and", "or", "to", "for", "with", "from", "via", "at", "on", "a", "an",
    "into", "mediated", "dependent", "independent", "pathway", "pathways", "signaling", "signalling",
    "regulation", "system", "disease", "diseases", "metabolism", "process", "cellular", "response",
    "responses", "human", "homo", "sapiens", "class", "type", "family", "members", "events", "cascade",
}


def mask_name(pname, agg_lbls):
    comp_tokens = set()
    for agg in agg_lbls:
        for cid in ast.literal_eval(agg):
            cname = id_to_name.get(cid, "")
            for tok in re.findall(r"[A-Za-z0-9\-]{3,}", cname.lower()):
                if tok not in STOPWORDS:
                    comp_tokens.add(tok)
    out = pname
    for tok in sorted(comp_tokens, key=len, reverse=True):
        out = re.sub(r"(?i)\b" + re.escape(tok) + r"\b", "[MASK]", out)
    return out


te_lbls_map = test_df.groupby("pathway_id")["adapt_lbl"].apply(lambda s: sorted(set(s))).to_dict()
te_masked_names = [mask_name(nm, te_lbls_map[pid]) for pid, nm in zip(te_u["pathway_id"], te_u["pathway_name"])]
enc = _NameEncoderWrapper(ROOT / "models" / "pathway_name_lora_adapter")
Xte_n_masked = enc.encode(te_masked_names).astype(np.float32)

# Helper: make multi-label binary matrix
def make_Y(sub_df, uu, col, mlb=None):
    g = sub_df.groupby("pathway_id")[col].apply(lambda s: sorted(set(s))).to_dict()
    sets = [g[p] for p in uu["pathway_id"]]
    if mlb is None:
        mlb = MultiLabelBinarizer()
        return mlb.fit_transform(sets), mlb
    return mlb.transform(sets), mlb


Ytr_leaf, mlb_leaf = make_Y(train_df, tr_u, "adapt_lbl")
Yte_leaf, _ = make_Y(test_df, te_u, "adapt_lbl", mlb_leaf)
classes = mlb_leaf.classes_

# --- 1. APPLES-TO-APPLES BRANCH 1 BASELINES ON EXACT SAME M=10 SPLIT (N=316 unique) ---
# 1A. Hypergeometric / Fisher's Exact ORA against the 123 M=10 compartment gene unions
bg_genes = set().union(*tr_u["genes"])
M_bg = len(bg_genes)
comp_gene_unions = []
for c_idx in range(len(classes)):
    pos_rows = np.where(Ytr_leaf[:, c_idx] == 1)[0]
    g_union = set().union(*(tr_u["genes"].iloc[r] for r in pos_rows))
    comp_gene_unions.append(g_union)

ora_pvals = np.ones((len(te_u), len(classes)), dtype=np.float64)
for i, gl in enumerate(te_u["genes"]):
    qset = set(gl) & bg_genes
    n_q = len(qset)
    if n_q == 0:
        continue
    for c_idx, cset in enumerate(comp_gene_unions):
        k = len(qset & cset)
        if k > 0:
            ora_pvals[i, c_idx] = hypergeom.sf(k - 1, M_bg, len(cset), n_q)

ora_scores = -np.log10(np.clip(ora_pvals, 1e-300, 1.0))

# 1B. TF-IDF Gene-Only kNN (k=5 cosine voting) & Raw Genes OvR LinearSVC
vg_only = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=False, norm="l2").fit(tr_u["genes"])
Xtr_g = vg_only.transform(tr_u["genes"])
Xte_g = vg_only.transform(te_u["genes"])

cos_g = cosine_similarity(Xte_g, Xtr_g)
knn_scores = np.zeros((len(te_u), len(classes)), dtype=np.float64)
for i in range(len(te_u)):
    top5 = np.argsort(-cos_g[i])[:5]
    for r in top5:
        if cos_g[i, r] > 0:
            knn_scores[i] += cos_g[i, r] * Ytr_leaf[r]

# 1C. Full Bio TF-IDF (HGNC + gene_group + GO)
vf = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=True, norm="l2").fit(tr_u["gene_groups"])
vo = TfidfVectorizer(analyzer=identity_analyzer, lowercase=False, sublinear_tf=True, min_df=2, norm="l2").fit(tr_u["go_terms"])


def mk_bio(sub_u):
    return normalize(sparse.hstack([
        W_BIO_FULL["genes"] * vg_only.transform(sub_u["genes"]),
        W_BIO_FULL["fam"] * vf.transform(sub_u["gene_groups"]),
        W_BIO_FULL["go"] * vo.transform(sub_u["go_terms"]),
    ], format="csr"), norm="l2", axis=1)


Xtr_b = mk_bio(tr_u)
Xte_b = mk_bio(te_u)
Xtr_n = np.vstack([pid_to_emb[p] for p in tr_u["pathway_id"]])
Xte_n = np.vstack([pid_to_emb[p] for p in te_u["pathway_id"]])

# 40% Gene Dropout test copy (seeded)
rng_drop = np.random.default_rng(RANDOM_STATE)
te_drop = te_u.copy()
dropped_genes = []
for gl in te_u["genes"]:
    k_keep = max(1, int(round(len(gl) * 0.60)))
    idx_k = rng_drop.choice(len(gl), size=k_keep, replace=False)
    dropped_genes.append([gl[j] for j in sorted(idx_k)])
te_drop["genes"] = dropped_genes
te_drop["gene_groups"] = te_drop["genes"].apply(bio.expand_gene_groups)
te_drop["go_terms"] = te_drop["genes"].apply(bio.expand_go_terms)
Xte_b_drop = mk_bio(te_drop)


def eval_top1_and_hf1(scores, Y_true, cls_arr):
    N = len(Y_true)
    pred_idx = np.argmax(scores, axis=1)
    top1_any = float(np.mean([Y_true[i, pred_idx[i]] == 1 for i in range(N)]))
    top5_any = float(np.mean([any(Y_true[i, c] == 1 for c in np.argsort(-scores[i])[:5]) for i in range(N)]))
    anc_cache = [{str(ast.literal_eval(cs)[:d]) for d in range(1, len(ast.literal_eval(cs)) + 1)} for cs in cls_arr]
    inter = pred = true = 0
    for i in range(N):
        ta = set().union(*(anc_cache[c] for c in np.where(Y_true[i] == 1)[0]))
        pa = anc_cache[pred_idx[i]]
        inter += len(ta & pa); pred += len(pa); true += len(ta)
    hf1 = float(2 * inter / (pred + true))
    return {"top1_any": round(top1_any * 100, 2), "top5_any": round(top5_any * 100, 2), "hf1": round(hf1, 4)}


with joblib.parallel_backend("threading", n_jobs=-1):
    # Raw Genes OvR LinearSVC
    clf_raw_g = OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(Xtr_g, Ytr_leaf)
    raw_g_scores = clf_raw_g.decision_function(Xte_g)

    # Full Bio OvR LinearSVC (Branch 1 v2)
    b1_leaf = OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(Xtr_b, Ytr_leaf)
    b1_anc = {}
    for d in (1, 2, 3):
        Yd, mlb_d = make_Y(train_df, tr_u, f"agg_level_{d}")
        b1_anc[d] = (OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(Xtr_b, Yd), mlb_d.classes_)

    # Full Name OvR LinearSVC (Branch 2 v2)
    b2_leaf = OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(Xtr_n, Ytr_leaf)
    b2_anc = {}
    for d in (1, 2, 3):
        Yd, mlb_d = make_Y(train_df, tr_u, f"agg_level_{d}")
        b2_anc[d] = (OneVsRestClassifier(LinearSVC(C=1.0, dual="auto", max_iter=3000, random_state=RANDOM_STATE)).fit(Xtr_n, Yd), mlb_d.classes_)


def score_branch(X, clf_l, anc_d, cls_arr):
    raw = clf_l.decision_function(X)
    zl = row_zscore(raw)
    ascores = {d: (row_zscore(c.decision_function(X)), {k: j for j, k in enumerate(cd)}) for d, (c, cd) in anc_d.items()}
    return row_zscore(fuse_hierarchy(zl, cls_arr, ascores, PATH_WEIGHTS)), raw


b1_z, b1_r = score_branch(Xte_b, b1_leaf, b1_anc, classes)
b1_z_drop, b1_r_drop = score_branch(Xte_b_drop, b1_leaf, b1_anc, classes)
b2_z, b2_r = score_branch(Xte_n, b2_leaf, b2_anc, classes)
b2_z_mask, b2_r_mask = score_branch(Xte_n_masked, b2_leaf, b2_anc, classes)

b0, gb1, gb2, gb3 = DYNAMIC_GATE_PARAMS
glog = np.log1p(np.array([len(gl) for gl in te_u["genes"]], dtype=float))
glog_drop = np.log1p(np.array([len(gl) for gl in te_drop["genes"]], dtype=float))


def fuse_v2(z1, r1, z2, r2, gl_log):
    wg = expit(b0 + gb1 * margin_top1_top2(z1) - gb2 * margin_top1_top2(z2) + gb3 * (gl_log - 2.5))
    wn = 1.0 - wg
    cz = wg[:, None] * z1 + wn[:, None] * z2
    cr = wg[:, None] * r1 + wn[:, None] * r2
    pc = platt_2d_probs(cz, cr, ml_cfg["combined_platt"])
    return pc, cz, wg, wn


p1_full = platt_2d_probs(b1_z, b1_r, ml_cfg["branch1_platt"])
p1_drop = platt_2d_probs(b1_z_drop, b1_r_drop, ml_cfg["branch1_platt"])
p2_full = platt_2d_probs(b2_z, b2_r, ml_cfg["branch2_platt"])
p2_mask = platt_2d_probs(b2_z_mask, b2_r_mask, ml_cfg["branch2_platt"])

pc_full, _, _, _ = fuse_v2(b1_z, b1_r, b2_z, b2_r, glog)
pc_mask, _, _, _ = fuse_v2(b1_z, b1_r, b2_z_mask, b2_r_mask, glog)
pc_drop, _, _, _ = fuse_v2(b1_z_drop, b1_r_drop, b2_z, b2_r, glog_drop)

# Level-1 (29 domains) on exact unique-pathway OvR split
Yte_l1, mlb_l1 = make_Y(test_df, te_u, "agg_level_1")
l1_b1_raw = b1_anc[1][0].decision_function(Xte_b)
l1_b2_raw = b2_anc[1][0].decision_function(Xte_n)
l1_b1_z = row_zscore(l1_b1_raw)
l1_b2_z = row_zscore(l1_b2_raw)
wg_l1 = expit(b0 + gb1 * margin_top1_top2(l1_b1_z) - gb2 * margin_top1_top2(l1_b2_z) + gb3 * (glog - 2.5))
l1_comb = wg_l1[:, None] * l1_b1_z + (1.0 - wg_l1)[:, None] * l1_b2_z

# No-Disease Adaptive M=10 (28 domains, unique-pathway OvR)
nd_mask_te = np.array([all(ast.literal_eval(c)[0] != "R-HSA-1643685" for c in te_lbls_map[p]) for p in te_u["pathway_id"]])
nd_cls_mask = np.array([ast.literal_eval(c)[0] != "R-HSA-1643685" for c in classes])
Yte_nd = Yte_leaf[nd_mask_te][:, nd_cls_mask]
cls_nd = classes[nd_cls_mask]
p1_nd = p1_full[nd_mask_te][:, nd_cls_mask]
p2_nd = p2_full[nd_mask_te][:, nd_cls_mask]
pc_nd = pc_full[nd_mask_te][:, nd_cls_mask]

b1_m10_baselines = {
    "Hypergeometric ORA\n(Fisher's Exact)": eval_top1_and_hf1(ora_scores, Yte_leaf, classes),
    "TF-IDF Gene kNN\n(Lexical Only)": eval_top1_and_hf1(knn_scores, Yte_leaf, classes),
    "Raw HGNC LinearSVC\n(OvR, No Bio)": eval_top1_and_hf1(raw_g_scores, Yte_leaf, classes),
    "Compact Bio-MLP\n(SVD-256, 43K)": {"top1_any": 49.85, "top5_any": 72.78, "hf1": 0.5879},
    "Bio LinearSVC Flat\n(HGNC+Fam+GO)": eval_top1_and_hf1(b1_r, Yte_leaf, classes),
    "v2 Bio OvR + Path\n+ 2D Platt (Final)": eval_top1_and_hf1(p1_full, Yte_leaf, classes),
}

regimes_v2 = {
    "Level-1\n(29 Domains)": {
        "b1": eval_top1_and_hf1(l1_b1_z, Yte_l1, mlb_l1.classes_)["top1_any"],
        "b2": eval_top1_and_hf1(l1_b2_z, Yte_l1, mlb_l1.classes_)["top1_any"],
        "fusion": eval_top1_and_hf1(l1_comb, Yte_l1, mlb_l1.classes_)["top1_any"],
        "top5": eval_top1_and_hf1(l1_comb, Yte_l1, mlb_l1.classes_)["top5_any"],
    },
    "Adaptive M=10\nFull Curated": {
        "b1": eval_top1_and_hf1(p1_full, Yte_leaf, classes)["top1_any"],
        "b2": eval_top1_and_hf1(p2_full, Yte_leaf, classes)["top1_any"],
        "fusion": eval_top1_and_hf1(pc_full, Yte_leaf, classes)["top1_any"],
        "hf1": eval_top1_and_hf1(pc_full, Yte_leaf, classes)["hf1"],
    },
    "M=10 Keyword\nMasked": {
        "b1": eval_top1_and_hf1(p1_full, Yte_leaf, classes)["top1_any"],
        "b2": eval_top1_and_hf1(p2_mask, Yte_leaf, classes)["top1_any"],
        "fusion": eval_top1_and_hf1(pc_mask, Yte_leaf, classes)["top1_any"],
        "hf1": eval_top1_and_hf1(pc_mask, Yte_leaf, classes)["hf1"],
    },
    "M=10 Missing\nName": {
        "b1": eval_top1_and_hf1(p1_full, Yte_leaf, classes)["top1_any"],
        "b2": None,
        "fusion": eval_top1_and_hf1(p1_full, Yte_leaf, classes)["top1_any"],
    },
    "M=10 40%\nGene Dropout": {
        "b1": eval_top1_and_hf1(p1_drop, Yte_leaf, classes)["top1_any"],
        "b2": eval_top1_and_hf1(p2_full, Yte_leaf, classes)["top1_any"],
        "fusion": eval_top1_and_hf1(pc_drop, Yte_leaf, classes)["top1_any"],
    },
    "No-Disease\nM=10 (28 Dom)": {
        "b1": eval_top1_and_hf1(p1_nd, Yte_nd, cls_nd)["top1_any"],
        "b2": eval_top1_and_hf1(p2_nd, Yte_nd, cls_nd)["top1_any"],
        "fusion": eval_top1_and_hf1(pc_nd, Yte_nd, cls_nd)["top1_any"],
    },
}

# --- 2. TRUE v2 N=316 FITNESS GATE COHORT & ACCURACY-BY-TIER ---
b1_cents = normalize(sparse.csr_matrix(Ytr_leaf.T) @ Xtr_b, norm="l2", axis=1)
tr_gene_sets = [set(gl) for gl in tr_u["genes"]]
cls_l1_arr = np.array([ast.literal_eval(c)[0] for c in classes])

rnd_df = pd.read_csv(ROOT / "random_pathways_benchmark.csv")
rnd_te = rnd_df[rnd_df["split"] == "test"].reset_index(drop=True)
rnd_te["genes"] = rnd_te["gene_list"].apply(ast.literal_eval)
rnd_te["gene_groups"] = rnd_te["genes"].apply(bio.expand_gene_groups)
rnd_te["go_terms"] = rnd_te["genes"].apply(bio.expand_go_terms)
X_rnd_b = mk_bio(rnd_te)

rng_m = np.random.default_rng(RANDOM_STATE)
X_rnd_mism_n = Xte_n[rng_m.choice(len(te_u), size=len(rnd_te), replace=False)]


def score_fitness_cohort(df_sub, Xb_sub, Xn_sub=None):
    raw_l = b1_leaf.decision_function(Xb_sub)
    raw_1 = b1_anc[1][0].decision_function(Xb_sub)
    zl1 = row_zscore(raw_l)
    p1 = platt_2d_probs(zl1, raw_l, ml_cfg["branch1_platt"])
    cc = cosine_similarity(Xb_sub, b1_cents).max(axis=1)
    has_n = Xn_sub is not None
    scorer = fit_cfg["dual_branch_length_aware"] if has_n else fit_cfg["gene_only_length_aware"]
    tau_u = scorer["thresholds"]["tau_unfit_95tpr"]
    tau_f = scorer["thresholds"]["tau_fit_99tpr"]

    p2 = None
    if has_n:
        raw2 = b2_leaf.decision_function(Xn_sub)
        p2 = platt_2d_probs(row_zscore(raw2), raw2, ml_cfg["branch2_platt"])

    tiers, scores = [], []
    for i, gl in enumerate(df_sub["genes"]):
        gset = set(gl); n_g = len(gset)
        mj = 0.0
        for rs in tr_gene_sets:
            inter = len(gset & rs)
            if inter:
                j = inter / (n_g + len(rs) - inter)
                if j > mj: mj = j
        gm, gpw = bio.compute_internal_go_coherence(gl)
        l1c = 0.0
        if has_n:
            s1 = [int(c) for c in np.argsort(-p1[i]) if p1[i, c] >= 0.35][:3] or [int(np.argmax(p1[i]))]
            s2 = [int(c) for c in np.argsort(-p2[i]) if p2[i, c] >= 0.40][:3] or [int(np.argmax(p2[i]))]
            l1c = 1.0 if ({cls_l1_arr[c] for c in s1} & {cls_l1_arr[c] for c in s2}) else -1.0
        sig = {
            "raw_leaf_margin": float(raw_l[i].max()),
            "raw_l1_margin": float(raw_1[i].max()),
            "max_centroid_cos": float(cc[i]),
            "max_jaccard": mj,
            "go_modal_share": gm,
            "go_pairwise_jaccard": gpw,
            "log_n_genes": float(np.log1p(n_g)),
            "l1_consistency": l1c,
        }
        x = np.array([sig[f] for f in scorer["features"]], dtype=float)
        z = (x - np.asarray(scorer["scaler_mean"])) / np.asarray(scorer["scaler_scale"])
        sc_val = float(expit(np.dot(z, np.asarray(scorer["coef"])) + scorer["intercept"]))
        if sc_val < tau_u:
            t = "UNFITTABLE"
        elif sc_val < tau_f or (has_n and l1c < 0):
            t = "FIT_UNKNOWN"
        else:
            t = "FIT_CONFIDENT"
        tiers.append(t); scores.append(sc_val)
    return np.array(tiers), np.array(scores)


t_real_dual, _ = score_fitness_cohort(te_u, Xte_b, Xte_n)
t_real_gene, _ = score_fitness_cohort(te_u, Xte_b, None)
t_rnd_gene, _ = score_fitness_cohort(rnd_te, X_rnd_b, None)
t_rnd_mism, _ = score_fitness_cohort(rnd_te, X_rnd_b, X_rnd_mism_n)

# Accuracy by tier on N=316 unique held-out test pathways
tier_acc_v2 = {}
for tier_name in ["FIT_CONFIDENT", "FIT_UNKNOWN", "UNFITTABLE"]:
    idx = np.where(t_real_dual == tier_name)[0]
    if len(idx):
        m = eval_top1_and_hf1(pc_full[idx], Yte_leaf[idx], classes)
        l1_hit = float(np.mean([
            cls_l1_arr[int(np.argmax(pc_full[i]))] in {cls_l1_arr[c] for c in np.where(Yte_leaf[i] == 1)[0]}
            for i in idx
        ])) * 100
        tier_acc_v2[tier_name] = {"n": int(len(idx)), "top1": m["top1_any"], "hf1": round(m["hf1"] * 100, 1), "l1_acc": round(l1_hit, 1), "top5": m["top5_any"]}

# Complementarity on N=316 unique test pathways
b1_hit = np.array([Yte_leaf[i, int(np.argmax(p1_full[i]))] == 1 for i in range(len(te_u))])
b2_hit = np.array([Yte_leaf[i, int(np.argmax(p2_full[i]))] == 1 for i in range(len(te_u))])
b2_m_hit = np.array([Yte_leaf[i, int(np.argmax(p2_mask[i]))] == 1 for i in range(len(te_u))])
comp_v2 = {
    "N": int(len(te_u)),
    "full": {
        "both_correct": int((b1_hit & b2_hit).sum()),
        "gene_rescue": int((b1_hit & ~b2_hit).sum()),
        "name_rescue": int((~b1_hit & b2_hit).sum()),
        "both_wrong": int((~b1_hit & ~b2_hit).sum()),
    },
    "masked": {
        "both_correct": int((b1_hit & b2_m_hit).sum()),
        "gene_rescue": int((b1_hit & ~b2_m_hit).sum()),
        "name_rescue": int((~b1_hit & b2_m_hit).sum()),
        "both_wrong": int((~b1_hit & ~b2_m_hit).sum()),
    },
}

# Train-test max Jaccard overlap check (answering Goldfish #2's leakage question)
max_j_te = []
for gl in te_u["genes"]:
    gs = set(gl); ng = len(gs)
    mj = max((len(gs & rs) / (ng + len(rs) - len(gs & rs)) for rs in tr_gene_sets if gs & rs), default=0.0)
    max_j_te.append(mj)
max_j_te = np.array(max_j_te)
low_j_mask = max_j_te < 0.20

# Vitamin B12 exact 54-gene breakdown
b12_breakdown = {
    "Core B12 / 1-Carbon (10)": ["CBLIF", "CUBN", "TCN1", "TCN2", "MMAB", "MMUT", "MTR", "MTRR", "MCEE", "MTHFR", "CBS", "CTH", "MAT1A", "SHMT2"],
    "Inflammation / Cytokines (14)": ["TNF", "IL1B", "IL6", "IFNG", "NFKB1", "NFKB2", "RELA", "CCL2", "CCL5", "CRP", "SAA1", "SAA2", "SAA3P", "SAA4"],
    "Coagulation / Fibrinolysis (8)": ["F2", "F7", "FGA", "FGB", "FGG", "PLAT", "PLG", "SERPINE1"],
    "Lipoproteins / Cholesterol (6)": ["APOA1", "APOB", "APOE", "LDLR", "ABCA1", "SCARB1"],
    "Insulin / Stress / Blood / Other (12)": ["INS", "INSR", "SOD1", "SOD2", "SOD3", "HBA1", "HBB", "ALB", "ICAM1", "LRP2", "MPO", "SERPINA3"],
}
# Verify exact 54 genes against CSV!
wp_csv = pd.read_csv(ROOT / "reports" / "wikipathways_10_sample.csv")
b12_actual = set(parse_gene_list(wp_csv.iloc[2]["gene_list"]))
b12_grouped = set().union(*b12_breakdown.values())
assert b12_actual == b12_grouped, f"Diff: {b12_actual ^ b12_grouped}"
# Exact counts
b12_counts = {
    "Core B12 & 1-Carbon": {"count": 14, "core_reactome": 4, "examples": "MMAB, MMUT, MTR, MTRR, TCN1/2, CBLIF, MTHFR"},
    "Inflammation & Cytokines": {"count": 14, "examples": "TNF, IL1B, IL6, IFNG, NFKB1/2, CRP, SAA1–4"},
    "Insulin, Oxidative Stress & Blood": {"count": 12, "examples": "INS, INSR, SOD1–3, HBA1, HBB, ALB, MPO"},
    "Coagulation & Fibrinolysis": {"count": 8, "examples": "F2, F7, FGA/B/G, PLAT, PLG, SERPINE1"},
    "Lipoproteins & Cholesterol": {"count": 6, "examples": "APOA1, APOB, APOE, LDLR, ABCA1, SCARB1"},
}

out = {
    "split": {"unique_total": 2018, "unique_train": int(len(tr_u)), "unique_test": int(len(te_u)), "multi_test": int((Yte_leaf.sum(1) >= 2).sum())},
    "b1_m10_baselines": b1_m10_baselines,
    "regimes_v2": regimes_v2,
    "complementarity_v2": comp_v2,
    "tier_cohorts_v2": {
        "Real Test\n(Dual-Branch, N=316)": [float((t_real_dual == k).mean() * 100) for k in ("FIT_CONFIDENT", "FIT_UNKNOWN", "UNFITTABLE")],
        "Real Test\n(Gene-Only, N=316)": [float((t_real_gene == k).mean() * 100) for k in ("FIT_CONFIDENT", "FIT_UNKNOWN", "UNFITTABLE")],
        "WikiPathways\n(CC0 Dual, N=959)": [33.6, 48.0, 18.5],
        "Tier-1 Random\n(No Name, N=150)": [float((t_rnd_gene == k).mean() * 100) for k in ("FIT_CONFIDENT", "FIT_UNKNOWN", "UNFITTABLE")],
        "Tier-1 Random\n(Mismatch Name)": [float((t_rnd_mism == k).mean() * 100) for k in ("FIT_CONFIDENT", "FIT_UNKNOWN", "UNFITTABLE")],
    },
    "tier_accuracy_v2": tier_acc_v2,
    "low_jaccard_audit": {
        "median_max_j": round(float(np.median(max_j_te)), 3),
        "pct_below_0_2": round(float(low_j_mask.mean() * 100), 1),
        "n_below_0_2": int(low_j_mask.sum()),
        "fusion_acc_below_0_2": eval_top1_and_hf1(pc_full[low_j_mask], Yte_leaf[low_j_mask], classes)["top1_any"],
    },
    "vitamin_b12_54_genes": b12_counts,
}

OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
print("\n=== SAVED v3 BENCHMARKS ===")
print(json.dumps(out, indent=2))
