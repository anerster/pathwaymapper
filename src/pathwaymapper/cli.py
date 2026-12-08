"""Command-line interface for PathwayMapper Version 2 (v2.2 Native Multi-Label Dual-Branch Reactome Mapper)."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .mapper import BUNDLE_VERSION, PathwayMapper
from .report import render_markdown_report, save_pdf_report, save_summary_csv


def _default_workspace() -> Path:
    pkg_root = Path(__file__).resolve().parents[2]
    if (pkg_root / "reactome_data.csv").exists():
        return pkg_root
    return Path.cwd()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pathwaymapper",
        description="Transparent Native Multi-Label Dual-Branch Reactome Pathway Mapper (gene_list + SapBERT/LoRA pathway_name).",
    )
    p.add_argument("input_csv", nargs="?", help="Path to 2-column CSV file (pathway_name, gene_list). pathway_name may be empty.")
    p.add_argument("-o", "--output", default=None, help="Output report path (.md or .pdf; default: reports/<input_stem>_report.md).")
    p.add_argument("--pdf", nargs="?", const="__AUTO__", default=None, help="Also export a formatted landscape PDF report (optional path; default: reports/<input_stem>_report.pdf).")
    p.add_argument("--summary-csv", default=None, help="Optional companion summary CSV output path.")
    p.add_argument("--top-k", type=int, default=10, help="Number of top similar pathways & M=10 compartments per branch (default: 10).")
    p.add_argument("--strict", action="store_true", help="Use strict 98%%-cal-TPR unfittable threshold instead of default 95%%-cal-TPR.")
    p.add_argument("--single-label", action="store_true", help="Disable native multi-label output and assign strictly 1 top compartment per fitted pathway.")
    p.add_argument("--max-labels", type=int, default=3, help="Maximum number of Adaptive M=10 compartments assigned per pathway in multi-label mode (default: 3).")
    p.add_argument("--label-threshold", type=float, default=None, help="Optional 2D Platt membership probability cutoff (default: calibrated 0.40 dual / 0.35 gene-only).")
    p.add_argument("--no-branch-rescue", action="store_true", help="Disable High-Confidence Distinct-Branch Split Rescue (use fused threshold only).")
    p.add_argument("--no-decompose", action="store_true", help="Disable automatic STRING PPI sub-module decomposition on UNFITTABLE broad gene lists.")
    p.add_argument("--workspace", default=None, help="Path to pathwaymapper data/models directory.")
    p.add_argument("--bundle", default=None, help="Path to cached mapper bundle (default: <workspace>/models/pathwaymapper_bundle.joblib).")
    p.add_argument("--refit", action="store_true", help="Force refitting and overwriting the cached mapper bundle.")
    p.add_argument("--build-bundle", action="store_true", help="Fit and save the cached mapper bundle without scoring an input CSV.")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    ws = Path(args.workspace).resolve() if args.workspace else _default_workspace()
    bundle_path = Path(args.bundle).resolve() if args.bundle else (ws / "models" / "pathwaymapper_bundle.joblib")

    t0 = time.perf_counter()
    mapper: PathwayMapper | None = None
    if not (args.build_bundle or args.refit) and bundle_path.exists():
        try:
            mapper = PathwayMapper.load(ws, bundle_path)
            print(f"[pathwaymapper] Loaded cached v{BUNDLE_VERSION} bundle from {bundle_path} in {time.perf_counter() - t0:.1f}s")
        except ValueError as exc:
            print(f"[pathwaymapper] {exc} Auto-rebuilding v{BUNDLE_VERSION} bundle...")

    if mapper is None:
        print(f"[pathwaymapper] Fitting full Reactome Version 2 (v{BUNDLE_VERSION}) native multi-label bundle -> {bundle_path} ...")
        mapper = PathwayMapper.fit_from_workspace(ws, bundle_out_path=bundle_path)
        print(f"[pathwaymapper] Bundle v{BUNDLE_VERSION} built & cached in {time.perf_counter() - t0:.1f}s")
        if args.build_bundle and not args.input_csv:
            return 0

    if not args.input_csv:
        parser.error("Provide an input CSV path (or pass --build-bundle to only build the cached model).")

    in_path = Path(args.input_csv).resolve()
    out_path = Path(args.output).resolve() if args.output else (ws / "reports" / f"{in_path.stem}_report.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    t1 = time.perf_counter()
    result = mapper.map_csv(
        in_path,
        top_k=args.top_k,
        strict=args.strict,
        multi_label=not args.single_label,
        max_labels=args.max_labels,
        label_threshold=args.label_threshold,
        branch_split_rescue=not args.no_branch_rescue,
        decompose_unfittable=not args.no_decompose,
    )

    pdf_path: Path | None = None
    md_path: Path | None = None

    if out_path.suffix.lower() == ".pdf":
        pdf_path = out_path
    else:
        md_path = out_path
        md_path.write_text(render_markdown_report(result), encoding="utf-8")

    if args.pdf is not None:
        pdf_path = (ws / "reports" / f"{in_path.stem}_report.pdf") if args.pdf == "__AUTO__" else Path(args.pdf).resolve()

    if pdf_path is not None:
        save_pdf_report(result, pdf_path)

    if args.summary_csv:
        save_summary_csv(result, Path(args.summary_csv).resolve())

    s = result["summary"]
    mode_lbl = "SINGLE-LABEL" if args.single_label else f"MULTI-LABEL (max={result['max_labels']})"
    print(f"[pathwaymapper] Mapped {s['total_pathways']} pathway(s) [{mode_lbl}] in {time.perf_counter() - t1:.1f}s:")
    print(f"  FIT_CONFIDENT : {s['fitted_confident']}")
    print(f"  FIT_UNKNOWN   : {s['fitted_unknown_review']}")
    print(f"  MULTI-LABEL   : {s['multi_label_assigned']} (>=2 compartments)")
    print(f"  UNFITTABLE    : {s['discarded_unfittable']}")
    if s.get("decomposed_unfittable_count", 0) > 0:
        print(
            f"  DECOMPOSED    : {s['decomposed_unfittable_count']} UNFITTABLE pathway(s) -> "
            f"{s['total_submodules_discovered']} coherent sub-module(s)"
        )
    if md_path is not None:
        print(f"  Markdown     -> {md_path}")
    if pdf_path is not None:
        print(f"  PDF          -> {pdf_path}")
    if args.summary_csv:
        print(f"  Summary CSV  -> {Path(args.summary_csv).resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
