# PathwayMapper — Phase 4 Sample Decision-Support Curation Report

Generated automatically by `dual_branch_fusion.ipynb` (strictly non-black-box-LLM: Branch 1 HGNC+GO `LinearSVC` + Branch 2 `SapBERT` PK-LoRA `LinearSVC`, late-fused with Confidence-Gated Dynamic Fusion + Jaccard Redundancy Filter + 95%-Sensitivity OOD Gate).

## 1. External WikiPathways (CC0 1.0) — High-Confidence Exact-Consensus Examples

| WP ID | WikiPathways Name | Genes | Mapped Reactome Compartment (Adaptive M=10) | Cal. Prob | Weights (G/N) | Redundancy | Top Branch 1 Gene/GO Evidence |
|---|---|---:|---|---:|---|---|---|
| `WP411` | mRNA processing | 126 | Metabolism of RNA | 1.00 | 0.24 / 0.76 | UNIQUE (J=0.41) | `NCBP1, NCBP2, NXF1, GO_P:GO:0006396, HNRNPD` |
| `WP80` | Nucleotide GPCRs | 11 | Signal Transduction > Signaling by GPCR > GPCR ligand binding > Class A/1 (Rhodopsin-like receptors) | 0.99 | 0.23 / 0.77 | UNIQUE (J=0.36) | `GO_F:GO:0004930, ADORA1, ADORA3, ADORA2B, GO_P:GO:0007186` |
| `WP545` | Complement activation | 23 | Immune System > Innate Immune System | 0.99 | 0.23 / 0.77 | UNIQUE (J=0.37) | `FAM:Complement system activation components, CFB, C5, GO_P:GO:0006956, CFP` |
| `WP5393` | Androgen biosynthesis | 21 | Metabolism > Metabolism of lipids > Metabolism of steroids | 0.98 | 0.23 / 0.77 | UNIQUE (J=0.24) | `HSD3B2, HSD3B1, FAM:Short chain dehydrogenase/reductase superfamily, AKR1C2, AKR1D1` |
| `WP5029` | Amino acid transport defects IEMs | 9 | Disease > Disorders of transmembrane transporters > SLC transporter disorders | 0.98 | 0.23 / 0.77 | UNIQUE (J=0.22) | `FAM:Solute carrier family 6, SLC1A1, SLC36A2, SLC3A1, SLC7A7` |

## 2. External WikiPathways (CC0 1.0) — Redundancy / Near-Duplicate Alerts

| WP ID | WikiPathways Name | Closest Reactome Pathway | Jaccard | Overlap Coef | Shared Genes | Status | Agreement |
|---|---|---|---:|---:|---:|---|---|
| `WP4506` | Tyrosine metabolism and related disorders | Tyrosine catabolism (`R-HSA-8963684`) | 1.00 | 1.00 | 5 | **REDUNDANT_HIGH** | BRANCH_CONFLICT |
| `WP3391` | Senescence associated secretory phenotype SASP | Senescence-Associated Secretory Phenotype (SASP) (`R-HSA-2559582`) | 0.99 | 1.00 | 111 | **REDUNDANT_HIGH** | EXACT_AGREE |
| `WP5567` | Telomere end packaging and neurodevelopmental disorders | Packaging Of Telomere Ends (`R-HSA-171306`) | 0.85 | 0.96 | 45 | **REDUNDANT_HIGH** | BRANCH_CONFLICT |
| `WP477` | Cytoplasmic ribosomal proteins | Peptide chain elongation (`R-HSA-156902`) | 0.83 | 0.92 | 81 | **REDUNDANT_HIGH** | EXACT_AGREE |
| `WP5031` | Biotin metabolism including IMDs | Biotin transport and metabolism (`R-HSA-196780`) | 0.82 | 1.00 | 9 | **REDUNDANT_HIGH** | BRANCH_CONFLICT |

## 3. Out-of-Hierarchy (Random / Unfit) Rejection Examples (95%-Sensitivity OOD Gate)

| Synthetic ID | Input Name | Genes | Max Jaccard | Branch 1 Raw Max | OOD Prob | Decision Tier |
|---|---|---:|---:|---:|---:|---|
| `RND_type_a_generic_000` | Random_Module_000 | 8 | 0.077 | -0.35 | 0.974 | **UNMAPPED_OUT_OF_HIERARCHY** |
| `RND_type_a_generic_001` | Random_Module_001 | 3 | 0.008 | -0.84 | 0.995 | **UNMAPPED_OUT_OF_HIERARCHY** |
| `RND_type_a_generic_002` | Random_Module_002 | 11 | 0.083 | -0.00 | 0.950 | **UNMAPPED_OUT_OF_HIERARCHY** |
| `RND_type_b_mismatch_000` | Defective BTD causes biotidinase deficiency *(mismatched)* | 5 | 0.014 | -0.66 | 0.995 | **UNMAPPED_OUT_OF_HIERARCHY** |
| `RND_type_b_mismatch_001` | Transport of the SLBP independent Mature mRNA *(mismatched)* | 19 | 0.032 | -0.68 | 0.994 | **UNMAPPED_OUT_OF_HIERARCHY** |
| `RND_type_b_mismatch_002` | GRB2 events in ERBB2 signaling *(mismatched)* | 5 | 0.030 | -0.44 | 0.981 | **UNMAPPED_OUT_OF_HIERARCHY** |
