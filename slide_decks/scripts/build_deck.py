#!/usr/bin/env python3
"""
Build the PathwayMapper 20-slide widescreen presentation (.pptx, Google Slides ready).
Embeds:
  - Original .ipynb plots (slide_decks/assets/ipynb_plots/)
  - Custom matplotlib/seaborn plots (slide_decks/assets/custom_plots/)
  - GenAI scientific illustrations (slide_decks/assets/genai/)
  - Native editable Google Slides vector diagrams, KPI cards, and tables
"""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parents[2]
DECK_DIR = ROOT / "slide_decks"
IPYNB_DIR = DECK_DIR / "assets" / "ipynb_plots"
CUSTOM_DIR = DECK_DIR / "assets" / "custom_plots"
GENAI_DIR = DECK_DIR / "assets" / "genai"
OUT_PPTX = DECK_DIR / "PathwayMapper_Project_Deck.pptx"

# Color Palette
C_NAVY = RGBColor(0x0F, 0x29, 0x42)
C_NAVY_DARK = RGBColor(0x09, 0x1A, 0x2B)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)
C_TEAL_LIGHT = RGBColor(0xE6, 0xF7, 0xF5)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_BLUE_LIGHT = RGBColor(0xEF, 0xF6, 0xFF)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_AMBER_LIGHT = RGBColor(0xFE, 0xF3, 0xC7)
C_CORAL = RGBColor(0xE1, 0x1D, 0x48)
C_CORAL_LIGHT = RGBColor(0xFF, 0xE4, 0xE6)
C_SLATE = RGBColor(0x47, 0x55, 0x69)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)

FONT_MAIN = "Arial"
FONT_MONO = "DejaVu Sans Mono"
TOTAL_SLIDES = 20


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=C_WHITE, line_color=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        sh.adjustments[0] = 0.06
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
    sh.shadow.inherit = False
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


def add_bullets(slide, x, y, w, h, items, font_size=13, color=C_NAVY,
                space_after=6, bullet_char="▪ "):
    """items: list of either str or (bold_prefix, regular_rest) tuples."""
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
        p.line_spacing = 1.15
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
            r2.font.bold = False
            r2.font.color.rgb = C_SLATE
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = C_SLATE
    return tb


def fit_image(slide, img_path, x, y, max_w, max_h, border=True):
    """Insert image preserving exact aspect ratio, centered inside (x, y, max_w, max_h)."""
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
    # Top accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, fill_color=C_TEAL)
    # Part pill (auto-sized so longer labels never wrap)
    pill_w = max(3.35, min(5.20, len(part_label) * 0.115 + 0.55))
    pill = add_rect(slide, 0.55, 0.22, pill_w, 0.28, fill_color=C_NAVY, rounded=True)
    pill.adjustments[0] = 0.45
    add_textbox(slide, 0.55, 0.22, pill_w, 0.28, part_label, font_size=9.5, bold=True,
                color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    # Title
    add_textbox(slide, 0.55, 0.55, 12.23, 0.48, title, font_size=22, bold=True, color=C_NAVY)
    if subtitle:
        add_textbox(slide, 0.55, 1.00, 12.23, 0.30, subtitle, font_size=12, color=C_MUTED)
        line_y = 1.32
    else:
        line_y = 1.06
    add_rect(slide, 0.55, line_y, 12.23, 0.018, fill_color=C_BORDER)
    # Footer
    add_rect(slide, 0.55, 7.12, 12.23, 0.012, fill_color=C_BORDER)
    add_textbox(slide, 0.55, 7.16, 8.5, 0.26,
                "PathwayMapper  •  Transparent Dual-Branch Reactome Hierarchy Mapping",
                font_size=9.5, color=C_MUTED)
    add_textbox(slide, 11.4, 7.16, 1.38, 0.26, f"{slide_num} / {TOTAL_SLIDES}",
                font_size=9.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)


def add_kpi_card(slide, x, y, w, h, value, label, sublabel, accent=C_TEAL):
    add_rect(slide, x, y, w, h, fill_color=C_WHITE, line_color=C_BORDER, line_pt=0.9, rounded=True)
    add_rect(slide, x, y, w, 0.08, fill_color=accent)
    add_textbox(slide, x + 0.14, y + 0.16, w - 0.28, 0.52, value, font_size=28, bold=True, color=accent)
    add_textbox(slide, x + 0.14, y + 0.68, w - 0.28, 0.30, label, font_size=12, bold=True, color=C_NAVY)
    add_textbox(slide, x + 0.14, y + 0.96, w - 0.28, 0.38, sublabel, font_size=10, color=C_MUTED)


def add_styled_table(slide, x, y, w, h, headers, rows, col_widths=None, font_size=10.5):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    # Header
    for j, head in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = head
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    # Body
    for i, row in enumerate(rows):
        bg = C_WHITE if i % 2 == 0 else C_ROW_ALT
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size - 0.3)
            r.font.bold = (j == 0)
            r.font.color.rgb = C_NAVY if j == 0 else C_SLATE
    return tbl_shape


