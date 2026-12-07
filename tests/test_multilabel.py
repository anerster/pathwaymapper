"""Automated verification tests for PathwayMapper v2 Native Multi-Label engine & CLI."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

import pandas as pd

from pathwaymapper.mapper import BUNDLE_VERSION, PathwayMapper
from pathwaymapper.report import render_markdown_report, save_pdf_report, save_summary_csv

WS = Path(__file__).resolve().parents[1]
BUNDLE_PATH = WS / "models" / "pathwaymapper_bundle.joblib"


def test_cli_help_and_flags():
    res = subprocess.run(
        [sys.executable, "-m", "pathwaymapper.cli", "--help"],
        capture_output=True,
        text=True,
        check=True,
    )
    for flag in ("--single-label", "--max-labels", "--label-threshold", "--no-branch-rescue", "--pdf", "--strict"):
        assert flag in res.stdout, f"Missing CLI flag {flag}"


def test_bundle_v2_invariants():
    mapper = PathwayMapper.load(WS, BUNDLE_PATH)
    b = mapper.bundle
    assert b["version"] == BUNDLE_VERSION
    assert len(b["ref_pids"]) == 2018
    assert len(b["classes"]) == 123
    assert len(b["b1_leaf"].estimators_) == 123
    assert len(b["b2_leaf"].estimators_) == 123
    # Verify multi-branch reference pathways are tracked with >1 compartment
    multi_refs = [c_list for c_list in b["ref_all_cls_indices"] if len(c_list) > 1]
    assert len(multi_refs) == 41, f"Expected 41 multi-label Reactome pathways at M=10, got {len(multi_refs)}"


def test_multilabel_singlelabel_empty_and_random(tmp_path: Path):
    mapper = PathwayMapper.load(WS, BUNDLE_PATH)
    reactome = pd.read_csv(WS / "reactome_data.csv")
    # Pick genuine multi-branch Reactome pathway (COPII-mediated vesicle transport) + unnamed + random
    copii_row = reactome[reactome["pathway_id"] == "R-HSA-204005"].iloc[0]
    copii_genes = ast.literal_eval(copii_row["gene_list"])

    rnd = pd.read_csv(WS / "random_pathways_benchmark.csv")
    rnd_genes = ast.literal_eval(rnd[rnd["split"] == "test"].iloc[0]["gene_list"])

    test_csv = tmp_path / "edge_cases.csv"
    pd.DataFrame([
        {"pathway_name": "COPII-mediated vesicle transport", "gene_list": ", ".join(copii_genes)},
        {"pathway_name": "", "gene_list": "TP53, BRCA1, BRCA2, ATM, CHEK2, RAD51, BARD1, PALB2"},
        {"pathway_name": "Module_001", "gene_list": ", ".join(rnd_genes)},
    ]).to_csv(test_csv, index=False)

    # 1. Native multi-label mode (default)
    res_ml = mapper.map_csv(test_csv, top_k=5, multi_label=True, max_labels=3)
    p_copii, p_empty, p_rnd = res_ml["pathways"]
    assert p_copii["fitness_tier"] != "UNFITTABLE"
    assert p_copii["assigned_count"] >= 2, f"Expected >=2 compartments for COPII, got {p_copii['assigned_compartments']}"
    assert p_empty["has_informative_name"] is False
    assert p_empty["w_gene"] == 1.0 and p_empty["agreement"] == "GENE_ONLY_NO_NAME"
    assert p_empty["fitness_tier"] != "UNFITTABLE"
    assert p_rnd["fitness_tier"] == "UNFITTABLE"
    assert p_rnd["assigned_count"] == 0

    # 2. Single-label override
    res_sl = mapper.map_csv(test_csv, top_k=5, multi_label=False)
    for p in res_sl["pathways"]:
        assert p["assigned_count"] <= 1
        assert p["is_multi_label"] is False

    # 3. Report renderers (MD, PDF, CSV)
    md = render_markdown_report(res_ml)
    assert "NATIVE MULTI-LABEL" in md
    assert "Multi-Label Fitted" in md
    pdf_out = tmp_path / "out.pdf"
    csv_out = tmp_path / "out.csv"
    save_pdf_report(res_ml, pdf_out)
    save_summary_csv(res_ml, csv_out)
    assert pdf_out.exists() and pdf_out.stat().st_size > 10_000
    csv_df = pd.read_csv(csv_out)
    assert "assigned_compartments_all" in csv_df.columns
    assert "assigned_provenance" in csv_df.columns


def test_wikipathways_10_multilabel_outputs():
    mapper = PathwayMapper.load(WS, BUNDLE_PATH)
    res = mapper.map_csv(WS / "reports" / "wikipathways_10_sample.csv", top_k=10, multi_label=True)
    assert res["summary"]["total_pathways"] == 10
    assert res["summary"]["multi_label_assigned"] >= 2
    by_name = {p["input_name"]: p for p in res["pathways"]}
    # Verify COVID-19 and p27 regulation both capture multi-domain biology
    covid = by_name["Lung pathology of COVID 19"]
    assert covid["is_multi_label"] is True
    covid_domains = {a["level1_domain"] for a in covid["assigned_compartments"]}
    assert "Disease" in covid_domains and "Immune System" in covid_domains
    # Verify Vitamin B12 remains conservatively gated UNFITTABLE
    assert by_name["Vitamin B12 metabolism"]["fitness_tier"] == "UNFITTABLE"
    # Verify Kleefstra remains clean single-label Chromatin organization
    kleef = by_name["Kleefstra syndrome"]
    assert kleef["assigned_count"] == 1
    assert kleef["assigned_compartments"][0]["compartment_path"] == "Chromatin organization"
