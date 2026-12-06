"""Gene normalization (3-tier HGNC), GO/family enrichment, and Reactome Adaptive M=10 helpers."""

from __future__ import annotations

import ast
import gzip
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd


GENERIC_NAME_RE = re.compile(
    r"(?i)^((custom|module|cluster|random|unknown|unannotated|geneset|gene_set|pathway|set|group|id)[_\-\s]*)+(\d+)?$"
)
PTM_PREFIX_RE = re.compile(r"^(?:(?:\d+x)?(?:p|Ub|Ac|Me|Myr|Palm|GlcNAc|NAc|Hyp|Hyl|SUMO|S|T|Y|K)\d*[-_])+|\(\d+-\d+\)")


def is_informative_name(name: object) -> bool:
    """Return True if pathway_name carries real biological text (not NaN, empty, or generic ID)."""
    if name is None or (isinstance(name, float) and np.isnan(name)):
        return False
    s = str(name).strip()
    if len(s) < 3 or s.lower() in {"nan", "none", "null", "na", "n/a"}:
        return False
    if GENERIC_NAME_RE.fullmatch(s):
        return False
    return True


def parse_gene_list(raw: object) -> list[str]:
    """Flexibly parse gene_list from Python list literal, comma/semicolon/pipe/whitespace string, or iterable."""
    if raw is None or (isinstance(raw, float) and np.isnan(raw)):
        return []
    if isinstance(raw, (list, tuple, set, np.ndarray)):
        return [str(x).strip() for x in raw if str(x).strip()]
    s = str(raw).strip()
    if not s or s.lower() in {"nan", "none", "[]"}:
        return []
    if s.startswith("[") and s.endswith("]"):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, (list, tuple, set)):
                return [str(x).strip() for x in parsed if str(x).strip()]
        except (ValueError, SyntaxError):
            pass
    # Split on comma, semicolon, tab, pipe, or whitespace
    tokens = re.split(r"[,;\t|\s]+", s.strip("[]()\"' "))
    return [t.strip("\"' ") for t in tokens if t.strip("\"' ")]


