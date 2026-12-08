#!/usr/bin/env python3
"""
Build PathwayMapper Slide Deck v4 (Version 2 — 25 slides, 16:9 widescreen, Google Slides ready).
EGM-hardened edition showcasing verified Version 2 upgrades:
  - Same-Space STRING v12.0 Physical PPI Diffusion (>=850, alpha=0.35) + Prototype Centroid Blend
  - Hybrid Branch 2 (0.70 SapBERT PK-LoRA + 0.30 Word/Char-WB TF-IDF)
  - Monotonic 5-Fold Inner-OOF 2D Platt Calibration (a1, a2 >= 0) -> 82.3% Top-1 / 80.5% Strict ML F1
  - Re-Calibrated Fitness Gate (0.993 Dual / 0.992 Gene-Only ROC-AUC, 95.3% mismatched random rejected)
  - Deterministic STRING PPI (>=700) Louvain Sub-Module Decomposition on UNFITTABLE broad gene lists (0/73 random FP)
  - Zero internal version seams, zero ASCII arrows (->), zero drop shadows, 100% consistent N=316 / 327-pair metrics
"""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
DECK_DIR = ROOT / "slide_decks"
V3_DIR = DECK_DIR / "assets" / "v3_plots"
V4_DIR = DECK_DIR / "assets" / "v4_plots"
GENAI_DIR = DECK_DIR / "assets" / "genai"
OUT_PPTX = DECK_DIR / "PathwayMapper_Project_Deck_v4.pptx"

C_NAVY = RGBColor(0x0F, 0x29, 0x42)
C_NAVY_DARK = RGBColor(0x09, 0x1A, 0x2B)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)
C_MINT = RGBColor(0x5E, 0xEA, 0xD4)
C_TEAL_LIGHT = RGBColor(0xE6, 0xF7, 0xF5)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_BLUE_LIGHT = RGBColor(0xEF, 0xF6, 0xFF)
C_PURPLE = RGBColor(0x7C, 0x3A, 0xED)
C_PURPLE_LIGHT = RGBColor(0xF5, 0xF3, 0xFF)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_AMBER_LIGHT = RGBColor(0xFE, 0xF3, 0xC7)
C_CORAL = RGBColor(0xE1, 0x1D, 0x48)
C_CORAL_LIGHT = RGBColor(0xFF, 0xE4, 0xE6)
C_SLATE = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BORDER = RGBColor(0xE2, 0xE8, 0xF0)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_MAIN = "Arial"
FONT_MONO = "DejaVu Sans Mono"
TOTAL_SLIDES = 25


