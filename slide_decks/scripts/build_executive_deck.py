#!/usr/bin/env python3
"""
Build PathwayMapper Executive Overview Slide Deck (10 slides, 16:9 widescreen, Google Slides ready).
EGM-hardened edition powered by 7 bespoke Nano Banana concept flowcharts + 1 crisp executive
headline-results chart, verified strictly against v4_benchmarks.json.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops
import matplotlib.pyplot as plt
import seaborn as sns
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
DECK_DIR = ROOT / "slide_decks"
EXEC_GENAI = DECK_DIR / "assets" / "exec_genai"
EXEC_GENAI.mkdir(parents=True, exist_ok=True)
GENAI_DIR = DECK_DIR / "assets" / "genai"
ARTIFACT_DIR = Path("/home/aner/.gemini/antigravity-cli/brain/f165833c-0d9b-418a-9ed8-7e0d3985f6b2")
OUT_PPTX = DECK_DIR / "PathwayMapper_Executive_Overview.pptx"

C_NAVY = RGBColor(0x0F, 0x29, 0x42)
C_NAVY_DARK = RGBColor(0x09, 0x1A, 0x2B)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)
C_MINT = RGBColor(0x5E, 0xEA, 0xD4)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_PURPLE = RGBColor(0x7C, 0x3A, 0xED)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_CORAL = RGBColor(0xE1, 0x1D, 0x48)
C_SLATE = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BORDER = RGBColor(0xE2, 0xE8, 0xF0)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_MAIN = "Arial"
TOTAL_SLIDES = 10

RAW_ARTIFACTS = {
    "exec_02_problem_flow.jpg": "exec_02_problem_flow_1796733452133.jpg",
    "exec_03_reactome_map.jpg": "adaptive_depth_rollup_flowchart_1796734092030.jpg",
    "exec_04_dual_lens.jpg": "pathwaymapper_two_lenses_flowchart_1796734092073.jpg",
    "exec_05_quality_gate.jpg": "pathwaymapper_quality_gate_flowchart_1796734086912.jpg",
    "exec_06_submodules.jpg": "submodule_decomposition_flowchart_1796734091832.jpg",
    "exec_08_wiki_demo_flow.jpg": "pathwaymapper_wikipathways_flowchart_1796734094077.jpg",
    "exec_09_user_workflow.jpg": "exec_09_user_workflow_1796733494938.jpg",
}


def prepare_trimmed_flowcharts():
    """Trim excess near-white outer margins cleanly so every Nano Banana flowchart frames seamlessly."""
    for out_name, src_name in RAW_ARTIFACTS.items():
        dst = EXEC_GENAI / out_name
        src = ARTIFACT_DIR / src_name
        if not src.exists():
            if dst.exists():
                continue
            raise FileNotFoundError(f"Missing generated flowchart: {src}")
        with Image.open(src).convert("RGB") as im:
            bg = Image.new("RGB", im.size, (255, 255, 255))
            diff = ImageChops.difference(im, bg).convert("L")
            mask = diff.point(lambda p: 255 if p > 12 else 0)
            bbox = mask.getbbox()
            if bbox:
                pad = 22
                x0 = max(0, bbox[0] - pad)
                y0 = max(0, bbox[1] - pad)
                x1 = min(im.size[0], bbox[2] + pad)
                y1 = min(im.size[1], bbox[3] + pad)
                im = im.crop((x0, y0, x1, y1))
            im.save(dst, quality=95)


def make_exec_performance_chart():
    """Slide 7: Single ultra-airy executive horizontal bar visual with bounded 0-100% spine & plain English."""
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.alpha": 0.6,
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "text.color": "#0F2942",
    })

    items = [
        ("Obscured Pathway Names\n(Key title words hidden)", 76.6, "+7.3% rescued by gene biology", "#2563EB"),
        ("Incomplete Lab Gene Lists\n(40% of genes dropped)", 82.0, "Stays steady despite missing data", "#0D9488"),
        ("Exact Biological Compartment\n(123 Reactome homes)", 82.3, "+4.1% over best single lens", "#0D9488"),
        ("Broad Biological Domain\n(29 major systems)", 89.6, "99.4% within Top-5 choices", "#0F2942"),
        ("Random Noise Rejected\n(Random genes + real titles)", 95.3, "0.0% Confident Fit (0.993 ROC-AUC)", "#D97706"),
    ]

    fig, ax = plt.subplots(figsize=(11.8, 4.40), dpi=300)
    y = np.arange(len(items))
    vals = [it[1] for it in items]
    cols = [it[3] for it in items]

    ax.barh(y, vals, height=0.58, color=cols, edgecolor="none", zorder=3)
    for i, (_, val, note, col) in enumerate(items):
        ax.text(val - 2.0, i, f"{val:.1f}%", va="center", ha="right", fontsize=11.4, fontweight="bold", color="#FFFFFF", zorder=4)
        ax.text(val + 1.8, i, note, va="center", ha="left", fontsize=9.8, fontweight="bold", color=col, zorder=4)

    ax.set_yticks(y)
    ax.set_yticklabels([it[0] for it in items], fontsize=10.3, fontweight="bold", color="#0F2942")
    ax.set_xlim(0, 148)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"], fontsize=10.0)
    # Bound bottom spine cleanly at 100% so axis never implies values > 100%
    ax.spines["bottom"].set_bounds(0, 100)
    ax.set_xlabel("Top-1 Primary Match Accuracy (N = 316 Unseen Real)  |  Noise Rejection (N = 150 Random)", fontsize=9.9, fontweight="bold", labelpad=8)
    ax.set_title("Proven Accuracy & Noise Defense Across Real-World Conditions", fontsize=13.0, fontweight="bold", loc="left", pad=14)
    sns.despine()
    ax.spines["bottom"].set_bounds(0, 100)
    plt.tight_layout()
    out_png = EXEC_GENAI / "exec_07_performance.png"
    fig.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_png


def _disable_shadow(shape):
    """Strip BOTH explicit shape effects AND Office theme effectRef shadow so LibreOffice renders 100% flat."""
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    old = spPr.find(qn("a:effectLst"))
    if old is not None:
        spPr.remove(old)
    from pptx.oxml import parse_xml
    spPr.append(parse_xml('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))
    # Neutralize python-pptx default <p:style><a:effectRef idx="2"> theme drop shadow
    style = shape._element.find(qn("p:style"))
    if style is not None:
        eff_ref = style.find(qn("a:effectRef"))
        if eff_ref is not None:
            eff_ref.set("idx", "0")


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


def fit_image(slide, img_path, x, y, max_w, max_h):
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
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))
    return px, py, w, h


def add_chrome(slide, tag_label, title, slide_num, subtitle):
    set_bg(slide, C_BG)
    add_rect(slide, 0, 0, 13.333, 0.07, fill_color=C_TEAL)
    pill_w = max(2.80, min(4.80, len(tag_label) * 0.112 + 0.55))
    pill = add_rect(slide, 0.55, 0.20, pill_w, 0.27, fill_color=C_NAVY, rounded=True)
    pill.adjustments[0] = 0.45
    add_textbox(slide, 0.55, 0.20, pill_w, 0.27, tag_label, font_size=9.2, bold=True,
                color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, 0.55, 0.52, 12.23, 0.46, title, font_size=22.5, bold=True, color=C_NAVY)
    add_textbox(slide, 0.55, 0.99, 12.23, 0.28, subtitle, font_size=12.0, color=C_MUTED)
    add_rect(slide, 0.55, 1.31, 12.23, 0.015, fill_color=C_BORDER)
    add_rect(slide, 0.55, 7.13, 12.23, 0.012, fill_color=C_BORDER)
    add_textbox(slide, 0.55, 7.17, 9.0, 0.25,
                "PathwayMapper  •  Executive Overview",
                font_size=9.3, color=C_MUTED)
    add_textbox(slide, 11.4, 7.17, 1.38, 0.25, f"{slide_num} / {TOTAL_SLIDES}",
                font_size=9.3, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)


def add_bottom_3_cards(slide, cards):
    """Compact, well-balanced bottom takeaway cards (1.12 in tall, crisp 10.1pt copy, zero wasted void)."""
    for i, (head, desc, col) in enumerate(cards):
        cx = 0.55 + i * 4.16
        add_rect(slide, cx, 5.86, 3.92, 1.12, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(slide, cx, 5.86, 3.92, 0.06, fill_color=col)
        add_textbox(slide, cx + 0.15, 5.96, 3.62, 0.26, head, font_size=11.0, bold=True, color=col)
        add_textbox(slide, cx + 0.15, 6.23, 3.62, 0.68, desc, font_size=10.0, color=C_SLATE)


def add_flowchart_slide(prs, blank, slide_num, tag, title, subtitle, img_name, cards):
    s = prs.slides.add_slide(blank)
    add_chrome(s, tag, title, slide_num, subtitle)
    add_rect(s, 0.55, 1.44, 12.23, 4.28, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s, EXEC_GENAI / img_name, 0.72, 1.51, 11.89, 4.14)
    add_bottom_3_cards(s, cards)
    return s


def add_kpi_card(slide, x, y, w, h, value, label, sublabel, accent):
    add_rect(slide, x, y, w, h, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_rect(slide, x + 0.14, y + 0.12, 0.45, 0.06, fill_color=accent)
    add_textbox(slide, x + 0.14, y + 0.22, w - 0.28, 0.50, value, font_size=28, bold=True, color=accent)
    add_textbox(slide, x + 0.14, y + 0.73, w - 0.28, 0.28, label, font_size=11.8, bold=True, color=C_NAVY)
    add_textbox(slide, x + 0.14, y + 1.02, w - 0.28, 0.36, sublabel, font_size=9.8, color=C_MUTED)


def build_executive_deck():
    prepare_trimmed_flowcharts()
    perf_png = make_exec_performance_chart()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1 — COVER (smooth reflow, zero orphan line breaks)
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY_DARK)
    s1.shapes.add_picture(str(GENAI_DIR / "hero_cover.jpg"), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    add_rect(s1, 0.65, 1.38, 6.35, 4.74, fill_color=C_NAVY_DARK)
    add_rect(s1, 0.65, 1.38, 0.10, 4.74, fill_color=C_TEAL)

    add_textbox(s1, 0.98, 1.56, 5.7, 0.34, "EXECUTIVE OVERVIEW  •  BIOLOGICAL INTELLIGENCE", font_size=11.0, bold=True, color=C_MINT)
    add_textbox(s1, 0.95, 1.96, 5.8, 0.95, "PathwayMapper", font_size=46, bold=True, color=C_WHITE)
    add_textbox(s1, 0.98, 2.94, 5.75, 1.02,
                "Making Biological Pathways Speak One Auditable Language",
                font_size=20, color=RGBColor(0xE2, 0xE8, 0xF0))
    add_rect(s1, 0.98, 4.06, 2.2, 0.04, fill_color=C_TEAL)
    add_textbox(s1, 0.98, 4.26, 5.65, 1.02,
                "Automatically maps external pathway databases and unnamed lab gene lists onto Reactome's human biology map — fast, local, and completely transparent.",
                font_size=12.4, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_textbox(s1, 0.98, 5.52, 5.75, 0.34,
                "github.com/anerster/pathwaymapper   |   Open-Source Python Tool",
                font_size=11.0, bold=True, color=C_MINT)

    # SLIDE 2 — THE PROBLEM
    add_flowchart_slide(
        prs, blank, 2,
        "1  |  THE CHALLENGE",
        "Why Pathway Analysis Breaks Across Databases",
        "Biologists waste hours reconciling conflicting pathway trees, flat databases, and unnamed RNA-seq gene lists.",
        "exec_02_problem_flow.jpg",
        [
            ("No Shared Ontology", "Reactome, WikiPathways, and KEGG organize human biology under incompatible rules — or no tree at all.", C_BLUE),
            ("Hidden Redundancy", "Identical biological pathways often appear under different titles across databases without any warning.", C_CORAL),
            ("Why Not Generative AI?", "Prompted Large Language Models hallucinate hierarchy paths and drift between runs — failing audit standards.", C_TEAL),
        ],
    )

    # SLIDE 3 — ONE REFERENCE MAP
    add_flowchart_slide(
        prs, blank, 3,
        "2  |  THE TARGET MAP",
        "One Reference Map: Reactome's Balanced Hierarchy",
        "PathwayMapper anchors every input onto 123 well-balanced biological compartments built from Reactome's 29 root domains.",
        "exec_03_reactome_map.jpg",
        [
            ("Adaptive Detail Level", "Rich areas like receptor signaling stay deeply specific, while small branches (< 10 pathways) roll upward.", C_TEAL),
            ("Zero Tiny Singletons", "Every target compartment holds ≥ 10 human pathways so each prediction rests on strong biological support.", C_NAVY),
            ("Multi-Domain Fidelity", "Biology is not a rigid tree: pathways bridging two domains (e.g., Disease + Immunity) hold multiple homes.", C_PURPLE),
        ],
    )

    # SLIDE 4 — TWO INDEPENDENT LENSES
    add_flowchart_slide(
        prs, blank, 4,
        "3  |  HOW IT THINKS",
        "Two Independent Lenses: Gene Biology + Pathway Names",
        "Scoring gene composition and pathway titles separately keeps every decision inspectable and resilient to missing names.",
        "exec_04_dual_lens.jpg",
        [
            ("Lens 1: Gene Biology", "Standardizes gene symbols and enriches with STRING protein-interaction networks and Gene Ontology functions.", C_TEAL),
            ("Lens 2: Pathway Name", "Pairs biomedical language AI with exact keyword matching — and turns off cleanly for unnamed gene sets.", C_BLUE),
            ("Transparent Fusion", "Blends both lenses with calibrated confidence and tags whether Genes or Name led — zero black-box AI.", C_AMBER),
        ],
    )

    # SLIDE 5 — QUALITY GATE & DUPLICATE CHECK
    add_flowchart_slide(
        prs, blank, 5,
        "4  |  BUILT-IN SKEPTICISM",
        "Knowing When to Trust, Review, or Reject",
        "Instead of forcing noisy gene lists into fake matches, PathwayMapper checks for duplicates and gates biological validity.",
        "exec_05_quality_gate.jpg",
        [
            ("Exact Duplicate Check", "Measures direct gene overlap against Reactome before placement, flagging hidden cross-database repeats.", C_BLUE),
            ("Grounded in Biology", "Even a clean title cannot fool the gate if its underlying gene list is random or biologically scattered.", C_NAVY),
            ("Three Clear Curator Tiers", "Separates Confident Fits from Expert Review and Rejected sets — while still displaying tentative clues.", C_CORAL),
        ],
    )

    # SLIDE 6 — SUB-MODULE DECOMPOSITION
    add_flowchart_slide(
        prs, blank, 6,
        "5  |  BROAD-PATHWAY RESCUE",
        "Finding Hidden Order Inside Messy Pathways",
        "When an overly broad diagram is rejected as a whole, physical protein clustering uncovers coherent cascades inside it.",
        "exec_06_submodules.jpg",
        [
            ("Safe Top-Level Rejection", "Broad diagrams mixing unrelated systems (like Vitamin B12's 54 genes) stay safely rejected as a whole.", C_CORAL),
            ("Protein-Network Clustering", "Groups tightly interacting proteins via the STRING protein network to isolate clean biological islands.", C_NAVY),
            ("Zero False Alarms", "Tested on all 73 eligible (20+ gene) random sets from our 150-set stress suite: 0% spurious clusters.", C_TEAL),
        ],
    )

    # SLIDE 7 — PROVEN PERFORMANCE AT A GLANCE
    s7 = prs.slides.add_slide(blank)
    add_chrome(
        s7,
        "6  |  PROVEN RESULTS",
        "High Accuracy & Noise Defense Under Real-World Stress",
        7,
        "Benchmarked strictly on 316 unseen human Reactome pathways (zero training overlap) and 150 active-gene random lists.",
    )
    add_rect(s7, 0.55, 1.44, 12.23, 4.28, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    fit_image(s7, perf_png, 0.72, 1.50, 11.89, 4.16)
    add_bottom_3_cards(
        s7,
        [
            ("Two Lenses Beat One", "Combining gene biology with pathway names outperforms the best single lens in every test (+4.1% to +7.3%).", C_TEAL),
            ("94.6% Consensus Accuracy", "Across the 53% of pathways (168 of 316) where both lenses agree, exact compartment accuracy hits 94.6%.", C_BLUE),
            ("0.993 Separation (ROC-AUC)", "Rejects 95.3% of mismatched random sets (random genes + real titles) with 0.0% falsely marked Confident Fit.", C_AMBER),
        ],
    )

    # SLIDE 8 — REAL-WORLD PROOF (10 UNSEEN WIKIPATHWAYS)
    add_flowchart_slide(
        prs, blank, 8,
        "7  |  REAL-WORLD PROOF",
        "Live Walkthrough: 10 Unseen External Pathways",
        "Ten randomly chosen pathways from an independent database (WikiPathways) mapped end-to-end with zero manual tuning.",
        "exec_08_wiki_demo_flow.jpg",
        [
            ("Sharp Precision & Rescue", "COVID-19 maps straight to 4th-level SARS-CoV Infections; protein networks rescue Titin to Muscle Contraction.", C_BLUE),
            ("Honest Conflict Flags", "Kleefstra syndrome's genes strongly favor Chromatin (76.9% gene-lens confidence) while its name conflicts.", C_AMBER),
            ("10 Clean Sub-Modules Found", "Vitamin B12 (4 modules) and CRH Signaling (6 modules) decompose cleanly — isolating the 4-gene CRH core.", C_CORAL),
        ],
    )

    # SLIDE 9 — RESEARCHER WORKFLOW
    add_flowchart_slide(
        prs, blank, 9,
        "8  |  RESEARCHER WORKFLOW",
        "From Spreadsheet to Audit-Ready Report in Seconds",
        "Designed for wet-lab biologists and bioinformaticians who want fast, local, publication-ready answers they can verify.",
        "exec_09_user_workflow.jpg",
        [
            ("Zero Infrastructure Burden", "Runs locally on a standard laptop CPU (~3 seconds for a 10-pathway batch) — no GPUs or cloud fees.", C_NAVY),
            ("Built-In Glossary & Evidence", "Every PDF report includes a plain-English Metric Guide, Top-10 similar Reactome pathways, and key genes.", C_TEAL),
            ("Human Always in Charge", "Even rejected or conflicting pathways display tentative matches and sub-modules for final expert sign-off.", C_BLUE),
        ],
    )

    # SLIDE 10 — EXECUTIVE SUMMARY & TAKEAWAYS
    s10 = prs.slides.add_slide(blank)
    add_chrome(
        s10,
        "9  |  SUMMARY",
        "PathwayMapper: Transparent, Reproducible, Ready for Discovery",
        10,
        "Bridging fragmented pathway databases and novel RNA-seq clusters onto Reactome with calibrated scientific rigor.",
    )

    add_kpi_card(s10, 0.55, 1.50, 2.90, 1.44, "89.6%", "Broad Domain Accuracy", "99.4% within Top-5 across 29 domains", C_NAVY)
    add_kpi_card(s10, 3.66, 1.50, 2.90, 1.44, "82.3%", "Exact Compartment", "123 balanced Reactome compartments", C_TEAL)
    add_kpi_card(s10, 6.77, 1.50, 2.90, 1.44, "0.993", "Noise-Gate ROC-AUC", "0.0% mismatched random Confident Fit", C_AMBER)
    add_kpi_card(s10, 9.88, 1.50, 2.90, 1.44, "0%", "Random False Modules", "0 / 73 spurious clusters (20+ gene sets)", C_BLUE)

    pillars = [
        ("WHY IT MATTERS", C_NAVY,
         "Unifies conflicting pathway databases and unannotated RNA-seq clusters into one consistent biological hierarchy — saving hours of manual curation."),
        ("WHY SCIENTISTS TRUST IT", C_TEAL,
         "100% deterministic and auditable with zero generative AI hallucinations. Every placement exposes gene vs. name weights, duplicates, and biological evidence."),
        ("OPEN-SOURCE & READY", C_BLUE,
         "Packaged Python command-line tool built strictly on open-license data (Reactome, official human gene symbols, Gene Ontology, STRING) with PDF reports."),
    ]
    for i, (head, col, body) in enumerate(pillars):
        cx = 0.55 + i * 4.16
        add_rect(s10, cx, 3.22, 3.92, 2.26, fill_color=C_WHITE, line_color=C_BORDER, rounded=True)
        add_rect(s10, cx, 3.22, 3.92, 0.42, fill_color=col)
        add_textbox(s10, cx + 0.16, 3.28, 3.60, 0.30, head, font_size=12.0, bold=True, color=C_WHITE)
        add_textbox(s10, cx + 0.16, 3.80, 3.60, 1.52, body, font_size=11.4, color=C_SLATE)

    add_rect(s10, 0.55, 5.76, 12.23, 1.14, fill_color=C_NAVY, rounded=True)
    add_rect(s10, 0.55, 5.76, 0.10, 1.14, fill_color=C_TEAL)
    add_textbox(s10, 0.85, 5.90, 7.6, 0.34, "Explore Code, Live Reports & Technical Deep-Dive", font_size=14.5, bold=True, color=C_WHITE)
    add_textbox(s10, 0.85, 6.30, 7.6, 0.42, "Full Python package, notebooks, automated tests, and WikiPathways reports available open-source.", font_size=10.8, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_textbox(s10, 8.55, 6.06, 3.95, 0.50, "github.com/anerster/pathwaymapper", font_size=14.0, bold=True, color=C_MINT, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    prs.save(str(OUT_PPTX))
    print(f"Saved {len(prs.slides)}-slide EGM-audited Executive Overview deck to: {OUT_PPTX}")


if __name__ == "__main__":
    build_executive_deck()
