---
tags:
  - AI_course
  - pathwaymapper
---

# Intro:
## Scientific background:
- Biological pathways are a sequence of molecules (mostly proteins) **physically** interacting with each other to transmit/propagate/filter a signal which induce a cellular function.
- Pathways in *wet labs* are investigated  with complicated *in-vitro* techniques that validates the molecule interactions and function.
- In bioinformatics (specifically in the RNAseq domain) a pathway is a list of genes, usually annotated with a name indicating biological relevance:  $$[Pathway\;Name]:[Gene_1, Gene_2, ..., Gene_n]$$
- Pathways in bioinformatics are either sourced from known pathways studied in the a *wet labs*, or are derived from molecular data (RNAseq) using computational methods, according to some biological assumptions (GO terms).
- Pathway analysis is still heavily debated as method to study and interpret molecular data. It is, however, still very common in literature and publication.
- To aid with pathway research, several pathway databases were created: KEGG, Reactome, Wikipathways, Gene Ontology and more.
- Each data base has it's own philosophy on what constitute a pathways worth curating and how to organize them.
- For most databases an ontology or hierarchy model was contrived to organize the pathways. Usually based on some biological reasoning.
- For example - in Reactome pathways are organized and curated in a very neat and complex hierarchical structure, according to different domains of cell or tissue functions: ![[Reactome hierarchy.png]]
- This structure allows analysis of pathways in varying levels of granularity, going from the most granular - the pathway level, to the most general level, with many levels in between.
- **This allows the researcher to see general trends, with biological sense, otherwise occluded by the multitudes of pathways in the database.**
## Problems:
1. Analysis of pathways often include more than one pathway database.
2. Different databases guided by different philosophies have different hierarchies that do not map perfectly onto each other.
3. Some databases don't have hierarchies at all.
4. New pathways are constantly introduced from literature, or from proprietary data of clients. These often lack any ontology and a meaningful name.
5. Pathways in different databases can be identical in composition but not in name, which may cause redundancies when analyzing multiple databases.
6. Pathways may be very similar in composition and in name, yet biologically distinct.
## Requirements and features:
- Map pathways onto a hierarchy of an existing database.
- Mapping should consider:
	- Pathway composition (gene list)
	- Pathway name semantical meaning (if it is annotated)
- Pathways suspected as redundant should be flagged. 
- System should be able to detect pathways which do not fit in the hierarchy (parameters to be determined by the data), with preference to false positive.
- Results should be **repeatable, reproducible and transparent**:
	- No black box LLMs.
	- Gene list and pathway banes should be scored separately to ensure transparency.
	- A combined score is to be produced by combining the scores above.
- System should produce a report. 
- Ultimate decision is left for the user.
- Specificity and accuracy TBD.
- Architecture: RAG classifier
# Plan:
### Prepare data:
1. Download Reactome database:
	1. Pathway names.
	2. Gene sets.
	3. Hierarchy.
2. Filter for human pathways.
3. Solve hierarchy.
4. Create labels from hierarchy
5. Divide dataset to training set (80%) and test set (20%).
6. Create a "random pathway sets" (~5% of total)
### Asses ML methods for embedding and retrieval:
1. Classifying Methods:
	1. Jaccard (to be in final version as a filter for redundant pathways).
	2. LDA
	3. TF-IDF
	4. MLP
	5. LLM based embedder (BERT)
2. Asses which ML methods gives best classifying results.
3. Run tests on gene lists and pathway name separately.
4. Find method and tune thresholds required to spot random and redundant pathways.
5. Find a way to combine scores to a final combined score (simple computation? MLP?)
6. Scheme:
    ![[AI engineer course/pathwaymapper/pathway mapper scheme 28.10.26.excalidraw]]


