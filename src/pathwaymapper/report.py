"""Structured Markdown & CSV report generator for PathwayMapper."""

from __future__ import annotations

from datetime import datetime
from html import escape as html_escape
from pathlib import Path
from typing import Any

import pandas as pd


def _esc(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _fmt_pathway_table(rows: list[dict[str, Any]], sim_label: str) -> list[str]:
    lines = [
        f"| Rank | Reactome Pathway ID | Reference Pathway Name | {sim_label} | Gene Jaccard (Shared) | Adaptive M=10 Compartment | Depth | M=10 Fit (z / Prob) |",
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
        f"| Rank | Adaptive M=10 Compartment | Depth | Path Margin (z) | Fit Prob | Nearest Reactome Pathway in Compartment ({sim_label}) |",
        "|---:|---|---:|---:|---:|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['rank']} | {_esc(r['compartment_path'])} | L{r['depth']} | "
            f"{r['path_z']:+.2f} | {r['fit_prob']:.1%} | "
            f"`{r['nearest_ref_id']}` {_esc(r['nearest_ref_name'])} ({r['nearest_ref_sim']:.3f}) |"
        )
    return lines


def render_markdown_report(result: dict[str, Any]) -> str:
    """Render full human-readable Markdown report with executive summary + per-pathway Top-10 sections."""
    s = result["summary"]
    total = max(1, s["total_pathways"])
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines: list[str] = [
        "# PathwayMapper — Automated Reactome Hierarchy Mapping Report",
        "",
        f"- **Generated**: {now}",
        f"- **Input CSV**: `{result['input_csv']}`",
        f"- **Architecture**: Transparent Dual-Branch Late Fusion (Branch 1: HGNC + `gene_group` + Human GO `LinearSVC` Path Fusion | Branch 2: `SapBERT` + Epoch-6 PK-LoRA `LinearSVC` Path Fusion | Zero black-box LLMs)",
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
        f"| **Discarded — Out-of-Hierarchy (`UNFITTABLE`)** | {s['discarded_unfittable']} | {s['discarded_unfittable'] / total:.1%} |",
        f"| Missing / Unannotated `pathway_name` (Gene-Only Fallback) | {s['missing_name_count']} | {s['missing_name_count'] / total:.1%} |",
        f"| Redundancy Alerts (`REDUNDANT_HIGH` / `OVERLAP_MODERATE`) | {s['redundant_high_count']} / {s['overlap_moderate_count']} | {(s['redundant_high_count'] + s['overlap_moderate_count']) / total:.1%} |",
        "",
        "### Summary Table — All Input Pathways",
        "",
        "| # | Input Pathway Name | Genes (HGNC) | Fitness Status | Fitness Score | Branch Agreement | Redundancy | Fitted Adaptive M=10 Compartment | Combined Fit Prob | Weights (G / N) |",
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

    # Domain rollup for fitted pathways
    fitted_domains = pd.Series([p["top1_level1_domain"] for p in result["pathways"] if p["fitness_tier"] != "UNFITTABLE"]).value_counts()
    if len(fitted_domains) > 0:
        lines += [
            "",
            "### Mapped Level-1 Reactome Domain Distribution (Fitted Pathways)",
            "",
            "| Reactome Level-1 Domain | Fitted Pathways |",
            "|---|---:|",
        ]
        for dom, cnt in fitted_domains.items():
            lines.append(f"| {_esc(dom)} | {int(cnt)} |")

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
        lines += [
            f"### Pathway {p['index']}: {title_name}",
            "",
            f"- **Decision**: **`{p['fitness_tier']}`** | **Fitness Score**: `{p['fitness_score']:.3f}` (cutoffs: `UNFITTABLE < {p['tau_unfit']:.3f}`, `FIT_CONFIDENT >= {p['tau_fit']:.3f}`)",
            f"- **Fitted Compartment (Adaptive M=10)**: `{p['assigned_compartment']}` (Combined Path z = `{p['top1_combined_z']:+.2f}`, Calibrated Fit Prob = `{p['top1_combined_prob']:.1%}`)",
            f"- **Gene Normalization**: `{p['hgnc_gene_count']}` Approved HGNC genes matched out of `{p['raw_gene_count']}` input tokens"
            + (f" (`{p['unmapped_gene_count']}` unmapped, e.g., `{', '.join(p['unmapped_sample'])}`)" if p["unmapped_gene_count"] > 0 else " (100% matched)"),
            f"- **Branch Agreement & Weights**: `{p['agreement']}` | `w_gene = {p['w_gene']:.2f}`, `w_name = {p['w_name']:.2f}`",
            f"- **Biological Fit Signals**: `raw_leaf_margin = {sig['raw_leaf_margin']:+.2f}`, `raw_l1_margin = {sig['raw_l1_margin']:+.2f}`, `max_centroid_cos = {sig['max_centroid_cos']:.3f}`, `go_modal_share = {sig['go_modal_share']:.2f}`, `go_pairwise_jaccard = {sig['go_pairwise_jaccard']:.4f}`",
            f"- **Redundancy Check**: **`{red['status']}`** — nearest Reactome pathway: "
            + (f"`{red['nearest_pid']}` {_esc(red['nearest_name'])} (Jaccard = `{red['max_jaccard']:.3f}`, Overlap Coef = `{red['max_overlap_coef']:.3f}`, Shared = `{red['shared_genes']}` genes)" if red["nearest_pid"] else "none (0 shared genes)"),
            f"- **Top Branch 1 Supporting Evidence (Genes / HGNC Families / GO)**: `{', '.join(p['b1_supporting_features']) if p['b1_supporting_features'] else 'none'}`",
            "",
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
    """Save machine-readable per-pathway summary table."""
    rows = []
    for p in result["pathways"]:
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
            "assigned_compartment": p["assigned_compartment"],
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
        })
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_csv, index=False)