def _disable_shadow(shape):
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    for tag in ("a:effectLst",):
        old = spPr.find(qn(tag))
        if old is not None:
            spPr.remove(old)
    from pptx.oxml import parse_xml
    spPr.append(parse_xml('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=C_WHITE, line_color=None, line_pt=0.9, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        sh.adjustments[0] = 0.05
    if fill_color is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
    else:
        sh.fill.background()
    if line_color is not None:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    _disable_shadow(sh)
    return sh


def add_textbox(slide, x, y, w, h, text="", font_size=14, bold=False, color=C_NAVY,
                align=PP_ALIGN.LEFT, font_name=FONT_MAIN, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, font_size=12.5, color=C_NAVY, space_after=6, bullet_char="▪ "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.16
        r_b = p.add_run()
        r_b.text = bullet_char
        r_b.font.name = FONT_MAIN
        r_b.font.size = Pt(font_size)
        r_b.font.bold = True
        r_b.font.color.rgb = C_TEAL
        if isinstance(item, tuple):
            prefix, rest = item
            r1 = p.add_run()
            r1.text = prefix
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = color
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = C_SLATE
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = C_SLATE
    return tb


def fit_image(slide, img_path, x, y, max_w, max_h, border=True):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    px = x + (max_w - w) / 2
    py = y + (max_h - h) / 2
    if border:
        add_rect(slide, px - 0.04, py - 0.04, w + 0.08, h + 0.08, fill_color=C_WHITE, line_color=C_BORDER, line_pt=0.8)
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))
    return px, py, w, h


def add_chrome(slide, part_label, title, slide_num, subtitle=None):
    set_bg(slide, C_BG)
    add_rect(slide, 0, 0, 13.333, 0.07, fill_color=C_TEAL)
    pill_w = max(3.20, min(5.60, len(part_label) * 0.112 + 0.55))
    pill = add_rect(slide, 0.55, 0.20, pill_w, 0.27, fill_color=C_NAVY, rounded=True)
    pill.adjustments[0] = 0.45
    add_textbox(slide, 0.55, 0.20, pill_w, 0.27, part_label, font_size=9.2, bold=True,
                color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, 0.55, 0.52, 12.23, 0.46, title, font_size=22, bold=True, color=C_NAVY)
    if subtitle:
        add_textbox(slide, 0.55, 0.98, 12.23, 0.28, subtitle, font_size=11.8, color=C_MUTED)
        line_y = 1.29
    else:
        line_y = 1.03
    add_rect(slide, 0.55, line_y, 12.23, 0.015, fill_color=C_BORDER)
    add_rect(slide, 0.55, 7.13, 12.23, 0.012, fill_color=C_BORDER)
    add_textbox(slide, 0.55, 7.17, 9.2, 0.25,
                "PathwayMapper  •  Deterministic Dual-Branch Reactome Ontology Mapping (Version 2)",
                font_size=9.3, color=C_MUTED)
    add_textbox(slide, 11.4, 7.17, 1.38, 0.25, f"{slide_num} / {TOTAL_SLIDES}",
                font_size=9.3, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)


def add_kpi_card(slide, x, y, w, h, value, label, sublabel, accent=C_TEAL):
    add_rect(slide, x, y, w, h, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_rect(slide, x + 0.14, y + 0.12, 0.45, 0.06, fill_color=accent)
    add_textbox(slide, x + 0.14, y + 0.22, w - 0.28, 0.50, value, font_size=28, bold=True, color=accent)
    add_textbox(slide, x + 0.14, y + 0.72, w - 0.28, 0.28, label, font_size=11.8, bold=True, color=C_NAVY)
    add_textbox(slide, x + 0.14, y + 1.00, w - 0.28, 0.36, sublabel, font_size=9.8, color=C_MUTED)


def build_deck_v4():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — COVER
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY_DARK)
    s1.shapes.add_picture(str(GENAI_DIR / "hero_cover.jpg"), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    add_rect(s1, 0.65, 1.32, 6.35, 4.86, fill_color=C_NAVY_DARK)
    add_rect(s1, 0.65, 1.32, 0.10, 4.86, fill_color=C_TEAL)

    add_textbox(s1, 0.98, 1.50, 5.8, 0.34, "COMPUTATIONAL BIOLOGY  •  REPRODUCIBLE ML  •  VERSION 2", font_size=10.8, bold=True, color=C_MINT)
    add_textbox(s1, 0.95, 1.90, 5.8, 0.95, "PathwayMapper", font_size=46, bold=True, color=C_WHITE)
    add_textbox(s1, 0.98, 2.88, 5.75, 1.05,
                "Transparent, Multi-Label Mapping of Biological Pathways onto the Human Reactome Hierarchy",
                font_size=18, color=RGBColor(0xE2, 0xE8, 0xF0))
    add_rect(s1, 0.98, 4.04, 2.2, 0.04, fill_color=C_TEAL)
    add_textbox(s1, 0.98, 4.24, 5.75, 1.12,
                "Combining physical protein interaction networks, hybrid biomedical NLP,\nmonotonic multi-label calibration, and sub-module decomposition\n— deterministic, local, and free of generative LLM hallucinations",
                font_size=11.6, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_textbox(s1, 0.98, 5.62, 5.75, 0.34,
                "github.com/anerster/pathwaymapper   |   Python Package & CLI",
                font_size=11, bold=True, color=C_MINT)

    # =========================================================================
    # SLIDE 2 — EXECUTIVE SUMMARY
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "PART 1  |  EXECUTIVE SUMMARY", "Executive Summary: Auditable Pathway Ontology Mapping", 2,
               "Placing external database pathways and unnamed RNA-seq gene sets onto Reactome's human hierarchy — with calibrated skepticism.")

    add_kpi_card(s2, 0.55, 1.48, 2.90, 1.44, "89.6%", "Top-Level Domain Acc", "99.4% Top-5 across 29 domains", C_NAVY)
    add_kpi_card(s2, 3.66, 1.48, 2.90, 1.44, "82.3%", "123-Compartment Acc", "80.9% F1 • +4.1% over best branch", C_TEAL)
    add_kpi_card(s2, 6.77, 1.48, 2.90, 1.44, "94.6%", "Dual-Branch Consensus", "Exact accuracy on branch agreement", C_BLUE)
    add_kpi_card(s2, 9.88, 1.48, 2.90, 1.44, "0.993", "Noise-Gate ROC-AUC", "95.3% mism. rnd cut • 0.0% Conf.", C_AMBER)

    pillars = [
        ("THE PROBLEM", C_CORAL, [
            ("Incompatible databases: ", "Reactome, WikiPathways, and KEGG use conflicting or flat structures."),
            ("Unnamed RNA-seq modules: ", "Novel gene clusters arrive with no ontology path and no curated name."),
            ("Unreliable black boxes: ", "Generative LLMs hallucinate ontology nodes and drift across runs."),
        ]),
        ("THE VERSION 2 SOLUTION", C_TEAL, [
            ("Two independent branches: ", "Score genes (HGNC + STRING PPI + Gene Ontology) and hybrid names separately."),
            ("Monotonic multi-label output: ", "Calibrated independent scores (80.5% Strict Multi-Label F1; −16 FP, −8 FN)."),
            ("Quality gate + decomposition: ", "Rejects random sets (0.993 AUC) & decomposes broad diagrams into sub-modules."),
        ]),
        ("RESEARCHER WORKFLOW", C_NAVY, [
            ("Fast local CPU CLI: ", "Maps 10 pathways in ~3s locally after bundle load (no GPU or APIs)."),
            ("Audit-ready dossiers: ", "Exports Markdown, Landscape PDF, and CSV with Top-10 evidence/branch."),
            ("Human retains control: ", "Explicit branch weights, provenance tags, and decomposed sub-modules."),
        ]),
    ]
    for idx, (head, accent, bullets) in enumerate(pillars):
        cx = 0.55 + idx * 4.16
        add_rect(s2, cx, 3.16, 3.92, 3.70, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
        add_rect(s2, cx, 3.16, 3.92, 0.40, fill_color=accent)
        add_textbox(s2, cx + 0.14, 3.21, 3.64, 0.30, head, font_size=11.8, bold=True, color=C_WHITE)
        add_bullets(s2, cx + 0.14, 3.72, 3.64, 2.98, bullets, font_size=11.6, space_after=10)

    # =========================================================================
    # SLIDE 3 — BIOLOGICAL INTRO 1
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, "PART 2  |  BIOLOGICAL INTRO", "What Is a Biological Pathway in Bioinformatics?", 3,
               "Translating wet-lab molecular signaling cascades into computational gene sets.")

    add_rect(s3, 0.55, 1.48, 5.95, 5.40, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_textbox(s3, 0.78, 1.66, 5.5, 0.34, "From Cell Biology to Named Gene Sets", font_size=15, bold=True, color=C_NAVY)
    add_bullets(s3, 0.78, 2.10, 5.5, 3.55, [
        ("Wet-Lab Reality: ", "A physical sequence of interacting proteins transmitting or filtering signals to drive a cellular function."),
        ("Bioinformatics Abstraction: ", "In RNA-seq & differential expression analyses, pathways reduce to gene sets:\n[Pathway Name] : [Gene₁, Gene₂, ..., Geneₙ]"),
        ("Two Main Origins: ", "(1) Literature-curated databases (Reactome, WikiPathways, KEGG, GO); (2) Unannotated computational clusters from RNA-seq."),
        ("Interpretation Bottleneck: ", "Enrichment tests return hundreds of overlapping hits — hiding higher-level biological themes."),
    ], font_size=12.2, space_after=10)

    add_rect(s3, 0.78, 5.82, 5.48, 0.84, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.0, rounded=True)
    add_textbox(s3, 0.94, 5.90, 5.16, 0.24, "EXAMPLE INPUT ROW", font_size=9.3, bold=True, color=C_TEAL)
    add_textbox(s3, 0.94, 6.16, 5.16, 0.44, "Lung pathology of COVID-19  →  [STING1, TLR7, TLR8, TBK1, NFKB1, IRF3, ...]",
                font_size=10.5, bold=True, color=C_NAVY, font_name=FONT_MONO)

    fit_image(s3, GENAI_DIR / "bio_pathway_to_genelist.jpg", 6.72, 1.48, 6.06, 5.02, border=True)
    add_textbox(s3, 6.76, 6.56, 2.95, 0.30, "Wet-Lab Signaling Cascade", font_size=10.2, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    add_textbox(s3, 9.75, 6.56, 3.00, 0.30, "Computational Gene-Set Profile", font_size=10.2, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)

    # =========================================================================
    # SLIDE 4 — EXISTING PATHWAY DATABASES COMPARISON
    # =========================================================================
    s4_db = prs.slides.add_slide(blank)
    add_chrome(s4_db, "PART 2  |  BIOLOGICAL INTRO", "Existing Human Pathway Databases: Reactome, KEGG & WikiPathways", 4,
               "Comparing scale, hierarchical structure, granularity, and licensing across the three major human pathway resources.")

    tbl_shape = s4_db.shapes.add_table(4, 5, Inches(0.55), Inches(1.48), Inches(12.23), Inches(3.68))
    tbl = tbl_shape.table
    for ci, cw in enumerate([Inches(1.75), Inches(1.85), Inches(2.85), Inches(2.90), Inches(2.88)]):
        tbl.columns[ci].width = cw

    headers_db = ["Database", "Human Pathways", "Includes Hierarchy?", "Granularity & Curation", "License & Role Here"]
    rows_db = [
        ["Reactome", "~2,883 entries\n(2,018 clean leaves)", "Yes — Deep Multi-Level Graph\n(29 root domains, up to 10+ levels; multi-parent)", "Fine-grained molecular reaction cascades; expert peer-reviewed", "CC BY 4.0 (Open)\nTarget reference ontology (123 compartments)"],
        ["KEGG (hsa)", "~350+ maps\n(broad composites)", "Yes — Shallow 2-Level BRITE\n(7 top categories → ~45 sub-groups)", "Broad textbook-style composite maps; curated by Kanehisa Labs", "Restrictive Bulk License\nExcluded from bulk download / training"],
        ["WikiPathways", "~960+ pathways\n(959 clean gene sets)", "No — Flat Collection\n(no unified tree; ontology tags only)", "Variable scope (atomic pathways to broad disease views); community-curated", "CC0 1.0 Public Domain\nUnseen external validation & live demo"],
    ]
    row_bgs = [C_TEAL_LIGHT, C_WHITE, C_BG]
    name_cols = [C_TEAL, C_AMBER, C_BLUE]

    for ci, htxt in enumerate(headers_db):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.10)
        p = cell.text_frame.paragraphs[0]; p.text = htxt
        p.font.name = FONT_MAIN; p.font.size = Pt(11.2); p.font.bold = True; p.font.color.rgb = C_WHITE

    for ri, rvals in enumerate(rows_db, start=1):
        for ci, val in enumerate(rvals):
            cell = tbl.cell(ri, ci)
            cell.fill.solid(); cell.fill.fore_color.rgb = row_bgs[ri - 1]
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.10)
            tf = cell.text_frame; tf.word_wrap = True
            for li, ln in enumerate(val.split("\n")):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                p.text = ln; p.font.name = FONT_MAIN
                if ci == 0:
                    p.font.size = Pt(13.0); p.font.bold = True; p.font.color.rgb = name_cols[ri - 1]
                elif li == 0 and ci in (1, 2, 4):
                    p.font.size = Pt(10.6); p.font.bold = True
                    p.font.color.rgb = C_CORAL if (ri == 3 and ci == 2) or (ri == 2 and ci == 4) else C_NAVY
                else:
                    p.font.size = Pt(10.0); p.font.color.rgb = C_SLATE

    db_cards = [
        ("Why Reactome Is Our Target Ontology", "Only open-licensed human database with a deep, expert-curated multi-level hierarchy (2,883 entries, 29 root domains) structured for systematic multi-scale mapping.", C_TEAL),
        ("Why WikiPathways Needs Hierarchy Mapping", "Rich CC0 community resource (~960 human sets) spanning modern biology & disease, but completely flat — making it our ideal unseen external testbed.", C_BLUE),
        ("Why KEGG Bulk Data Is Excluded", "Provides ~350+ broad composite maps under a shallow 2-level BRITE taxonomy, but restrictive bulk-download licensing precludes open redistributable ML training.", C_AMBER),
    ]
    for i, (h, txt, col) in enumerate(db_cards):
        cx = 0.55 + i * 4.16
        add_rect(s4_db, cx, 5.42, 3.92, 1.54, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s4_db, cx, 5.42, 3.92, 0.06, fill_color=col)
        add_textbox(s4_db, cx + 0.14, 5.54, 3.64, 0.28, h, font_size=11.0, bold=True, color=col)
        add_textbox(s4_db, cx + 0.14, 5.84, 3.64, 1.02, txt, font_size=9.8, color=C_SLATE)

    # =========================================================================
    # SLIDE 5 — REACTOME DAG STRUCTURE
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "PART 2  |  BIOLOGICAL INTRO", "Inside Reactome: A Multi-Level Directed Acyclic Graph (DAG)", 5,
               "Reactome is not a simple tree — pathways vary sharply in depth and can legitimately belong to multiple biological domains.")

    for i, (val, lbl, col) in enumerate([("2,883", "Human Pathways", C_NAVY), ("29", "Root Domains (L1)", C_TEAL), ("2,018", "Unique Terminal Leaves", C_BLUE), ("41", "Multi-Parent DAG Leaves", C_PURPLE)]):
        mx = 0.55 + i * 3.12
        add_rect(s5, mx, 1.46, 2.88, 0.88, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s5, mx, 1.46, 0.08, 0.88, fill_color=col)
        add_textbox(s5, mx + 0.16, 1.52, 2.60, 0.42, val, font_size=22, bold=True, color=col)
        add_textbox(s5, mx + 0.16, 1.98, 2.60, 0.28, lbl, font_size=10.2, bold=True, color=C_SLATE)

    fit_image(s5, V3_DIR / "v3_plot_04_reactome_zoom.png", 0.55, 2.48, 12.23, 4.46, border=True)

    # =========================================================================
    # SLIDE 6 — RATIONALE: SIX PAIN POINTS
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "PART 3  |  RATIONALE", "Why We Built PathwayMapper: Six Practical Bottlenecks", 6,
               "Multi-database studies and unannotated RNA-seq modules lack a unified, auditable ontology bridge.")

    pains = [
        ("1. Incompatible Hierarchies", "KEGG, WikiPathways, GO, and Reactome organize pathways under conflicting philosophies."),
        ("2. Flat / Unstructured Databases", "Resources like WikiPathways and custom gene modules carry no hierarchy at all."),
        ("3. Unnamed Novel Gene Sets", "RNA-seq co-expression modules and client DEG lists arrive without curated pathway names."),
        ("4. Silent Cross-DB Redundancy", "Identical gene sets hide under different titles (e.g., Tyrosine catabolism vs. disorders, J = 1.00)."),
        ("5. Multi-Domain & Broad Diagrams", "Disease and external pathways span multiple compartments or mix unrelated cascades."),
        ("6. Generative LLM Unreliability", "Prompted LLMs hallucinate ontology paths, drift over time, and cannot be audited for publication."),
    ]
    for i, (head, desc) in enumerate(pains):
        py = 1.48 + i * 0.90
        add_rect(s6, 0.55, py, 6.25, 0.80, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s6, 0.55, py, 0.08, 0.80, fill_color=C_CORAL if i == 5 else (C_AMBER if i >= 3 else C_NAVY))
        add_textbox(s6, 0.76, py + 0.07, 5.90, 0.26, head, font_size=12, bold=True, color=C_NAVY)
        add_textbox(s6, 0.76, py + 0.35, 5.90, 0.40, desc, font_size=10.5, color=C_SLATE)

    fit_image(s6, GENAI_DIR / "glassbox_harmonization.jpg", 7.02, 1.48, 5.76, 4.98, border=True)
    add_textbox(s6, 7.04, 6.54, 1.90, 0.32, "Fragmented DBs", font_size=10, bold=True, color=C_CORAL, align=PP_ALIGN.CENTER)
    add_textbox(s6, 8.95, 6.54, 1.90, 0.32, "Transparent Lens", font_size=10, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER)
    add_textbox(s6, 10.86, 6.54, 1.90, 0.32, "Reactome Hierarchy", font_size=10, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)

    # =========================================================================
    # SLIDE 7 — DESIGN PRINCIPLES
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "PART 3  |  RATIONALE", "Design Principles & System Guarantees", 7,
               "Deterministic, reproducible engineering designed so the biologist always retains final scientific authority.")

    principles = [
        ("01", "Deterministic & Auditable", "Zero generative LLMs or API drift. Linear-interpretable gene/PPI weights + deterministic retrieval-backed SapBERT & lexical embeddings.", C_NAVY),
        ("02", "Strict Branch Separation", "Gene composition (Branch 1) and pathway semantics (Branch 2) are scored independently before late fusion with explicit (w_gene, w_name) weights.", C_TEAL),
        ("03", "Native Multi-Label DAG Fidelity", "Unique-pathway OvR models + monotonic 2D Platt calibration let dual-domain pathways hold independent probabilities without softmax bias.", C_BLUE),
        ("04", "Exact Duplicate Flagging", "Exact Gene-Set Jaccard and Overlap Coefficient flag cross-database redundancies before ontology placement.", C_AMBER),
        ("05", "Noise Rejection + Sub-Modules", "0.993-AUC fitness gate rejects random/diffuse sets while deterministic STRING PPI clustering recovers coherent sub-modules from broad diagrams.", C_CORAL),
        ("06", "Human-in-the-Loop Dossiers", "Reports surface Top-10 similar Reactome pathways, supporting genes/GO terms, decomposed sub-modules, and tentative fits for sign-off.", C_PURPLE),
    ]
    for idx, (num, head, desc, accent) in enumerate(principles):
        col, row = idx % 3, idx // 3
        cx, cy = 0.65 + col * 4.12, 1.65 + row * 2.62
        add_rect(s7, cx, cy, 3.80, 0.06, fill_color=accent)
        add_textbox(s7, cx, cy + 0.16, 0.65, 0.42, num, font_size=22, bold=True, color=accent)
        add_textbox(s7, cx + 0.65, cy + 0.22, 3.15, 0.36, head, font_size=14, bold=True, color=C_NAVY)
        add_textbox(s7, cx, cy + 0.68, 3.80, 1.45, desc, font_size=11.6, color=C_SLATE)

    # =========================================================================
    # SLIDE 8 — ADAPTIVE M=10 & TREE hF1
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "PART 3  |  TARGETS & EVALUATION METRICS", "Defining Targets & Success: Adaptive M=10 & Tree hF1", 8,
               "Why fixed-depth Reactome cuts fail, how Adaptive M=10 balances resolution, and why Tree hF1 rewards biological proximity.")

    fit_image(s8, V3_DIR / "v3_plot_07_m10_and_hf1.png", 0.55, 1.44, 12.23, 4.18, border=True)

    add_rect(s8, 0.55, 5.74, 6.02, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s8, 0.55, 5.74, 0.08, 1.24, fill_color=C_TEAL)
    add_textbox(s8, 0.74, 5.81, 5.72, 0.26, "Adaptive M=10 Roll-Up Rule (123 Compartments)", font_size=11.4, bold=True, color=C_NAVY)
    add_textbox(s8, 0.74, 6.09, 5.72, 0.84,
                "Walk upward from Depth 4 → 1 until each compartment holds ≥ 10 unique human pathways. Keeps deep L3–L4 specificity for rich biology (GPCRs, Cell Cycle) while merging tiny 1–3 pathway leaves into their parent — yielding 0 singletons and 100% seen test classes.",
                font_size=9.7, color=C_SLATE)

    add_rect(s8, 6.76, 5.74, 6.02, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s8, 6.76, 5.74, 0.08, 1.24, fill_color=C_BLUE)
    add_textbox(s8, 6.95, 5.81, 5.72, 0.26, "Why Pair Top-1 Any-Hit with Hierarchical Tree hF1", font_size=11.4, bold=True, color=C_NAVY)
    add_textbox(s8, 6.95, 6.09, 5.72, 0.84,
                "Flat exact accuracy scores a close sibling compartment the same (0%) as a completely unrelated domain. Tree hF1 scores ancestor-set overlap across depths L1–L4 (generalizing via union of ancestors for multi-label predictions) so biological proximity is measured honestly.",
                font_size=9.7, color=C_SLATE)

    # =========================================================================
    # SLIDE 9 — SYSTEM OVERVIEW & KEY DEFINITIONS
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "PART 3  |  SYSTEM MAP & EVALUATION PROTOCOL", "System Overview: Dual-Branch Pipeline & Key Definitions", 9,
               "Complete mental map of PathwayMapper Version 2 before examining abandoned baselines and component benchmarks.")

    add_rect(s9, 0.55, 1.42, 12.23, 3.96, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s9, GENAI_DIR / "system_pipeline_overview.jpg", 0.72, 1.50, 11.89, 3.80, border=False)

    add_rect(s9, 0.55, 5.50, 12.23, 1.50, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_rect(s9, 0.55, 5.50, 0.10, 1.50, fill_color=C_NAVY)
    add_textbox(s9, 0.78, 5.57, 11.85, 0.25, "KEY EVALUATION DEFINITIONS & BENCHMARK PROTOCOL (USED THROUGHOUT THIS DECK)", font_size=9.5, bold=True, color=C_NAVY)
    add_bullets(s9, 0.78, 5.84, 11.85, 1.12, [
        ("Stratified Split: ", "2,018 unique Reactome leaves → 1,702 train / 316 held-out test (7 multi-branch test sets = 327 pairs; 0 pathway_id leakage; 100% seen M=10 classes)."),
        ("Decision & Decomposition Rules: ", "FIT_CONFIDENT requires Fitness ≥ 0.879 + domain agree; UNFITTABLE (< 0.332, ≥ 12g) runs Protein–Protein Interaction (PPI ≥ 700) Louvain."),
        ("Stress Regimes: ", "Keyword-Masked hides compartment tokens as [MASK]; Tier-1 Random draws uniform 4–32 gene sets from 10,371 active Reactome genes (150 cal / 150 test)."),
    ], font_size=9.2, space_after=3)

    # =========================================================================
    # SLIDE 10 — EARLY PITFALLS
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Early Exploration: Four Structural Bottlenecks Uncovered", 10,
               "Diagnosing why naive gene-list classification stalled at 27–32% accuracy before ontology and feature redesign.")

    pitfalls = [
        ("42.1%", "Raw Reactome Protein-Entity Pollution", C_CORAL,
         "Raw Reactome gene tables decorated 42.1% of entries with modification prefixes, coordinates, or legacy aliases (e.g., p-T195-ORC6, VE-cadherin) — fragmenting 11,679 HGNC symbols into 18,099 tokens."),
        ("16.4%", "Unseen Classes at Fixed Depth 4", C_AMBER,
         "Cutting Reactome uniformly at Depth 4 created 538 sparse classes (median 2 pathways/class). Random splitting left 54/329 depth-4 test rows in unseen classes, capping accuracy at 83.6%."),
        ("16 / 326", "Zero-Overlap Lexical Blind Spots", C_BLUE,
         "In pure bag-of-genes space on the early 326-row test split, paralogs (COL1A1 vs. COL1A2) have 0.0 similarity — leaving 16 test pathways with zero shared training genes."),
        ("41 DAG", "Single-Label Contradictory Negatives", C_NAVY,
         "Repeating Reactome's 41 multi-branch leaves across rows in multi-class SVMs fed identical pathways as both positive and negative examples for their own compartments, while softmax blocked ≥ 2 labels."),
    ]
    for idx, (stat, title_p, accent, body) in enumerate(pitfalls):
        col, row = idx % 2, idx // 2
        cx, cy = 0.55 + col * 6.24, 1.54 + row * 2.68
        add_rect(s10, cx, cy, 5.99, 2.42, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s10, cx, cy, 0.10, 2.42, fill_color=accent)
        add_textbox(s10, cx + 0.26, cy + 0.16, 2.4, 0.52, stat, font_size=28, bold=True, color=accent)
        add_textbox(s10, cx + 0.26, cy + 0.70, 5.45, 0.32, title_p, font_size=14, bold=True, color=C_NAVY)
        add_textbox(s10, cx + 0.26, cy + 1.06, 5.45, 1.24, body, font_size=11.6, color=C_SLATE)

    # =========================================================================
    # SLIDE 11 — BRANCH 1 APPLES-TO-APPLES & ABANDONED MODELS
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Branch 1 (gene_list): Apples-to-Apples Baselines & Abandoned Models", 11,
               "Benchmarked head-to-head on the exact same Adaptive M=10 split (123 classes, N=316), including Hypergeometric Over-Representation Analysis (ORA).")

    fit_image(s11, V4_DIR / "v4_plot_11_b1_baselines.png", 0.55, 1.44, 12.23, 4.30, border=True)

    add_rect(s11, 0.55, 5.88, 12.23, 1.08, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s11, 0.55, 5.88, 0.10, 1.08, fill_color=C_CORAL)
    add_bullets(s11, 0.78, 5.93, 11.85, 0.98, [
        ("Beats Hypergeometric ORA by +17.7%: ", "Fisher's Exact enrichment stalls at 38.6% (47.1 hF1); TF-IDF kNN reaches 43.4% vs. 56.3% Final Bio+PPI OvR."),
        ("Abandoned — Deep MLPs: ", "Raw 4-layer MLP (2.36M params) overfit severely (+54% gap, val loss 2.11 → 3.17+); Compact Bio-MLP (49.9%) trailed Bio LinearSVC & hid gene weights."),
        ("Abandoned — Hard Top-3 Cascade: ", "Hard domain gating reduced Top-5 recall (−6.1% vs. flat) — replaced by soft Hierarchical Path Margin Fusion."),
    ], font_size=9.5, space_after=3)

    # =========================================================================
    # SLIDE 12 — HOW BIO-ENRICHED + PPI LINEARSVC OvR WORKS
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, "PART 4  |  BRANCH 1 ENGINE — BIO + PPI LINEARSVC OvR", "How Bio-Enriched + STRING PPI LinearSVC OvR Works (Branch 1)", 12,
               "Turning raw gene lists into physically diffused, bio-enriched vectors scored by 123 independent binary hyperplanes.")

    add_rect(s12, 0.55, 1.42, 12.23, 4.18, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s12, GENAI_DIR / "bio_linearsvc_ovr.jpg", 0.72, 1.49, 11.89, 4.04, border=False)

    svc_cards = [
        ("1. Same-Space STRING PPI + Bio Enrichment",
         "Normalizes to 11,679 HUGO Gene Nomenclature (HGNC) symbols, diffuses genes along STRING v12.0 physical PPIs (≥850, α=0.35), and adds protein families (×0.45) + Human GO (×0.85).", C_TEAL),
        ("2. 123 One-vs-Rest (OvR) Hyperplanes",
         "Fits one binary separator w·x + b per Adaptive M=10 compartment on 2,018 unique leaves, blended with multi-label prototype centroid cosine (w=0.20) to stabilize sparse gene sets.", C_BLUE),
        ("3. Regularized & Directly Auditable",
         "Convex L2-regularized margin optimization resists overfitting (56.3% M=10, 65.8% L1, +17.7% vs. ORA) while exposing exact per-gene, family, and GO feature weights in every report.", C_PURPLE),
    ]
    for i, (h, txt, col) in enumerate(svc_cards):
        cx = 0.55 + i * 4.16
        add_rect(s12, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s12, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s12, cx + 0.14, 5.83, 3.64, 0.25, h, font_size=10.4, bold=True, color=col)
        add_textbox(s12, cx + 0.14, 6.09, 3.64, 0.85, txt, font_size=8.9, color=C_SLATE)

    # =========================================================================
    # SLIDE 13 — HIERARCHICAL PATH MARGIN FUSION + MONOTONIC 2D PLATT
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, "PART 4  |  CORE SCORING — PATH MARGIN FUSION", "Hierarchical Path Margin Fusion & Monotonic 2D Platt", 13,
               "Shared scoring backbone inside both branches — guiding deep leaves with ancestor margins and noise-safe calibration.")

    fit_image(s13, GENAI_DIR / "path_margin_fusion.jpg", 0.55, 1.44, 7.55, 4.18, border=True)

    add_rect(s13, 8.28, 1.44, 4.50, 4.18, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s13, 8.28, 1.44, 4.50, 0.38, fill_color=C_NAVY)
    add_textbox(s13, 8.42, 1.50, 4.22, 0.26, "4-STEP SCORING & MONOTONIC CALIBRATION", font_size=9.8, bold=True, color=C_WHITE)

    add_bullets(s13, 8.42, 1.92, 4.22, 1.65, [
        ("1. Parallel Depth SVMs: ", "Fit OvR LinearSVC at L1 (29), L2, L3, and M=10 Leaf (123)."),
        ("2. Row-Wise z-Score: ", "Standardize each depth's margins onto one shared σ scale."),
        ("3. Weighted Path Average: ", "Combine active ancestors (0.25 each) + leaf (0.55) along Reactome's tree."),
    ], font_size=9.7, space_after=5)

    add_rect(s13, 8.44, 3.60, 4.18, 0.96, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.0, rounded=True)
    add_textbox(s13, 8.54, 3.66, 3.98, 0.24, "DEPTH-NORMALIZED PATH SCORE", font_size=8.4, bold=True, color=C_TEAL)
    add_textbox(s13, 8.54, 3.90, 3.98, 0.62,
                "s_path(c) = (0.55·z_leaf + Σ 0.25·z_anc) / Σ w_active\n"
                "L4: ÷1.30  |  L3: ÷1.05  |  L2: ÷0.80  |  L1: ÷0.55",
                font_size=8.5, bold=True, color=C_NAVY, font_name=FONT_MONO)

    add_bullets(s13, 8.42, 4.64, 4.22, 0.94, [
        ("4. Monotonic 2D Platt (a₁, a₂ ≥ 0): ", "P(c | x) = σ(a₁·z_path + a₂·raw_leaf + b) fit on 5-fold inner Out-Of-Fold (OOF) scores with non-negativity bounds."),
    ], font_size=9.3, space_after=2)

    pmf_cards = [
        ("Soft Guidance, Zero Hard Cutoffs",
         "Replaced Hard Top-3 Parent Cascade (−6.1% Top-5 recall): ancestor consensus breaks ties among small L4 leaves while unmistakable leaf matches can still win.", C_TEAL),
        ("Level Playing Field Across Depths",
         "Dividing by active weight sum (0.55–1.30) guarantees deep L4 compartments get zero unfair additive bonus over L1 or L2 compartments.", C_BLUE),
        ("Why Monotonic Bounds (a₁, a₂ ≥ 0) Matter",
         "Unconstrained 2D Platt allowed collinearity to assign negative slope to raw_leaf — risking inflated P_fit on random noise. L-BFGS-B bounds fix noise safety and boost F1.", C_AMBER),
    ]
    for i, (h, txt, col) in enumerate(pmf_cards):
        cx = 0.55 + i * 4.16
        add_rect(s13, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s13, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s13, cx + 0.14, 5.83, 3.64, 0.26, h, font_size=10.5, bold=True, color=col)
        add_textbox(s13, cx + 0.14, 6.10, 3.64, 0.84, txt, font_size=9.1, color=C_SLATE)

    # =========================================================================
    # SLIDE 14 — BRANCH 2 & KEY SYSTEM PIVOTS ABANDONED
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_chrome(s14, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Branch 2 (pathway_name): Hybrid Evolution & Abandoned Pivots", 14,
               "Keyword-masked stress testing exposed general-English collapse — and revealed why pairing SapBERT PK-LoRA with lexical TF-IDF wins.")

    fit_image(s14, V4_DIR / "v4_plot_14_b2_encoders.png", 0.55, 1.44, 12.23, 4.02, border=True)

    pivots_b2 = [
        ("BGE-small & Standalone TF-IDF", "General English collapsed to 63.7 hF1 under masking; standalone TF-IDF missed synonyms — blending 30% TF-IDF + 70% SapBERT LoRA hits 85.1 hF1.", C_TEAL),
        ("Random-Batch LoRA & MLP Head", "Random batches starved sibling positives; MLP dropped −9.5% vs. SVC → adopted P×K-batched LoRA (PK-LoRA) + OvR LinearSVC.", C_AMBER),
        ("Meta-MLP & Name-Biased Gate", "Opaque 160-param stacker hid branch weights; early name-biased gate had 11.0% Real False Positive Rate (FPR) → monotonic 2D Platt & 8-signal gate.", C_BLUE),
        ("KEGG External Bulk Data", "Abandoned due to restrictive bulk-download licensing → switched to WikiPathways (CC0 1.0 Public Domain, N = 959).", C_NAVY),
    ]
    for i, (h, txt, col) in enumerate(pivots_b2):
        cx = 0.55 + i * 3.10
        add_rect(s14, cx, 5.60, 2.93, 1.38, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s14, cx, 5.60, 2.93, 0.06, fill_color=col)
        add_textbox(s14, cx + 0.12, 5.71, 2.69, 0.30, h, font_size=10.3, bold=True, color=col)
        add_textbox(s14, cx + 0.12, 6.02, 2.69, 0.90, txt, font_size=9.2, color=C_SLATE)

    # =========================================================================
    # SLIDE 15 — BRANCH 2 FINAL (HYBRID) & COMPLEMENTARITY
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_chrome(s15, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Branch 2 Final: Hybrid SapBERT + Lexical & Cross-Modal Rescue", 15,
               "Strictly within Branch 2, combining 70% SapBERT PK-LoRA with 30% word/char TF-IDF lifts every metric while preserving branch separation.")

    fit_image(s15, V4_DIR / "v4_plot_15_complementarity.png", 0.55, 1.44, 12.23, 4.12, border=True)

    add_rect(s15, 0.55, 5.70, 6.02, 1.26, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s15, 0.55, 5.70, 0.08, 1.26, fill_color=C_TEAL)
    add_textbox(s15, 0.74, 5.77, 5.72, 0.26, "Why Both Branches Matter (N = 316 Unique Test)", font_size=11.5, bold=True, color=C_NAVY)
    add_bullets(s15, 0.74, 6.04, 5.72, 0.88, [
        ("Mutual Rescue: ", "Genes rescue 6.0% of curated and 12.7% of keyword-masked pathways where hybrid names fail (Oracle ceiling 84.2% / 82.0%)."),
        ("Consensus Precision: ", "When both branches independently predict the same compartment (n = 168), exact accuracy hits 94.6%."),
    ], font_size=9.6, space_after=3)

    add_rect(s15, 6.76, 5.70, 6.02, 1.26, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s15, 6.76, 5.70, 0.08, 1.26, fill_color=C_BLUE)
    add_textbox(s15, 6.95, 5.77, 5.72, 0.26, "Why Semantic + Lexical Synergy Works Inside Branch 2", font_size=11.5, bold=True, color=C_NAVY)
    add_bullets(s15, 6.95, 6.04, 5.72, 0.88, [
        ("Complementary Inductive Biases: ", "SapBERT PK-LoRA (98K params, 0.09%) captures UMLS synonyms while word(1–2)/char-wb(3–5) TF-IDF locks onto exact acronyms (MAPK, SLC, CYP)."),
        ("Consistent Lift: ", "Full M=10 +2.2% (78.2%), Masked +2.5% (69.3%), No-Disease +2.2% (77.4%), and Multi-Label F1 +3.1% (76.9%)."),
    ], font_size=9.5, space_after=3)

    # =========================================================================
    # SLIDE 16 (NEW) — VERSION 2 ABLATION SCORECARD: ADOPTED VS ABANDONED
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_chrome(s16, "PART 5  |  VERSION 2 ABLATION SCORECARD", "Evidence-Driven Upgrades: What Won vs. What Was Abandoned", 16,
               "Every Version 2 idea was strictly ablated on the exact same N = 316 leak-free split — only verified winners entered production.")

    fit_image(s16, V4_DIR / "v4_plot_16_ablation_scorecard.png", 0.55, 1.44, 12.23, 4.12, border=True)

    abl_cards = [
        ("Adopted: Same-Space PPI + Hybrid B2",
         "Diffusing STRING physical PPI (≥850) in-place inside HGNC vocabulary (not a separate block) + 0.70/0.30 Hybrid B2 + Monotonic 2D Platt drove +2.22% Full, +3.48% Masked & +3.4% ML F1.", C_TEAL),
        ("Abandoned: GO IC, DAG & Complex Portal",
         "TF-IDF already applies corpus IDF so GO Information Content (IC) double-penalized informative terms (−1.3%); GO DAG 1-hop was flat; Complex Portal covered fewer genes than HGNC families.", C_CORAL),
        ("Abandoned: 8-Feat Gate, Depth Platt & MONDO",
         "8-feature meta-gate overfit 617 OOF disagreements (−2.2%); Depth-Stratified Platt broke cross-depth ranking (−2.5%); MONDO ontology matched only 18/316 Reactome titles (−1.0%).", C_AMBER),
    ]
    for i, (h, txt, col) in enumerate(abl_cards):
        cx = 0.55 + i * 4.16
        add_rect(s16, cx, 5.70, 3.92, 1.28, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s16, cx, 5.70, 3.92, 0.06, fill_color=col)
        add_textbox(s16, cx + 0.14, 5.80, 3.64, 0.26, h, font_size=10.4, bold=True, color=col)
        add_textbox(s16, cx + 0.14, 6.08, 3.64, 0.84, txt, font_size=9.0, color=C_SLATE)

    # =========================================================================
    # SLIDE 17 — MASTER BENCHMARK ACROSS ALL 6 REGIMES
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_chrome(s17, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Master Evaluation: All 6 Operating Regimes (Version 2)", 17,
               "Evaluated end-to-end across six operating regimes on N = 316 unique held-out Reactome pathways (0 pathway_id overlap).")

    fit_image(s17, V4_DIR / "v4_plot_17_master_6_regimes.png", 0.55, 1.44, 12.23, 4.22, border=True)

    highlights = [
        ("89.6% / 99.4%", "Level-1 Acc / Top-5", "+1.9% over Branch 2 (29 domains)", C_NAVY),
        ("82.3% / 0.865", "M=10 Top-1 / Tree hF1", "+4.1% over B2 • +2.2% vs. prior", C_TEAL),
        ("76.6% (+7.3%)", "Keyword-Masked M=10", "Largest fusion gain (+3.5% vs. prior)", C_BLUE),
        ("78.6% (n=84)", "Low-Overlap Generalization", "Test sets with max train Jaccard < 0.20", C_AMBER),
    ]
    for i, (val, lbl, sub, col) in enumerate(highlights):
        cx = 0.55 + i * 3.10
        add_rect(s17, cx, 5.80, 2.93, 1.18, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s17, cx, 5.80, 0.08, 1.18, fill_color=col)
        add_textbox(s17, cx + 0.16, 5.87, 2.68, 0.36, val, font_size=16.5, bold=True, color=col)
        add_textbox(s17, cx + 0.16, 6.24, 2.68, 0.26, lbl, font_size=10.8, bold=True, color=C_NAVY)
        add_textbox(s17, cx + 0.16, 6.51, 2.68, 0.36, sub, font_size=9.3, color=C_MUTED)

    # =========================================================================
    # SLIDE 18 — NATIVE MULTI-LABEL OvR & MONOTONIC 2D PLATT
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_chrome(s18, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Native Multi-Label OvR, Monotonic 2D Platt & Split Rescue", 18,
               "Enforcing non-negative 2D Platt slopes on 5-fold inner-OOF cuts false positives and false negatives across every mode.")

    fit_image(s18, V4_DIR / "v4_plot_18_multilabel.png", 0.55, 1.44, 12.23, 4.02, border=True)

    ml_cards = [
        ("1. Unique-Pathway OvR Training",
         "Binary OneVsRest LinearSVC on 2,018 unique leaves removes contradictory negatives on Reactome's 41 multi-branch leaves → Dual Top-1 reaches 82.3% (80.9% F1, 0.865 hF1).", C_NAVY),
        ("2. Monotonic 5-Fold Inner-OOF Platt",
         "Bounding a₁, a₂ ≥ 0 eliminates collinear negative slopes on raw_leaf, lifting Strict Multi-Label (τ=0.40) to 80.2% Prec / 80.7% Rec / 80.5% F1 (−16 FP, −8 FN).", C_TEAL),
        ("3. CLI Split Rescue Operating Point",
         "Adds distinct-domain Branch-Split Rescue (P_gene ≥ 0.50 & P_name ≥ 0.45), maximizing Recall (81.0%, TP=265, lowest FN=62) while cutting FP 115 → 96 (−19 FP).", C_BLUE),
    ]
    for i, (head, desc, col) in enumerate(ml_cards):
        cx = 0.55 + i * 4.16
        add_rect(s18, cx, 5.60, 3.92, 1.38, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s18, cx, 5.60, 3.92, 0.06, fill_color=col)
        add_textbox(s18, cx + 0.14, 5.71, 3.64, 0.28, head, font_size=10.8, bold=True, color=col)
        add_textbox(s18, cx + 0.14, 6.00, 3.64, 0.92, desc, font_size=9.4, color=C_SLATE)

    # =========================================================================
    # SLIDE 19 — HOW THE BIOLOGICAL FITNESS GATE WORKS
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_chrome(s19, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "How the Random-Gene Biological Fitness Gate Works", 19,
               "Rejecting random, noisy, or overly diffuse gene lists using 8 length-aware signals calibrated on active Reactome genes.")

    add_rect(s19, 0.55, 1.42, 12.23, 4.18, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s19, GENAI_DIR / "fitness_gate_schematic.jpg", 0.72, 1.49, 11.89, 4.04, border=False)

    fg_cards = [
        ("1. Composition-Grounded Signals",
         "A curated name alone can score 94%+ in Branch 2 even when the gene list is diffuse or random. Grounding 6 of 8 signals in gene margins, Jaccard, and GO-BP coherence catches noise reliably.", C_TEAL),
        ("2. Length-Aware Tier-1 Calibration",
         "Small 4-gene lists behave differently from 32-gene lists. Calibrating on uniform random sets drawn strictly from 10,371 active Reactome genes (the hardest null) yields 0.993 ROC-AUC.", C_PURPLE),
        ("3. Three Tiers + Sub-Module Recovery",
         "FIT_CONFIDENT demands Fitness ≥ 0.879 AND domain agreement (0.0% mismatched random); UNFITTABLE (< 0.332) discards noise and runs STRING PPI clustering on broad sets (≥ 12g).", C_CORAL),
    ]
    for i, (h, txt, col) in enumerate(fg_cards):
        cx = 0.55 + i * 4.16
        add_rect(s19, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s19, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s19, cx + 0.14, 5.83, 3.64, 0.25, h, font_size=10.5, bold=True, color=col)
        add_textbox(s19, cx + 0.14, 6.09, 3.64, 0.85, txt, font_size=9.0, color=C_SLATE)

    # =========================================================================
    # SLIDE 20 — FITNESS GATE & REDUNDANCY FILTER EVALUATION
    # =========================================================================
    s20 = prs.slides.add_slide(blank)
    add_chrome(s20, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Tier-1 Random-Gene Fitness Gate & Redundancy Filter", 20,
               "Re-calibrated on N = 316 unique real pathways vs. N = 150 active-Reactome random gene lists (lengths 4–32).")

    fit_image(s20, V4_DIR / "v4_plot_20_fitness_gate.png", 0.55, 1.44, 12.23, 4.02, border=True)

    add_rect(s20, 0.55, 5.60, 12.23, 1.38, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s20, 0.55, 5.60, 0.10, 1.38, fill_color=C_TEAL)
    add_bullets(s20, 0.78, 5.68, 11.85, 1.24, [
        ("Stronger Separation (0.9933 Dual / 0.9918 Gene-Only ROC-AUC): ", "Rejects 95.3% of mismatched-name random lists as UNFITTABLE and allows 0.0% into FIT_CONFIDENT (3.48% real FPR; 1.3% no-name random reach Confident)."),
        ("High Reliability in FIT_CONFIDENT (n = 188, 59.5%): ", "Achieves 89.4% Top-1 Any-Hit, 92.9 hF1, 96.3% Level-1 accuracy, and 97.3% Top-5 recall."),
        ("Zero Spurious Sub-Modules on Random Sets: ", "Running STRING physical PPI (≥700) Louvain decomposition on all Tier-1 random sets ≥ 20 genes produced 0 / 73 (0.0%) false sub-modules."),
    ], font_size=9.6, space_after=4)

    # =========================================================================
    # SLIDE 21 — PACKAGED CLI & ZOOMED READABLE PDF PREVIEW
    # =========================================================================
    s21 = prs.slides.add_slide(blank)
    add_chrome(s21, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Packaged Python CLI & Researcher-First Report UX", 21,
               "One-command local CPU execution (~3s for 10 pathways) producing audit-ready Markdown, Landscape PDF, and CSV reports.")

    add_rect(s21, 0.55, 1.46, 5.30, 2.02, fill_color=C_NAVY_DARK, rounded=True)
    add_textbox(s21, 0.74, 1.56, 4.92, 0.24, "TERMINAL  •  LOCAL CPU (~3s BUNDLE LOAD, ~3s MAP)", font_size=8.7, bold=True, color=C_MINT)
    add_textbox(s21, 0.74, 1.84, 4.92, 1.56,
                "$ pathwaymapper wikipathways_10_sample.csv \\\n"
                "    --pdf --summary-csv summary.csv\n\n"
                "# Optional overrides:\n"
                "$ pathwaymapper degs.csv --strict --max-labels 2\n"
                "$ pathwaymapper degs.csv --no-decompose --single-label",
                font_size=8.9, color=RGBColor(0xE2, 0xE8, 0xF0), font_name=FONT_MONO)

    add_rect(s21, 0.55, 3.62, 5.30, 3.32, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_textbox(s21, 0.75, 3.74, 4.90, 0.30, "Designed for Transparent Curation", font_size=13.5, bold=True, color=C_NAVY)
    add_bullets(s21, 0.75, 4.10, 4.90, 2.74, [
        ("Flexible 2-Column CSV: ", "Handles HGNC symbols, aliases, or Entrez IDs; unnamed rows route 100% to Branch 1 (56.3% M=10 / 65.8% L1)."),
        ("Metric & Parameter Guide: ", "Built-in Page 2 glossary defines Fitness, W(G/N), Path z, P_fit, and Bio-Cos for biologists."),
        ("Decomposed Sub-Modules: ", "Broad UNFITTABLE gene lists automatically display a dedicated sub-module table right inside the PDF & CSV."),
        ("Conservative Safeguard: ", "Discarded sets still show tentative matches & Top-10 evidence so curators retain full authority."),
    ], font_size=10.4, space_after=6)

    add_rect(s21, 6.06, 1.46, 6.72, 0.38, fill_color=C_NAVY, rounded=True)
    add_textbox(s21, 6.20, 1.51, 6.44, 0.28, "Zoomed Excerpt — Generated Version 2 Landscape PDF Executive Summary",
                font_size=9.8, bold=True, color=C_WHITE)
    fit_image(s21, V4_DIR / "v4_plot_21_pdf_zoom_crop.png", 6.06, 1.96, 6.72, 3.62, border=True)

    cols_r = [
        ("Fitness & Agreement", "Shows calibrated score, tier badge, and EXACT / SAME_DOMAIN / CONFLICT tag.", C_TEAL),
        ("Sub-Module Callout", "Inline teal indicator highlights coherent sub-modules recovered from UNFITTABLE sets.", C_AMBER),
        ("Provenance & Weights", "Every assigned compartment carries [Gene+Name] / [Gene-Driven] / [Name-Driven].", C_BLUE),
    ]
    for i, (ch, cd, cc) in enumerate(cols_r):
        rx = 6.06 + i * 2.28
        add_rect(s21, rx, 5.72, 2.16, 1.22, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s21, rx, 5.72, 2.16, 0.06, fill_color=cc)
        add_textbox(s21, rx + 0.10, 5.82, 1.96, 0.24, ch, font_size=9.2, bold=True, color=cc)
        add_textbox(s21, rx + 0.10, 6.08, 1.96, 0.80, cd, font_size=8.5, color=C_SLATE)

    # =========================================================================
    # SLIDE 22 — DEMO OVERVIEW: 10 UNSEEN WIKIPATHWAYS
    # =========================================================================
    s22 = prs.slides.add_slide(blank)
    add_chrome(s22, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Live Demo: 10 Unseen Human WikiPathways (CC0 1.0)", 22,
               "Randomly sampled external pathways (20–93 genes, 100% HGNC matched) mapped end-to-end with zero manual tuning.")

    demo_kpis = [
        ("10 / 10", "HGNC Normalized", "20–93 genes per pathway", C_NAVY),
        ("2  (20%)", "FIT_CONFIDENT", "Score ≥ 0.879 + Domain Agree", C_TEAL),
        ("6  (60%)", "FIT_UNKNOWN", "Incl. Titin PPI Exact-Agree", C_AMBER),
        ("2  (20%)", "UNFITTABLE", "Both decomposed → 10 Modules", C_CORAL),
        ("1 Alert", "OVERLAP_MODERATE", "p27 reg. (Jaccard = 0.231)", C_BLUE),
    ]
    for i, (val, lbl, sub, col) in enumerate(demo_kpis):
        cx = 0.55 + i * 2.48
        add_rect(s22, cx, 1.44, 2.32, 1.00, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s22, cx, 1.44, 2.32, 0.06, fill_color=col)
        add_textbox(s22, cx + 0.10, 1.54, 2.12, 0.36, val, font_size=17.5, bold=True, color=col)
        add_textbox(s22, cx + 0.10, 1.92, 2.12, 0.24, lbl, font_size=9.8, bold=True, color=C_NAVY)
        add_textbox(s22, cx + 0.10, 2.16, 2.12, 0.24, sub, font_size=8.4, color=C_MUTED)

    fit_image(s22, V4_DIR / "v4_plot_22_wiki10.png", 0.55, 2.58, 12.23, 4.38, border=True)

    # =========================================================================
    # SLIDE 23 — DEMO DEEP DIVE 1/2: PRECISION, PPI RESCUE & CANDID TRADE-OFF
    # =========================================================================
    s23 = prs.slides.add_slide(blank)
    add_chrome(s23, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Demo Deep Dive (1/2): Depth-4 Precision, PPI Rescue & Review", 23,
               "How STRING PPI diffusion and Hybrid Branch 2 sharpen real external mappings — and flag eponym conflicts honestly for curators.")

    fit_image(s23, V4_DIR / "v4_plot_23_case_studies.png", 0.55, 1.44, 12.23, 4.18, border=True)

    case_cards = [
        ("Depth-4 Upgrade & Confident Hits",
         "#1 COVID-19 upgrades from L3 Viral Infections to exact Depth-4 SARS-CoV Infections (B1 flags Innate Immunity).\n#2 Cardiac progenitor hits 81.7% fused P (82.1% B2, FIT_CONFIDENT).", C_NAVY),
        ("STRING PPI Exact-Agree Rescue",
         "#9 Titin cardiomyocyte signaling (33g) moves from UNFITTABLE to EXACT_AGREE Muscle contraction [Gene+Name] as physical PPI links TTN & TCAP to sarcomere genes.", C_BLUE),
        ("Candid External Eponym Trade-Off",
         "#4 Kleefstra syndrome: B1 surges to 76.9% Chromatin organization (BAF complex), while lexical 'syndrome' nudges B2 to SLC disorders (17.8%) → flagged BRANCH_CONFLICT for review.", C_AMBER),
    ]
    for i, (h, txt, col) in enumerate(case_cards):
        cx = 0.55 + i * 4.16
        add_rect(s23, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s23, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s23, cx + 0.14, 5.84, 3.64, 0.26, h, font_size=10.4, bold=True, color=col)
        add_textbox(s23, cx + 0.14, 6.10, 3.64, 0.84, txt, font_size=8.9, color=C_SLATE)

    # =========================================================================
    # SLIDE 24 — DEMO DEEP DIVE 2/2: SUB-MODULE DECOMPOSITION ON BROAD PATHWAYS
    # =========================================================================
    s24 = prs.slides.add_slide(blank)
    add_chrome(s24, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Demo Deep Dive (2/2): Sub-Module Decomposition on Broad Diagrams", 24,
               "Broad multi-system WikiPathways stay safely UNFITTABLE — yet STRING physical PPI clustering recovers coherent cascades inside.")

    fit_image(s24, V4_DIR / "v4_plot_24_submodules.png", 0.55, 1.44, 12.23, 4.18, border=True)

    decomp_cards = [
        ("Vitamin B12 (54g) → 4 Clean Sub-Modules",
         "Whole diagram stays DISCARDED (Fit 0.028), while Louvain separates Plasma lipoproteins (9g, Fit 1.00, P 76.6%), Coagulation (5g, Fit 1.00), Innate NF-κB (4g), and B12/Endocytosis (7g).", C_TEAL),
        ("CRH Signaling (93g) → Exact 4-Gene Core",
         "Whole 93-gene neuro-immune-endocrine overview stays DISCARDED (Fit 0.145), yet clustering isolates the exact 4-gene CRH, CRHBP, CRHR1, CRHR2 core → Class A/1 GPCRs (Fit 0.959, P 54.5%).", C_BLUE),
        ("Zero False Positives on Random Lists",
         "Tested across all 73 Tier-1 active-Reactome random gene lists ≥ 20g (matching Wiki10's 20–93g range): deterministic STRING PPI (≥700) clustering gave 0 / 73 (0.0%) spurious modules.", C_NAVY),
    ]
    for i, (h, txt, col) in enumerate(decomp_cards):
        cx = 0.55 + i * 4.16
        add_rect(s24, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s24, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s24, cx + 0.14, 5.84, 3.64, 0.26, h, font_size=10.4, bold=True, color=col)
        add_textbox(s24, cx + 0.14, 6.10, 3.64, 0.84, txt, font_size=8.9, color=C_SLATE)

    # =========================================================================
    # SLIDE 25 — SUMMARY & FINAL HELD-OUT BENCHMARKS
    # =========================================================================
    s25 = prs.slides.add_slide(blank)
    add_chrome(s25, "PART 7  |  SUMMARY", "Summary & Final Held-Out Benchmarks (Version 2)", 25,
               "Deterministic domain engineering + hybrid biomedical NLP + monotonic multi-label calibration + sub-module decomposition.")

    add_rect(s25, 0.55, 1.48, 5.38, 5.42, fill_color=C_NAVY, rounded=True)
    add_rect(s25, 0.80, 1.68, 1.65, 0.05, fill_color=C_MINT)
    add_textbox(s25, 0.80, 1.82, 4.88, 0.36, "Three Core Takeaways", font_size=16.5, bold=True, color=C_WHITE)

    takeaways = [
        ("1. Physical PPI + Bio-Enrichment Beats ORA",
         "HGNC normalization + same-space STRING PPI (≥850) + families + GO + prototype centroids beat Hypergeometric ORA by +17.7% (56.3% M=10; 65.8% L1) with inspectable weights."),
        ("2. Hybrid NLP + Monotonic Calibration",
         "Pairing 70% SapBERT PK-LoRA with 30% word/char TF-IDF and monotonic 2D Platt reaches 82.3% M=10 Top-1 (80.9% F1), 76.6% Masked (+7.3% over B2; +3.5% vs. v1), and 80.5% Strict ML F1."),
        ("3. Calibrated Skepticism + Sub-Modules",
         "The 0.993-AUC fitness gate rejects 95.3% of mismatched random sets (0.0% Confident) while STRING Louvain decomposes broad UNFITTABLE diagrams with 0.0% random false modules."),
    ]
    for idx, (head, desc) in enumerate(takeaways):
        ty = 2.30 + idx * 1.46
        add_textbox(s25, 0.80, ty, 4.88, 0.30, head, font_size=11.8, bold=True, color=C_MINT)
        add_textbox(s25, 0.80, ty + 0.33, 4.88, 1.02, desc, font_size=10.2, color=RGBColor(0xE2, 0xE8, 0xF0))

    add_rect(s25, 6.14, 1.48, 6.64, 3.74, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s25, 6.14, 1.48, 6.64, 0.40, fill_color=C_TEAL)
    add_textbox(s25, 6.30, 1.54, 6.34, 0.28, "FINAL HELD-OUT BENCHMARKS  (ADAPTIVE M=10 • N=316 PATHWAYS / 327 PAIRS)",
                font_size=9.4, bold=True, color=C_WHITE)

    bt_shape = s25.shapes.add_table(6, 9, Inches(6.22), Inches(1.96), Inches(6.48), Inches(2.54))
    bt = bt_shape.table
    for ci, cw in enumerate([Inches(1.94), Inches(0.60), Inches(0.60), Inches(0.60), Inches(0.58), Inches(0.58), Inches(0.52), Inches(0.53), Inches(0.53)]):
        bt.columns[ci].width = cw

    b_hdrs = ["Model / Mode", "Top-1", "Prec", "Rec", "F1", "hF1", "TP", "FP", "FN"]
    b_rows = [
        ["Branch 1 (gene + PPI)", "56.3%", "56.4%", "55.4%", "55.9%", "0.625", "181", "140", "146"],
        ["Branch 2 (Hybrid NLP)", "78.2%", "77.0%", "76.8%", "76.9%", "0.851", "251", "75", "76"],
        ["Combined Top-1", "82.3%", "82.3%", "79.5%", "80.9%", "0.865", "260", "56", "67"],
        ["Combined (τ=0.40)", "82.3%", "80.2%", "80.7%", "80.5%", "0.864", "264", "65", "63"],
        ["Combined + Rescue*", "82.3%", "73.4%", "81.0%", "77.0%", "0.828", "265", "96", "62"],
    ]

    for ci, ht in enumerate(b_hdrs):
        cell = bt.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.06); cell.margin_right = Inches(0.05)
        p = cell.text_frame.paragraphs[0]; p.text = ht
        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.RIGHT
        p.font.name = FONT_MAIN; p.font.size = Pt(8.8); p.font.bold = True; p.font.color.rgb = C_WHITE

    for ri, rvals in enumerate(b_rows, start=1):
        is_comb = ri >= 3
        bg_c = C_TEAL_LIGHT if ri == 3 else (C_BG if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(rvals):
            cell = bt.cell(ri, ci)
            cell.fill.solid(); cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06); cell.margin_right = Inches(0.05)
            p = cell.text_frame.paragraphs[0]; p.text = val
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.RIGHT
            p.font.name = FONT_MAIN; p.font.size = Pt(8.6)
            p.font.bold = (ci == 0) or (ri == 3 and ci in (1, 2, 4, 5, 7)) or (ri == 5 and ci in (3, 6, 8))
            p.font.color.rgb = C_TEAL if (ri == 3 and ci in (1, 2, 4, 5)) else (C_BLUE if (ri == 5 and ci in (3, 6, 8)) else (C_NAVY if is_comb else C_SLATE))

    add_rect(s25, 6.22, 4.58, 6.48, 0.54, fill_color=C_BG, line_color=C_BORDER, line_pt=0.8, rounded=True)
    add_textbox(s25, 6.32, 4.64, 6.28, 0.44,
                "*Default CLI (max Recall & TP, lowest FN=62); B1/B2 rows in multi-label mode (τ=0.35/0.40). L1: 89.6% / 99.4% Top-5.\n"
                "Fitness Gate: 0.993 Dual ROC-AUC  •  89.4% Top-1 in FIT_CONFIDENT  •  95.3% Mismatched Rnd Rejected (0.0% Conf.)",
                font_size=7.6, bold=True, color=C_NAVY)

    add_rect(s25, 6.14, 5.38, 6.64, 1.52, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.2, rounded=True)
    add_textbox(s25, 6.34, 5.50, 6.24, 0.28, "OPEN-SOURCE CODE, ABLATIONS, TESTS & REPORTS", font_size=10.2, bold=True, color=C_TEAL)
    add_textbox(s25, 6.34, 5.82, 6.24, 0.34, "https://github.com/anerster/pathwaymapper", font_size=13.5, bold=True, color=C_NAVY)
    add_textbox(s25, 6.34, 6.20, 6.24, 0.56, "Packaged CLI, STRING PPI & Hybrid B2 engine, monotonic 2D Platt config,\nablation notebooks, automated tests, and WikiPathways reports.", font_size=10.0, color=C_SLATE)

    prs.save(str(OUT_PPTX))
    print(f"Saved {len(prs.slides)}-slide EGM-hardened Version 2 (v4) deck to: {OUT_PPTX}")


if __name__ == "__main__":
    build_deck_v4()