def add_arrow_right(slide, x, y, w=0.32, h=0.22, color=C_TEAL):
    sh = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — COVER (PART 1)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY_DARK)
    s1.shapes.add_picture(str(GENAI_DIR / "hero_cover.jpg"), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    # Subtle dark gradient backing box on left for ultra-legible text
    add_rect(s1, 0.65, 1.35, 6.25, 4.75, fill_color=C_NAVY_DARK, line_color=None)
    add_rect(s1, 0.65, 1.35, 0.10, 4.75, fill_color=C_TEAL)

    add_textbox(s1, 0.98, 1.52, 5.7, 0.35, "BIOINFORMATICS  •  EXPLAINABLE ML", font_size=11.5, bold=True, color=C_TEAL)
    add_textbox(s1, 0.95, 1.92, 5.8, 0.95, "PathwayMapper", font_size=46, bold=True, color=C_WHITE)
    add_textbox(s1, 0.98, 2.92, 5.65, 1.10,
                "Transparent, Reproducible Mapping of Biological Pathways onto the Human Reactome Hierarchy",
                font_size=18, bold=False, color=RGBColor(0xE2, 0xE8, 0xF0))
    add_rect(s1, 0.98, 4.15, 2.2, 0.04, fill_color=C_TEAL)
    add_textbox(s1, 0.98, 4.35, 5.65, 0.95,
                "Dual-Branch Composition (HGNC + GO) & Biomedical NLP (SapBERT LoRA)\nwith Jaccard Redundancy Filtering & Random-Gene Fitness Calibration\n— Zero Black-Box LLMs",
                font_size=12, color=RGBColor(0x94, 0xA3, 0xB8))
    add_textbox(s1, 0.98, 5.55, 5.65, 0.35,
                "github.com/anerster/pathwaymapper   |   Python CLI & Package",
                font_size=11, bold=True, color=C_TEAL)

    # =========================================================================
    # SLIDE 2 — EXECUTIVE SUMMARY (PART 1)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "PART 1  |  EXECUTIVE SUMMARY", "Executive Summary: Glass-Box Pathway Ontology Mapping", 2,
               "Harmonizing external pathway databases and unnamed RNA-seq gene sets onto Reactome's Adaptive M=10 hierarchy.")

    add_kpi_card(s2, 0.55, 1.52, 2.90, 1.42, "87.8%", "Level-1 Domain Accuracy", "99.1% Top-5 across 29 Reactome domains", C_NAVY)
    add_kpi_card(s2, 3.66, 1.52, 2.90, 1.42, "76.5%", "Adaptive M=10 Accuracy", "0.853 tree hF1 across 123 compartments", C_TEAL)
    add_kpi_card(s2, 6.77, 1.52, 2.90, 1.42, "96.1%", "Dual-Branch Consensus", "Exact accuracy when Branch 1 & 2 agree", C_BLUE)
    add_kpi_card(s2, 9.88, 1.52, 2.90, 1.42, "0.990", "Fitness Gate ROC-AUC", "94.0% random TPR @ 2.75% real FPR", C_AMBER)

    # Three pillar cards
    pillars = [
        ("THE CHALLENGE", C_CORAL, [
            ("Fragmented databases: ", "Reactome, WikiPathways, and KEGG use incompatible or flat hierarchies."),
            ("Unnamed novel modules: ", "RNA-seq DEG clusters arrive without ontology paths or curated names."),
            ("Trust & auditability: ", "Black-box LLMs hallucinate paths and fail scientific reproducibility."),
        ]),
        ("OUR ARCHITECTURE", C_TEAL, [
            ("Branch 1 (gene_list): ", "HGNC symbols + protein families + Human GO -> LinearSVC Path Fusion."),
            ("Branch 2 (pathway_name): ", "SapBERT + tiny PK-LoRA (0.09% params); auto-bypassed if empty."),
            ("Built-in safeguards: ", "Exact Jaccard duplicate check + Tier-1 random-gene fitness gate."),
        ]),
        ("READY-TO-USE TOOL", C_NAVY, [
            ("Fast local CPU CLI: ", "Cached bundle loads in ~2s; maps 10 pathways in ~4s (no GPU/APIs)."),
            ("Researcher-first reports: ", "Generates Markdown, Landscape A4 PDF, and machine-readable CSV."),
            ("Human-in-the-loop: ", "Top-10 similar pathways & M=10 scores per branch — biologist decides."),
        ]),
    ]
    for idx, (head, accent, bullets) in enumerate(pillars):
        cx = 0.55 + idx * 4.16
        add_rect(s2, cx, 3.18, 3.92, 3.72, fill_color=C_WHITE, line_color=C_BORDER, line_pt=0.9, rounded=True)
        add_rect(s2, cx, 3.18, 3.92, 0.42, fill_color=accent)
        add_textbox(s2, cx + 0.14, 3.23, 3.64, 0.32, head, font_size=12, bold=True, color=C_WHITE)
        add_bullets(s2, cx + 0.14, 3.74, 3.64, 3.05, bullets, font_size=12, space_after=10)

    # =========================================================================
    # SLIDE 3 — BIOLOGICAL INTRO 1 (PART 2)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, "PART 2  |  BIOLOGICAL INTRO", "What Is a Biological Pathway in Bioinformatics?", 3,
               "Bridging wet-lab molecular interactions and computational RNA-seq gene sets.")

    add_rect(s3, 0.55, 1.52, 6.05, 5.38, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_textbox(s3, 0.78, 1.68, 5.6, 0.36, "From Cell Biology to Gene Sets", font_size=15, bold=True, color=C_NAVY)
    add_bullets(s3, 0.78, 2.12, 5.6, 3.55, [
        ("Wet-Lab Reality: ", "A physical sequence of interacting molecules (mostly proteins) transmitting or filtering signals to drive a cellular function."),
        ("Bioinformatics Abstraction: ", "In RNA-seq & differential expression studies, pathways are represented as named gene sets:\n[Pathway Name] : [Gene_1, Gene_2, ..., Gene_n]"),
        ("Two Main Origins: ", "(1) Literature-curated databases (Reactome, WikiPathways, KEGG, GO); (2) Data-driven clusters derived computationally from molecular profiles."),
        ("Interpretation Bottleneck: ", "Enrichment tests often return hundreds of overlapping pathways — hiding broader biological themes."),
    ], font_size=12.5, space_after=11)

    # Formula highlight box
    add_rect(s3, 0.78, 5.82, 5.58, 0.86, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.0, rounded=True)
    add_textbox(s3, 0.94, 5.90, 5.26, 0.25, "EXAMPLE INPUT FORMAT", font_size=9.5, bold=True, color=C_TEAL)
    add_textbox(s3, 0.94, 6.16, 5.26, 0.45, "Lung pathology of COVID-19  ->  [STING1, TLR7, TLR8, TBK1, NFKB1, IRF3, ...]",
                font_size=11, bold=True, color=C_NAVY, font_name=FONT_MONO)

    fit_image(s3, GENAI_DIR / "bio_pathway_to_genelist.jpg", 6.82, 1.52, 5.96, 5.38, border=True)

    # =========================================================================
    # SLIDE 4 — BIOLOGICAL INTRO 2: REACTOME HIERARCHY (PART 2)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "PART 2  |  BIOLOGICAL INTRO", "Why Hierarchies Matter: The Human Reactome Ontology", 4,
               "Hierarchical organization lets researchers zoom from granular reactions to high-level cell and tissue domains.")

    # Left column: 3 mini stats + explanation
    mini_stats = [
        ("2,883", "Human Entries", C_NAVY),
        ("29", "Level-1 Domains", C_TEAL),
        ("2,018", "Clean Terminal Leaves", C_BLUE),
    ]
    for i, (val, lbl, col) in enumerate(mini_stats):
        mx = 0.55 + i * 1.98
        add_rect(s4, mx, 1.52, 1.85, 1.02, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s4, mx, 1.52, 1.85, 0.07, fill_color=col)
        add_textbox(s4, mx + 0.08, 1.66, 1.69, 0.42, val, font_size=22, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s4, mx + 0.08, 2.12, 1.69, 0.34, lbl, font_size=10, bold=True, color=C_SLATE, align=PP_ALIGN.CENTER)

    add_rect(s4, 0.55, 2.72, 5.82, 4.18, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_textbox(s4, 0.78, 2.88, 5.36, 0.34, "Key Structural Properties of Reactome", font_size=14.5, bold=True, color=C_NAVY)
    add_bullets(s4, 0.78, 3.30, 5.36, 3.45, [
        ("Multi-Granularity Lens: ", "29 root domains (Immune System, Metabolism, Cell Cycle, Disease...) branch up to depth 11 (median depth 4)."),
        ("Terminal Leaves Focus: ", "2,035 terminal leaf pathways (2,018 unique clean HGNC sets) represent atomic curated pathways."),
        ("DAG Multi-Parent Reality: ", "19 pathways legitimately belong to multiple branches (e.g., Spry regulation of FGF signaling appears in 4 compartments)."),
        ("Aggregated Path Labels: ", "Concatenating full root-to-node paths eliminates naming collisions across nested sub-compartments."),
    ], font_size=12, space_after=9)

    fit_image(s4, IPYNB_DIR / "reactome_hierarchy.png", 6.58, 1.52, 6.20, 5.38, border=True)

    # =========================================================================
    # SLIDE 5 — RATIONALE: THE PROBLEM (PART 3)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "PART 3  |  RATIONALE", "Why We Built PathwayMapper: Six Real-World Pain Points", 5,
               "Multi-database pathway analyses and proprietary RNA-seq modules lack a unified, auditable ontology bridge.")

    pains = [
        ("1. Incompatible Hierarchies", "KEGG, WikiPathways, GO, and Reactome follow different curation philosophies that do not align 1-to-1."),
        ("2. Flat / Unstructured Databases", "Many databases (e.g., WikiPathways) and custom gene sets have no hierarchy at all."),
        ("3. Unnamed Novel Modules", "RNA-seq co-expression modules and proprietary client gene lists arrive without curated names."),
        ("4. Silent Cross-DB Redundancy", "Identical gene sets appear under different names (e.g., Tyrosine catabolism vs. Tyrosine disorders, J=1.00)."),
        ("5. Shared Genes, Distinct Biology", "Disease pathways reuse healthy gene symbols — requiring both gene and semantic context."),
        ("6. Black-Box LLM Unreliability", "LLM prompting is non-reproducible, prone to ontology hallucination, and impossible to audit."),
    ]
    for i, (head, desc) in enumerate(pains):
        py = 1.50 + i * 0.90
        add_rect(s5, 0.55, py, 6.25, 0.80, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s5, 0.55, py, 0.08, 0.80, fill_color=C_CORAL if i == 5 else (C_AMBER if i >= 3 else C_NAVY))
        add_textbox(s5, 0.76, py + 0.07, 5.90, 0.26, head, font_size=12, bold=True, color=C_NAVY)
        add_textbox(s5, 0.76, py + 0.34, 5.90, 0.42, desc, font_size=10.5, color=C_SLATE)

    fit_image(s5, GENAI_DIR / "glassbox_harmonization.jpg", 7.02, 1.52, 5.76, 5.36, border=True)

    # =========================================================================
    # SLIDE 6 — RATIONALE: CORE DESIGN PRINCIPLES (PART 3)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "PART 3  |  RATIONALE", "Design Principles & Non-Negotiable System Constraints", 6,
               "Every architectural choice enforces scientific transparency, reproducibility, and researcher agency.")

    principles = [
        ("Zero Black-Box LLMs", "No opaque generative prompts or API drift. Deterministic linear margins, curated databases (HGNC/GO), and inspectable encoder embeddings.", C_NAVY),
        ("Strict Branch Separation", "Gene composition (Branch 1) and pathway semantics (Branch 2) are scored independently, then fused transparently with visible weights.", C_TEAL),
        ("Lossless Unnamed Fallback", "Empty or generic names (e.g., Module_01) automatically set w_gene = 1.0, w_name = 0.0 with zero accuracy degradation.", C_BLUE),
        ("Explicit Redundancy Flagging", "Exact Gene-Set Jaccard & Overlap Coefficient detect cross-database duplicates before ontology placement.", C_AMBER),
        ("Conservative OOD Gating", "Calibrated on active-Reactome random gene lists with preference for false positives — flagging noisy lists instead of hallucinating fits.", C_CORAL),
        ("Human-in-the-Loop Decisions", "Outputs comprehensive Markdown, PDF, and CSV dossiers showing Top-10 evidence per branch so the biologist retains final authority.", C_TEAL),
    ]
    for idx, (head, desc, accent) in enumerate(principles):
        col = idx % 3
        row = idx // 3
        cx = 0.55 + col * 4.16
        cy = 1.56 + row * 2.70
        add_rect(s6, cx, cy, 3.92, 2.46, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s6, cx, cy, 3.92, 0.08, fill_color=accent)
        add_textbox(s6, cx + 0.18, cy + 0.24, 3.56, 0.36, head, font_size=14.5, bold=True, color=C_NAVY)
        add_textbox(s6, cx + 0.18, cy + 0.68, 3.56, 1.60, desc, font_size=12, color=C_SLATE)

    # =========================================================================
    # SLIDE 7 — EARLY DESIGN & STRUCTURAL PITFALLS (PART 4)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Early Exploration: Four Root-Cause Pitfalls Uncovered", 7,
               "Diagnosing why naive gene-list classification stalled at 27–32% deep accuracy in early prototypes.")

    pitfalls = [
        ("42.1%", "Raw Reactome PE String Pollution", C_CORAL,
         "Raw NCBI2Reactome strings carried PTMs, cleavage coords, and aliases (p-T195-ORC6, C4B(1454-1744), VE-cadherin), fragmenting 11,679 HGNC genes into 18,099 tokens and mismatching plain RNA-seq inputs."),
        ("16.4%", "Unseen Classes at Fixed agg_level_4", C_AMBER,
         "Cutting Reactome uniformly at depth 4 produced 538–569 sparse classes (median 2 pathways/class). Random splitting left 54/329 test pathways in unseen classes — capping accuracy at 83.6%."),
        ("16 / 326", "Zero-Overlap Lexical Blind Spots", C_BLUE,
         "In raw gene TF-IDF space, paralogs and co-functional proteins (COL1A1 vs. COL1A2, OR1D4 vs. OR1E3) have 0.0 cosine similarity — causing 16 test pathways to fail completely with zero shared genes."),
        ("0 vs. 1", "Flat Accuracy Ignores Tree Proximity", C_NAVY,
         "Standard accuracy penalized a sibling compartment under the exact right Level-3 parent identically to predicting an unrelated domain — hiding true hierarchical placement quality until hF1 was added."),
    ]
    for idx, (stat, title_p, accent, body) in enumerate(pitfalls):
        col = idx % 2
        row = idx // 2
        cx = 0.55 + col * 6.24
        cy = 1.56 + row * 2.70
        add_rect(s7, cx, cy, 5.99, 2.46, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s7, cx, cy, 0.12, 2.46, fill_color=accent)
        add_textbox(s7, cx + 0.28, cy + 0.18, 2.0, 0.55, stat, font_size=28, bold=True, color=accent)
        add_textbox(s7, cx + 0.28, cy + 0.72, 5.45, 0.34, title_p, font_size=14, bold=True, color=C_NAVY)
        add_textbox(s7, cx + 0.28, cy + 1.08, 5.45, 1.25, body, font_size=11.8, color=C_SLATE)

    # =========================================================================
    # SLIDE 8 — BRANCH 1 ABANDONED METHODS (PART 4)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Branch 1 (gene_list): Methods Tried & Abandoned", 8,
               "Systematic evaluation across TF-IDF, BM25, 4-Layer MLP, Compact Bio-MLP, LinearSVC, and Hard Cascades.")

    fit_image(s8, CUSTOM_DIR / "plot_1_abandoned_b1_comparison.png", 0.55, 1.48, 7.25, 4.18, border=True)
    # Balanced right panel: caption + ipynb plot + quantitative comparison card
    add_rect(s8, 7.98, 1.48, 4.80, 0.62, fill_color=C_NAVY, rounded=True)
    add_textbox(s8, 8.12, 1.54, 4.52, 0.50,
                "MLP Overfitting Cure (accuracy_experiments.ipynb)\nSVD-256 -> (128, 64) Compact Bio-MLP (43K params)",
                font_size=10, bold=True, color=C_WHITE)
    fit_image(s8, IPYNB_DIR / "exp_bio_mlp_overfit.png", 7.98, 2.20, 4.80, 2.48, border=True)
    add_rect(s8, 7.98, 4.78, 4.80, 0.88, fill_color=C_AMBER_LIGHT, line_color=C_AMBER, line_pt=1.0, rounded=True)
    add_textbox(s8, 8.12, 4.85, 4.52, 0.74,
                "Raw 4L-MLP (2.36M params): Val loss exploded 2.11 -> 3.17+ (+73% gap)\nCompact Bio-MLP (43K): Flat val loss (1.32), 61.2% No-Disease L1 —\nstill abandoned for prod because LinearSVC beat it at M=10 (54.1% vs 49.9%).",
                font_size=9.2, color=C_NAVY)

    # Bottom takeaway strip
    add_rect(s8, 0.55, 5.82, 12.23, 1.15, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s8, 0.55, 5.82, 0.10, 1.15, fill_color=C_CORAL)
    add_bullets(s8, 0.78, 5.88, 11.85, 1.02, [
        ("Abandoned — TF-IDF (43.6% L1) & BM25 (46.3% L1): ", "Pure lexical overlap cannot bridge paralogs or sparse 5-gene pathways."),
        ("Abandoned — 4-Layer Raw MLP (19.5% L4, 2.36M params): ", "Severe overfitting (+41%–73% gap; val loss exploded 2.11 -> 3.17+). SVD Compact Bio-MLP (43K params) cured loss explosion (54.9% L1) but still trailed LinearSVC (54.1% vs 49.9% M=10) and lacked direct gene-weight interpretability."),
        ("Abandoned — Hard Top-3 Parent Cascade: ", "Hard gating cut Top-5 candidate diversity (-6.1% vs flat); replaced by soft Hierarchical Path Margin Fusion."),
    ], font_size=10.5, space_after=3)

    # =========================================================================
    # SLIDE 9 — BRANCH 2 ABANDONED METHODS (PART 4)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Branch 2 (pathway_name): Encoders & Training Schemes Abandoned", 9,
               "Keyword-masked stress testing exposed why general-English embeddings fail on biomedical pathway nomenclature.")

    fit_image(s9, CUSTOM_DIR / "plot_2_branch2_encoders_masked.png", 0.55, 1.48, 12.23, 3.88, border=True)

    abandoned_b2 = [
        ("Lexical Word+Char TF-IDF", "69.1% M=10 | 0.720 Masked hF1\nAbandoned: Misses biomedical synonyms (Cobalamin vs. Vitamin B12).", C_SLATE),
        ("BGE-small (General 384d)", "67.3% M=10 | 54.4% Masked Acc!\nAbandoned: Collapsed below TF-IDF when keywords masked — lacks UMLS knowledge.", C_CORAL),
        ("Frozen PubMedBERT / SapBERT", "71.6%–72.8% M=10 | 24.4% Zero-Shot\nUpgraded: Strong linear probe, but weak hierarchy alignment & +13.1% gap.", C_AMBER),
        ("Random-Batch LoRA & MLP Head", "63.3% M=10 (MLP head, -9.5%)\nAbandoned: Random batches starved sibling positives; replaced by PK-LoRA + SVC.", C_NAVY),
    ]
    for i, (h, txt, col) in enumerate(abandoned_b2):
        cx = 0.55 + i * 3.10
        add_rect(s9, cx, 5.52, 2.93, 1.46, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s9, cx, 5.52, 2.93, 0.07, fill_color=col)
        add_textbox(s9, cx + 0.12, 5.64, 2.69, 0.34, h, font_size=11, bold=True, color=col)
        add_textbox(s9, cx + 0.12, 5.98, 2.69, 0.94, txt, font_size=9.8, color=C_SLATE)

    # =========================================================================
    # SLIDE 10 — FUSION, OOD & DATA DECISIONS ABANDONED (PART 4)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "PART 4  |  EARLY DESIGN & ABANDONED METHODS", "Fusion, OOD Calibration & External Validation: Key Pivots", 10,
               "Why we moved from black-box stackers, name-biased OOD gates, and restricted databases to transparent, legal alternatives.")

    headers = ["Component", "Early Approach (Abandoned)", "Observed Weakness / Risk", "Final Adopted Solution & Gain"]
    rows = [
        [
            "External Cross-DB Validation",
            "KEGG Bulk Download",
            "Restrictive commercial / bulk-download licensing incompatible with open-source distribution.",
            "WikiPathways (CC0 1.0 Public Domain, N=959 human pathways) — 100% legal, reproducible."
        ],
        [
            "Dual-Branch Combiner",
            "Shared Meta-MLP (160p) / Early Concatenation",
            "Slightly higher full curated score (76.45%), but opaque nonlinear mixing hid branch weights.",
            "Dynamic Margin-Gated Late Fusion: #1 on Keyword-Masked (70.64%) & Level-1 (87.81%), explicit (w_gene, w_name)."
        ],
        [
            "Out-of-Hierarchy (OOD) Gate",
            "V1 Gate with has_name Feature (Fixed Length)",
            "ROC-AUC 0.964, 11.0% Real FPR; penalized unnamed real gene lists and biased against short/long sets.",
            "Tier-1 Length-Aware Fitness Gate (GO-BP coherence + l1_consistency): 0.9904 ROC-AUC, 2.75% Real FPR!"
        ],
        [
            "Random Benchmark Generation",
            "V1 Parser (Index-[0] Bug -> 1,205 stale tokens)",
            "Only sampled first gene of each list — artificially easy negative distribution.",
            "Fixed Tier-1 Reactome-Pool [4, 32]: uniform draws from all 10,371 active HGNC Reactome genes (N=300)."
        ],
    ]
    add_styled_table(s10, 0.55, 1.55, 12.23, 5.20, headers, rows, col_widths=[2.15, 2.65, 3.65, 3.78], font_size=11)

    # =========================================================================
    # SLIDE 11 — FINAL ARCHITECTURE DIAGRAM (PART 5)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "PART 5  |  FINAL ARCHITECTURE & METHODS", "Final Architecture: Transparent Dual-Branch Mapping Pipeline", 11,
               "Editable end-to-end schematic — strictly separated branches, dynamic fusion, redundancy filter, and fitness gate.")

    # Column 1: Input
    add_rect(s11, 0.45, 2.95, 1.75, 1.95, fill_color=C_NAVY, rounded=True)
    add_textbox(s11, 0.52, 3.12, 1.61, 0.35, "INPUT CSV", font_size=11, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)
    add_textbox(s11, 0.52, 3.48, 1.61, 1.25, "2 Columns:\n• pathway_name\n  (optional)\n• gene_list\n(HGNC / Alias / Entrez)", font_size=10, color=C_WHITE, align=PP_ALIGN.CENTER)

    add_arrow_right(s11, 2.26, 3.82, 0.28, 0.22, C_NAVY)

    # Column 2: Preprocessing & Dual Branches
    # Top track: Branch 1
    add_rect(s11, 2.60, 1.55, 3.15, 1.78, fill_color=C_WHITE, line_color=C_TEAL, line_pt=1.8, rounded=True)
    add_rect(s11, 2.60, 1.55, 3.15, 0.36, fill_color=C_TEAL)
    add_textbox(s11, 2.68, 1.58, 2.99, 0.30, "BRANCH 1: COMPOSITION (gene_list)", font_size=10, bold=True, color=C_WHITE)
    add_textbox(s11, 2.70, 1.98, 2.95, 1.28, "• 3-Tier Approved HGNC Normalization\n• Multi-Modal Bio TF-IDF:\n  [1.0 Genes | 0.45 Fam | 0.85 Human GO]\n• Multi-Level LinearSVC (L1..L3 + M=10)\n• Hierarchical Path Margin Fusion", font_size=9.8, color=C_NAVY)

    # Middle track: Redundancy & GO Coherence
    add_rect(s11, 2.60, 3.48, 3.15, 1.18, fill_color=C_AMBER_LIGHT, line_color=C_AMBER, line_pt=1.3, rounded=True)
    add_textbox(s11, 2.70, 3.55, 2.95, 0.26, "COMPOSITIONAL DIAGNOSTICS", font_size=9.8, bold=True, color=C_AMBER)
    add_textbox(s11, 2.70, 3.82, 2.95, 0.78, "• Exact Gene-Set Jaccard & Overlap Coef.\n• Classifier-Free Internal GO-BP Coherence\n  (go_modal_share + go_pairwise_jaccard)", font_size=9.5, color=C_NAVY)

    # Bottom track: Branch 2
    add_rect(s11, 2.60, 4.82, 3.15, 1.90, fill_color=C_WHITE, line_color=C_BLUE, line_pt=1.8, rounded=True)
    add_rect(s11, 2.60, 4.82, 3.15, 0.36, fill_color=C_BLUE)
    add_textbox(s11, 2.68, 4.85, 2.99, 0.30, "BRANCH 2: SEMANTICS (pathway_name)", font_size=10, bold=True, color=C_WHITE)
    add_textbox(s11, 2.70, 5.24, 2.95, 1.40, "• Informative Name Check\n  (Empty/Generic -> Auto Bypass w_g=1.0)\n• SapBERT + Epoch-6 PK-Batched LoRA\n  (Layers 8–11, r=8, 98K params = 0.09%)\n• Multi-Level LinearSVC + Path Fusion", font_size=9.8, color=C_NAVY)

    add_arrow_right(s11, 5.82, 2.34, 0.28, 0.22, C_TEAL)
    add_arrow_right(s11, 5.82, 3.96, 0.28, 0.22, C_AMBER)
    add_arrow_right(s11, 5.82, 5.66, 0.28, 0.22, C_BLUE)

    # Column 3: Fusion + Fitness Gate
    add_rect(s11, 6.18, 1.85, 3.15, 2.15, fill_color=C_WHITE, line_color=C_NAVY, line_pt=1.8, rounded=True)
    add_rect(s11, 6.18, 1.85, 3.15, 0.36, fill_color=C_NAVY)
    add_textbox(s11, 6.26, 1.88, 2.99, 0.30, "DYNAMIC LATE FUSION", font_size=10, bold=True, color=C_WHITE)
    add_textbox(s11, 6.28, 2.28, 2.95, 1.62, "• Margin-Gated Dynamic Weights\n  (explicit w_gene / w_name per pathway)\n• Calibrated Softmax Posteriors\n• Branch Agreement Audit:\n  EXACT_AGREE (96.1% acc)\n  SAME_DOMAIN_AGREE | CONFLICT", font_size=9.8, color=C_NAVY)

    add_rect(s11, 6.18, 4.25, 3.15, 2.15, fill_color=C_WHITE, line_color=C_CORAL, line_pt=1.8, rounded=True)
    add_rect(s11, 6.18, 4.25, 3.15, 0.36, fill_color=C_CORAL)
    add_textbox(s11, 6.26, 4.28, 2.99, 0.30, "3-TIER FITNESS GATE (Tier-1 Cal.)", font_size=10, bold=True, color=C_WHITE)
    add_textbox(s11, 6.28, 4.68, 2.95, 1.62, "• 8 Length-Aware Biological Signals\n  (Margins, Centroid, Jaccard, GO-BP,\n   log(1+n_genes), l1_consistency)\n• FIT_CONFIDENT (>= 0.890)\n• FIT_UNKNOWN (0.289 – 0.890)\n• UNFITTABLE (< 0.289; 0.990 AUC)", font_size=9.8, color=C_NAVY)

    add_arrow_right(s11, 9.40, 2.82, 0.28, 0.22, C_NAVY)
    add_arrow_right(s11, 9.40, 5.22, 0.28, 0.22, C_CORAL)

    # Column 4: Reports
    add_rect(s11, 9.76, 1.85, 3.12, 4.55, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.8, rounded=True)
    add_rect(s11, 9.76, 1.85, 3.12, 0.42, fill_color=C_TEAL)
    add_textbox(s11, 9.84, 1.91, 2.96, 0.30, "STRUCTURED REPORTS", font_size=10.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_bullets(s11, 9.88, 2.42, 2.88, 3.85, [
        ("Formats: ", "Markdown (.md), Landscape A4 PDF (.pdf), Summary CSV (.csv)."),
        ("Executive Dashboard: ", "Tier counts, domain rollup, redundancy alerts."),
        ("Per-Pathway Dossier: ", "Top-10 Reactome pathways & M=10 compartments separately for Branch 1, Branch 2 & Combined."),
        ("Full Audit Trail: ", "Supporting genes, HGNC families & GO terms."),
    ], font_size=10.2, space_after=8)

    # =========================================================================
    # SLIDE 12 — BRANCH 1 FINAL & ADAPTIVE M=10 (PART 5)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, "PART 5  |  FINAL ARCHITECTURE & METHODS", "Branch 1 Final: Bio-Enrichment, Adaptive M=10 & Path Fusion", 12,
               "Structural & biological engineering nearly doubled gene-list accuracy (28.7% -> 54.1% exact, 0.610 hF1).")

    add_rect(s12, 0.55, 1.50, 5.45, 5.42, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_bullets(s12, 0.74, 1.66, 5.08, 3.92, [
        ("3-Tier HGNC Cleanup: ", "97.7% Entrez + 1.8% alias/GMT + 0.5% regex -> 18,099 raw PE strings collapsed to 11,679 standard HGNC symbols."),
        ("Multi-Modal Bio TF-IDF: ", "Independently L2-normalized blocks [1.0 Genes | 0.45 HGNC gene_group | 0.85 Human GO (904K annotations)]. Slashed zero-overlap test sets 16 -> 1 (0 No-Disease)."),
        ("Adaptive M=10 Hierarchy: ", "Walks up from L4 -> L1 stopping at deepest node with >=10 unique pathways -> 123 balanced compartments, 0 singletons, 100% seen test classes, 0 pathway_id leakage."),
        ("Hierarchical Path Margin Fusion: ", "Row-wise z-scores margins across L1, L2, L3, and M=10 SVMs, then averages along each candidate's ancestor path (deep L4 accuracy hits 63.1%!)."),
    ], font_size=11.5, space_after=9)

    add_rect(s12, 0.74, 5.78, 5.08, 0.94, fill_color=C_NAVY, rounded=True)
    add_textbox(s12, 0.88, 5.86, 4.80, 0.24, "DEPTH-NORMALIZED PATH MARGIN FORMULA", font_size=9, bold=True, color=C_TEAL)
    add_textbox(s12, 0.88, 6.14, 4.80, 0.50,
                "S_path(x,c) = [ w_leaf*z_leaf(c) + sum(w_d*z_d(anc_d)) ]\n              / [ w_leaf + sum(w_d) ]",
                font_size=9.0, bold=True, color=C_WHITE, font_name=FONT_MONO)

    add_rect(s12, 6.18, 1.50, 6.60, 0.50, fill_color=C_NAVY, rounded=True)
    add_textbox(s12, 6.32, 1.58, 6.32, 0.34,
                "Controlled Ablation & Adaptive Depth Sweep (hierarchical_adaptive_classifier.ipynb)",
                font_size=10.5, bold=True, color=C_WHITE)
    fit_image(s12, IPYNB_DIR / "hier_ablation_and_sweep.png", 6.18, 2.12, 6.60, 3.52, border=True)
    add_rect(s12, 6.18, 5.78, 6.60, 1.14, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.0, rounded=True)
    add_textbox(s12, 6.34, 5.86, 6.28, 0.26, "KEY FINDING: DEEP POPULATED BRANCHES ARE THE EASIEST TO CLASSIFY", font_size=9.5, bold=True, color=C_TEAL)
    add_textbox(s12, 6.34, 6.14, 6.28, 0.72,
                "Inside Adaptive M=10, Depth-4 compartments reach 63.1% exact accuracy (81.5% Top-5) and Depth-3 reaches 59.4% (83.3% Top-5) — outperforming residual Depth-1 orphans (44.9%) because rich biological sub-branches share cohesive GO & family signatures.",
                font_size=10, color=C_NAVY)

    # =========================================================================
    # SLIDE 13 — BRANCH 2 FINAL & DYNAMIC FUSION (PART 5)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, "PART 5  |  FINAL ARCHITECTURE & METHODS", "Branch 2 Final: SapBERT PK-LoRA & Dual-Branch Complementarity", 13,
               "Fine-tuning only 0.09% of parameters on CPU aligns pathway names to Reactome hierarchy text and unlocks 96.1% consensus accuracy.")

    fit_image(s13, IPYNB_DIR / "name_lora_curves.png", 0.55, 1.48, 6.02, 3.68, border=True)
    fit_image(s13, IPYNB_DIR / "fusion_complementarity_and_sweep.png", 6.76, 1.48, 6.02, 3.68, border=True)

    # Two concise summary cards below
    add_rect(s13, 0.55, 5.32, 6.02, 1.64, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s13, 0.55, 5.32, 0.09, 1.64, fill_color=C_BLUE)
    add_textbox(s13, 0.76, 5.40, 5.70, 0.28, "PK-Batched Contrastive LoRA (SapBERT, Best Epoch 6)", font_size=12, bold=True, color=C_NAVY)
    add_bullets(s13, 0.76, 5.70, 5.70, 1.20, [
        ("Tiny footprint: ", "Layers 8–11 query/value (r=8) = 98,304 params (0.090%), ~18 min CPU."),
        ("Loss: ", "0.45*MultiPosInfoNCE(name<->hierarchy) + 0.55*SupCon(siblings), P=12xK=3."),
        ("Gains: ", "+27.8% L1 Zero-Shot, +2.97% No-Disease M=10, train-val gap 13.1% -> 8.4%."),
    ], font_size=10.2, space_after=3)

    add_rect(s13, 6.76, 5.32, 6.02, 1.64, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s13, 6.76, 5.32, 0.09, 1.64, fill_color=C_TEAL)
    add_textbox(s13, 6.97, 5.40, 5.70, 0.28, "True Cross-Modal Complementarity & Dynamic Fusion", font_size=12, bold=True, color=C_NAVY)
    add_bullets(s13, 6.97, 5.70, 5.70, 1.20, [
        ("Mutual rescue: ", "Gene-only rescues 8.9% of curated (15.0% masked!) pathways where Name fails."),
        ("Consensus power: ", "When Branch 1 & 2 agree (EXACT_AGREE, 47.1% of test) -> 96.1% exact accuracy!"),
        ("Transparent weighting: ", "Confidence-gated (w_gene, w_name) adapts automatically to empty/noisy inputs."),
    ], font_size=10.2, space_after=3)

    # =========================================================================
    # SLIDE 14 — MASTER BENCHMARK RESULTS (PART 5)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_chrome(s14, "PART 5  |  FINAL ARCHITECTURE & METHODS", "Master Evaluation: Branch 1 vs. Branch 2 vs. Late Fusion", 14,
               "Evaluated on the exact same leak-free Stratified Split (1,762 train / 327 held-out test, 0 pathway_id overlap, 100% seen M=10).")

    fit_image(s14, CUSTOM_DIR / "plot_3_master_fusion_regimes.png", 0.55, 1.48, 12.23, 4.10, border=True)

    # Compact summary highlight cards across bottom
    highlights = [
        ("87.8% / 99.1%", "Level-1 Acc / Top-5", "29 domains (+1.56% over B2)", C_NAVY),
        ("76.5% / 0.853", "M=10 Acc / Tree hF1", "+3.67% Acc, +0.044 WF1", C_TEAL),
        ("70.6% (+7.0%)", "Keyword-Masked M=10", "Largest gain when names obscure", C_BLUE),
        ("77.1% (+4.3%)", "40% Gene Dropout", "Resilient to noisy/incomplete lists", C_AMBER),
    ]
    for i, (val, lbl, sub, col) in enumerate(highlights):
        cx = 0.55 + i * 3.10
        add_rect(s14, cx, 5.74, 2.93, 1.22, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s14, cx, 5.74, 0.08, 1.22, fill_color=col)
        add_textbox(s14, cx + 0.16, 5.82, 2.68, 0.38, val, font_size=17, bold=True, color=col)
        add_textbox(s14, cx + 0.16, 6.22, 2.68, 0.28, lbl, font_size=11, bold=True, color=C_NAVY)
        add_textbox(s14, cx + 0.16, 6.50, 2.68, 0.36, sub, font_size=9.5, color=C_MUTED)

    # =========================================================================
    # SLIDE 15 — FITNESS GATE & REDUNDANCY FILTER (PART 5)
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_chrome(s15, "PART 5  |  FINAL ARCHITECTURE & METHODS", "Tier-1 Random-Gene Fitness Gate & Redundancy Filter", 15,
               "Separating real biological pathways (N=327) from active-Reactome random gene lists (N=150, lengths [4, 32]).")

    fit_image(s15, IPYNB_DIR / "fitness_roc_and_operating_points.png", 0.55, 1.48, 6.20, 3.82, border=True)
    fit_image(s15, IPYNB_DIR / "fitness_tiers_and_accuracy.png", 6.92, 1.48, 5.86, 3.82, border=True)

    add_rect(s15, 0.55, 5.45, 12.23, 1.52, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s15, 0.55, 5.45, 0.10, 1.52, fill_color=C_TEAL)
    add_bullets(s15, 0.78, 5.53, 11.85, 1.38, [
        ("8 Transparent Length-Aware Signals: ", "Absolute B1 margins (raw_leaf, raw_l1), centroid cosine, max_jaccard, classifier-independent Internal GO-BP Coherence (go_modal_share, go_pairwise_jaccard), log(1+n_genes), and name-neutral l1_consistency."),
        ("Calibrated Separation: ", "0.9895 ROC-AUC (Gene-Only) and 0.9904 ROC-AUC (Dual-Branch) — catching 94.0% of random lists at only 2.75% Real FPR (99.3% of mismatched-name random lists flagged!)."),
        ("Precision & External Validation: ", "Inside FIT_CONFIDENT: 90.0% Exact Acc, 0.941 hF1, 96.7% L1 Acc. Across all 959 WikiPathways CC0 sets: caught 16 REDUNDANT_HIGH (e.g., Tyrosine J=1.00, Ribosomal J=0.835) & 88 OVERLAP_MODERATE."),
    ], font_size=10.5, space_after=4)

    # =========================================================================
    # SLIDE 16 — PACKAGED CLI & REPORTING UX (PART 5)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_chrome(s16, "PART 5  |  FINAL ARCHITECTURE & METHODS", "Packaged Python CLI & Researcher-First Reporting UX", 16,
               "One-command local CPU execution producing audit-ready Markdown, Landscape A4 PDF, and CSV reports.")

    # Left: Terminal box + specs
    add_rect(s16, 0.55, 1.52, 5.55, 1.88, fill_color=C_NAVY_DARK, rounded=True)
    add_textbox(s16, 0.74, 1.62, 5.15, 0.25, "TERMINAL  •  LOCAL CPU EXECUTION (~4s FOR 10 PATHWAYS)", font_size=9, bold=True, color=C_TEAL)
    add_textbox(s16, 0.74, 1.92, 5.15, 1.35,
                "$ pathwaymapper reports/wikipathways_10_sample.csv \\\n"
                "    --pdf \\\n"
                "    --summary-csv reports/summary.csv\n\n"
                "# Optional stricter 98%-cal-TPR rejection gate:\n"
                "$ pathwaymapper my_deg_modules.csv --strict --pdf",
                font_size=10, color=RGBColor(0xE2, 0xE8, 0xF0), font_name=FONT_MONO)

    add_rect(s16, 0.55, 3.56, 5.55, 3.36, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_textbox(s16, 0.75, 3.70, 5.15, 0.32, "What Every Report Delivers", font_size=14, bold=True, color=C_NAVY)
    add_bullets(s16, 0.75, 4.08, 5.15, 2.74, [
        ("Flexible 2-Column CSV Input: ", "Accepts HGNC symbols, legacy aliases, or NCBI Entrez IDs; pathway_name may be blank."),
        ("Executive Summary Dashboard: ", "KPI tier counts, full summary table, redundancy alerts, and Level-1 Reactome domain distribution."),
        ("Per-Pathway Evidence Dossier: ", "Normalization rate, biological fit signals, dynamic (w_gene / w_name), top supporting genes/families/GO terms."),
        ("3× Top-10 Similarity Tables: ", "Separate Top-10 Reactome pathways & Top-10 M=10 compartments for Branch 1, Branch 2, and Combined."),
    ], font_size=11.2, space_after=7)

    # Right: Rendered Page 1 of actual PDF report
    fit_image(s16, IPYNB_DIR / "wiki10_pdf-01.png", 6.30, 1.52, 6.48, 5.40, border=True)

    # =========================================================================
    # SLIDE 17 — DEMO OVERVIEW: 10 RANDOM WIKIPATHWAYS (PART 6)
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_chrome(s17, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Live Demo: 10 Random Human WikiPathways (CC0 1.0)", 17,
               "Unseen external pathways (20–93 genes, 100% HGNC normalized) mapped end-to-end with zero human intervention.")

    demo_kpis = [
        ("10 / 10", "HGNC Normalized", "20–93 genes/pathway", C_NAVY),
        ("2 (20%)", "FIT_CONFIDENT", "High fit + branch agreement", C_TEAL),
        ("5 (50%)", "FIT_UNKNOWN", "Mapped + flagged for review", C_AMBER),
        ("3 (30%)", "UNFITTABLE", "Discarded (tentative shown)", C_CORAL),
        ("1 Alert", "OVERLAP_MODERATE", "p27 reg. (J = 0.231)", C_BLUE),
    ]
    for i, (val, lbl, sub, col) in enumerate(demo_kpis):
        cx = 0.55 + i * 2.48
        add_rect(s17, cx, 1.48, 2.32, 1.02, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s17, cx, 1.48, 2.32, 0.06, fill_color=col)
        add_textbox(s17, cx + 0.10, 1.58, 2.12, 0.36, val, font_size=18, bold=True, color=col)
        add_textbox(s17, cx + 0.10, 1.96, 2.12, 0.24, lbl, font_size=10, bold=True, color=C_NAVY)
        add_textbox(s17, cx + 0.10, 2.20, 2.12, 0.24, sub, font_size=8.8, color=C_MUTED)

    fit_image(s17, CUSTOM_DIR / "plot_4_wiki10_demo_overview.png", 0.55, 2.66, 12.23, 4.30, border=True)

    # =========================================================================
    # SLIDE 18 — DEMO DEEP DIVE 1/2 (PART 6)
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_chrome(s18, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Demo Deep Dive (1/2): Confirmation & Cross-Branch Rescue", 18,
               "How strictly separate composition and semantic branches validate, rescue, and disambiguate real external pathways.")

    cases_1 = [
        ("DUAL-BRANCH CONFIRMATION  •  FIT_CONFIDENT", C_TEAL, C_TEAL_LIGHT, [
            ("#2 Cardiac progenitor differentiation (53g, Fit 0.978): ",
             "SAME_DOMAIN_AGREE -> Developmental Biology (69.6%). Top match: R-HSA-9733709 Cardiogenesis backed by SOX2, NANOG, NODAL, POU5F1, MESP1, bHLH family."),
            ("#8 S1P receptor signal transduction (25g, Fit 0.949): ",
             "SAME_DOMAIN_AGREE -> Depth-4 Signal Transduction > GPCR > Class A/1 (Rhodopsin-like receptors). S1P receptors ARE Class A GPCRs — nailed via S1PR3 + GPCR GO terms!"),
        ]),
        ("GENE-LIST RESCUE OF AN OPAQUE EPONYM  •  FIT_UNKNOWN (BRANCH_CONFLICT)", C_BLUE, C_BLUE_LIGHT, [
            ("#4 Kleefstra syndrome (29g, Fit 0.992): ",
             "The eponymous syndrome name gives Branch 2 no biochemical clue (guesses Disease > SLC transporter disorders, 16.5%)."),
            ("Branch 1 Rescue: ",
             "Sees ACTL6A, SMARCD1, SMARCC1, SMARCA2 & BAF complex family (z = +7.48, 78.9%) -> rescues mapping into Chromatin organization (Kleefstra syndrome IS a chromatin-remodeling disorder!)."),
        ]),
        ("SEMANTIC DISAMBIGUATION (DISEASE vs. HEALTHY)  •  FIT_UNKNOWN (BRANCH_CONFLICT)", C_AMBER, C_AMBER_LIGHT, [
            ("#1 Lung pathology of COVID-19 (20g, Fit 0.990): ",
             "Branch 1 reads host innate immune genes (STING1, TLR7/8, TBK1, NFKB1, IRF3) -> Immune System > Innate Immune System (45.7%)."),
            ("Branch 2 + Fusion: ",
             "Branch 2 recognizes COVID-19 -> Disease > Viral Infection Pathways > SARS-CoV Infections (56.7%). Combined places it in SARS-CoV Infections while exposing both views to the biologist."),
        ]),
    ]
    for i, (badge, col, light_col, bullets) in enumerate(cases_1):
        cy = 1.50 + i * 1.84
        add_rect(s18, 0.55, cy, 12.23, 1.68, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s18, 0.55, cy, 0.12, 1.68, fill_color=col)
        add_rect(s18, 0.80, cy + 0.14, 7.6, 0.30, fill_color=light_col, rounded=True)
        add_textbox(s18, 0.90, cy + 0.16, 7.4, 0.26, badge, font_size=10, bold=True, color=col)
        add_bullets(s18, 0.80, cy + 0.50, 11.75, 1.12, bullets, font_size=11.2, space_after=5)

    # =========================================================================
    # SLIDE 19 — DEMO DEEP DIVE 2/2 (PART 6)
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_chrome(s19, "PART 6  |  WIKIPATHWAYS DEMONSTRATION", "Demo Deep Dive (2/2): Conservative Rejection & Redundancy", 19,
               "Why transparent diagnostics + human-in-the-loop review outperform silent black-box automation.")

    # Left spotlight: Vitamin B12 metabolism
    add_rect(s19, 0.55, 1.52, 6.45, 5.40, fill_color=C_WHITE, line_color=C_CORAL, line_pt=1.5, rounded=True)
    add_rect(s19, 0.55, 1.52, 6.45, 0.48, fill_color=C_CORAL)
    add_textbox(s19, 0.74, 1.60, 6.08, 0.32, "SPOTLIGHT: #3 Vitamin B12 metabolism -> UNFITTABLE (0.057)", font_size=12, bold=True, color=C_WHITE)
    add_bullets(s19, 0.74, 2.14, 6.08, 3.40, [
        ("The Paradox: ", "Both branches scored EXACT_AGREE (95.8% prob) on Metabolism of water-soluble vitamins and cofactors (nearest: R-HSA-9759218 Cobalamin metabolism)."),
        ("Why Did the Fitness Gate Flag It UNFITTABLE? ",
         "WikiPathways bundles 54 heterogeneous genes (lipoprotein clearance, interleukins, coagulation, transport + only 4 core cobalamin genes TCN1, MMAB, LRP2, MTHFR)."),
        ("Transparent Signals Caught Dispersion: ",
         "raw_leaf_margin = -0.68 | raw_l1_margin = -0.65 | go_modal_share = 0.20 | go_pairwise_jaccard = 0.015 (scattered like a random gene list!)."),
        ("Human-in-the-Loop Value: ",
         "Honors 'preference for false positive' by discarding the noisy 54-gene bundle, YET still surfaces the tentative compartment so the biologist can inspect or split the pathway."),
    ], font_size=11.3, space_after=9)

    add_rect(s19, 0.74, 5.88, 6.08, 0.84, fill_color=C_CORAL_LIGHT, rounded=True)
    add_textbox(s19, 0.90, 5.96, 5.76, 0.68,
                "Takeaway: Without a composition-grounded fitness gate, a strong name match (98.5%) would silently endorse a 54-gene pathway whose molecular composition spans 5 unrelated Reactome domains.",
                font_size=10.5, bold=True, color=C_NAVY)

    # Right column: Two stacked cards
    add_rect(s19, 7.22, 1.52, 5.56, 2.62, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s19, 7.22, 1.52, 5.56, 0.42, fill_color=C_NAVY)
    add_textbox(s19, 7.40, 1.59, 5.20, 0.28, "CROSS-CUTTING DIAGRAMS GATED OUT", font_size=11, bold=True, color=C_WHITE)
    add_bullets(s19, 7.40, 2.06, 5.20, 1.98, [
        ("#9 Cardiomyocyte signaling on titin (33g, Fit 0.115): ", "Mixes MAPK signaling & muscle contraction (B1 vs B2 conflict) -> safely flagged UNFITTABLE."),
        ("#10 Corticotropin releasing hormone sig. (93g, Fit 0.057): ", "Broad 93-gene neuro-immune-endocrine diagram absent as one Reactome compartment -> correctly gated out."),
    ], font_size=11, space_after=8)

    add_rect(s19, 7.22, 4.32, 5.56, 2.60, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s19, 7.22, 4.32, 5.56, 0.42, fill_color=C_AMBER)
    add_textbox(s19, 7.40, 4.39, 5.20, 0.28, "LIVE REDUNDANCY FILTER ALERT", font_size=11, bold=True, color=C_WHITE)
    add_bullets(s19, 7.40, 4.86, 5.20, 1.96, [
        ("#5 Regulation of p27 expression (25g, Fit 0.834): ",
         "Flagged OVERLAP_MODERATE (Jaccard = 0.231) against Reactome Signaling by LTK in cancer (shared MAPK1/MAPK3 core)."),
        ("Actionable Audit: ", "Alerts analysts to gene-set overlap before running downstream enrichment across combined databases."),
    ], font_size=11, space_after=8)

    # =========================================================================
    # SLIDE 20 — SUMMARY & FUTURE DIRECTIONS (PART 7)
    # =========================================================================
    s20 = prs.slides.add_slide(blank)
    add_chrome(s20, "PART 7  |  SUMMARY", "Summary & Future Directions", 20,
               "Transparent domain engineering + targeted biomedical NLP delivers reproducible, researcher-trusted ontology mapping.")

    # Left: 3 Key Takeaways
    add_rect(s20, 0.55, 1.52, 6.75, 5.38, fill_color=C_NAVY, rounded=True)
    add_rect(s20, 0.82, 1.72, 1.80, 0.06, fill_color=C_TEAL)
    add_textbox(s20, 0.82, 1.86, 6.20, 0.38, "Three Key Takeaways", font_size=17, bold=True, color=C_WHITE)

    takeaways = [
        ("1. Domain Engineering Beat Brute-Force Deep Learning",
         "HGNC normalization + HGNC families + Human GO + Adaptive M=10 + Path Margin Fusion nearly doubled gene-only accuracy (28.7% -> 54.1%) while keeping every gene weight inspectable."),
        ("2. Targeted Biomedical NLP + Strict Separation Scales",
         "SapBERT + tiny PK-LoRA (0.09% params) + dynamic late fusion reaches 87.8% L1 / 76.5% M=10 / 96.1% consensus accuracy — with lossless 100% fallback for unnamed RNA-seq modules."),
        ("3. Calibrated Skepticism Protects Biological Integrity",
         "Length-aware GO-BP coherence + margin gating (0.990 ROC-AUC) flags random or diffuse gene lists while keeping full Top-10 evidence visible for human curation."),
    ]
    for idx, (head, desc) in enumerate(takeaways):
        ty = 2.30 + idx * 1.48
        add_textbox(s20, 0.82, ty, 6.20, 0.34, head, font_size=13, bold=True, color=C_TEAL)
        add_textbox(s20, 0.82, ty + 0.36, 6.20, 1.00, desc, font_size=11.5, color=RGBColor(0xE2, 0xE8, 0xF0))

    # Right: Next Steps + Repo card
    add_rect(s20, 7.52, 1.52, 5.26, 3.68, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
    add_rect(s20, 7.52, 1.52, 5.26, 0.44, fill_color=C_TEAL)
    add_textbox(s20, 7.72, 1.60, 4.86, 0.28, "NEXT STEPS & EXTENSIONS", font_size=12, bold=True, color=C_WHITE)
    add_bullets(s20, 7.72, 2.12, 4.86, 2.95, [
        ("Native Multi-Label Output: ", "Assign multi-branch Reactome paths for pathways legitimately spanning >1 compartment."),
        ("Optional --no-disease Mode: ", "Pure physiological mapping for healthy-tissue RNA-seq experiments (lifts gene-only accuracy to 61–62%)."),
        ("Pipeline & Web Integration: ", "Lightweight interactive web UI + Nextflow / Bioconductor module for automated RNA-seq workflows."),
    ], font_size=11.5, space_after=11)

    add_rect(s20, 7.52, 5.38, 5.26, 1.52, fill_color=C_TEAL_LIGHT, line_color=C_TEAL, line_pt=1.2, rounded=True)
    add_textbox(s20, 7.72, 5.50, 4.86, 0.30, "OPEN-SOURCE CODE & SAMPLE REPORTS", font_size=10.5, bold=True, color=C_TEAL)
    add_textbox(s20, 7.72, 5.84, 4.86, 0.34, "https://github.com/anerster/pathwaymapper", font_size=13, bold=True, color=C_NAVY)
    add_textbox(s20, 7.72, 6.22, 4.86, 0.56, "Includes packaged CLI, Epoch-6 SapBERT PK-LoRA weights,\ncalibrated thresholds, notebooks, and WikiPathways reports.", font_size=10.5, color=C_SLATE)

    prs.save(str(OUT_PPTX))
    print(f"Saved {len(prs.slides)}-slide deck to: {OUT_PPTX}")


if __name__ == "__main__":
    build_deck()