# Implementation:
## Recatome data downloaded:
1. [ReactomePathways.csv](file:///mnt/g/My%20Drive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/ReactomePathways.csv):
	- Maps names to reactome ID with all species
	- Downloaded from: https://download.reactome.org/97/ReactomePathways.txt
2. [ReactomePathwaysRelation.csv](file:///mnt/g/My Drive/Obsidianer2/AI engineer course/pathwaymapper/raw pathway data/ReactomePathwaysRelation.csv):
	- Parent child relationship
	- Only human.
	- Shaped in 2 columns (|Parent|Chiled|)
	- Downloaded from: https://download.reactome.org/97/ReactomePathwaysRelation.txt
3. [ReactomePathways.gmt](file:///mnt/g/My Drive/Obsidianer2/AI engineer course/pathwaymapper/raw pathway data/ReactomePathways.gmt)
	- List of genes in each pathway (all species?)
	- Downloaded from: https://download.reactome.org/97/NCBI2Reactome_PE_Pathway.txt
## Reactome data exploration:
- Exploration was done in [[AI engineer course/pathwaymapper/import_pathways_from_db.ipynb]]
- ### Numbers:
	-  [ReactomePathways.csv](file:///mnt/g/My%20Drive/Obsidianer2/AI%20engineer%20course/pathwaymapper/raw%20pathway%20data/ReactomePathways.csv) contains **2,883** distinct pathway IDs, and **2,872** pathway names, after filtering for homo spaiens.
	- [ReactomePathwaysRelation.csv](file:///mnt/g/My Drive/Obsidianer2/AI engineer course/pathwaymapper/raw pathway data/ReactomePathwaysRelation.csv) contains distinct IDs for:
		- Parents: **848** 
		- Children: **2,854**
		- Parents with no parents (Terminal parents): **29**
		- Unique children with no children (terminal children): **2,035**
> [!info]+ Decision regarding terminal children
> > - Note that the total number of unique IDs (2,883) equals to the sum of all children (2,854) and terminal parents (29).
> > - The terminal children (2,035) does not contain all pathways listed. Some of which correspond with intermediate levels.
> > - For this project I will only **focus on terminal children as pathways to be considered**.
	
- ### Terminal children duplicates
	- There is a certain duplicity in the terminal children:
		- **2,016**: with no duplicity:
		- **18**: 2 copies.
		- **1**: 4 copies
	- ![[terminal_child_duplicity.png]]
	- This means there some pathways that have different hierarchies (fit in a few compartments).
	- For example: **R-HSA-1295596** has 4 copies. This fits the **Spry regulation of FGF signaling** pathway which shows up in 4 different hierarchy compartments:
	- ![[reactome hierarchies of Spry regulation of FGF signaling.png]]

- ### Hierarchies depth:
	- Most pathways have hierarchies with **5 or less levels** (median = 4, max = 11):
	- ![[hierarchy_len_hist.png]]

- ### Number of pathways in compartments in levels:
	- Number of pathways in each compartment drops significantly deeper in the hierarchy.
	- ![[number_of_pw_distribution_along_depth.png]]
	- I level 4, the distribution of number of pathways in the compartment in the level, is pretty smooth, with a **med = 3, max = 35, min = 1**.
	- ![[level_4_count_of_counts.png]]
	- I level 5, the distribution of number of pathways in the compartment in the level, is pretty smooth, with a **med = 2, max = 22, min = 1**.![[level_5_count_of_counts.png]]

- ### Duplicates residing in the same compartments in the same level:
	- The number of identical terminal children per compartment in each level drops to 42 in level 4.
	- The number rises a bit until level 6 (64), and then it goes down and disappears in level 10.
	- ![[dups_number_in_compartment_in_level.png]]
	- The reason for the unexpected rise is compartments in the intermediate levels with the same name, that are nested in compartments with different names.
	- For example pathway **R-HSA-9758274** (**Regulation of NF-kappa B signaling**) has 8 occurrences in level 6, all under the **TAK1-dependent IKK and NF-kappa-B activation (Homo sapiens)** compartment in level 5, which is itself nested in different compartments in higher levels: ![[hierarchy duplicates.png|575]]
	- To over come this problem, I will implement an aggregative compartment name, where for every level a compartment name is made of the concatenation of the compartments in which it is nested.
	- When using the aggregated compartment labels, the number of pathways per compartment drops sharply at level 2, and stays rather constant all the way to level 11 (med = 3, min =1, max =69). This is the result of higher level compartments dragged on to lower levels, where in the previous analysis they would be labeled as NANs and would be excluded for having no values at those levels.
	- ![[number_of_pw_distribution_along_depth_agg.png]]
	- When using an aggregated compartment labels, the number of duplicated drops to 0 at level 6. At level 5, there are only 2 duplicates, belonging to the **R-HSA-69091** (**Polymerase switching (Homo sapiens)**) pathway.
	- ![[hierarchy_len_hist_agg.png]]

> [!note]+ Decisions!
> 1. Labels will be the **aggregation of levels**.
> 2. The best depth seems to be level 6 (no duplicates).
> 3. **BUT** all levels will be tested on the classifiers. 
> 4. Training and test data will be taken randomly from each compartment in level 2 because it has a relatively high median count (5) of pathways per compartment): 
> 	1. if compartment has >=5 pathways -->  13% for test
> 	2. if compartment has <5 pathways --> 1 for test
> 	3. What ever is left ~85% --> for train
> 	4. Add 5% worth of random pathways --> 1/5 for test, 4/5 for train
> 	5. labels of random --> "random"

