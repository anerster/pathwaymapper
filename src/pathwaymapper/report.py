"""Structured Markdown, Landscape PDF & CSV report generator for PathwayMapper Version 2 (v2.2 Native Multi-Label)."""

from __future__ import annotations

from datetime import datetime
from html import escape as html_escape
from pathlib import Path
from typing import Any

import pandas as pd

PARAMETER_GLOSSARY: list[tuple[str, str, str, str, str]] = [
    (
        "Fitness",
        "Calibrated biological validity score from the 8-signal Fitness Gate (raw margins, centroid cosine, max Jaccard, GO-BP coherence, gene count, domain agreement).",
        "0.000 – 1.000",
        "Coherent Reactome-like pathway (>= CONFIDENT cutoff + domain agree -> FIT_CONFIDENT).",
        "Diffuse, multi-system, or random gene list (< UNFITTABLE cutoff -> discarded).",
    ),
    (
        "W (G/N)",
        "Dynamic late-fusion weights (w_gene / w_name) for Branch 1 (genes) vs. Branch 2 (hybrid SapBERT + lexical pathway name); always sums to 1.00.",
        "0.00 – 1.00 each",
        "Higher G (1.00/0.00 if unnamed) = genes lead; higher N = pathway-name semantics & lexical patterns lead.",
        "Lower branch weight = less decisive margin gap or branch bypassed.",
    ),
    (
        "Path z",
        "Row-standardized hierarchical path margin (z_path) across all 123 Adaptive M=10 compartments (combining L1–L3 ancestor + leaf margins; Branch 1 includes prototype centroid cosine).",
        "~ -2.0 to +8.0+",
        "Compartment + ancestors stand many standard deviations above the other 122 compartments.",
        "Near 0 = average compartment; negative = worse fit than typical Reactome compartments.",
    ),
    (
        "P_fit",
        "Independent calibrated membership probability from the monotonic 2D Platt sigmoid (z_path + un-standardized raw_leaf); does not sum to 100% across compartments.",
        "0.0% – 100.0%",
        "Strong compartment membership (>= active multi-label cutoff assigns compartment; high per-branch confidence triggers Split Rescue).",
        "Weak relative or absolute fit; unlikely to belong to this compartment even if ranked #1.",
    ),
    (
        "Top1 P",
        "Fused P_fit probability of the #1 highest-ranked combined Adaptive M=10 compartment in the Executive Summary table.",
        "0.0% – 100.0%",
        "High confidence in the top fused placement (typically when both branches agree).",
        "Lower fused confidence, often due to branch disagreement (e.g., BRANCH_CONFLICT or Split Rescue).",
    ),
    (
        "M=10 Fit (z / P)",
        "Path z and P_fit of the Adaptive M=10 compartment that a listed top reference Reactome pathway belongs to.",
        "z / 0–100%",
        "Both the reference pathway and its parent M=10 compartment strongly fit the input.",
        "Local gene/name overlap with that pathway, but its broader M=10 compartment fits weakly.",
    ),
    (
        "Bio-Cos",
        "Cosine similarity vs. a Reactome pathway in Branch 1's unit-normalized bio-enriched TF-IDF space (HGNC genes + same-space STRING PPI>=850 diffusion + HGNC families + Human GO).",
        "0.000 – 1.000",
        "Strong shared biology across genes, physical interactors, paralog families, and/or GO biological processes.",
        "Little shared gene, physical-PPI, protein-family, or GO functional signature with that reference pathway.",
    ),
]


