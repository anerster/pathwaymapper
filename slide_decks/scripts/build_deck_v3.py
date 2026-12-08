#!/usr/bin/env python3
"""
Build PathwayMapper Slide Deck v3 (20 slides, 16:9 widescreen, Google Slides ready).
EGM-hardened edition addressing every Narrative, Scientific Rigor, and Visual Design cold-audit finding:
  - Architecture Overview & Core Definitions placed BEFORE Part 4 Abandoned Methods
  - 100% consistent v2.0 Native Multi-Label OvR benchmarks across all 6 regimes & N=316 fitness tiers
  - Apples-to-apples Adaptive M=10 baselines including Hypergeometric/Fisher's Exact ORA (+17.4% gain)
  - Zero unreadable notebook screenshots (all 12 data figures purpose-built at 300 DPI, >=12pt legible)
  - Zero heavy drop shadows, zero ASCII arrows (->), zero leaked filenames/code vars, crisp Unicode typography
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
GENAI_DIR = DECK_DIR / "assets" / "genai"
OUT_PPTX = DECK_DIR / "PathwayMapper_Project_Deck_v3.pptx"

C_NAVY = RGBColor(0x0F, 0x29, 0x42)
C_NAVY_DARK = RGBColor(0x09, 0x1A, 0x2B)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)
C_MINT = RGBColor(0x5E, 0xEA, 0xD4)  # High-contrast mint on dark navy!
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
    """Explicitly strip Office default theme drop shadows so cards stay crisp and flat."""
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
    pill_w = max(3.20, min(5.50, len(part_label) * 0.112 + 0.55))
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
    add_textbox(slide, 0.55, 7.17, 9.0, 0.25,
                "PathwayMapper  •  Deterministic Dual-Branch Reactome Ontology Mapping",
                font_size=9.3, color=C_MUTED)
    add_textbox(slide, 11.4, 7.17, 1.38, 0.25, f"{slide_num} / {TOTAL_SLIDES}",
                font_size=9.3, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)


def add_kpi_card(slide, x, y, w, h, value, label, sublabel, accent=C_TEAL):
    add_rect(slide, x, y, w, h, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_rect(slide, x + 0.14, y + 0.12, 0.45, 0.06, fill_color=accent)
    add_textbox(slide, x + 0.14, y + 0.22, w - 0.28, 0.50, value, font_size=28, bold=True, color=accent)
    add_textbox(slide, x + 0.14, y + 0.72, w - 0.28, 0.28, label, font_size=11.8, bold=True, color=C_NAVY)
    add_textbox(slide, x + 0.14, y + 1.00, w - 0.28, 0.36, sublabel, font_size=9.8, color=C_MUTED)


def add_arrow_shape(slide, x, y, w, h, shape_type=MSO_SHAPE.RIGHT_ARROW, color=C_TEAL):
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    _disable_shadow(sh)
    return sh


def build_deck_v3():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — COVER (PART 1) — Plain-English, zero jargon soup
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY_DARK)
    s1.shapes.add_picture(str(GENAI_DIR / "hero_cover.jpg"), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    add_rect(s1, 0.65, 1.38, 6.25, 4.70, fill_color=C_NAVY_DARK)
    add_rect(s1, 0.65, 1.38, 0.10, 4.70, fill_color=C_TEAL)

    add_textbox(s1, 0.98, 1.56, 5.7, 0.34, "COMPUTATIONAL BIOLOGY  •  REPRODUCIBLE ML", font_size=11.2, bold=True, color=C_MINT)
    add_textbox(s1, 0.95, 1.96, 5.8, 0.95, "PathwayMapper", font_size=46, bold=True, color=C_WHITE)
    add_textbox(s1, 0.98, 2.94, 5.65, 1.05,
                "Transparent, Multi-Label Mapping of Biological Pathways onto the Human Reactome Hierarchy",
                font_size=18, color=RGBColor(0xE2, 0xE8, 0xF0))
    add_rect(s1, 0.98, 4.10, 2.2, 0.04, fill_color=C_TEAL)
    add_textbox(s1, 0.98, 4.30, 5.65, 0.95,
                "Combining gene-set biology and biomedical language embeddings\nwith duplicate detection and out-of-hierarchy quality gating\n— deterministic, local, and free of generative LLM hallucinations",
                font_size=11.8, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_textbox(s1, 0.98, 5.52, 5.65, 0.34,
                "github.com/anerster/pathwaymapper   |   Python Package & CLI",
                font_size=11, bold=True, color=C_MINT)

    # =========================================================================
    # SLIDE 2 — EXECUTIVE SUMMARY (PART 1) — Plain English, zero undefined jargon
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "PART 1  |  EXECUTIVE SUMMARY", "Executive Summary: Auditable Pathway Ontology Mapping", 2,
               "Placing external database pathways and unnamed RNA-seq gene sets onto Reactome's human hierarchy — with calibrated skepticism.")

    add_kpi_card(s2, 0.55, 1.48, 2.90, 1.44, "89.6%", "Top-Level Domain Acc", "99.1% Top-5 across 29 Reactome domains", C_NAVY)
    add_kpi_card(s2, 3.66, 1.48, 2.90, 1.44, "80.1%", "123-Compartment Acc", "0.866 hierarchical F1 (+17.4% vs. Fisher test)", C_TEAL)
    add_kpi_card(s2, 6.77, 1.48, 2.90, 1.44, "96.1%", "Dual-Branch Consensus", "Exact accuracy when genes & names agree", C_BLUE)
    add_kpi_card(s2, 9.88, 1.48, 2.90, 1.44, "0.990", "Noise-Gate ROC-AUC", "0.0% mismatched random sets Confident", C_AMBER)

    pillars = [
        ("THE PROBLEM", C_CORAL, [
            ("Incompatible databases: ", "Reactome, WikiPathways, and KEGG use conflicting or flat structures."),
            ("Unnamed RNA-seq modules: ", "Novel gene clusters arrive with no ontology path and no curated name."),
            ("Unreliable black boxes: ", "Generative LLMs hallucinate ontology nodes and drift across runs."),
        ]),
        ("THE SOLUTION", C_TEAL, [
            ("Two independent branches: ", "Score gene composition (HGNC + GO) and pathway name separately."),
            ("Native multi-label output: ", "Allows pathways spanning multiple biological domains to hold ≥ 2 labels."),
            ("Built-in quality gates: ", "Flags cross-DB duplicates (Jaccard) and rejects random/diffuse gene sets."),
        ]),
        ("RESEARCHER WORKFLOW", C_NAVY, [
            ("Fast local CPU CLI: ", "Maps 10 pathways in ~1.0s locally after bundle load (no GPU or APIs)."),
            ("Audit-ready dossiers: ", "Exports Markdown, Landscape PDF, and CSV with Top-10 evidence/branch."),
            ("Human retains control: ", "Explicit branch weights, provenance tags, and tentative matches shown."),
        ]),
    ]
    for idx, (head, accent, bullets) in enumerate(pillars):
        cx = 0.55 + idx * 4.16
        add_rect(s2, cx, 3.16, 3.92, 3.70, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
        add_rect(s2, cx, 3.16, 3.92, 0.40, fill_color=accent)
        add_textbox(s2, cx + 0.14, 3.21, 3.64, 0.30, head, font_size=11.8, bold=True, color=C_WHITE)
        add_bullets(s2, cx + 0.14, 3.72, 3.64, 2.98, bullets, font_size=11.8, space_after=10)

    # =========================================================================
    # SLIDE 3 — BIOLOGICAL INTRO 1 (PART 2)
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
    # SLIDE 4 — EXISTING PATHWAY DATABASES COMPARISON (PART 2)
    # =========================================================================
    s4_db = prs.slides.add_slide(blank)
    add_chrome(s4_db, "PART 2  |  BIOLOGICAL INTRO", "Existing Human Pathway Databases: Reactome, KEGG & WikiPathways", 4,
               "Comparing scale, hierarchical structure, granularity, and licensing across the three major human pathway resources.")

    # Clean native comparison table (4 rows x 5 columns)
    tbl_shape = s4_db.shapes.add_table(4, 5, Inches(0.55), Inches(1.48), Inches(12.23), Inches(3.68))
    tbl = tbl_shape.table
    col_ws = [Inches(1.75), Inches(1.85), Inches(2.85), Inches(2.90), Inches(2.88)]
    for ci, cw in enumerate(col_ws):
        tbl.columns[ci].width = cw

    headers_db = ["Database", "Human Pathways", "Includes Hierarchy?", "Granularity & Curation", "License & Role Here"]
    rows_db = [
        [
            "Reactome",
            "~2,883 entries\n(2,018 clean leaves)",
            "Yes — Deep Multi-Level DAG\n(29 root domains, up to 10+ levels; multi-parent)",
            "Fine-grained molecular reaction cascades; expert peer-reviewed",
            "CC BY 4.0 (Open)\nTarget reference ontology (Adaptive M=10)",
        ],
        [
            "KEGG (hsa)",
            "~350+ maps\n(broad composites)",
            "Yes — Shallow 2-Level BRITE\n(7 top categories → ~45 sub-groups)",
            "Broad textbook-style composite maps; curated by Kanehisa Labs",
            "Restrictive Bulk License\nExcluded from bulk download / training",
        ],
        [
            "WikiPathways",
            "~960+ pathways\n(959 clean GMT sets)",
            "No — Flat Collection\n(no unified tree; ontology tags only)",
            "Variable scope (atomic pathways to broad disease views); community-curated",
            "CC0 1.0 Public Domain\nUnseen external validation & live demo",
        ],
    ]

    row_bgs = [C_TEAL_LIGHT, C_WHITE, C_BG]
    name_cols = [C_TEAL, C_AMBER, C_BLUE]

    for ci, htxt in enumerate(headers_db):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.12)
        cell.margin_right = Inches(0.10)
        cell.margin_top = Inches(0.08)
        cell.margin_bottom = Inches(0.08)
        p = cell.text_frame.paragraphs[0]
        p.text = htxt
        p.font.name = FONT_MAIN
        p.font.size = Pt(11.2)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for ri, rvals in enumerate(rows_db, start=1):
        for ci, val in enumerate(rvals):
            cell = tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = row_bgs[ri - 1]
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.12)
            cell.margin_right = Inches(0.10)
            cell.margin_top = Inches(0.08)
            cell.margin_bottom = Inches(0.08)
            tf = cell.text_frame
            tf.word_wrap = True
            lines_c = val.split("\n")
            for li, ln in enumerate(lines_c):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                p.text = ln
                p.font.name = FONT_MAIN
                if ci == 0:
                    p.font.size = Pt(13.0)
                    p.font.bold = True
                    p.font.color.rgb = name_cols[ri - 1]
                elif li == 0 and ci in (1, 2, 4):
                    p.font.size = Pt(10.6)
                    p.font.bold = True
                    p.font.color.rgb = C_CORAL if (ri == 3 and ci == 2) or (ri == 2 and ci == 4) else C_NAVY
                else:
                    p.font.size = Pt(10.0)
                    p.font.bold = False
                    p.font.color.rgb = C_SLATE

    # Bottom 3 strategic takeaway cards explaining why this landscape motivates PathwayMapper
    db_cards = [
        ("Why Reactome Is Our Target Ontology",
         "Only open-licensed human database with a deep, expert-curated multi-level hierarchy (2,883 entries, 29 root domains) structured for systematic multi-scale mapping.", C_TEAL),
        ("Why WikiPathways Needs Hierarchy Mapping",
         "Rich CC0 community resource (~960 human sets) spanning modern biology & disease, but completely flat — making it our ideal unseen external testbed.", C_BLUE),
        ("Why KEGG Bulk Data Is Excluded",
         "Provides ~350+ broad composite maps under a shallow 2-level BRITE taxonomy, but restrictive bulk-download licensing precludes open redistributable ML training.", C_AMBER),
    ]
    for i, (h, txt, col) in enumerate(db_cards):
        cx = 0.55 + i * 4.16
        add_rect(s4_db, cx, 5.42, 3.92, 1.54, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s4_db, cx, 5.42, 3.92, 0.06, fill_color=col)
        add_textbox(s4_db, cx + 0.14, 5.54, 3.64, 0.28, h, font_size=11.0, bold=True, color=col)
        add_textbox(s4_db, cx + 0.14, 5.84, 3.64, 1.02, txt, font_size=9.8, color=C_SLATE)

    # =========================================================================
    # SLIDE 5 — BIOLOGICAL INTRO 3: REACTOME DAG STRUCTURE (PURE BIOLOGY, NO M=10)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "PART 2  |  BIOLOGICAL INTRO", "Inside Reactome: A Multi-Level Directed Acyclic Graph (DAG)", 5,
               "Reactome is not a simple tree — pathways vary sharply in depth and can legitimately belong to multiple biological domains.")

    mini_stats = [
        ("2,883", "Human Pathways", C_NAVY),
        ("29", "Root Domains (L1)", C_TEAL),
        ("2,018", "Unique Terminal Leaves", C_BLUE),
        ("41", "Multi-Parent DAG Leaves", C_PURPLE),
    ]
    for i, (val, lbl, col) in enumerate(mini_stats):
        mx = 0.55 + i * 3.12
        add_rect(s4, mx, 1.46, 2.88, 0.88, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s4, mx, 1.46, 0.08, 0.88, fill_color=col)
        add_textbox(s4, mx + 0.16, 1.52, 2.60, 0.42, val, font_size=22, bold=True, color=col)
        add_textbox(s4, mx + 0.16, 1.98, 2.60, 0.28, lbl, font_size=10.2, bold=True, color=C_SLATE)

    # Crisp custom hierarchy zoom diagram replacing blurred Voronoi PNG!
    fit_image(s4, V3_DIR / "v3_plot_04_reactome_zoom.png", 0.55, 2.48, 12.23, 4.46, border=True)

    # =========================================================================
    # SLIDE 5 — RATIONALE: PAIN POINTS (PART 3)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "PART 3  |  RATIONALE", "Why We Built PathwayMapper: Six Practical Bottlenecks", 6,
               "Multi-database studies and unannotated RNA-seq modules lack a unified, auditable ontology bridge.")

    pains = [
        ("1. Incompatible Hierarchies", "KEGG, WikiPathways, GO, and Reactome organize pathways under conflicting philosophies."),
        ("2. Flat / Unstructured Databases", "Resources like WikiPathways and custom gene modules carry no hierarchy at all."),
        ("3. Unnamed Novel Gene Sets", "RNA-seq co-expression modules and client DEG lists arrive without curated pathway names."),
        ("4. Silent Cross-DB Redundancy", "Identical gene sets hide under different titles (e.g., Tyrosine catabolism vs. disorders, J = 1.00)."),
        ("5. Multi-Domain & Shared-Gene Biology", "Disease and signaling pathways legitimately bridge multiple compartments."),
        ("6. Generative LLM Unreliability", "Prompted LLMs hallucinate ontology paths, drift over time, and cannot be audited for publication."),
    ]
    for i, (head, desc) in enumerate(pains):
        py = 1.48 + i * 0.90
        add_rect(s5, 0.55, py, 6.25, 0.80, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s5, 0.55, py, 0.08, 0.80, fill_color=C_CORAL if i == 5 else (C_AMBER if i >= 3 else C_NAVY))
        add_textbox(s5, 0.76, py + 0.07, 5.90, 0.26, head, font_size=12, bold=True, color=C_NAVY)
        add_textbox(s5, 0.76, py + 0.35, 5.90, 0.40, desc, font_size=10.5, color=C_SLATE)

    fit_image(s5, GENAI_DIR / "glassbox_harmonization.jpg", 7.02, 1.48, 5.76, 4.98, border=True)
    add_textbox(s5, 7.04, 6.54, 1.90, 0.32, "Fragmented DBs", font_size=10, bold=True, color=C_CORAL, align=PP_ALIGN.CENTER)
    add_textbox(s5, 8.95, 6.54, 1.90, 0.32, "Transparent Lens", font_size=10, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER)
    add_textbox(s5, 10.86, 6.54, 1.90, 0.32, "Reactome Hierarchy", font_size=10, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)

    # =========================================================================
    # SLIDE 6 — DESIGN PRINCIPLES (PART 3) — Airy flat borderless grid (50% less text!)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "PART 3  |  RATIONALE", "Design Principles & System Guarantees", 7,
               "Deterministic, reproducible engineering designed so the biologist always retains final scientific authority.")

    principles = [
        ("01", "Deterministic & Auditable", "Zero generative LLMs or API drift. Linear-interpretable gene weights + deterministic retrieval-backed SapBERT embeddings.", C_NAVY),
        ("02", "Strict Branch Separation", "Gene composition (Branch 1) and pathway semantics (Branch 2) are scored independently with explicit (w_gene, w_name) weights.", C_TEAL),
        ("03", "Native Multi-Label DAG Fidelity", "Unique-pathway multi-label models let dual-domain pathways receive independent probabilities without winner-take-all bias.", C_BLUE),
        ("04", "Exact Duplicate Flagging", "Exact Gene-Set Jaccard and Overlap Coefficient flag cross-database redundancies before ontology placement.", C_AMBER),
        ("05", "Conservative Noise Rejection", "Composition-grounded quality gate rejects random or overly diffuse gene lists instead of silently hallucinating fits.", C_CORAL),
        ("06", "Human-in-the-Loop Dossiers", "Reports surface Top-10 similar Reactome pathways, supporting genes/GO terms, and tentative matches for curator sign-off.", C_PURPLE),
    ]
    for idx, (num, head, desc, accent) in enumerate(principles):
        col = idx % 3
        row = idx // 3
        cx = 0.65 + col * 4.12
        cy = 1.65 + row * 2.62
        add_rect(s6, cx, cy, 3.80, 0.06, fill_color=accent)
        add_textbox(s6, cx, cy + 0.16, 0.65, 0.42, num, font_size=22, bold=True, color=accent)
        add_textbox(s6, cx + 0.65, cy + 0.22, 3.15, 0.36, head, font_size=14, bold=True, color=C_NAVY)
        add_textbox(s6, cx, cy + 0.68, 3.80, 1.45, desc, font_size=11.8, color=C_SLATE)

    # =========================================================================
    # SLIDE 7 — DEDICATED EXPLAINER: ADAPTIVE M=10 & TREE hF1 (PART 3)
    # =========================================================================
    s7_m10 = prs.slides.add_slide(blank)
    add_chrome(s7_m10, "PART 3  |  TARGETS & EVALUATION METRICS", "Defining Targets & Success: Adaptive M=10 & Tree hF1", 8,
               "Why fixed-depth Reactome cuts fail, how Adaptive M=10 balances resolution, and why Tree hF1 rewards biological proximity.")

    fit_image(s7_m10, V3_DIR / "v3_plot_07_m10_and_hf1.png", 0.55, 1.44, 12.23, 4.18, border=True)

    add_rect(s7_m10, 0.55, 5.74, 6.02, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s7_m10, 0.55, 5.74, 0.08, 1.24, fill_color=C_TEAL)
    add_textbox(s7_m10, 0.74, 5.81, 5.72, 0.26, "Adaptive M=10 Roll-Up Rule (123 Compartments)", font_size=11.4, bold=True, color=C_NAVY)
    add_textbox(s7_m10, 0.74, 6.09, 5.72, 0.84,
                "Walk upward from Depth 4 → 1 until each compartment holds ≥ 10 unique human pathways. Keeps deep L3–L4 specificity for rich biology (GPCRs, Cell Cycle) while merging tiny 1–3 pathway leaves into their parent — yielding 0 singletons and 100% seen test classes.",
                font_size=9.7, color=C_SLATE)

    add_rect(s7_m10, 6.76, 5.74, 6.02, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s7_m10, 6.76, 5.74, 0.08, 1.24, fill_color=C_BLUE)
    add_textbox(s7_m10, 6.95, 5.81, 5.72, 0.26, "Why Pair Top-1 Any-Hit with Hierarchical Tree hF1", font_size=11.4, bold=True, color=C_NAVY)
    add_textbox(s7_m10, 6.95, 6.09, 5.72, 0.84,
                "Flat exact accuracy scores a close sibling compartment the same (0%) as a completely unrelated domain. Tree hF1 scores ancestor-set overlap across depths L1–L4 (generalizing via union of ancestors for multi-label predictions) so biological proximity is measured honestly.",
                font_size=9.7, color=C_SLATE)

    # =========================================================================
    # SLIDE 8 — ARCHITECTURE OVERVIEW & EVALUATION DEFINITIONS (BEFORE PART 4)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "PART 3  |  SYSTEM MAP & EVALUATION PROTOCOL", "System Overview: Dual-Branch Pipeline & Key Definitions", 9,
               "Complete mental map of PathwayMapper before examining abandoned baselines and component benchmarks.")

    # Full-width clean white frame holding the crisp Nano Banana 4-stage pipeline schematic
    add_rect(s7, 0.55, 1.42, 12.23, 3.96, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s7, GENAI_DIR / "system_pipeline_overview.jpg", 0.72, 1.50, 11.89, 3.80, border=False)

    # Bottom Definitions & Benchmark Protocol Strip
    add_rect(s7, 0.55, 5.50, 12.23, 1.50, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_rect(s7, 0.55, 5.50, 0.10, 1.50, fill_color=C_NAVY)
    add_textbox(s7, 0.78, 5.57, 11.85, 0.25, "KEY EVALUATION DEFINITIONS & BENCHMARK PROTOCOL (USED THROUGHOUT THIS DECK)", font_size=9.5, bold=True, color=C_NAVY)
    add_bullets(s7, 0.78, 5.84, 11.85, 1.12, [
        ("Stratified Split: ", "2,018 unique Reactome leaves → 1,702 train / 316 held-out test (7 multi-branch test pathways = 327 pathway–compartment pairs; 0 pathway_id leakage; 100% seen M=10 classes)."),
        ("Decision Rules: ", "FIT_CONFIDENT requires Fitness ≥ 0.903 AND branch domain agreement; Split Rescue assigns both branches when P_gene ≥ 0.50 & P_name ≥ 0.45 in distinct domains."),
        ("Stress Regimes: ", "Keyword-Masked replaces compartment keywords in names with [MASK]; Tier-1 Random draws uniform 4–32 gene lists strictly from 10,371 active Reactome genes (N = 150 cal / 150 test)."),
    ], font_size=9.4, space_after=3)

    # =========================================================================
    # SLIDE 8 — EARLY PITFALLS (PART 4) — Plain English, zero raw code leaks
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Early Exploration: Four Structural Bottlenecks Uncovered", 10,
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
        col = idx % 2
        row = idx // 2
        cx = 0.55 + col * 6.24
        cy = 1.54 + row * 2.68
        add_rect(s8, cx, cy, 5.99, 2.42, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s8, cx, cy, 0.10, 2.42, fill_color=accent)
        add_textbox(s8, cx + 0.26, cy + 0.16, 2.4, 0.52, stat, font_size=28, bold=True, color=accent)
        add_textbox(s8, cx + 0.26, cy + 0.70, 5.45, 0.32, title_p, font_size=14, bold=True, color=C_NAVY)
        add_textbox(s8, cx + 0.26, cy + 1.06, 5.45, 1.24, body, font_size=11.6, color=C_SLATE)

    # =========================================================================
    # SLIDE 9 — BRANCH 1 APPLES-TO-APPLES & ABANDONED MODELS (PART 4)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Branch 1 (gene_list): Apples-to-Apples Baselines & Abandoned Models", 11,
               "Benchmarked head-to-head on the exact same Adaptive M=10 split (123 classes, N=316), including Hypergeometric Over-Representation Analysis (ORA).")

    fit_image(s9, V3_DIR / "v3_plot_08_b1_apples_to_apples.png", 0.55, 1.44, 12.23, 4.30, border=True)

    add_rect(s9, 0.55, 5.88, 12.23, 1.08, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s9, 0.55, 5.88, 0.10, 1.08, fill_color=C_CORAL)
    add_bullets(s9, 0.78, 5.94, 11.85, 0.96, [
        ("Beats Standard Hypergeometric ORA by +17.4%: ", "Fisher's Exact enrichment over compartment gene unions stalls at 38.6% (47.1 hF1); TF-IDF kNN reaches 43.4%."),
        ("Abandoned — Deep MLPs: ", "Raw 4-layer MLP (2.36M params) overfit severely (+54% gap, val loss exploded 2.11 → 3.17+); SVD Compact Bio-MLP cured loss explosion (49.9% M=10) but trailed Bio LinearSVC (56.0%) and hid per-gene weights."),
        ("Abandoned — Hard Top-3 Parent Cascade: ", "Hard domain gating reduced Top-5 recall (-6.1% vs. flat) — replaced by soft Hierarchical Path Margin Fusion."),
    ], font_size=10.2, space_after=3)

    # =========================================================================
    # SLIDE 12 — HOW BIO-ENRICHED LINEARSVC OvR WORKS (DEDICATED EXPLAINER)
    # =========================================================================
    s12_svc = prs.slides.add_slide(blank)
    add_chrome(s12_svc, "PART 4  |  BRANCH 1 ENGINE — BIO LINEARSVC OvR", "How Bio-Enriched LinearSVC OvR Works (Branch 1)", 12,
               "Turning raw gene lists into sparse, inspectable multi-modal vectors scored by 123 independent binary hyperplanes.")

    add_rect(s12_svc, 0.55, 1.42, 12.23, 4.18, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s12_svc, GENAI_DIR / "bio_linearsvc_ovr.jpg", 0.72, 1.49, 11.89, 4.04, border=False)

    svc_cards = [
        ("1. Multi-Modal Bio Enrichment",
         "Maps raw tokens to 11,679 HGNC symbols (×1.0), expands protein families (×0.45) to link paralogs (COL1A1 ↔ COL1A2), and adds Human GO (×0.85; 904K annotations) — cutting zero-overlap blind spots 16 → 1.", C_TEAL),
        ("2. 123 Independent Binary Hyperplanes",
         "Fits one linear separator w_c·x + b_c per Adaptive M=10 compartment on 2,018 unique leaves — avoiding contradictory negatives on DAG multi-branch leaves and allowing ≥ 2 positive margins.", C_BLUE),
        ("3. Regularized & Directly Auditable",
         "Convex L2-regularized margin optimization resists overfitting on sparse gene vectors (beating MLPs and ORA by +17.4%) while exposing exact per-gene, family, and GO feature weights in every report.", C_PURPLE),
    ]
    for i, (h, txt, col) in enumerate(svc_cards):
        cx = 0.55 + i * 4.16
        add_rect(s12_svc, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s12_svc, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s12_svc, cx + 0.14, 5.83, 3.64, 0.25, h, font_size=10.5, bold=True, color=col)
        add_textbox(s12_svc, cx + 0.14, 6.09, 3.64, 0.85, txt, font_size=9.0, color=C_SLATE)

    # =========================================================================
    # SLIDE 13 — BRANCH 2 & KEY SYSTEM PIVOTS ABANDONED (PART 4)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Branch 2 (pathway_name) & Key System Pivots Abandoned", 13,
               "Keyword-masked stress testing exposed general-English encoder failure; legal & transparency audits drove three system pivots.")

    fit_image(s10, V3_DIR / "v3_plot_09_b2_encoders.png", 0.55, 1.44, 12.23, 4.02, border=True)

    pivots_b2 = [
        ("BGE-small & Lexical TF-IDF", "General English collapsed to 63.7 hF1 under masking (below TF-IDF 72.0); TF-IDF missed synonyms (Cobalamin ↔ B12).", C_CORAL),
        ("Random-Batch LoRA & MLP Head", "Random batches starved sibling positives; MLP head dropped -9.5% vs. LinearSVC → adopted PK-Batched LoRA + OvR SVC.", C_AMBER),
        ("Meta-MLP & Name-Biased OOD", "Opaque 160-param stacker hid branch weights; early name-biased OOD gate had 11.0% Real FPR → replaced with 2D Platt & set-aware gate.", C_BLUE),
        ("KEGG External Bulk Data", "Abandoned due to restrictive bulk-download licensing → switched to WikiPathways (CC0 1.0 Public Domain, N = 959).", C_NAVY),
    ]
    for i, (h, txt, col) in enumerate(pivots_b2):
        cx = 0.55 + i * 3.10
        add_rect(s10, cx, 5.60, 2.93, 1.38, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s10, cx, 5.60, 2.93, 0.06, fill_color=col)
        add_textbox(s10, cx + 0.12, 5.71, 2.69, 0.30, h, font_size=10.6, bold=True, color=col)
        add_textbox(s10, cx + 0.12, 6.02, 2.69, 0.90, txt, font_size=9.4, color=C_SLATE)

    # =========================================================================
    # SLIDE 12 — HIERARCHICAL PATH MARGIN FUSION (PART 5 OPENER — SHARED BACKBONE)
    # =========================================================================
    s12_pmf = prs.slides.add_slide(blank)
    add_chrome(s12_pmf, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Hierarchical Path Margin Fusion: Soft Multi-Depth Scoring", 14,
               "Shared scoring backbone inside both branches — guiding deep leaves with ancestor margins without hard cutoffs.")

    # Left: Crisp Nano Banana conceptual schematic
    fit_image(s12_pmf, GENAI_DIR / "path_margin_fusion.jpg", 0.55, 1.44, 7.55, 4.18, border=True)

    # Right: Exact 4-Step Scoring & Depth Normalization card
    add_rect(s12_pmf, 8.28, 1.44, 4.50, 4.18, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s12_pmf, 8.28, 1.44, 4.50, 0.38, fill_color=C_NAVY)
    add_textbox(s12_pmf, 8.42, 1.50, 4.22, 0.26, "4-STEP SCORING & NORMALIZATION", font_size=10.2, bold=True, color=C_WHITE)

    add_bullets(s12_pmf, 8.42, 1.92, 4.22, 1.65, [
        ("1. Parallel Depth SVMs: ", "Fit OvR LinearSVC at L1 (29), L2, L3, and M=10 Leaf (123)."),
        ("2. Row-Wise z-Score: ", "Standardize each depth's margins onto one shared σ scale."),
        ("3. Weighted Path Average: ", "Combine active ancestors (0.25 each) + leaf (0.55) along Reactome's tree."),
    ], font_size=9.7, space_after=5)

    # Equation callout inside right card
    add_rect(s12_pmf, 8.44, 3.60, 4.18, 0.96, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.0, rounded=True)
    add_textbox(s12_pmf, 8.54, 3.66, 3.98, 0.24, "DEPTH-NORMALIZED PATH SCORE", font_size=8.4, bold=True, color=C_TEAL)
    add_textbox(s12_pmf, 8.54, 3.90, 3.98, 0.62,
                "s_path(c) = (0.55·z_leaf + Σ 0.25·z_anc) / Σ w_active\n"
                "L4: ÷1.30  |  L3: ÷1.05  |  L2: ÷0.80  |  L1: ÷0.55",
                font_size=8.5, bold=True, color=C_NAVY, font_name=FONT_MONO)

    add_bullets(s12_pmf, 8.42, 4.66, 4.22, 0.90, [
        ("4. 2D Platt Calibration: ", "P(c | x) = σ(a₁·z_path + a₂·raw_leaf + b) pairs relative tree rank with absolute margin scale."),
    ], font_size=9.5, space_after=2)

    # Bottom 3 concise takeaways
    pmf_cards = [
        ("Soft Guidance, Zero Hard Cutoffs",
         "Replaced Hard Top-3 Parent Cascade (-6.1% Top-5 recall): ancestor consensus breaks ties among small L4 leaves while unmistakable leaf matches can still win.", C_TEAL),
        ("Level Playing Field Across Depths",
         "Dividing by the exact sum of active weights (0.55–1.30) guarantees deep L4 compartments get zero unfair additive bonus over L1 or L2 compartments.", C_BLUE),
        ("Preserves Random-Noise Guard",
         "Bypassing un-standardized raw_leaf alongside z_path ensures random gene lists (negative raw margins) cannot slip past 2D Platt or the Fitness Gate.", C_AMBER),
    ]
    for i, (h, txt, col) in enumerate(pmf_cards):
        cx = 0.55 + i * 4.16
        add_rect(s12_pmf, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s12_pmf, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s12_pmf, cx + 0.14, 5.83, 3.64, 0.26, h, font_size=10.6, bold=True, color=col)
        add_textbox(s12_pmf, cx + 0.14, 6.10, 3.64, 0.84, txt, font_size=9.2, color=C_SLATE)

    # =========================================================================
    # SLIDE 13 — BRANCH 1 FINAL & TRANSPARENT GAIN DECOMPOSITION (PART 5)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Branch 1 Final: Biological Enrichment & Gain Decomposition", 15,
               "Transparently separating ontology/split redesign from HGNC, protein-family, GO enrichment, and OvR modeling gains.")

    fit_image(s11, V3_DIR / "v3_plot_12_b1_progression.png", 0.55, 1.44, 12.23, 4.18, border=True)

    b1_cards = [
        ("3-Tier HGNC Cleanup", "97.7% Entrez + 1.8% alias/GMT + 0.5% regex cleanup collapsed 18,099 raw tokens to 11,679 approved symbols.", C_NAVY),
        ("Multi-Modal Bio TF-IDF", "Unit-normalized [1.0 Genes | 0.45 HGNC Families | 0.85 Human GO (904K annotations)] cut zero-overlap pathways 16 → 1.", C_BLUE),
        ("Adaptive M=10 + Path Fusion", "Rich deep branches score highest (Depth 4: 63.1%, Depth 3: 59.4%); path z-scores drive well-calibrated 2D Platt probabilities.", C_TEAL),
    ]
    for i, (h, txt, col) in enumerate(b1_cards):
        cx = 0.55 + i * 4.16
        add_rect(s11, cx, 5.76, 3.92, 1.22, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s11, cx, 5.76, 0.08, 1.22, fill_color=col)
        add_textbox(s11, cx + 0.16, 5.83, 3.66, 0.28, h, font_size=11.2, bold=True, color=col)
        add_textbox(s11, cx + 0.16, 6.12, 3.66, 0.80, txt, font_size=9.7, color=C_SLATE)

    # =========================================================================
    # SLIDE 12 — BRANCH 2 FINAL & COMPLEMENTARITY (PART 5)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Branch 2 Final: SapBERT PK-LoRA & Cross-Modal Complementarity", 16,
               "Fine-tuning just 0.09% of parameters on CPU aligns names to hierarchy text while genes rescue 14.6% of obscured pathways.")

    fit_image(s12, V3_DIR / "v3_plot_13_complementarity.png", 0.55, 1.44, 12.23, 4.12, border=True)

    add_rect(s12, 0.55, 5.70, 6.02, 1.26, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s12, 0.55, 5.70, 0.08, 1.26, fill_color=C_TEAL)
    add_textbox(s12, 0.74, 5.77, 5.72, 0.26, "Why Both Branches Matter (N = 316 Unique Test)", font_size=11.5, bold=True, color=C_NAVY)
    add_bullets(s12, 0.74, 6.04, 5.72, 0.88, [
        ("Mutual Rescue: ", "Genes rescue 8.5% of curated and 14.6% of keyword-masked pathways where names fail (Oracle ceiling 84.5% / 81.3%)."),
        ("Consensus Precision: ", "When both branches predict the same compartment, exact accuracy hits 96.1%."),
    ], font_size=9.8, space_after=3)

    add_rect(s12, 6.76, 5.70, 6.02, 1.26, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s12, 6.76, 5.70, 0.08, 1.26, fill_color=C_BLUE)
    add_textbox(s12, 6.95, 5.77, 5.72, 0.26, "Candid Assessment of PK-Batched Contrastive LoRA", font_size=11.5, bold=True, color=C_NAVY)
    add_bullets(s12, 6.95, 6.04, 5.72, 0.88, [
        ("Tiny CPU Footprint: ", "Layers 8–11 query/value (r=8) = 98K params (0.09%), P=12 classes × K=3 siblings, ~18 min CPU."),
        ("Where It Helps Most: ", "Supervised single-label probe is near-flat vs. frozen; LoRA's wins are Zero-Shot (+27.8% L1), No-Disease (+3.0%; 75.2% OvR), and -4.7% overfit gap."),
    ], font_size=9.8, space_after=3)

    # =========================================================================
    # SLIDE 13 — MASTER BENCHMARK ACROSS ALL 6 REGIMES (PART 5) — 100% v2 OvR!
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Master Evaluation: All 6 Operating Regimes (Multi-Label OvR)", 17,
               "Evaluated end-to-end across six operating regimes on N = 316 unique held-out Reactome pathways (0 pathway_id overlap).")

    fit_image(s13, V3_DIR / "v3_plot_14_master_6_regimes_v2.png", 0.55, 1.44, 12.23, 4.22, border=True)

    highlights = [
        ("89.6% / 99.1%", "Level-1 Acc / Top-5", "+2.5% over Branch 2 (29 domains)", C_NAVY),
        ("80.1% / 0.866", "M=10 Top-1 / Tree hF1", "+4.1% over B2 (123 compartments)", C_TEAL),
        ("73.1% (+6.3%)", "Keyword-Masked M=10", "Largest gain when names are obscured", C_BLUE),
        ("77.4% (n=84)", "Low-Overlap Generalization", "Test sets with max train Jaccard < 0.20", C_AMBER),
    ]
    for i, (val, lbl, sub, col) in enumerate(highlights):
        cx = 0.55 + i * 3.10
        add_rect(s13, cx, 5.80, 2.93, 1.18, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s13, cx, 5.80, 0.08, 1.18, fill_color=col)
        add_textbox(s13, cx + 0.16, 5.87, 2.68, 0.36, val, font_size=16.5, bold=True, color=col)
        add_textbox(s13, cx + 0.16, 6.24, 2.68, 0.26, lbl, font_size=10.8, bold=True, color=C_NAVY)
        add_textbox(s13, cx + 0.16, 6.51, 2.68, 0.36, sub, font_size=9.3, color=C_MUTED)

    # =========================================================================
    # SLIDE 14 — NATIVE MULTI-LABEL OvR & 2D PLATT CALIBRATION (PART 5)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_chrome(s14, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Native Multi-Label OvR, 2D Platt Calibration & Split Rescue", 18,
               "Eliminating contradictory negatives and winner-take-all softmax improves both Top-1 precision and multi-branch recall.")

    fit_image(s14, V3_DIR / "v3_plot_15_multilabel_v2.png", 0.55, 1.44, 12.23, 4.02, border=True)

    ml_cards = [
        ("1. Unique-Pathway OvR Training",
         "Binary OneVsRest LinearSVC on 2,018 unique leaves removes contradictory negatives on Reactome's 41 multi-branch leaves → Dual Top-1 75.5% → 80.1% (Tree hF1 0.866).", C_NAVY),
        ("2. 2D Platt Sigmoid Calibration",
         "Calibrates P(c | x) = σ(a₁·z_path + a₂·raw_margin + b) strictly on inner validation — restoring absolute margin scale without summing to 1.0 across compartments.", C_TEAL),
        ("3. Split Rescue & Caveat",
         "Doubles multi-branch recall on Reactome's n = 7 multi-branch test sets (20.0% → 38.9%, Multi-F1 0.505) and predicts 2–3 labels on 9.7% of WikiPathways (unverified external rate).", C_BLUE),
    ]
    for i, (head, desc, col) in enumerate(ml_cards):
        cx = 0.55 + i * 4.16
        add_rect(s14, cx, 5.60, 3.92, 1.38, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s14, cx, 5.60, 3.92, 0.06, fill_color=col)
        add_textbox(s14, cx + 0.14, 5.71, 3.64, 0.28, head, font_size=11.0, bold=True, color=col)
        add_textbox(s14, cx + 0.14, 6.00, 3.64, 0.92, desc, font_size=9.5, color=C_SLATE)

    # =========================================================================
    # SLIDE 19 — HOW THE RANDOM-GENE BIOLOGICAL FITNESS GATE WORKS (EXPLAINER)
    # =========================================================================
    s19_fg = prs.slides.add_slide(blank)
    add_chrome(s19_fg, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "How the Random-Gene Biological Fitness Gate Works", 19,
               "Rejecting random, noisy, or overly diffuse gene lists using 8 length-aware signals calibrated on active Reactome genes.")

    add_rect(s19_fg, 0.55, 1.42, 12.23, 4.18, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s19_fg, GENAI_DIR / "fitness_gate_schematic.jpg", 0.72, 1.49, 11.89, 4.04, border=False)

    fg_cards = [
        ("1. Composition-Grounded Signals",
         "A curated name alone can score 98%+ in Branch 2 even when the gene list is diffuse or random. Grounding 6 of 8 signals in gene margins, Jaccard, and classifier-free GO-BP coherence catches noise reliably.", C_TEAL),
        ("2. Length-Aware Tier-1 Calibration",
         "Small 4-gene lists behave differently from 32-gene lists. Calibrating on uniform random sets drawn strictly from 10,371 active Reactome genes (the hardest null) yields 0.990 ROC-AUC.", C_PURPLE),
        ("3. Three Actionable Curator Tiers",
         "FIT_CONFIDENT demands both high fitness AND domain agreement (0.0% mismatched random); FIT_UNKNOWN flags borderline/conflicting sets; UNFITTABLE discards noise while keeping tentative fits visible.", C_CORAL),
    ]
    for i, (h, txt, col) in enumerate(fg_cards):
        cx = 0.55 + i * 4.16
        add_rect(s19_fg, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s19_fg, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s19_fg, cx + 0.14, 5.83, 3.64, 0.25, h, font_size=10.5, bold=True, color=col)
        add_textbox(s19_fg, cx + 0.14, 6.09, 3.64, 0.85, txt, font_size=9.0, color=C_SLATE)

    # =========================================================================
    # SLIDE 20 — FITNESS GATE & REDUNDANCY FILTER EVALUATION (PART 5)
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_chrome(s15, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Tier-1 Random-Gene Fitness Gate & Redundancy Filter", 20,
               "Calibrated on N = 316 unique real pathways vs. N = 150 active-Reactome random gene lists (lengths 4–32).")

    fit_image(s15, V3_DIR / "v3_plot_16_fitness_gate_v2.png", 0.55, 1.44, 12.23, 4.02, border=True)

    add_rect(s15, 0.55, 5.60, 12.23, 1.38, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s15, 0.55, 5.60, 0.10, 1.38, fill_color=C_TEAL)
    add_bullets(s15, 0.78, 5.68, 11.85, 1.24, [
        ("8 Length-Aware Biological Signals: ", "Absolute Branch 1 leaf & L1 margins, centroid cosine, max Jaccard, classifier-free GO-BP concentration & pairwise GO Jaccard, log(1 + genes), and domain-set overlap."),
        ("Calibrated Separation (0.990 ROC-AUC): ", "91.4% Top-1 / 94.4 hF1 / 95.7% L1 inside FIT_CONFIDENT (n = 186); 0.0% of mismatched-name random lists (2.7% no-name) reach FIT_CONFIDENT (2.85% real FPR)."),
        ("WikiPathways Shift & Redundancy (N = 959): ", "18.5% flagged UNFITTABLE (broad diagrams span multiple Reactome leaves); Jaccard filter caught 16 High (Tyrosine J = 1.00) & 88 Moderate overlaps."),
    ], font_size=9.7, space_after=4)

    # =========================================================================
    # SLIDE 16 — PACKAGED CLI & ZOOMED READABLE PDF PREVIEW (PART 5)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_chrome(s16, "PART 5  |  FINAL ARCHITECTURE & BENCHMARKS", "Packaged Python CLI & Researcher-First Report UX", 21,
               "One-command local CPU execution (~1.0s for 10 pathways) producing audit-ready Markdown, Landscape PDF, and CSV reports.")

    add_rect(s16, 0.55, 1.46, 5.30, 1.98, fill_color=C_NAVY_DARK, rounded=True)
    add_textbox(s16, 0.74, 1.56, 4.92, 0.24, "TERMINAL  •  LOCAL CPU (~2s BUNDLE LOAD, ~1s MAP)", font_size=8.8, bold=True, color=C_MINT)
    add_textbox(s16, 0.74, 1.84, 4.92, 1.50,
                "$ pathwaymapper wikipathways_10.csv \\\n"
                "    --pdf --summary-csv summary.csv\n\n"
                "# Optional overrides:\n"
                "$ pathwaymapper degs.csv --max-labels 2 --strict\n"
                "$ pathwaymapper degs.csv --single-label --pdf",
                font_size=9.5, color=RGBColor(0xE2, 0xE8, 0xF0), font_name=FONT_MONO)

    add_rect(s16, 0.55, 3.60, 5.30, 3.34, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_textbox(s16, 0.75, 3.72, 4.90, 0.30, "Designed for Transparent Curation", font_size=13.5, bold=True, color=C_NAVY)
    add_bullets(s16, 0.75, 4.08, 4.90, 2.75, [
        ("Flexible 2-Column CSV: ", "Handles HGNC symbols, aliases, or Entrez IDs; unnamed rows route 100% to Branch 1 (56.0% M=10 / 65.2% L1)."),
        ("Color-Coded Provenance: ", "Labels every compartment [Gene+Name], [Gene-Driven], [Name-Driven], or [Fused]."),
        ("Per-Pathway Dossier: ", "Shows supporting genes, HGNC families, GO terms, Jaccard match & Top-10 candidates per branch."),
        ("Conservative Safeguard: ", "Discarded sets still display their tentative match so curators can override with full evidence."),
    ], font_size=10.6, space_after=6)

    # Zoomed, readable crop of Page 1 of the actual PDF report — positioned flush under header!
    add_rect(s16, 6.06, 1.46, 6.72, 0.38, fill_color=C_NAVY, rounded=True)
    add_textbox(s16, 6.20, 1.51, 6.44, 0.28, "Zoomed Excerpt — Generated Landscape PDF Executive Summary (Rows 1–6)",
                font_size=9.8, bold=True, color=C_WHITE)
    fit_image(s16, V3_DIR / "v3_plot_17_pdf_zoom_crop.png", 6.06, 1.96, 6.72, 3.62, border=True)
    # Crisp 3-column report-anatomy callout filling lower right cleanly
    cols_r = [
        ("Fitness & Agreement", "Shows calibrated score, tier badge, and EXACT / SAME_DOMAIN / SPLIT_RESCUED tag.", C_TEAL),
        ("Redundancy Alert", "Inline Jaccard overlap check flags cross-DB duplicates before curation.", C_AMBER),
        ("Provenance & Weights", "Every assigned compartment carries [Gene-Driven] / [Name-Driven] + (w_g / w_n).", C_BLUE),
    ]
    for i, (ch, cd, cc) in enumerate(cols_r):
        rx = 6.06 + i * 2.28
        add_rect(s16, rx, 5.72, 2.16, 1.22, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s16, rx, 5.72, 2.16, 0.06, fill_color=cc)
        add_textbox(s16, rx + 0.10, 5.82, 1.96, 0.24, ch, font_size=9.3, bold=True, color=cc)
        add_textbox(s16, rx + 0.10, 6.08, 1.96, 0.80, cd, font_size=8.6, color=C_SLATE)

    # =========================================================================
    # SLIDE 17 — DEMO OVERVIEW: 10 UNSEEN WIKIPATHWAYS (PART 6) — 100% KPI Math!
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_chrome(s17, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Live Demo: 10 Unseen Human WikiPathways (CC0 1.0)", 22,
               "Randomly sampled external pathways (20–93 genes, 100% HGNC matched) mapped end-to-end with zero manual tuning.")

    # Mutually exclusive tiers sum cleanly to 10/10 (100%)!
    demo_kpis = [
        ("10 / 10", "HGNC Normalized", "20–93 genes per pathway", C_NAVY),
        ("2  (20%)", "FIT_CONFIDENT", "Score ≥ 0.903 + Domain Agree", C_TEAL),
        ("5  (50%)", "FIT_UNKNOWN", "Review (incl. 2 Multi-Label)", C_AMBER),
        ("3  (30%)", "UNFITTABLE", "Discarded (tentative shown)", C_CORAL),
        ("1 Alert", "OVERLAP_MODERATE", "p27 reg. (Jaccard = 0.231)", C_BLUE),
    ]
    for i, (val, lbl, sub, col) in enumerate(demo_kpis):
        cx = 0.55 + i * 2.48
        add_rect(s17, cx, 1.44, 2.32, 1.00, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s17, cx, 1.44, 2.32, 0.06, fill_color=col)
        add_textbox(s17, cx + 0.10, 1.54, 2.12, 0.36, val, font_size=17.5, bold=True, color=col)
        add_textbox(s17, cx + 0.10, 1.92, 2.12, 0.24, lbl, font_size=9.8, bold=True, color=C_NAVY)
        add_textbox(s17, cx + 0.10, 2.16, 2.12, 0.24, sub, font_size=8.6, color=C_MUTED)

    fit_image(s17, V3_DIR / "v3_plot_18_wiki10_v3.png", 0.55, 2.58, 12.23, 4.38, border=True)

    # =========================================================================
    # SLIDE 18 — DEMO DEEP DIVE 1/2: VISUAL CASE STUDIES (PART 6)
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_chrome(s18, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Demo Deep Dive (1/2): Confirmation, Gene Rescue & Split Rescue", 23,
               "How independent branch probabilities drive clean single-label precision and targeted 2-compartment assignments.")

    fit_image(s18, V3_DIR / "v3_plot_19_case_studies_bars.png", 0.55, 1.44, 12.23, 4.18, border=True)

    case_cards = [
        ("Split-Rescued Dual Biology (2 Comp.)",
         "#1 COVID-19 → Viral Infections [Name] + Innate Immunity [Gene: IRF3, TBK1, STING1].\n#5 p27 reg. → RNA Pol II Transcription [Name] + Signal Transduction [Gene: TSC1/2, MAP2K1/2].", C_BLUE),
        ("Clean Single-Label Confirmation",
         "#2 Cardiac progenitor (Fit 0.960) → Developmental Biology (nearest: Cardiogenesis).\n#8 S1P receptor (Fit 0.945) → Depth-4 Class A/1 Rhodopsin GPCRs (S1PR2 + GPCR GO).", C_TEAL),
        ("Selective Eponym Gene Rescue",
         "#4 Kleefstra syndrome (Fit 0.980): B1 sees BAF chromatin complex (P_gene 67.6%); weak B2 eponym guess (5.4%) stays below 45% → clean 1-label Chromatin organization.", C_PURPLE),
    ]
    for i, (h, txt, col) in enumerate(case_cards):
        cx = 0.55 + i * 4.16
        add_rect(s18, cx, 5.74, 3.92, 1.24, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s18, cx, 5.74, 3.92, 0.06, fill_color=col)
        add_textbox(s18, cx + 0.14, 5.84, 3.64, 0.26, h, font_size=10.6, bold=True, color=col)
        add_textbox(s18, cx + 0.14, 6.10, 3.64, 0.84, txt, font_size=9.1, color=C_SLATE)

    # =========================================================================
    # SLIDE 19 — DEMO DEEP DIVE 2/2: VISUAL VITAMIN B12 PARADOX (PART 6)
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_chrome(s19, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Demo Deep Dive (2/2): The Vitamin B12 Paradox & Redundancy", 24,
               "Why a 98.8% name match is conservatively rejected when its 54 genes span 5 unrelated biological systems.")

    # Left: Visual 54-gene breakdown chart + crisp paradox banner
    add_rect(s19, 0.55, 1.46, 7.65, 0.68, fill_color=C_CORAL_LIGHT, line_color=C_CORAL, line_pt=1.0, rounded=True)
    add_textbox(s19, 0.72, 1.52, 7.32, 0.56,
                "#3 Vitamin B12 metabolism:  P_name = 98.8% (Cobalamin)   vs.   P_gene = 3.5% (GO concentration = 0.20)\n→  Fitness = 0.072 (UNFITTABLE)  •  Discarded, yet tentative Cobalamin match still surfaced to curator",
                font_size=10.0, bold=True, color=C_NAVY)
    fit_image(s19, V3_DIR / "v3_plot_20_vitamin_b12_genes.png", 0.55, 2.26, 7.65, 4.66, border=True)

    # Right: Remaining 5 demo pathways accounted cleanly (including #6!)
    add_rect(s19, 8.42, 1.46, 4.36, 2.66, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s19, 8.42, 1.46, 4.36, 0.38, fill_color=C_NAVY)
    add_textbox(s19, 8.56, 1.52, 4.08, 0.26, "OTHER BROAD DIAGRAMS GATED OUT", font_size=10.2, bold=True, color=C_WHITE)
    add_bullets(s19, 8.56, 1.96, 4.08, 2.08, [
        ("#9 Titin cardiomyocyte sig. (33g, Fit 0.128): ", "Weak gene fit (P_gene 7.7%) across MAPK & muscle contraction → UNFITTABLE."),
        ("#10 CRH signaling (93g, Fit 0.103): ", "Broad 93-gene neuro-immune-endocrine overview (P_gene 4.1%) → UNFITTABLE."),
    ], font_size=10.2, space_after=8)

    add_rect(s19, 8.42, 4.30, 4.36, 2.62, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s19, 8.42, 4.30, 4.36, 0.38, fill_color=C_AMBER)
    add_textbox(s19, 8.56, 4.36, 4.08, 0.26, "REVIEW & REDUNDANCY HIGHLIGHTS", font_size=10.2, bold=True, color=C_WHITE)
    add_bullets(s19, 8.56, 4.80, 4.08, 2.05, [
        ("#5 p27 regulation (25g): ", "OVERLAP_MODERATE (J = 0.231 vs. Signaling by LTK in cancer) + 2 rescued compartments."),
        ("#6 Cardiovascular & #7 PDT AP-1: ", "Mapped conservatively to Disease signal transduction & Cellular stress [Review]."),
    ], font_size=10.2, space_after=8)

    # =========================================================================
    # SLIDE 24 — SUMMARY & FINAL MODEL BENCHMARKS (PART 7)
    # =========================================================================
    s20 = prs.slides.add_slide(blank)
    add_chrome(s20, "PART 7  |  SUMMARY", "Summary & Final Held-Out Benchmarks", 25,
               "Deterministic domain engineering + lightweight biomedical NLP + multi-label calibration for reproducible pathway mapping.")

    # Left: Three Core Takeaways (compact crisp navy panel)
    add_rect(s20, 0.55, 1.48, 5.38, 5.42, fill_color=C_NAVY, rounded=True)
    add_rect(s20, 0.80, 1.68, 1.65, 0.05, fill_color=C_MINT)
    add_textbox(s20, 0.80, 1.82, 4.88, 0.36, "Three Core Takeaways", font_size=16.5, bold=True, color=C_WHITE)

    takeaways = [
        ("1. Bio-Enrichment Outperforms ORA",
         "HGNC normalization + protein families + Human GO + OvR beats Hypergeometric ORA by +17.4% (56.0% vs. 38.6% M=10; 65.2% L1) with inspectable linear weights."),
        ("2. Dual-Branch Fusion & Split Rescue",
         "Combining genes with SapBERT PK-LoRA hits 89.6% L1, 80.1% M=10 (0.866 hF1), 77.4% on low-overlap sets (J < 0.20), and rescues dual-domain pathways."),
        ("3. Calibrated Skepticism for Curators",
         "The 0.990 ROC-AUC fitness gate keeps 0.0% of mismatched random sets from FIT_CONFIDENT and surfaces Top-10 evidence + tentative fits for human sign-off."),
    ]
    for idx, (head, desc) in enumerate(takeaways):
        ty = 2.30 + idx * 1.46
        add_textbox(s20, 0.80, ty, 4.88, 0.30, head, font_size=12.0, bold=True, color=C_MINT)
        add_textbox(s20, 0.80, ty + 0.33, 4.88, 1.02, desc, font_size=10.4, color=RGBColor(0xE2, 0xE8, 0xF0))

    # Right Top: Final Model Benchmarks Table (N = 316 unique held-out test pathways, 327 true pairs)
    add_rect(s20, 6.14, 1.48, 6.64, 3.74, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s20, 6.14, 1.48, 6.64, 0.40, fill_color=C_TEAL)
    add_textbox(s20, 6.30, 1.54, 6.34, 0.28, "FINAL HELD-OUT BENCHMARKS  (ADAPTIVE M=10 • N=316 PATHWAYS / 327 PAIRS)",
                font_size=9.5, bold=True, color=C_WHITE)

    bt_shape = s20.shapes.add_table(6, 9, Inches(6.22), Inches(1.96), Inches(6.48), Inches(2.54))
    bt = bt_shape.table
    b_widths = [Inches(1.94), Inches(0.60), Inches(0.60), Inches(0.60), Inches(0.58), Inches(0.58), Inches(0.52), Inches(0.53), Inches(0.53)]
    for ci, cw in enumerate(b_widths):
        bt.columns[ci].width = cw

    b_hdrs = ["Model / Mode", "Top-1", "Prec", "Rec", "F1", "hF1", "TP", "FP", "FN"]
    b_rows = [
        ["Branch 1 (gene_list)", "56.0%", "55.7%", "55.0%", "55.4%", "0.626", "180", "143", "147"],
        ["Branch 2 (name LoRA)", "75.9%", "72.7%", "74.9%", "73.8%", "0.836", "245", "92", "82"],
        ["Combined Top-1", "80.1%", "80.1%", "77.4%", "78.7%", "0.866", "253", "63", "74"],
        ["Combined (τ=0.40)", "80.1%", "76.0%", "78.3%", "77.1%", "0.856", "256", "81", "71"],
        ["Combined + Rescue*", "80.1%", "69.4%", "79.8%", "74.3%", "0.827", "261", "115", "66"],
    ]

    for ci, ht in enumerate(b_hdrs):
        cell = bt.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.06)
        cell.margin_right = Inches(0.05)
        p = cell.text_frame.paragraphs[0]
        p.text = ht
        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.RIGHT
        p.font.name = FONT_MAIN
        p.font.size = Pt(8.8)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for ri, rvals in enumerate(b_rows, start=1):
        is_comb = ri >= 3
        bg_c = C_TEAL_LIGHT if ri == 3 else (C_BG if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(rvals):
            cell = bt.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.05)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.RIGHT
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.6)
            p.font.bold = (ci == 0) or (ri == 3 and ci in (1, 2, 4, 5, 7)) or (ri == 5 and ci in (3, 6, 8))
            p.font.color.rgb = C_TEAL if (ri == 3 and ci in (1, 2, 4, 5)) else (C_BLUE if (ri == 5 and ci in (3, 6, 8)) else (C_NAVY if is_comb else C_SLATE))

    # Crisp Fitness Gate & L1 footnote strip inside the right benchmark card
    add_rect(s20, 6.22, 4.58, 6.48, 0.54, fill_color=C_BG, line_color=C_BORDER, line_pt=0.8, rounded=True)
    add_textbox(s20, 6.32, 4.64, 6.28, 0.44,
                "*Default CLI (max Recall & TP, lowest FN=66).  Level-1 (29 dom): 89.6% Acc / 99.1% Top-5.\n"
                "Fitness Gate: 0.990 ROC-AUC  •  91.4% Top-1 in FIT_CONFIDENT  •  2.85% Real FPR  •  0.0% Mismatched Rnd Conf.",
                font_size=7.9, bold=True, color=C_NAVY)

    # Right Bottom: Open-Source Code Card
    add_rect(s20, 6.14, 5.38, 6.64, 1.52, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.2, rounded=True)
    add_textbox(s20, 6.34, 5.50, 6.24, 0.28, "OPEN-SOURCE CODE, TESTS & REPORTS", font_size=10.2, bold=True, color=C_TEAL)
    add_textbox(s20, 6.34, 5.82, 6.24, 0.34, "https://github.com/anerster/pathwaymapper", font_size=13.5, bold=True, color=C_NAVY)
    add_textbox(s20, 6.34, 6.20, 6.24, 0.56, "Packaged CLI, Epoch-6 SapBERT PK-LoRA weights, 2D Platt config,\nautomated tests, notebooks, and WikiPathways reports.", font_size=10.2, color=C_SLATE)

    prs.save(str(OUT_PPTX))
    print(f"Saved {len(prs.slides)}-slide EGM-hardened v3 deck to: {OUT_PPTX}")


if __name__ == "__main__":
    build_deck_v3()
