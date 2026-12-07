#!/usr/bin/env python3
"""
Generate publication-quality matplotlib & seaborn plots for the PathwayMapper slide deck.
All values match verified notebook benchmarks and reports/wikipathways_10_sample_summary.csv.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
import matplotlib.pyplot as plt
import seaborn as sns

# Palette matching PathwayMapper presentation theme
NAVY = "#0F2942"
TEAL = "#0D9488"
BLUE = "#2563EB"
AMBER = "#D97706"
CORAL = "#E11D48"
SLATE = "#64748B"
LIGHT_SLATE = "#CBD5E1"
BG_WHITE = "#FFFFFF"

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "slide_decks" / "assets" / "custom_plots"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="talk")
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 1.0,
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.alpha": 0.7,
    "figure.facecolor": BG_WHITE,
    "axes.facecolor": BG_WHITE,
    "text.color": NAVY,
    "axes.labelcolor": NAVY,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
})


def make_plot_1_abandoned_b1():
    """Branch 1 (gene_list) progression: abandoned baselines vs final Adaptive M=10 Path Fusion."""
    data = [
        ("Raw 4L-MLP (2.36M params)\n[Abandoned: Overfit]", 43.6, 19.5, "Abandoned"),
        ("TF-IDF Cosine (kNN)\n[Abandoned: Lexical]", 43.6, 27.4, "Abandoned"),
        ("Okapi BM25 (kNN)\n[Abandoned: Lexical]", 46.3, 27.1, "Abandoned"),
        ("Raw LinearSVC\n[Baseline: Flat L4]", 50.3, 32.5, "Baseline"),
        ("Compact Bio-MLP (43K)\n[Abandoned: <SVC]", 54.9, 32.2, "Abandoned"),
        ("Bio LinearSVC (Genes+Fam+GO)\n[Flat L4, 538 cls]", 59.2, 38.0, "Intermediate"),
        ("Final: Bio LinearSVC\n+ Adaptive M=10 Path Fusion", 65.0, 54.1, "Adopted"),
    ]
    df = pd.DataFrame(data, columns=["Model", "L1_Acc", "Deep_Acc", "Status"])

    fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=300)
    y = np.arange(len(df))
    h = 0.36

    l1_colors = [
        "#94A3B8" if s == "Abandoned" else ("#64748B" if s == "Baseline" else ("#3B82F6" if s == "Intermediate" else NAVY))
        for s in df["Status"]
    ]
    deep_colors = [
        "#FDA4AF" if s == "Abandoned" else ("#F59E0B" if s == "Baseline" else ("#14B8A6" if s == "Intermediate" else TEAL))
        for s in df["Status"]
    ]

    bars1 = ax.barh(y + h / 2, df["L1_Acc"], height=h, color=l1_colors, edgecolor="none", label="Top-Level Domain (agg_level_1, 29 cls)")
    bars2 = ax.barh(y - h / 2, df["Deep_Acc"], height=h, color=deep_colors, edgecolor="none", label="Deep Target (agg_level_4 -> Adaptive M=10)")

    for b in bars1:
        w = b.get_width()
        ax.text(w + 0.9, b.get_y() + b.get_height() / 2, f"{w:.1f}%", va="center", ha="left", fontsize=10.5, fontweight="bold", color=NAVY)
    for idx, b in enumerate(bars2):
        w = b.get_width()
        suffix = "  (M=10, 123 cls)" if idx == len(df) - 1 else ""
        c = TEAL if idx == len(df) - 1 else "#475569"
        ax.text(w + 0.9, b.get_y() + b.get_height() / 2, f"{w:.1f}%{suffix}", va="center", ha="left", fontsize=10.5, fontweight="bold", color=c)

    ax.set_yticks(y)
    ax.set_yticklabels(df["Model"], fontsize=10.5)
    ax.set_xlim(0, 82)
    ax.set_xlabel("Held-Out Test Exact Accuracy (%)", fontsize=12, fontweight="bold", labelpad=8)
    ax.set_title("Branch 1 (gene_list Only): Abandoned Baselines vs. Final Architecture", fontsize=14, fontweight="bold", pad=30, loc="left")
    legend_handles = [
        Patch(facecolor=NAVY, label="Top-Level Domain (agg_level_1, 29 cls)"),
        Patch(facecolor=TEAL, label="Deep Target (agg_level_4 -> Adaptive M=10)"),
        Patch(facecolor="#94A3B8", label="Abandoned Baseline"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(0.0, 1.10), ncol=3, frameon=False, fontsize=9.8)
    sns.despine(left=False, bottom=False)
    plt.tight_layout()
    fig.savefig(OUT_DIR / "plot_1_abandoned_b1_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_plot_2_branch2_encoders():
    """Branch 2 (pathway_name) comparison: normal vs keyword-masked hF1 + Zero-Shot LoRA jump."""
    enc_df = pd.DataFrame([
        ("BGE-small\n(General)", 0.759, 0.637),
        ("Lexical TF-IDF\n(word+char)", 0.772, 0.720),
        ("PubMedBERT\n(Frozen)", 0.809, 0.741),
        ("SapBERT\n(Frozen)", 0.830, 0.741),
        ("SapBERT +\nPK-LoRA (Ep6)", 0.837, 0.754),
    ], columns=["Encoder", "Full_hF1", "Masked_hF1"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300, gridspec_kw={"width_ratios": [1.55, 1.0]})

    # Left: Full vs Masked hF1
    x = np.arange(len(enc_df))
    w = 0.36
    b1 = ax1.bar(x - w / 2, enc_df["Full_hF1"] * 100, width=w, color=[SLATE, SLATE, BLUE, BLUE, NAVY], label="Full Curated Names")
    b2 = ax1.bar(x + w / 2, enc_df["Masked_hF1"] * 100, width=w, color=[CORAL, "#94A3B8", "#60A5FA", "#2DD4BF", TEAL], label="Keyword-Masked Stress Test")

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.9, f"{h:.1f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=NAVY)
    for i, bar in enumerate(b2):
        h = bar.get_height()
        c = CORAL if i == 0 else (TEAL if i == len(enc_df) - 1 else "#334155")
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.9, f"{h:.1f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=c)

    ax1.set_xticks(x)
    ax1.set_xticklabels(enc_df["Encoder"], fontsize=9.5)
    ax1.set_ylim(50, 92)
    ax1.set_ylabel("Hierarchical Tree F1 (hF1 × 100)", fontsize=11, fontweight="bold")
    ax1.set_title("Adaptive M=10 Tree hF1: Full vs. Keyword-Masked", fontsize=12.5, fontweight="bold", loc="left", pad=28)
    ax1.legend(
        handles=[
            Patch(facecolor=NAVY, label="Full Curated Names"),
            Patch(facecolor=TEAL, label="Keyword-Masked (Best)"),
            Patch(facecolor=CORAL, label="General-Domain Collapse"),
        ],
        loc="upper left", bbox_to_anchor=(0.0, 1.11), ncol=3, frameon=False, fontsize=9.0,
    )

    # Right: Zero-Shot Alignment Jump from PK-LoRA
    zs_df = pd.DataFrame([
        ("Level-1\n(29 domains)", 24.38, 52.19),
        ("Adaptive M=10\n(123 comp.)", 37.31, 48.01),
    ], columns=["Target", "Frozen", "LoRA"])

    x2 = np.arange(len(zs_df))
    w2 = 0.34
    z1 = ax2.bar(x2 - w2 / 2, zs_df["Frozen"], width=w2, color="#94A3B8", label="SapBERT Frozen")
    z2 = ax2.bar(x2 + w2 / 2, zs_df["LoRA"], width=w2, color=TEAL, label="SapBERT + PK-LoRA")

    for bar in z1:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.1, f"{h:.1f}%", ha="center", va="bottom", fontsize=10, fontweight="bold", color="#475569")
    for idx, bar in enumerate(z2):
        h = bar.get_height()
        gain = zs_df["LoRA"].iloc[idx] - zs_df["Frozen"].iloc[idx]
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.1, f"{h:.1f}%\n(+{gain:.1f}%)", ha="center", va="bottom", fontsize=10, fontweight="bold", color=TEAL)

    ax2.set_xticks(x2)
    ax2.set_xticklabels(zs_df["Target"], fontsize=10.5)
    ax2.set_ylim(0, 66)
    ax2.set_ylabel("Zero-Shot Exact Accuracy (%)", fontsize=11, fontweight="bold")
    ax2.set_title("Zero-Shot Hierarchy Alignment", fontsize=12.5, fontweight="bold", loc="left", pad=28)
    ax2.legend(loc="upper left", bbox_to_anchor=(0.0, 1.11), ncol=2, frameon=False, fontsize=9.2)

    sns.despine()
    plt.tight_layout(w_pad=2.2)
    fig.savefig(OUT_DIR / "plot_2_branch2_encoders_masked.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_plot_3_master_fusion():
    """Master Dual-Branch Fusion Benchmark across all 6 operating regimes."""
    regimes = [
        ("Level-1\n(29 Domains)", 65.00, 86.25, 87.81, "+1.6%"),
        ("Adaptive M=10\nFull Curated", 54.13, 72.78, 76.45, "+3.7%"),
        ("M=10 Keyword\nMasked", 54.13, 63.61, 70.64, "+7.0%"),
        ("M=10 Missing\nName", 54.13, np.nan, 54.13, "Auto B1"),
        ("M=10 40%\nGene Dropout", 52.29, 72.78, 77.06, "+4.3%"),
        ("No-Disease\nM=10 (28 Dom)", 50.42, 71.19, 74.58, "+3.4%"),
    ]
    df = pd.DataFrame(regimes, columns=["Regime", "B1", "B2", "Fusion", "Gain"])

    fig, ax = plt.subplots(figsize=(11.8, 5.0), dpi=300)
    x = np.arange(len(df))
    w = 0.26

    bars_b1 = ax.bar(x - w, df["B1"], width=w, color="#64748B", label="Branch 1 Only (gene_list: HGNC+Fam+GO)")
    b2_vals = df["B2"].fillna(0)
    bars_b2 = ax.bar(x, b2_vals, width=w, color=BLUE, label="Branch 2 Only (pathway_name: SapBERT PK-LoRA)")
    bars_fu = ax.bar(x + w, df["Fusion"], width=w, color=TEAL, label="Dual-Branch Late Fusion")

    for i, bar in enumerate(bars_b1):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f}", ha="center", va="bottom", fontsize=9, color="#475569", fontweight="bold")
    for i, bar in enumerate(bars_b2):
        if pd.isna(df["B2"].iloc[i]):
            ax.text(bar.get_x() + bar.get_width() / 2, 3.0, "N/A", ha="center", va="bottom", fontsize=8.5, color="#94A3B8", style="italic")
        else:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f}", ha="center", va="bottom", fontsize=9, color=BLUE, fontweight="bold")
    for i, bar in enumerate(bars_fu):
        h = bar.get_height()
        gain = df["Gain"].iloc[i]
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", va="bottom", fontsize=9.5, color=NAVY, fontweight="bold")
        ax.text(
            bar.get_x() + bar.get_width() / 2, h + 6.2, gain,
            ha="center", va="bottom", fontsize=8.5, fontweight="bold",
            color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.22", facecolor=TEAL if "+" in gain else NAVY, edgecolor="none"),
        )

    ax.set_xticks(x)
    ax.set_xticklabels(df["Regime"], fontsize=10)
    ax.set_ylim(0, 104)
    ax.set_ylabel("Held-Out Exact Accuracy (%)", fontsize=11.5, fontweight="bold")
    ax.set_title("Dual-Branch Late Fusion Outperforms Every Single Branch Across All Operating Regimes", fontsize=13.5, fontweight="bold", loc="left", pad=30)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.10), ncol=3, frameon=False, fontsize=9.8)
    sns.despine()
    plt.tight_layout()
    fig.savefig(OUT_DIR / "plot_3_master_fusion_regimes.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_plot_4_wiki10_demo():
    """Data-driven chart loaded directly from reports/wikipathways_10_sample_summary.csv."""
    csv_path = ROOT / "reports" / "wikipathways_10_sample_summary.csv"
    df = pd.read_csv(csv_path)

    short_names = {
        "4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression": "p27 regulation (tamoxifen/dex/RA)",
        "Hypothesized pathways in pathogenesis of cardiovascular disease": "Pathogenesis of cardiovascular disease",
        "Photodynamic therapy induced AP 1 survival signaling": "PDT-induced AP-1 survival signaling",
        "Cardiomyocyte signaling converging on titin": "Cardiomyocyte signaling on titin",
        "Corticotropin releasing hormone signaling": "Corticotropin releasing hormone sig.",
        "Cardiac progenitor differentiation": "Cardiac progenitor differentiation",
        "S1P receptor signal transduction": "S1P receptor signal transduction",
        "Lung pathology of COVID 19": "Lung pathology of COVID-19",
        "Vitamin B12 metabolism": "Vitamin B12 metabolism",
        "Kleefstra syndrome": "Kleefstra syndrome",
    }
    df["label"] = df["pathway_name"].map(lambda s: short_names.get(s, s))
    df = df.sort_values("fitness_score", ascending=True).reset_index(drop=True)

    tier_colors = {
        "FIT_CONFIDENT": TEAL,
        "FIT_UNKNOWN": AMBER,
        "UNFITTABLE": CORAL,
    }
    colors = [tier_colors[t] for t in df["fitness_tier"]]

    fig, ax = plt.subplots(figsize=(11.2, 5.3), dpi=300)
    y = np.arange(len(df))

    # Threshold regions
    ax.axvspan(0.0, 0.289, color="#FFE4E6", alpha=0.45, zorder=0)
    ax.axvspan(0.289, 0.890, color="#FEF3C7", alpha=0.35, zorder=0)
    ax.axvspan(0.890, 1.05, color="#CCFBF1", alpha=0.45, zorder=0)

    ax.axvline(0.289, color=CORAL, linestyle="--", linewidth=1.6, zorder=1)
    ax.axvline(0.890, color=TEAL, linestyle="--", linewidth=1.6, zorder=1)

    ax.text(0.145, 9.65, "UNFITTABLE\n(<0.289)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=CORAL)
    ax.text(0.590, 9.65, "FIT_UNKNOWN\n(Review Zone)", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#B45309")
    ax.text(0.975, 9.65, "CONFIDENT\n(>=0.890)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=TEAL)

    bars = ax.barh(y, df["fitness_score"], height=0.60, color=colors, edgecolor="none", zorder=3)

    for i, row in df.iterrows():
        score = row["fitness_score"]
        agree_tag = {
            "EXACT_AGREE": "Exact Agree",
            "SAME_DOMAIN_AGREE": "Domain Agree",
            "BRANCH_CONFLICT": "Conflict",
        }.get(row["agreement"], row["agreement"])
        red_tag = " | OVERLAP" if row["redundancy_status"] != "UNIQUE" else ""
        annot = f" {score:.3f}  ({row['hgnc_gene_count']}g | {agree_tag}{red_tag})"
        ax.text(score + 0.012, i, annot, va="center", ha="left", fontsize=9.5, fontweight="bold", color=NAVY, zorder=4)

    ax.set_yticks(y)
    ax.set_yticklabels(df["label"], fontsize=10.5, fontweight="bold")
    ax.set_xlim(0.0, 1.48)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylim(-0.6, 10.3)
    ax.set_xlabel("Calibrated Biological Fitness Score (Tier-1 Reactome-Pool Gate)", fontsize=11.5, fontweight="bold", labelpad=8)
    ax.set_title("10 Random WikiPathways (CC0 1.0): Fitness Tiers, Gene Counts & Branch Agreement", fontsize=13.5, fontweight="bold", loc="left", pad=14)
    sns.despine(left=False, bottom=False)
    plt.tight_layout()
    fig.savefig(OUT_DIR / "plot_4_wiki10_demo_overview.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_plot_5_v1_vs_v2_multilabel():
    """v1 Single-Label vs. v2 Native Multi-Label OvR comparison + WikiPathways CC0 cardinality."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7), dpi=300, gridspec_kw={"width_ratios": [1.55, 1.0]})

    metrics = [
        ("Branch 1\nTop-1", 54.13, 56.01, "+1.9%"),
        ("Branch 2\nTop-1", 72.78, 75.95, "+3.2%"),
        ("Dual-Branch\nTop-1", 75.54, 80.06, "+4.5%"),
        ("Tree hF1\n(×100)", 85.16, 86.58, "+1.4"),
        ("Multi-Branch\nRecall (|Y|>=2)", 20.00, 38.89, "+18.9%"),
    ]
    df = pd.DataFrame(metrics, columns=["Metric", "v1", "v2", "Gain"])
    x = np.arange(len(df))
    w = 0.36
    b1 = ax1.bar(x - w / 2, df["v1"], width=w, color="#94A3B8", label="v1 Single-Label (Duplicated Rows + Softmax)")
    b2 = ax1.bar(x + w / 2, df["v2"], width=w, color=TEAL, label="v2 Native Multi-Label (Unique OvR + 2D Platt)")

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}", ha="center", va="bottom", fontsize=9.2, color="#475569", fontweight="bold")
    for idx, bar in enumerate(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}", ha="center", va="bottom", fontsize=9.5, color=NAVY, fontweight="bold")
        ax1.text(
            bar.get_x() + bar.get_width() / 2, h + 6.8, df["Gain"].iloc[idx],
            ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.20", facecolor=BLUE if idx == 4 else TEAL, edgecolor="none"),
        )

    ax1.set_xticks(x)
    ax1.set_xticklabels(df["Metric"], fontsize=9.5)
    ax1.set_ylim(0, 104)
    ax1.set_ylabel("Held-Out Reactome Score (%)", fontsize=11, fontweight="bold")
    ax1.set_title("v1 Single-Label vs. v2 Native Multi-Label OvR", fontsize=12.5, fontweight="bold", loc="left", pad=28)
    ax1.legend(loc="upper left", bbox_to_anchor=(0.0, 1.12), ncol=1, frameon=False, fontsize=9.0)

    # Right: WikiPathways CC0 (N=959) cardinality
    cats = ["1 Compartment\n(Clean Single)", "2 Compartments\n(Dual-Biology)", "3 Compartments\n(Broad Cross-Cut)"]
    cnts = [866, 91, 2]
    cols = [NAVY, TEAL, BLUE]
    b3 = ax2.bar(cats, cnts, width=0.55, color=cols)
    for bar, c_val in zip(b3, cnts):
        pct = 100.0 * c_val / 959.0
        ax2.text(bar.get_x() + bar.get_width() / 2, c_val + 18, f"{c_val}\n({pct:.1f}%)",
                 ha="center", va="bottom", fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_ylim(0, 1050)
    ax2.set_ylabel("Pathways Count (WikiPathways N=959)", fontsize=10.5, fontweight="bold")
    ax2.set_title("External Multi-Label Cardinality (Mean = 1.10)", fontsize=12.2, fontweight="bold", loc="left", pad=28)
    ax2.tick_params(axis="x", labelsize=9.0)

    sns.despine()
    plt.tight_layout(w_pad=2.0)
    fig.savefig(OUT_DIR / "plot_5_v1_vs_v2_multilabel.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_plot_6_wiki10_demo_v2():
    """Data-driven v2 Multi-Label chart loaded directly from reports/wikipathways_10_sample_summary_v2.csv."""
    csv_path = ROOT / "reports" / "wikipathways_10_sample_summary_v2.csv"
    df = pd.read_csv(csv_path)

    short_names = {
        "4 hydroxytamoxifen dexamethasone and retinoic acids regulation of p27 expression": "p27 regulation (tamoxifen/dex/RA)",
        "Hypothesized pathways in pathogenesis of cardiovascular disease": "Pathogenesis of cardiovascular disease",
        "Photodynamic therapy induced AP 1 survival signaling": "PDT-induced AP-1 survival signaling",
        "Cardiomyocyte signaling converging on titin": "Cardiomyocyte signaling on titin",
        "Corticotropin releasing hormone signaling": "Corticotropin releasing hormone sig.",
        "Cardiac progenitor differentiation": "Cardiac progenitor differentiation",
        "S1P receptor signal transduction": "S1P receptor signal transduction",
        "Lung pathology of COVID 19": "Lung pathology of COVID-19",
        "Vitamin B12 metabolism": "Vitamin B12 metabolism",
        "Kleefstra syndrome": "Kleefstra syndrome",
    }
    df["label"] = df["pathway_name"].map(lambda s: short_names.get(s, s))
    df = df.sort_values("fitness_score", ascending=True).reset_index(drop=True)

    colors = []
    for _, r in df.iterrows():
        if r["fitness_tier"] == "UNFITTABLE":
            colors.append(CORAL)
        elif bool(r["is_multi_label"]):
            colors.append(BLUE)
        elif r["fitness_tier"] == "FIT_CONFIDENT":
            colors.append(TEAL)
        else:
            colors.append(AMBER)

    fig, ax = plt.subplots(figsize=(11.4, 5.2), dpi=300)
    y = np.arange(len(df))

    ax.axvspan(0.0, 0.290, color="#FFE4E6", alpha=0.45, zorder=0)
    ax.axvspan(0.290, 0.903, color="#FEF3C7", alpha=0.32, zorder=0)
    ax.axvspan(0.903, 1.05, color="#CCFBF1", alpha=0.45, zorder=0)
    ax.axvline(0.290, color=CORAL, linestyle="--", linewidth=1.5, zorder=1)
    ax.axvline(0.903, color=TEAL, linestyle="--", linewidth=1.5, zorder=1)

    ax.text(0.145, 9.62, "UNFITTABLE\n(<0.290)", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=CORAL)
    ax.text(0.596, 9.62, "FIT_UNKNOWN\n(Review Zone)", ha="center", va="bottom", fontsize=8.6, fontweight="bold", color="#B45309")
    ax.text(0.976, 9.62, "CONFIDENT\n(>=0.903)", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=TEAL)

    ax.barh(y, df["fitness_score"], height=0.60, color=colors, edgecolor="none", zorder=3)

    for i, row in df.iterrows():
        score = row["fitness_score"]
        if row["fitness_tier"] == "UNFITTABLE":
            tag = f" {score:.3f}  ({row['hgnc_gene_count']}g | DISCARDED)"
            c_txt = CORAL
        elif bool(row["is_multi_label"]):
            extra = " | OVERLAP" if row["redundancy_status"] != "UNIQUE" else ""
            tag = f" {score:.3f}  ({row['hgnc_gene_count']}g | 2 COMPARTMENTS [Split Rescue]{extra})"
            c_txt = BLUE
        else:
            agree_s = "Domain Agree" if row["agreement"] == "SAME_DOMAIN_AGREE" else "1 Comp."
            tag = f" {score:.3f}  ({row['hgnc_gene_count']}g | {agree_s})"
            c_txt = NAVY
        ax.text(score + 0.012, i, tag, va="center", ha="left", fontsize=9.2, fontweight="bold", color=c_txt, zorder=4)

    ax.set_yticks(y)
    ax.set_yticklabels(df["label"], fontsize=10.3, fontweight="bold")
    ax.set_xlim(0.0, 1.62)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylim(-0.6, 10.3)
    ax.set_xlabel("Calibrated Biological Fitness Score (v2.0 OvR Tier-1 Gate)", fontsize=11.2, fontweight="bold", labelpad=8)
    ax.set_title("10 Random WikiPathways (v2 Native Multi-Label): Fitness Tiers & Split-Rescued Dual-Biology Pathways", fontsize=12.6, fontweight="bold", loc="left", pad=36)
    ax.legend(
        handles=[
            Patch(facecolor=TEAL, label="FIT_CONFIDENT (1 Comp.)"),
            Patch(facecolor=BLUE, label="MULTI-LABEL (2 Comp. Split-Rescued)"),
            Patch(facecolor=AMBER, label="FIT_UNKNOWN (1 Comp.)"),
            Patch(facecolor=CORAL, label="UNFITTABLE (Discarded)"),
        ],
        loc="upper left", bbox_to_anchor=(0.0, 1.13), ncol=4, frameon=False, fontsize=8.8,
    )
    sns.despine(left=False, bottom=False)
    plt.tight_layout()
    fig.savefig(OUT_DIR / "plot_6_wiki10_demo_v2.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_plot_1_abandoned_b1()
    make_plot_2_branch2_encoders()
    make_plot_3_master_fusion()
    make_plot_4_wiki10_demo()
    make_plot_5_v1_vs_v2_multilabel()
    make_plot_6_wiki10_demo_v2()
    print("Generated 6 custom slide plots (v1 + v2) in:", OUT_DIR)