def _esc(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _fmt_pathway_table(rows: list[dict[str, Any]], sim_label: str) -> list[str]:
    lines = [
        f"| Rank | Reactome Pathway ID | Reference Pathway Name | {sim_label} | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / P_fit) |",
        "|---:|---|---|---:|---:|---|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['rank']} | `{r['ref_pathway_id']}` | {_esc(r['ref_pathway_name'])} | "
            f"{r['similarity']:.3f} | {r['gene_jaccard']:.3f} ({r['shared_genes']}) | "
            f"{_esc(r['m10_compartment'])} | L{r['m10_depth']} | "
            f"{r['m10_fit_z']:+.2f} / {r['m10_fit_prob']:.1%} |"
        )
    return lines


def _fmt_compartment_table(rows: list[dict[str, Any]], sim_label: str) -> list[str]:
    lines = [
        f"| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | P_fit (2D Platt) | Assigned | Nearest Reactome Pathway in Compartment ({sim_label}) |",
        "|---:|---|---:|---:|---:|:---:|---|",
    ]
    for r in rows:
        flag = "**YES**" if r.get("is_assigned") else "—"
        lines.append(
            f"| {r['rank']} | {_esc(r['compartment_path'])} | L{r['depth']} | "
            f"{r['path_z']:+.2f} | {r['fit_prob']:.1%} | {flag} | "
            f"`{r['nearest_ref_id']}` {_esc(r['nearest_ref_name'])} ({r['nearest_ref_sim']:.3f}) |"
        )
    return lines


def _fmt_submodules_table(submodules: list[dict[str, Any]]) -> list[str]:
    lines = [
        "| Sub-Module | Genes (n) | Member HGNC Genes | Sub-Module Fitness | Mapped Reactome Compartment (Branch 1 v2) | Depth | P_gene (2D Platt) |",
        "|---:|---:|---|---:|---|---:|---:|",
    ]
    for m in submodules:
        g_disp = ", ".join(m["genes"][:12]) + (f", ... (+{m['n_genes'] - 12} more)" if m["n_genes"] > 12 else "")
        lines.append(
            f"| Mod {m['index']} | {m['n_genes']} | `{g_disp}` | "
            f"**{m['fitness_tier']}** ({m['fitness_score']:.3f}) | "
            f"{_esc(m['compartment_path'])} | L{m['depth']} | {m['p_gene']:.1%} |"
        )
    return lines


def _mode_banner_str(result: dict[str, Any]) -> str:
    if result.get("multi_label_mode", True):
        rescue_str = "Branch-Split Rescue ON" if result.get("branch_split_rescue", True) else "Strict Fused Only"
        return f"NATIVE MULTI-LABEL (max={result.get('max_labels', 3)}, tau={result.get('label_threshold', 0.40):.2f}, {rescue_str})"
    return "SINGLE-LABEL (Top-1 Forced)"


def render_markdown_report(result: dict[str, Any]) -> str:
    """Render full human-readable Markdown report with executive summary + per-pathway Top-10 sections."""
    s = result["summary"]
    total = max(1, s["total_pathways"])
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines: list[str] = [
        "# PathwayMapper Version 2 — Automated Reactome Hierarchy Mapping Report",
        "",
        f"- **Generated**: {now}",
        f"- **Input CSV**: `{result['input_csv']}`",
        f"- **Engine Version**: `v{result.get('version', '2.2')}`",
        f"- **Architecture**: Transparent Native Multi-Label Dual-Branch Late Fusion (Branch 1: HGNC + Same-Space STRING PPI>=850 + `gene_group` + Human GO OvR `LinearSVC` + Prototype Centroid | Branch 2: 0.70 `SapBERT` PK-LoRA + 0.30 Word/Char-WB TF-IDF OvR `LinearSVC` | Monotonic 2D Platt Calibration | STRING PPI>=700 Sub-Module Decomposition | Zero black-box LLMs)",
        f"- **Assignment Mode**: `{_mode_banner_str(result)}`",
        f"- **Fitness Gate Mode**: `{'STRICT (98% cal. random TPR)' if result['strict_mode'] else 'STANDARD (95% cal. random TPR)'}` calibrated on Tier-1 Reactome-Pool random gene lists (`models/fitness_thresholds.json`)",
        "",
        "---",
        "",
        "## 1. Executive Summary",
        "",
        "| Metric | Count | Share |",
        "|---|---:|---:|",
        f"| **Total Input Pathways** | {s['total_pathways']} | 100.0% |",
        f"| **Fitted — Confident (`FIT_CONFIDENT`)** | {s['fitted_confident']} | {s['fitted_confident'] / total:.1%} |",
        f"| **Fitted — Uncertain / Review (`FIT_UNKNOWN`)** | {s['fitted_unknown_review']} | {s['fitted_unknown_review'] / total:.1%} |",
        f"| **Multi-Label Fitted (`>= 2` Compartments)** | {s['multi_label_assigned']} | {s['multi_label_assigned'] / total:.1%} |",
        f"| **Discarded — Out-of-Hierarchy (`UNFITTABLE`)** | {s['discarded_unfittable']} | {s['discarded_unfittable'] / total:.1%} |",
        f"| **Decomposed `UNFITTABLE` -> Coherent Sub-Modules** | {s.get('decomposed_unfittable_count', 0)} ({s.get('total_submodules_discovered', 0)} sub-modules) | {s.get('decomposed_unfittable_count', 0) / total:.1%} |",
        f"| Missing / Unannotated `pathway_name` (Gene-Only Fallback) | {s['missing_name_count']} | {s['missing_name_count'] / total:.1%} |",
        f"| Redundancy Alerts (`REDUNDANT_HIGH` / `OVERLAP_MODERATE`) | {s['redundant_high_count']} / {s['overlap_moderate_count']} | {(s['redundant_high_count'] + s['overlap_moderate_count']) / total:.1%} |",
        "",
        "### Summary Table — All Input Pathways",
        "",
        "| # | Input Pathway Name | Genes (HGNC) | Fitness Status | Fitness Score | Branch Agreement | Redundancy | Assigned Adaptive M=10 Compartment(s) | Top-1 P_fit | Weights (G / N) |",
        "|---:|---|---:|---|---:|---|---|---|---:|---|",
    ]

    for p in result["pathways"]:
        disp_name = _esc(p["input_name"]) if p["has_informative_name"] else "*(empty — gene-only)*"
        red = p["redundancy"]
        red_str = f"**{red['status']}** (J={red['max_jaccard']:.2f})" if red["status"] != "UNIQUE" else f"UNIQUE (J={red['max_jaccard']:.2f})"
        lines.append(
            f"| {p['index']} | {disp_name} | {p['hgnc_gene_count']}/{p['raw_gene_count']} | "
            f"**{p['fitness_tier']}** | {p['fitness_score']:.3f} | {p['agreement']} | {red_str} | "
            f"{_esc(p['assigned_compartment'])} | {p['top1_combined_prob']:.1%} | "
            f"{p['w_gene']:.2f} / {p['w_name']:.2f} |"
        )

    # Domain rollup across ALL assigned compartments of fitted pathways
    all_assigned_domains = [
        a["level1_domain"]
        for p in result["pathways"]
        if p["fitness_tier"] != "UNFITTABLE"
        for a in p["assigned_compartments"]
    ]
    if all_assigned_domains:
        fitted_domains = pd.Series(all_assigned_domains).value_counts()
        lines += [
            "",
            "### Mapped Level-1 Reactome Domain Distribution (All Assigned Compartments)",
            "",
            "| Reactome Level-1 Domain | Assigned Compartment Hits |",
            "|---|---:|",
        ]
        for dom, cnt in fitted_domains.items():
            lines.append(f"| {_esc(dom)} | {int(cnt)} |")

    lines += [
        "",
        "### Metric & Parameter Guide",
        "",
        "| Parameter | Meaning | Typical Range | Higher Value Means | Lower Value Means |",
        "|---|---|---|---|---|",
    ]
    for param, meaning, rng, high_txt, low_txt in PARAMETER_GLOSSARY:
        lines.append(f"| **`{param}`** | {meaning} | `{rng}` | {high_txt} | {low_txt} |")

    lines += [
        "",
        "---",
        "",
        f"## 2. Detailed Per-Pathway Profiles (Top-{result['top_k']} Per Branch + Adaptive M=10 Compartment Fitting)",
        "",
    ]

    for p in result["pathways"]:
        title_name = _esc(p["input_name"]) if p["has_informative_name"] else "Unannotated Gene Set (Empty Pathway Name)"
        red = p["redundancy"]
        sig = p["signals"]

        if p["fitness_tier"] == "UNFITTABLE":
            comp_block = [
                f"- **Assigned Compartments**: `DISCARDED` (top tentative: `{p['top1_compartment_path']}`, Combined Path z = `{p['top1_combined_z']:+.2f}`, P_fit = `{p['top1_combined_prob']:.1%}`)"
            ]
        else:
            comp_block = [f"- **Assigned Adaptive M=10 Compartments (`{p['assigned_count']}`)**:"]
            for a in p["assigned_compartments"]:
                b2_part = f", P_name=`{a['b2_prob']:.1%}`" if p["has_informative_name"] else ""
                comp_block.append(
                    f"  - `[{a['rank']}]` **`{a['compartment_path']}`** (`L{a['depth']}`, **`{a['provenance']}`**) — "
                    f"P_comb=`{a['comb_prob']:.1%}`, z=`{a['comb_z']:+.2f}`, P_gene=`{a['b1_prob']:.1%}`{b2_part}"
                )

        lines += [
            f"### Pathway {p['index']}: {title_name}",
            "",
            f"- **Decision**: **`{p['fitness_tier']}`** | **Fitness Score**: `{p['fitness_score']:.3f}` (cutoffs: `UNFITTABLE < {p['tau_unfit']:.3f}`, `FIT_CONFIDENT >= {p['tau_fit']:.3f}`)",
            *comp_block,
            f"- **Gene Normalization**: `{p['hgnc_gene_count']}` Approved HGNC genes matched out of `{p['raw_gene_count']}` input tokens"
            + (f" (`{p['unmapped_gene_count']}` unmapped, e.g., `{', '.join(p['unmapped_sample'])}`)" if p["unmapped_gene_count"] > 0 else " (100% matched)"),
            f"- **Branch Agreement & Weights**: `{p['agreement']}` | `w_gene = {p['w_gene']:.2f}`, `w_name = {p['w_name']:.2f}`",
            f"- **Biological Fit Signals**: `raw_leaf_margin = {sig['raw_leaf_margin']:+.2f}`, `raw_l1_margin = {sig['raw_l1_margin']:+.2f}`, `max_centroid_cos = {sig['max_centroid_cos']:.3f}`, `go_modal_share = {sig['go_modal_share']:.2f}`, `go_pairwise_jaccard = {sig['go_pairwise_jaccard']:.4f}`",
            f"- **Redundancy Check**: **`{red['status']}`** — nearest Reactome pathway: "
            + (f"`{red['nearest_pid']}` {_esc(red['nearest_name'])} (Jaccard = `{red['max_jaccard']:.3f}`, Overlap Coef = `{red['max_overlap_coef']:.3f}`, Shared = `{red['shared_genes']}` genes)" if red["nearest_pid"] else "none (0 shared genes)"),
            f"- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `{', '.join(p['b1_supporting_features']) if p['b1_supporting_features'] else 'none'}`",
            "",
        ]

        if p.get("submodules"):
            lines += [
                f"#### {p['index']}.0 Decomposed Coherent Sub-Modules (STRING Physical PPI >= 700 Louvain)",
                "",
                "> The full gene set was conservatively gated `UNFITTABLE` (multi-system/broad), but deterministic STRING physical PPI clustering decomposed it into coherent biological sub-modules mapped independently via Branch 1:",
                "",
                *_fmt_submodules_table(p["submodules"]),
                "",
            ]

        lines += [
            f"#### {p['index']}.1 Branch 1 (`gene_list`) — Top-{result['top_k']} Most Similar Reactome Pathways & M=10 Fit",
            "",
            *_fmt_pathway_table(p["top10_gene_pathways"], "Bio-Cos Sim"),
            "",
            f"#### {p['index']}.1b Branch 1 (`gene_list`) — Top-{result['top_k']} Adaptive M=10 Compartments",
            "",
            *_fmt_compartment_table(p["top10_gene_compartments"], "Bio-Cos"),
            "",
        ]

        if p["has_informative_name"]:
            lines += [
                f"#### {p['index']}.2 Branch 2 (`pathway_name`) — Top-{result['top_k']} Most Similar Reactome Pathways & M=10 Fit",
                "",
                *_fmt_pathway_table(p["top10_name_pathways"], "Name Cos Sim"),
                "",
                f"#### {p['index']}.2b Branch 2 (`pathway_name`) — Top-{result['top_k']} Adaptive M=10 Compartments",
                "",
                *_fmt_compartment_table(p["top10_name_compartments"], "Name Cos"),
                "",
            ]
        else:
            lines += [
                f"#### {p['index']}.2 Branch 2 (`pathway_name`) — Inactive",
                "",
                "> `pathway_name` was empty or generic; Branch 2 was cleanly bypassed and 100% weight (`w_gene = 1.00`) was routed to Branch 1 (`gene_list`).",
                "",
            ]

        lines += [
            f"#### {p['index']}.3 Combined Dual-Branch — Top-{result['top_k']} Most Similar Reactome Pathways & M=10 Fit",
            "",
            *_fmt_pathway_table(p["top10_combined_pathways"], "Combined Sim"),
            "",
            f"#### {p['index']}.3b Combined Dual-Branch — Top-{result['top_k']} Adaptive M=10 Compartments",
            "",
            *_fmt_compartment_table(p["top10_combined_compartments"], "Comb. Sim"),
            "",
            "---",
            "",
        ]

    return "\n".join(lines) + "\n"


def save_summary_csv(result: dict[str, Any], out_csv: Path) -> None:
    """Save machine-readable per-pathway summary table including native multi-label fields."""
    rows = []
    for p in result["pathways"]:
        assigned_paths = [a["compartment_path"] for a in p["assigned_compartments"]]
        assigned_provs = [a["provenance"] for a in p["assigned_compartments"]]
        rows.append({
            "index": p["index"],
            "pathway_name": p["input_name"],
            "raw_gene_count": p["raw_gene_count"],
            "hgnc_gene_count": p["hgnc_gene_count"],
            "fitness_tier": p["fitness_tier"],
            "fitness_score": round(p["fitness_score"], 4),
            "agreement": p["agreement"],
            "w_gene": round(p["w_gene"], 3),
            "w_name": round(p["w_name"], 3),
            "assigned_count": p["assigned_count"],
            "is_multi_label": p["is_multi_label"],
            "assigned_compartment": p["assigned_compartment"],
            "assigned_compartments_all": " | ".join(assigned_paths),
            "assigned_provenance": " | ".join(assigned_provs),
            "top1_level1_domain": p["top1_level1_domain"],
            "top1_depth": p["top1_depth"],
            "top1_combined_z": round(p["top1_combined_z"], 3),
            "top1_combined_prob": round(p["top1_combined_prob"], 4),
            "b1_top1_compartment": p["b1_top1_compartment"],
            "b1_top1_prob": round(p["b1_top1_prob"], 4),
            "b2_top1_compartment": p["b2_top1_compartment"],
            "b2_top1_prob": round(p["b2_top1_prob"], 4) if pd.notna(p["b2_top1_prob"]) else "",
            "redundancy_status": p["redundancy"]["status"],
            "max_jaccard": round(p["redundancy"]["max_jaccard"], 3),
            "nearest_reactome_id": p["redundancy"]["nearest_pid"] or "",
            "nearest_reactome_name": p["redundancy"]["nearest_name"] or "",
            "b1_supporting_features": ", ".join(p["b1_supporting_features"]),
            "submodules_count": len(p.get("submodules", [])),
            "submodules_summary": " | ".join(
                f"Mod{m['index']}({m['n_genes']}g, Fit={m['fitness_score']:.2f}, P={m['p_gene']:.0%}): {m['compartment_path']}"
                for m in p.get("submodules", [])
            ),
        })
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_csv, index=False)


