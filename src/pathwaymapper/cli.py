"""Command-line interface for PathwayMapper."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .mapper import PathwayMapper
from .report import render_markdown_report, save_pdf_report, save_summary_csv


def _default_workspace() -> Path:
    # Works whether run from repo root or anywhere else via installed editable package
    pkg_root = Path(__file__).resolve().parents[2]
    if (pkg_root / "reactome_data.csv").exists():
        return pkg_root
    return Path.cwd()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pathwaymapper",
        description="Transparent Dual-Branch Reactome Pathway Mapper (gene_list + SapBERT/LoRA pathway_name).",
    )
    p.add_argument("input_csv", nargs="?", help="Path to 2-column CSV file (pathway_name, gene_list). pathway_name may be empty.")
    p.add_argument("-o", "--output", default=None, help="Output report path (.md or .pdf; default: reports/<input_stem>_report.md).")
    p.add_argument("--pdf", nargs="?", const="__AUTO__", default=None, help="Also export a formatted landscape PDF report (optional path; default: reports/<input_stem>_report.pdf).")
    p.add_argument("--summary-csv", default=None, help="Optional companion summary CSV output path.")
    p.add_argument("--top-k", type=int, default=10, help="Number of top similar pathways & M=10 compartments per branch (default: 10).")
    p.add_argument("--strict", action="store_true", help="Use strict 98%%-cal-TPR unfittable threshold instead of default 95%%-cal-TPR.")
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
    if args.build_bundle or args.refit or not bundle_path.exists():
        print(f"[pathwaymapper] Fitting full Reactome mapper bundle -> {bundle_path} ...")
        mapper = PathwayMapper.fit_from_workspace(ws, bundle_out_path=bundle_path)
        print(f"[pathwaymapper] Bundle built & cached in {time.perf_counter() - t0:.1f}s")
        if args.build_bundle and not args.input_csv:
            return 0
    else:
        mapper = PathwayMapper.load(ws, bundle_path)
        print(f"[pathwaymapper] Loaded cached bundle from {bundle_path} in {time.perf_counter() - t0:.1f}s")

    if not args.input_csv:
        parser.error("Provide an input CSV path (or pass --build-bundle to only build the cached model).")

    in_path = Path(args.input_csv).resolve()
    out_path = Path(args.output).resolve() if args.output else (ws / "reports" / f"{in_path.stem}_report.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    t1 = time.perf_counter()
    result = mapper.map_csv(in_path, top_k=args.top_k, strict=args.strict)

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
    print(f"[pathwaymapper] Mapped {s['total_pathways']} pathway(s) in {time.perf_counter() - t1:.1f}s:")
    print(f"  FIT_CONFIDENT : {s['fitted_confident']}")
    print(f"  FIT_UNKNOWN   : {s['fitted_unknown_review']}")
    print(f"  UNFITTABLE    : {s['discarded_unfittable']}")
    if md_path is not None:
        print(f"  Markdown     -> {md_path}")
    if pdf_path is not None:
        print(f"  PDF          -> {pdf_path}")
    if args.summary_csv:
        print(f"  Summary CSV  -> {Path(args.summary_csv).resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