class BioReferenceTables:
    """Loads HGNC (Approved symbols, aliases, previous symbols, Entrez IDs, gene_group) and Human GO annotations."""

    def __init__(self, hgnc_path: Path, goa_path: Path):
        self.hgnc_path = Path(hgnc_path)
        self.goa_path = Path(goa_path)

        hgnc_df = pd.read_csv(
            self.hgnc_path,
            sep="\t",
            low_memory=False,
            usecols=["symbol", "alias_symbol", "prev_symbol", "gene_group", "entrez_id", "status"],
        )
        approved = hgnc_df[hgnc_df["status"] == "Approved"].copy()

        self.approved_upper: dict[str, str] = {}
        self.alias_upper: dict[str, str] = {}
        self.entrez_to_symbol: dict[str, str] = {}
        self.gene_to_groups: dict[str, list[str]] = {}

        for row in approved.itertuples(index=False):
            sym = str(row.symbol).strip()
            self.approved_upper[sym.upper()] = sym

            if pd.notna(row.entrez_id):
                try:
                    self.entrez_to_symbol[str(int(float(row.entrez_id)))] = sym
                except ValueError:
                    pass

            if pd.notna(row.gene_group):
                fams = [f"FAM:{g.strip()}" for g in str(row.gene_group).split("|") if g.strip()]
                if fams:
                    self.gene_to_groups[sym] = fams

            for col_val in (row.prev_symbol, row.alias_symbol):
                if pd.notna(col_val):
                    for tok in str(col_val).split("|"):
                        t = tok.strip().upper()
                        if t and t not in self.approved_upper and t not in self.alias_upper:
                            self.alias_upper[t] = sym

        # Load Human GO annotations (positive annotations only)
        go_all: dict[str, set[str]] = defaultdict(set)
        go_bp: dict[str, set[str]] = defaultdict(set)
        with gzip.open(self.goa_path, "rt", encoding="utf-8") as f:
            for line in f:
                if line.startswith("!"):
                    continue
                parts = line.rstrip("\n").split("\t")
                if len(parts) < 9:
                    continue
                sym, qual, go_id, aspect = parts[2].strip(), parts[3].strip(), parts[4].strip(), parts[8].strip()
                if "NOT" in qual.split("|"):
                    continue
                go_all[sym].add(f"GO_{aspect}:{go_id}")
                if aspect == "P":
                    go_bp[sym].add(go_id)

        self.gene_to_go: dict[str, list[str]] = {sym: sorted(s) for sym, s in go_all.items()}

        bp_df = Counter()
        for s in go_bp.values():
            for t in s:
                bp_df[t] += 1
        max_generic_df = int(0.15 * len(go_bp))
        self.specific_go_bp: dict[str, set[str]] = {
            sym: {t for t in s if 2 <= bp_df[t] <= max_generic_df}
            for sym, s in go_bp.items()
        }

    def normalize_genes(self, raw_tokens: Iterable[str]) -> tuple[list[str], list[str]]:
        """3-tier HGNC normalization: Approved symbol -> Entrez/Prev/Alias -> PTM-stripped symbol."""
        clean: set[str] = set()
        unmapped: list[str] = []
        for tok in raw_tokens:
            t = str(tok).strip()
            if not t:
                continue
            up = t.upper()
            if up in self.approved_upper:
                clean.add(self.approved_upper[up])
            elif t in self.entrez_to_symbol:
                clean.add(self.entrez_to_symbol[t])
            elif up in self.alias_upper:
                clean.add(self.alias_upper[up])
            else:
                stripped = PTM_PREFIX_RE.sub("", t).strip("-_ ").upper()
                if stripped in self.approved_upper:
                    clean.add(self.approved_upper[stripped])
                elif stripped in self.alias_upper:
                    clean.add(self.alias_upper[stripped])
                else:
                    unmapped.append(t)
        return sorted(clean), unmapped

    def expand_gene_groups(self, genes: list[str]) -> list[str]:
        out: list[str] = []
        for g in genes:
            out.extend(self.gene_to_groups.get(g, ()))
        return out

    def expand_go_terms(self, genes: list[str]) -> list[str]:
        out: list[str] = []
        for g in genes:
            out.extend(self.gene_to_go.get(g, ()))
        return out

    def compute_internal_go_coherence(self, genes: list[str]) -> tuple[float, float]:
        """Return (go_modal_share, go_pairwise_jaccard) over specific Human GO-BP terms."""
        n_g = len(genes)
        if n_g < 2:
            return 0.0, 0.0
        bp_sets = [self.specific_go_bp.get(g, set()) for g in genes]
        term_counts: Counter[str] = Counter()
        for s in bp_sets:
            for t in s:
                term_counts[t] += 1
        modal_share = (max(term_counts.values()) / n_g) if term_counts else 0.0

        capped = bp_sets[:50]
        m = len(capped)
        j_sum = 0.0
        pairs = 0
        for i in range(m):
            si = capped[i]
            for j in range(i + 1, m):
                sj = capped[j]
                pairs += 1
                if si and sj:
                    inter = len(si & sj)
                    if inter:
                        j_sum += inter / (len(si) + len(sj) - inter)
        mean_pw_j = j_sum / pairs if pairs > 0 else 0.0
        return float(modal_share), float(mean_pw_j)


def build_adaptive_labels(df: pd.DataFrame, min_size: int = 10, max_depth: int = 4) -> tuple[np.ndarray, np.ndarray]:
    """Assign each Reactome row to its deepest compartment (<= max_depth) containing >= min_size unique pathways."""
    counts = {
        d: df.groupby(f"agg_level_{d}")["pathway_id"].nunique().to_dict()
        for d in range(1, max_depth + 1)
    }
    depths = np.ones(len(df), dtype=int)
    labels = np.empty(len(df), dtype=object)
    for i, row in enumerate(df.itertuples(index=False)):
        chosen_d = 1
        for d in range(max_depth, 0, -1):
            if counts[d].get(getattr(row, f"agg_level_{d}"), 0) >= min_size:
                chosen_d = d
                break
        depths[i] = chosen_d
        labels[i] = getattr(row, f"agg_level_{chosen_d}")

    for _ in range(max_depth):
        lbl_cnt = pd.DataFrame({"pid": df["pathway_id"].values, "lbl": labels}).groupby("lbl")["pid"].nunique().to_dict()
        changed = False
        for i in range(len(labels)):
            if depths[i] > 1 and lbl_cnt[labels[i]] < min_size:
                depths[i] -= 1
                labels[i] = df[f"agg_level_{depths[i]}"].iloc[i]
                changed = True
        if not changed:
            break
    return labels, depths


def identity_analyzer(tokens: list[str]) -> list[str]:
    """Top-level picklable analyzer for pre-tokenized TfidfVectorizer."""
    return tokens