def save_pdf_report(result: dict[str, Any], out_pdf: Path) -> None:
    """Render a clean, landscape publication-grade PDF report with native multi-label badges & Top-10 tables."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            KeepTogether,
            LongTable,
            PageBreak,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError as exc:
        raise RuntimeError(
            "PDF output requires 'reportlab'. Install it with: uv pip install reportlab"
        ) from exc

    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)

    page_w, page_h = landscape(A4)
    margin = 0.45 * inch
    usable_w = page_w - 2 * margin

    NAVY = colors.HexColor("#0F2942")
    TEAL = colors.HexColor("#0D9488")
    B1_HDR = colors.HexColor("#0F4C5C")
    B2_HDR = colors.HexColor("#1E3A8A")
    SUB_HDR = colors.HexColor("#0D6E6E")
    SLATE = colors.HexColor("#334E68")
    LIGHT_BG = colors.HexColor("#F8FAFC")
    CARD_BG = colors.HexColor("#F1F5F9")
    GRID = colors.HexColor("#D5DCE4")
    MUTED = colors.HexColor("#5C6B7A")

    def _lerp_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> colors.Color:
        t = max(0.0, min(1.0, float(t)))
        r = (c1[0] + (c2[0] - c1[0]) * t) / 255.0
        g = (c1[1] + (c2[1] - c1[1]) * t) / 255.0
        b = (c1[2] + (c2[2] - c1[2]) * t) / 255.0
        return colors.Color(r, g, b)

    def _heat_color(val: float, vmin: float, vmax: float, palette: str = "teal") -> colors.Color:
        """Map a numeric score into a high-legibility pastel-to-rich heatmap background color."""
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return colors.white
        t = (float(val) - vmin) / max(1e-9, vmax - vmin)
        t = max(0.0, min(1.0, t))
        if palette == "teal":
            stops = [(0.0, (248, 251, 251)), (0.35, (213, 243, 238)), (0.70, (148, 224, 212)), (1.0, (92, 202, 185))]
        elif palette == "blue":
            stops = [(0.0, (248, 250, 253)), (0.35, (220, 235, 254)), (0.70, (169, 204, 252)), (1.0, (122, 176, 250))]
        else:
            stops = [(0.0, (253, 236, 239)), (0.5, (254, 243, 199)), (1.0, (167, 243, 208))]
        for idx in range(len(stops) - 1):
            t0, c0 = stops[idx]
            t1, c1 = stops[idx + 1]
            if t <= t1:
                return _lerp_rgb(c0, c1, (t - t0) / max(1e-9, t1 - t0))
        return _lerp_rgb(stops[-1][1], stops[-1][1], 1.0)

    def _fitness_heat_color(score: float, tau_unfit: float, tau_fit: float) -> colors.Color:
        """Mode-aware 3-zone diverging heatmap color for biological fitness scores."""
        s_val = max(0.0, min(1.0, float(score)))
        if s_val < tau_unfit:
            t = s_val / max(1e-6, tau_unfit)
            return _lerp_rgb((248, 196, 208), (253, 236, 239), t)
        if s_val < tau_fit:
            t = (s_val - tau_unfit) / max(1e-6, tau_fit - tau_unfit)
            return _lerp_rgb((254, 243, 205), (252, 225, 152), 1.0 - abs(2.0 * t - 1.0) * 0.4)
        t = (s_val - tau_fit) / max(1e-6, 1.0 - tau_fit)
        return _lerp_rgb((204, 242, 224), (134, 222, 188), t)

    styles = getSampleStyleSheet()
    st_title = ParagraphStyle("PMTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=15.5, leading=19, textColor=colors.white, alignment=0, spaceAfter=2)
    st_sub = ParagraphStyle("PMSub", parent=styles["Normal"], fontName="Helvetica", fontSize=8.2, leading=10.8, textColor=colors.HexColor("#DCE6F2"))
    st_h1 = ParagraphStyle("PMH1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=NAVY, spaceBefore=8, spaceAfter=5)
    st_h2 = ParagraphStyle("PMH2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=SLATE, spaceBefore=7, spaceAfter=3)
    st_h3 = ParagraphStyle("PMH3", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=9.0, leading=11.5, textColor=NAVY, spaceBefore=6, spaceAfter=2.5, keepWithNext=True)
    st_meta = ParagraphStyle("PMMeta", parent=styles["Normal"], fontName="Helvetica", fontSize=8.0, leading=11.0, textColor=colors.HexColor("#1F2933"))
    st_kpi = ParagraphStyle("PMKpi", parent=styles["Normal"], fontName="Helvetica", fontSize=7.4, leading=13.5, alignment=1, textColor=colors.HexColor("#1F2933"))
    st_cell = ParagraphStyle("PMCell", parent=styles["Normal"], fontName="Helvetica", fontSize=7.0, leading=9.0, textColor=colors.HexColor("#1F2933"))
    st_cell_r = ParagraphStyle("PMCellR", parent=st_cell, alignment=2)
    st_cell_c = ParagraphStyle("PMCellC", parent=st_cell, alignment=1)
    st_hdr = ParagraphStyle("PMHdr", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.2, leading=9.0, textColor=colors.white)
    st_hdr_r = ParagraphStyle("PMHdrR", parent=st_hdr, alignment=2)
    st_hdr_c = ParagraphStyle("PMHdrC", parent=st_hdr, alignment=1)

    def _p(text: object, style=st_cell) -> Paragraph:
        return Paragraph(html_escape(str(text)), style)

    def _tier_html(tier: str) -> str:
        col = "#1E7E34" if tier == "FIT_CONFIDENT" else ("#B76E00" if tier == "FIT_UNKNOWN" else "#B71C1C")
        return f'<font color="{col}"><b>{html_escape(tier)}</b></font>'

    def _red_html(red: dict[str, Any]) -> str:
        st = red["status"]
        col = "#B71C1C" if st == "REDUNDANT_HIGH" else ("#B76E00" if st == "OVERLAP_MODERATE" else "#5C6B7A")
        return f'<font color="{col}"><b>{html_escape(st)}</b></font> (J={red["max_jaccard"]:.2f})'

    def _prov_html(prov: str) -> str:
        col = "#0D9488" if prov == "Gene+Name" else ("#1D4ED8" if prov == "Name-Driven" else ("#7C3AED" if prov == "Gene-Driven" else "#334E68"))
        return f'<font color="{col}"><b>[{html_escape(prov)}]</b></font>'

    def _assigned_summary_html(p: dict[str, Any]) -> str:
        if p["fitness_tier"] == "UNFITTABLE":
            base = f'<font color="#B71C1C"><b>DISCARDED</b></font> (tentative: {html_escape(p["top1_compartment_path"])})'
            subs = p.get("submodules", [])
            if subs:
                base += f'<br/><font color="#0D9488"><b>-&gt; {len(subs)} coherent sub-module(s) decomposed</b></font>'
            return base
        parts = []
        for a in p["assigned_compartments"]:
            prefix = f"<b>[{a['rank']}]</b> " if p["assigned_count"] > 1 else ""
            parts.append(f"{prefix}{html_escape(a['compartment_path'])} {_prov_html(a['provenance'])}")
        return "<br/>".join(parts)

    def _make_long_table(
        data: list[list[Any]],
        col_fracs: list[float],
        header_bg: colors.Color = NAVY,
        cell_bgs: list[tuple[int, int, colors.Color]] | None = None,
    ) -> LongTable:
        col_widths = [usable_w * f for f in col_fracs]
        tbl = LongTable(data, colWidths=col_widths, repeatRows=1)
        cmds: list[Any] = [
            ("BACKGROUND", (0, 0), (-1, 0), header_bg),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
            ("GRID", (0, 0), (-1, -1), 0.35, GRID),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]
        if cell_bgs:
            for col_i, row_i, bg_col in cell_bgs:
                cmds.append(("BACKGROUND", (col_i, row_i), (col_i, row_i), bg_col))
        tbl.setStyle(TableStyle(cmds))
        return tbl

    def _pathway_table_pdf(rows: list[dict[str, Any]], sim_label: str, header_bg: colors.Color = NAVY) -> LongTable:
        hdr = [
            Paragraph("#", st_hdr_c),
            Paragraph("Reactome ID", st_hdr),
            Paragraph("Reference Pathway Name", st_hdr),
            Paragraph(html_escape(sim_label), st_hdr_r),
            Paragraph("Jaccard (Sh.)", st_hdr_r),
            Paragraph("Adaptive M=10 Compartment", st_hdr),
            Paragraph("Depth", st_hdr_c),
            Paragraph("M=10 Fit (z / P)", st_hdr_r),
        ]
        body = [hdr]
        cell_bgs: list[tuple[int, int, colors.Color]] = []
        for row_i, r in enumerate(rows, start=1):
            body.append([
                _p(r["rank"], st_cell_c),
                _p(r["ref_pathway_id"], st_cell),
                _p(r["ref_pathway_name"], st_cell),
                Paragraph(f"<b>{r['similarity']:.3f}</b>", st_cell_r),
                _p(f"{r['gene_jaccard']:.3f} ({r['shared_genes']})", st_cell_r),
                _p(r["m10_compartment"], st_cell),
                _p(f"L{r['m10_depth']}", st_cell_c),
                Paragraph(f"{r['m10_fit_z']:+.2f} / <b>{r['m10_fit_prob']:.1%}</b>", st_cell_r),
            ])
            cell_bgs.append((3, row_i, _heat_color(r["similarity"], 0.0, 0.80, "teal")))
            cell_bgs.append((4, row_i, _heat_color(r["gene_jaccard"], 0.0, 0.50, "blue")))
            cell_bgs.append((7, row_i, _heat_color(r["m10_fit_prob"], 0.0, 0.85, "teal")))
        return _make_long_table(body, [0.03, 0.10, 0.24, 0.08, 0.09, 0.31, 0.045, 0.105], header_bg=header_bg, cell_bgs=cell_bgs)

    def _compartment_table_pdf(rows: list[dict[str, Any]], sim_label: str, header_bg: colors.Color = NAVY) -> LongTable:
        hdr = [
            Paragraph("#", st_hdr_c),
            Paragraph("Adaptive M=10 Compartment", st_hdr),
            Paragraph("Depth", st_hdr_c),
            Paragraph("Path z", st_hdr_r),
            Paragraph("P_fit", st_hdr_r),
            Paragraph("Assigned", st_hdr_c),
            Paragraph(f"Nearest Reactome Pathway in Compartment ({html_escape(sim_label)})", st_hdr),
        ]
        body = [hdr]
        cell_bgs: list[tuple[int, int, colors.Color]] = []
        for row_i, r in enumerate(rows, start=1):
            nearest = f"{r['nearest_ref_id']} — {r['nearest_ref_name']} ({r['nearest_ref_sim']:.3f})"
            asgn = Paragraph('<font color="#0D9488"><b>YES</b></font>', st_cell_c) if r.get("is_assigned") else _p("—", st_cell_c)
            body.append([
                _p(r["rank"], st_cell_c),
                _p(r["compartment_path"], st_cell),
                _p(f"L{r['depth']}", st_cell_c),
                Paragraph(f"<b>{r['path_z']:+.2f}</b>", st_cell_r),
                Paragraph(f"<b>{r['fit_prob']:.1%}</b>", st_cell_r),
                asgn,
                _p(nearest, st_cell),
            ])
            cell_bgs.append((3, row_i, _heat_color(r["path_z"], 0.0, 6.5, "blue")))
            cell_bgs.append((4, row_i, _heat_color(r["fit_prob"], 0.0, 0.85, "teal")))
            if r.get("is_assigned"):
                cell_bgs.append((5, row_i, colors.HexColor("#DCF7F2")))
        return _make_long_table(body, [0.03, 0.39, 0.045, 0.06, 0.065, 0.065, 0.345], header_bg=header_bg, cell_bgs=cell_bgs)

    def _submodules_table_pdf(submodules: list[dict[str, Any]], tau_unfit: float = 0.333, tau_fit: float = 0.944) -> LongTable:
        hdr = [
            Paragraph("Mod", st_hdr_c),
            Paragraph("Genes", st_hdr_c),
            Paragraph("Member HGNC Genes", st_hdr),
            Paragraph("Sub-Module Fitness", st_hdr),
            Paragraph("Mapped Reactome Compartment (Branch 1 v2)", st_hdr),
            Paragraph("Depth", st_hdr_c),
            Paragraph("P_gene", st_hdr_r),
        ]
        body = [hdr]
        cell_bgs: list[tuple[int, int, colors.Color]] = []
        for row_i, m in enumerate(submodules, start=1):
            g_disp = ", ".join(m["genes"][:12]) + (f", ... (+{m['n_genes'] - 12})" if m["n_genes"] > 12 else "")
            fit_cell = Paragraph(f"{_tier_html(m['fitness_tier'])} ({m['fitness_score']:.3f})", st_cell)
            body.append([
                _p(f"M{m['index']}", st_cell_c),
                _p(str(m["n_genes"]), st_cell_c),
                _p(g_disp, st_cell),
                fit_cell,
                _p(m["compartment_path"], st_cell),
                _p(f"L{m['depth']}", st_cell_c),
                Paragraph(f"<b>{m['p_gene']:.1%}</b>", st_cell_r),
            ])
            cell_bgs.append((3, row_i, _fitness_heat_color(m["fitness_score"], tau_unfit, tau_fit)))
            cell_bgs.append((6, row_i, _heat_color(m["p_gene"], 0.0, 0.85, "teal")))
        return _make_long_table(body, [0.04, 0.05, 0.28, 0.14, 0.38, 0.045, 0.065], header_bg=SUB_HDR, cell_bgs=cell_bgs)

    def _draw_footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setStrokeColor(GRID)
        canvas.setLineWidth(0.5)
        canvas.line(margin, 0.34 * inch, page_w - margin, 0.34 * inch)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(margin, 0.21 * inch, f"PathwayMapper Version 2 (v{result.get('version', '2.2')}) — Native Multi-Label Dual-Branch Reactome Report  |  Input: {Path(result['input_csv']).name}")
        canvas.drawRightString(page_w - margin, 0.21 * inch, f"Page {doc_obj.page}")
        canvas.restoreState()

    story: list[Any] = []
    s = result["summary"]
    total = max(1, s["total_pathways"])
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Header Banner
    banner_tbl = Table(
        [[
            Paragraph(f"PathwayMapper Version 2 (v{result.get('version', '2.2')}) — Native Multi-Label Reactome Mapping Report", st_title),
        ], [
            Paragraph(
                f"Generated: {now}  |  Input: {html_escape(Path(result['input_csv']).name)}  |  "
                f"Assignment: {html_escape(_mode_banner_str(result))}  |  "
                f"Fitness Gate: {'STRICT (98% TPR)' if result['strict_mode'] else 'STANDARD (95% TPR)'}",
                st_sub,
            )
        ]],
        colWidths=[usable_w],
    )
    banner_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 3.0, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
    ]))
    story.append(banner_tbl)
    story.append(Spacer(1, 8))

    # Section 1: Executive Summary (7-tile KPI bar with semantic pastel tints)
    story.append(Paragraph("1. Executive Summary", st_h1))
    kpi_data = [[
        Paragraph(f"<b>Total Input</b><br/><font size='11.5'>{s['total_pathways']}</font>", st_kpi),
        Paragraph(f"<font color='#1E7E34'><b>FIT_CONFIDENT</b></font><br/><font size='11.5' color='#1E7E34'><b>{s['fitted_confident']}</b></font> ({s['fitted_confident']/total:.0%})", st_kpi),
        Paragraph(f"<font color='#B76E00'><b>FIT_UNKNOWN</b></font><br/><font size='11.5' color='#B76E00'><b>{s['fitted_unknown_review']}</b></font> ({s['fitted_unknown_review']/total:.0%})", st_kpi),
        Paragraph(f"<font color='#0D9488'><b>MULTI-LABEL</b></font><br/><font size='11.5' color='#0D9488'><b>{s['multi_label_assigned']}</b></font> ({s['multi_label_assigned']/total:.0%})", st_kpi),
        Paragraph(f"<font color='#B71C1C'><b>UNFITTABLE</b></font><br/><font size='11.5' color='#B71C1C'><b>{s['discarded_unfittable']}</b></font> ({s['discarded_unfittable']/total:.0%})", st_kpi),
        Paragraph(f"<b>Missing Name</b><br/><font size='11.5'>{s['missing_name_count']}</font> ({s['missing_name_count']/total:.0%})", st_kpi),
        Paragraph(f"<b>Redundancy</b><br/><font size='11.5'>{s['redundant_high_count']} / {s['overlap_moderate_count']}</font> (Hi/Mod)", st_kpi),
    ]]
    kpi_tbl = Table(kpi_data, colWidths=[usable_w / 7.0] * 7)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), CARD_BG),
        ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#E8F8F2")),
        ("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#FEF7E0")),
        ("BACKGROUND", (3, 0), (3, 0), colors.HexColor("#E6F7F5")),
        ("BACKGROUND", (4, 0), (4, 0), colors.HexColor("#FDECEE")),
        ("BACKGROUND", (5, 0), (6, 0), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, GRID),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, GRID),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 8))

    # Master Summary Table (with heatmap shading on Fitness and Top1 P columns)
    story.append(Paragraph("Summary Table — All Input Pathways", st_h2))
    sum_hdr = [
        Paragraph("#", st_hdr_c),
        Paragraph("Input Pathway Name", st_hdr),
        Paragraph("Genes", st_hdr_c),
        Paragraph("Fitness Status", st_hdr),
        Paragraph("Fitness", st_hdr_r),
        Paragraph("Agreement", st_hdr),
        Paragraph("Redundancy", st_hdr),
        Paragraph("Assigned Adaptive M=10 Compartment(s)", st_hdr),
        Paragraph("Top1 P", st_hdr_r),
        Paragraph("W (G/N)", st_hdr_c),
    ]
    sum_rows = [sum_hdr]
    sum_bgs: list[tuple[int, int, colors.Color]] = []
    for row_i, p in enumerate(result["pathways"], start=1):
        disp_nm = html_escape(p["input_name"]) if p["has_informative_name"] else "<i>(empty — gene-only)</i>"
        sum_rows.append([
            _p(p["index"], st_cell_c),
            Paragraph(disp_nm, st_cell),
            _p(f"{p['hgnc_gene_count']}/{p['raw_gene_count']}", st_cell_c),
            Paragraph(_tier_html(p["fitness_tier"]), st_cell),
            Paragraph(f"<b>{p['fitness_score']:.3f}</b>", st_cell_r),
            _p(p["agreement"], st_cell),
            Paragraph(_red_html(p["redundancy"]), st_cell),
            Paragraph(_assigned_summary_html(p), st_cell),
            Paragraph(f"<b>{p['top1_combined_prob']:.1%}</b>", st_cell_r),
            _p(f"{p['w_gene']:.2f}/{p['w_name']:.2f}", st_cell_c),
        ])
        sum_bgs.append((4, row_i, _fitness_heat_color(p["fitness_score"], p["tau_unfit"], p["tau_fit"])))
        sum_bgs.append((8, row_i, _heat_color(p["top1_combined_prob"], 0.0, 0.85, "teal")))
    story.append(_make_long_table(sum_rows, [0.025, 0.145, 0.048, 0.088, 0.048, 0.132, 0.118, 0.288, 0.050, 0.058], header_bg=NAVY, cell_bgs=sum_bgs))

    all_assigned_domains = [
        a["level1_domain"]
        for p in result["pathways"]
        if p["fitness_tier"] != "UNFITTABLE"
        for a in p["assigned_compartments"]
    ]
    if all_assigned_domains:
        fitted_domains = pd.Series(all_assigned_domains).value_counts()
        dom_rows = [[Paragraph("Reactome Level-1 Domain", st_hdr), Paragraph("Assigned Hits", st_hdr_r)]]
        for dom, cnt in fitted_domains.items():
            dom_rows.append([_p(dom, st_cell), _p(int(cnt), st_cell_r)])
        story.append(KeepTogether([
            Spacer(1, 8),
            Paragraph("Mapped Level-1 Reactome Domain Distribution (All Assigned Compartments)", st_h2),
            _make_long_table(dom_rows, [0.35, 0.12]),
        ]))

    # Compact Metric & Parameter Guide right before per-pathway dossiers
    gloss_rows = [[
        Paragraph("Parameter", st_hdr),
        Paragraph("Meaning", st_hdr),
        Paragraph("Range", st_hdr_c),
        Paragraph("Higher Value Means", st_hdr),
        Paragraph("Lower Value Means", st_hdr),
    ]]
    for param, meaning, rng, high_txt, low_txt in PARAMETER_GLOSSARY:
        gloss_rows.append([
            Paragraph(f"<b>{html_escape(param)}</b>", st_cell),
            _p(meaning, st_cell),
            _p(rng, st_cell_c),
            _p(high_txt, st_cell),
            _p(low_txt, st_cell),
        ])
    # Compact Heatmap Color Legend right below Metric & Parameter Guide
    legend_data = [[
        Paragraph("<b>Score Heatmap Shading:</b>", st_cell),
        Paragraph("<b>Low</b>", st_cell_c),
        Paragraph("<b>Mid</b>", st_cell_c),
        Paragraph("<b>High (Sim / P_fit)</b>", st_cell_c),
        Paragraph("<b>Low</b>", st_cell_c),
        Paragraph("<b>Mid</b>", st_cell_c),
        Paragraph("<b>High (Path z / Jaccard)</b>", st_cell_c),
        Paragraph("<b>Unfittable</b>", st_cell_c),
        Paragraph("<b>Review Zone</b>", st_cell_c),
        Paragraph("<b>Confident Fitness</b>", st_cell_c),
    ]]
    leg_tbl = Table(
        legend_data,
        colWidths=[usable_w * f for f in [0.135, 0.06, 0.06, 0.135, 0.06, 0.06, 0.16, 0.10, 0.105, 0.125]],
    )
    leg_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), CARD_BG),
        ("BACKGROUND", (1, 0), (1, 0), _heat_color(0.05, 0.0, 1.0, "teal")),
        ("BACKGROUND", (2, 0), (2, 0), _heat_color(0.45, 0.0, 1.0, "teal")),
        ("BACKGROUND", (3, 0), (3, 0), _heat_color(0.95, 0.0, 1.0, "teal")),
        ("BACKGROUND", (4, 0), (4, 0), _heat_color(0.05, 0.0, 1.0, "blue")),
        ("BACKGROUND", (5, 0), (5, 0), _heat_color(0.45, 0.0, 1.0, "blue")),
        ("BACKGROUND", (6, 0), (6, 0), _heat_color(0.95, 0.0, 1.0, "blue")),
        ("BACKGROUND", (7, 0), (7, 0), _fitness_heat_color(0.05, 0.33, 0.88)),
        ("BACKGROUND", (8, 0), (8, 0), _fitness_heat_color(0.60, 0.33, 0.88)),
        ("BACKGROUND", (9, 0), (9, 0), _fitness_heat_color(0.98, 0.33, 0.88)),
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    story.append(KeepTogether([
        Spacer(1, 10),
        Paragraph("Metric & Parameter Guide", st_h2),
        _make_long_table(gloss_rows, [0.105, 0.305, 0.095, 0.255, 0.240]),
        Spacer(1, 6),
        leg_tbl,
    ]))

    # Section 2: Per-Pathway Profiles
    for p in result["pathways"]:
        story.append(PageBreak())
        title_nm = html_escape(p["input_name"]) if p["has_informative_name"] else "Unannotated Gene Set (Empty Pathway Name)"
        story.append(Paragraph(f"Pathway {p['index']}: {title_nm}", st_h1))

        red = p["redundancy"]
        sig = p["signals"]
        red_detail = (
            f"{html_escape(str(red['nearest_pid']))} {html_escape(str(red['nearest_name']))} "
            f"(Jaccard={red['max_jaccard']:.3f}, Overlap={red['max_overlap_coef']:.3f}, Shared={red['shared_genes']})"
            if red["nearest_pid"] else "none (0 shared genes)"
        )
        unmap_str = (
            f" ({p['unmapped_gene_count']} unmapped: {html_escape(', '.join(p['unmapped_sample']))})"
            if p["unmapped_gene_count"] > 0 else " (100% matched)"
        )
        b1_ev = html_escape(", ".join(p["b1_supporting_features"])) if p["b1_supporting_features"] else "none"

        if p["fitness_tier"] == "UNFITTABLE":
            assigned_meta_html = (
                f"<b>Assigned Compartments:</b> <font color='#B71C1C'><b>DISCARDED</b></font> "
                f"(top tentative: {html_escape(p['top1_compartment_path'])}, z={p['top1_combined_z']:+.2f}, P_fit={p['top1_combined_prob']:.1%})"
            )
        else:
            ac_lines = []
            for a in p["assigned_compartments"]:
                b2_s = f", P_name={a['b2_prob']:.1%}" if p["has_informative_name"] else ""
                ac_lines.append(
                    f"&nbsp;&nbsp;<b>[{a['rank']}]</b> {html_escape(a['compartment_path'])} (L{a['depth']}) "
                    f"{_prov_html(a['provenance'])} — P_comb={a['comb_prob']:.1%}, z={a['comb_z']:+.2f}, P_gene={a['b1_prob']:.1%}{b2_s}"
                )
            assigned_meta_html = f"<b>Assigned Adaptive M=10 Compartments ({p['assigned_count']}):</b><br/>" + "<br/>".join(ac_lines)

        meta_html = (
            f"<b>Decision:</b> {_tier_html(p['fitness_tier'])} &nbsp;|&nbsp; "
            f"<b>Fitness Score:</b> {p['fitness_score']:.3f} (UNFITTABLE &lt; {p['tau_unfit']:.3f}, CONFIDENT &gt;= {p['tau_fit']:.3f}) &nbsp;|&nbsp; "
            f"<b>Agreement:</b> {html_escape(p['agreement'])} &nbsp;|&nbsp; "
            f"<b>Weights:</b> w_gene={p['w_gene']:.2f}, w_name={p['w_name']:.2f}<br/>"
            f"{assigned_meta_html}<br/>"
            f"<b>HGNC Genes:</b> {p['hgnc_gene_count']}/{p['raw_gene_count']}{unmap_str} &nbsp;|&nbsp; "
            f"<b>Signals:</b> raw_leaf={sig['raw_leaf_margin']:+.2f}, raw_l1={sig['raw_l1_margin']:+.2f}, "
            f"cent_cos={sig['max_centroid_cos']:.3f}, go_modal={sig['go_modal_share']:.2f}, go_pwJ={sig['go_pairwise_jaccard']:.4f}<br/>"
            f"<b>Redundancy:</b> {_red_html(red)} — {red_detail}<br/>"
            f"<b>Top Branch 1 Evidence:</b> {b1_ev}"
        )
        tier_accent = (
            colors.HexColor("#0D9488")
            if p["fitness_tier"] == "FIT_CONFIDENT"
            else (colors.HexColor("#D97706") if p["fitness_tier"] == "FIT_UNKNOWN" else colors.HexColor("#E11D48"))
        )
        tier_bg = (
            colors.HexColor("#F0FAF6")
            if p["fitness_tier"] == "FIT_CONFIDENT"
            else (colors.HexColor("#FFFBF0") if p["fitness_tier"] == "FIT_UNKNOWN" else colors.HexColor("#FFF5F6"))
        )
        meta_tbl = Table([[Paragraph(meta_html, st_meta)]], colWidths=[usable_w])
        meta_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), tier_bg),
            ("BOX", (0, 0), (-1, -1), 0.6, GRID),
            ("LINEBEFORE", (0, 0), (0, -1), 4.0, tier_accent),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(meta_tbl)
        story.append(Spacer(1, 5))

        if p.get("submodules"):
            story.append(
                Paragraph(
                    f"{p['index']}.0 Decomposed Coherent Sub-Modules (STRING Physical PPI >= 700 Louvain — {len(p['submodules'])} modules recovered)",
                    st_h3,
                )
            )
            story.append(_submodules_table_pdf(p["submodules"]))
            story.append(Spacer(1, 4))

        k = result["top_k"]
        story.append(Paragraph(f"{p['index']}.1 Branch 1 (gene_list) — Top-{k} Most Similar Reactome Pathways & M=10 Fit", st_h3))
        story.append(_pathway_table_pdf(p["top10_gene_pathways"], "Bio-Cos", header_bg=B1_HDR))
        story.append(Paragraph(f"{p['index']}.1b Branch 1 (gene_list) — Top-{k} Adaptive M=10 Compartments", st_h3))
        story.append(_compartment_table_pdf(p["top10_gene_compartments"], "Bio-Cos", header_bg=B1_HDR))

        if p["has_informative_name"]:
            story.append(Paragraph(f"{p['index']}.2 Branch 2 (pathway_name) — Top-{k} Most Similar Reactome Pathways & M=10 Fit", st_h3))
            story.append(_pathway_table_pdf(p["top10_name_pathways"], "Name Cos", header_bg=B2_HDR))
            story.append(Paragraph(f"{p['index']}.2b Branch 2 (pathway_name) — Top-{k} Adaptive M=10 Compartments", st_h3))
            story.append(_compartment_table_pdf(p["top10_name_compartments"], "Name Cos", header_bg=B2_HDR))
        else:
            story.append(Paragraph(f"{p['index']}.2 Branch 2 (pathway_name) — Inactive (Gene-Only Fallback, w_gene = 1.00)", st_h3))

        story.append(Paragraph(f"{p['index']}.3 Combined Dual-Branch — Top-{k} Most Similar Reactome Pathways & M=10 Fit", st_h3))
        story.append(_pathway_table_pdf(p["top10_combined_pathways"], "Comb. Sim", header_bg=NAVY))
        story.append(Paragraph(f"{p['index']}.3b Combined Dual-Branch — Top-{k} Adaptive M=10 Compartments", st_h3))
        story.append(_compartment_table_pdf(p["top10_combined_compartments"], "Comb. Sim", header_bg=NAVY))

    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=landscape(A4),
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=0.48 * inch,
        title="PathwayMapper Version 2 — Native Multi-Label Reactome Hierarchy Mapping Report",
        author="PathwayMapper",
    )
    doc.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