def save_pdf_report(result: dict[str, Any], out_pdf: Path) -> None:
    """Render a clean, landscape publication-grade PDF report with wrapped tables and per-pathway Top-10 sections."""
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

    NAVY = colors.HexColor("#1B365D")
    SLATE = colors.HexColor("#334E68")
    LIGHT_BG = colors.HexColor("#F4F7FA")
    CARD_BG = colors.HexColor("#EEF3F8")
    GRID = colors.HexColor("#D5DCE4")
    GREEN = colors.HexColor("#1E7E34")
    AMBER = colors.HexColor("#B76E00")
    RED = colors.HexColor("#B71C1C")
    MUTED = colors.HexColor("#5C6B7A")

    styles = getSampleStyleSheet()
    st_title = ParagraphStyle("PMTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=colors.white, alignment=0, spaceAfter=2)
    st_sub = ParagraphStyle("PMSub", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#DCE6F2"))
    st_h1 = ParagraphStyle("PMH1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=NAVY, spaceBefore=8, spaceAfter=5)
    st_h2 = ParagraphStyle("PMH2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=SLATE, spaceBefore=7, spaceAfter=3)
    st_h3 = ParagraphStyle("PMH3", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=9.0, leading=11.5, textColor=NAVY, spaceBefore=6, spaceAfter=2.5, keepWithNext=True)
    st_meta = ParagraphStyle("PMMeta", parent=styles["Normal"], fontName="Helvetica", fontSize=8.0, leading=11.0, textColor=colors.HexColor("#1F2933"))
    st_kpi = ParagraphStyle("PMKpi", parent=styles["Normal"], fontName="Helvetica", fontSize=7.8, leading=14.5, alignment=1, textColor=colors.HexColor("#1F2933"))
    st_cell = ParagraphStyle("PMCell", parent=styles["Normal"], fontName="Helvetica", fontSize=7.2, leading=9.2, textColor=colors.HexColor("#1F2933"))
    st_cell_r = ParagraphStyle("PMCellR", parent=st_cell, alignment=2)
    st_cell_c = ParagraphStyle("PMCellC", parent=st_cell, alignment=1)
    st_hdr = ParagraphStyle("PMHdr", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.3, leading=9.2, textColor=colors.white)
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

    def _make_long_table(data: list[list[Any]], col_fracs: list[float]) -> LongTable:
        col_widths = [usable_w * f for f in col_fracs]
        tbl = LongTable(data, colWidths=col_widths, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
            ("GRID", (0, 0), (-1, -1), 0.35, GRID),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        return tbl

    def _pathway_table_pdf(rows: list[dict[str, Any]], sim_label: str) -> LongTable:
        hdr = [
            Paragraph("#", st_hdr_c),
            Paragraph("Reactome ID", st_hdr),
            Paragraph("Reference Pathway Name", st_hdr),
            Paragraph(html_escape(sim_label), st_hdr_r),
            Paragraph("Jaccard (Sh.)", st_hdr_r),
            Paragraph("Adaptive M=10 Compartment", st_hdr),
            Paragraph("Depth", st_hdr_c),
            Paragraph("M=10 Fit (z / Prob)", st_hdr_r),
        ]
        body = [hdr]
        for r in rows:
            body.append([
                _p(r["rank"], st_cell_c),
                _p(r["ref_pathway_id"], st_cell),
                _p(r["ref_pathway_name"], st_cell),
                _p(f"{r['similarity']:.3f}", st_cell_r),
                _p(f"{r['gene_jaccard']:.3f} ({r['shared_genes']})", st_cell_r),
                _p(r["m10_compartment"], st_cell),
                _p(f"L{r['m10_depth']}", st_cell_c),
                _p(f"{r['m10_fit_z']:+.2f} / {r['m10_fit_prob']:.1%}", st_cell_r),
            ])
        return _make_long_table(body, [0.03, 0.10, 0.24, 0.08, 0.09, 0.31, 0.045, 0.105])

    def _compartment_table_pdf(rows: list[dict[str, Any]], sim_label: str) -> LongTable:
        hdr = [
            Paragraph("#", st_hdr_c),
            Paragraph("Adaptive M=10 Compartment", st_hdr),
            Paragraph("Depth", st_hdr_c),
            Paragraph("Path z", st_hdr_r),
            Paragraph("Fit Prob", st_hdr_r),
            Paragraph(f"Nearest Reactome Pathway in Compartment ({html_escape(sim_label)})", st_hdr),
        ]
        body = [hdr]
        for r in rows:
            nearest = f"{r['nearest_ref_id']} — {r['nearest_ref_name']} ({r['nearest_ref_sim']:.3f})"
            body.append([
                _p(r["rank"], st_cell_c),
                _p(r["compartment_path"], st_cell),
                _p(f"L{r['depth']}", st_cell_c),
                _p(f"{r['path_z']:+.2f}", st_cell_r),
                _p(f"{r['fit_prob']:.1%}", st_cell_r),
                _p(nearest, st_cell),
            ])
        return _make_long_table(body, [0.035, 0.42, 0.05, 0.065, 0.07, 0.36])

    def _draw_footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setStrokeColor(GRID)
        canvas.setLineWidth(0.5)
        canvas.line(margin, 0.34 * inch, page_w - margin, 0.34 * inch)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(margin, 0.21 * inch, f"PathwayMapper — Transparent Dual-Branch Reactome Report  |  Input: {Path(result['input_csv']).name}")
        canvas.drawRightString(page_w - margin, 0.21 * inch, f"Page {doc_obj.page}")
        canvas.restoreState()

    story: list[Any] = []
    s = result["summary"]
    total = max(1, s["total_pathways"])
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Header Banner
    banner_tbl = Table(
        [[
            Paragraph("PathwayMapper — Automated Reactome Hierarchy Mapping Report", st_title),
        ], [
            Paragraph(
                f"Generated: {now}  |  Input: {html_escape(Path(result['input_csv']).name)}  |  "
                f"Mode: {'STRICT (98% cal. random TPR)' if result['strict_mode'] else 'STANDARD (95% cal. random TPR)'}  |  "
                f"Branch 1 (HGNC+GO LinearSVC) + Branch 2 (SapBERT PK-LoRA LinearSVC)",
                st_sub,
            )
        ]],
        colWidths=[usable_w],
    )
    banner_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
    ]))
    story.append(banner_tbl)
    story.append(Spacer(1, 8))

    # Section 1: Executive Summary
    story.append(Paragraph("1. Executive Summary", st_h1))
    kpi_data = [[
        Paragraph(f"<b>Total Input</b><br/><font size='12'>{s['total_pathways']}</font>", st_kpi),
        Paragraph(f"<font color='#1E7E34'><b>FIT_CONFIDENT</b></font><br/><font size='12' color='#1E7E34'><b>{s['fitted_confident']}</b></font> ({s['fitted_confident']/total:.0%})", st_kpi),
        Paragraph(f"<font color='#B76E00'><b>FIT_UNKNOWN (Review)</b></font><br/><font size='12' color='#B76E00'><b>{s['fitted_unknown_review']}</b></font> ({s['fitted_unknown_review']/total:.0%})", st_kpi),
        Paragraph(f"<font color='#B71C1C'><b>UNFITTABLE (Discarded)</b></font><br/><font size='12' color='#B71C1C'><b>{s['discarded_unfittable']}</b></font> ({s['discarded_unfittable']/total:.0%})", st_kpi),
        Paragraph(f"<b>Missing Name</b><br/><font size='12'>{s['missing_name_count']}</font> ({s['missing_name_count']/total:.0%})", st_kpi),
        Paragraph(f"<b>Redundancy Alerts</b><br/><font size='12'>{s['redundant_high_count']} / {s['overlap_moderate_count']}</font> (High/Mod)", st_kpi),
    ]]
    kpi_tbl = Table(kpi_data, colWidths=[usable_w / 6.0] * 6)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, GRID),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, GRID),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 8))

    # Master Summary Table
    story.append(Paragraph("Summary Table — All Input Pathways", st_h2))
    sum_hdr = [
        Paragraph("#", st_hdr_c),
        Paragraph("Input Pathway Name", st_hdr),
        Paragraph("Genes", st_hdr_c),
        Paragraph("Fitness Status", st_hdr),
        Paragraph("Fitness", st_hdr_r),
        Paragraph("Agreement", st_hdr),
        Paragraph("Redundancy", st_hdr),
        Paragraph("Fitted Adaptive M=10 Compartment", st_hdr),
        Paragraph("Fit %", st_hdr_r),
        Paragraph("W (G/N)", st_hdr_c),
    ]
    sum_rows = [sum_hdr]
    for p in result["pathways"]:
        disp_nm = html_escape(p["input_name"]) if p["has_informative_name"] else "<i>(empty — gene-only)</i>"
        sum_rows.append([
            _p(p["index"], st_cell_c),
            Paragraph(disp_nm, st_cell),
            _p(f"{p['hgnc_gene_count']}/{p['raw_gene_count']}", st_cell_c),
            Paragraph(_tier_html(p["fitness_tier"]), st_cell),
            _p(f"{p['fitness_score']:.3f}", st_cell_r),
            _p(p["agreement"], st_cell),
            Paragraph(_red_html(p["redundancy"]), st_cell),
            _p(p["assigned_compartment"], st_cell),
            _p(f"{p['top1_combined_prob']:.1%}", st_cell_r),
            _p(f"{p['w_gene']:.2f}/{p['w_name']:.2f}", st_cell_c),
        ])
    story.append(_make_long_table(sum_rows, [0.026, 0.155, 0.050, 0.092, 0.050, 0.122, 0.122, 0.273, 0.050, 0.060]))

    fitted_domains = pd.Series([p["top1_level1_domain"] for p in result["pathways"] if p["fitness_tier"] != "UNFITTABLE"]).value_counts()
    if len(fitted_domains) > 0:
        dom_rows = [[Paragraph("Reactome Level-1 Domain", st_hdr), Paragraph("Fitted Pathways", st_hdr_r)]]
        for dom, cnt in fitted_domains.items():
            dom_rows.append([_p(dom, st_cell), _p(int(cnt), st_cell_r)])
        story.append(KeepTogether([
            Spacer(1, 8),
            Paragraph("Mapped Level-1 Reactome Domain Distribution (Fitted Pathways)", st_h2),
            _make_long_table(dom_rows, [0.35, 0.12]),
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
        ev_str = html_escape(", ".join(p["b1_supporting_features"])) if p["b1_supporting_features"] else "none"
        unmap_str = (
            f" ({p['unmapped_gene_count']} unmapped: {html_escape(', '.join(p['unmapped_sample']))})"
            if p["unmapped_gene_count"] > 0 else " (100% matched)"
        )

        card_lines = [
            f"<b>Decision:</b> {_tier_html(p['fitness_tier'])}  |  <b>Fitness Score:</b> {p['fitness_score']:.3f} "
            f"(cutoffs: UNFITTABLE &lt; {p['tau_unfit']:.3f}, FIT_CONFIDENT &ge; {p['tau_fit']:.3f})  |  "
            f"<b>Agreement:</b> {html_escape(p['agreement'])}  |  <b>Weights:</b> w_gene={p['w_gene']:.2f}, w_name={p['w_name']:.2f}",
            f"<b>Fitted Adaptive M=10 Compartment:</b> {html_escape(p['assigned_compartment'])} "
            f"(Combined Path z = {p['top1_combined_z']:+.2f}, Fit Prob = {p['top1_combined_prob']:.1%})",
            f"<b>Genes (HGNC):</b> {p['hgnc_gene_count']}/{p['raw_gene_count']}{unmap_str}  |  "
            f"<b>Fit Signals:</b> raw_leaf={sig['raw_leaf_margin']:+.2f}, raw_l1={sig['raw_l1_margin']:+.2f}, "
            f"cent_cos={sig['max_centroid_cos']:.3f}, go_modal={sig['go_modal_share']:.2f}, go_pwj={sig['go_pairwise_jaccard']:.4f}",
            f"<b>Redundancy:</b> {_red_html(red)} — nearest Reactome: {red_detail}",
            f"<b>Top Branch 1 Supporting Evidence (Genes / Families / GO):</b> {ev_str}",
        ]
        card = Table([[Paragraph("<br/>".join(card_lines), st_meta)]], colWidths=[usable_w])
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
            ("BOX", (0, 0), (-1, -1), 0.6, NAVY),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(card)
        story.append(Spacer(1, 5))

        top_k = result["top_k"]
        # Branch 1
        story.append(Paragraph(f"{p['index']}.1 Branch 1 (gene_list) — Top-{top_k} Most Similar Reactome Pathways & M=10 Fit", st_h3))
        story.append(_pathway_table_pdf(p["top10_gene_pathways"], "Bio-Cos"))
        story.append(Paragraph(f"{p['index']}.1b Branch 1 (gene_list) — Top-{top_k} Adaptive M=10 Compartments", st_h3))
        story.append(_compartment_table_pdf(p["top10_gene_compartments"], "Bio-Cos"))

        # Branch 2
        if p["has_informative_name"]:
            story.append(Paragraph(f"{p['index']}.2 Branch 2 (pathway_name) — Top-{top_k} Most Similar Reactome Pathways & M=10 Fit", st_h3))
            story.append(_pathway_table_pdf(p["top10_name_pathways"], "Name Cos"))
            story.append(Paragraph(f"{p['index']}.2b Branch 2 (pathway_name) — Top-{top_k} Adaptive M=10 Compartments", st_h3))
            story.append(_compartment_table_pdf(p["top10_name_compartments"], "Name Cos"))
        else:
            story.append(Paragraph(f"{p['index']}.2 Branch 2 (pathway_name) — Inactive", st_h3))
            story.append(Paragraph("<i>pathway_name was empty or generic; Branch 2 was bypassed cleanly (w_gene = 1.00).</i>", st_meta))

        # Combined
        story.append(Paragraph(f"{p['index']}.3 Combined Dual-Branch — Top-{top_k} Most Similar Reactome Pathways & M=10 Fit", st_h3))
        story.append(_pathway_table_pdf(p["top10_combined_pathways"], "Comb. Sim"))
        story.append(Paragraph(f"{p['index']}.3b Combined Dual-Branch — Top-{top_k} Adaptive M=10 Compartments", st_h3))
        story.append(_compartment_table_pdf(p["top10_combined_compartments"], "Comb. Sim"))

    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=landscape(A4),
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=0.45 * inch,
        title="PathwayMapper Reactome Mapping Report",
        author="PathwayMapper",
    )
    doc.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
