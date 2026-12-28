# Artificial Intelligence support for Spatial Planning

**A GeoAI Spatial Decision-Support Framework for Urban Governance**

<p align="center">
  <a href="https://github.com/desmond-lartey/Knowledge-Management-Informatics/blob/Fires/LICENSE" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/github/license/desmond-lartey/Knowledge-Management-Informatics" alt="License"></a>
  <a href="https://github.com/desmond-lartey/Knowledge-Management-Informatics/stargazers" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/github/stars/desmond-lartey/Knowledge-Management-Informatics?style=social" alt="Stars"></a>
  <a href="https://github.com/desmond-lartey/Knowledge-Management-Informatics/network/members" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/github/forks/desmond-lartey/Knowledge-Management-Informatics?style=social" alt="Forks"></a>
  <a href="https://www.youtube.com/@desmondlartey31" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/YouTube-Tutorials-red" alt="YouTube"></a>
  <img src="https://visitor-badge.laobi.icu/badge?page_id=desmond-lartey.Knowledge-Management-Informatics" alt="Visitors">
</p>

Other companion published articles within this research is stored here: [Mapping-AI- literature-discourse](https://github.com/desmond-lartey/Mapping-literature-discourse)

This repository contains the complete, reproducible pipeline for the study *"Artificial Intelligence Support for Spatial Planning: A GeoAI Decision-Support Framework for Urban Governance"* by Desmond Lartey and Kris M.Y. Law. It translates high-resolution aerial imagery into interpretable spatial diagnostics and planning recommendations that align with professional governance judgment.

The framework moves GeoAI beyond pixel-level classification toward governance-relevant decision support by integrating five stages into a single pipeline: semantic segmentation of the built environment, grid-based spatial aggregation, perceptual and functional indicator computation, composite index construction, and rule-based recommendation generation. Every stage is auditable, every indicator is disclosed, and every recommendation can be traced from input to output.

---

## What this framework does

Given aerial imagery and building footprint data for an urban area, the pipeline produces:

- A **U-Net segmentation model** that classifies built structures from NAIP aerial imagery, evaluated with standard metrics (IoU = 0.477, F1 = 0.646, Precision = 0.570, Recall = 0.746, Accuracy = 0.805 on held-out validation).
- A **100-metre spatial grid** in which each cell carries building coverage, vegetation coverage, and road density derived from the imagery and OpenStreetMap.
- Five **morphological indicators** (greenness, openness, enclosure, walkability, imageability) computed as overhead proxies, with imageability measured as morphological distinctiveness from the eight neighbouring cells.
- A **Perceptual Quality Index (PQI)** of four non-redundant indicators and three **deficit indicators** (spatial quality, vegetation, network accessibility) combined into a **composite priority score**.
- **Ordered rule-based screening suggestions** across four intervention types; the first rule that applies gives one suggestion per cell.
- A **validation suite** producing expert face-validity statistics, inter-rater reliability, and indicator-weighting sensitivity analysis.

---

## Repository structure

```
Knowledge-Management-Informatics/
├── README.md                        ← this file
├── LICENSE
├── requirements.txt                 ← Python dependencies
├── CITATION.cff                     ← citation metadata
│
├── mkdocs.yml                       ← MkDocs Material site config
├── docs/                            ← documentation source (MkDocs Material)
│   ├── index.md                     ← documentation home
│   ├── methodology.md               ← full method with equations
│   ├── indicators.md                ← every indicator formula, disclosed
│   ├── recommendation-logic.md      ← the rule-based decision table
│   ├── validation.md                ← expert validation & reliability
│   ├── sensitivity.md               ← PQI weighting robustness
│   ├── reproducibility.md           ← step-by-step reproduction guide
│   └── javascripts/mathjax.js       ← equation rendering config
│
├── notebooks/
│   └── GeoAI_Urban_Planner_Pipeline.ipynb   ← full end-to-end pipeline
│
├── src/                            ← modular Python source
│   ├── segmentation.py              ← training, inference, evaluation
│   ├── spatial_aggregation.py       ← grid, coverage, road density
│   ├── indicators.py                ← perceptual indicators + indices
│   ├── recommendations.py           ← rule-based recommendation engine
│   ├── validation.py                ← expert pack generation + scoring
│   └── sensitivity.py               ← PQI weighting sensitivity analysis
│
├── data/
│   └── sample/                      ← small worked example (AL subset)
│
├── figures/                        ← figure scripts
│   └── sensitivity_figures.py
│
├── revision/                       ← code and data behind the revised paper
│   ├── KBS_revision_analysis.ipynb  ← revised PQI, priority score, stability tests, expert statistics, figures
│   ├── round2_checks.ipynb          ← segmentation-error propagation, threshold positions, expert cells
│   ├── round2_checks.py             ← the same checks as a script
│   └── data/
│       ├── AL_revised_scores.csv    ← indicator scores and suggestions for all 3,116 cells
│       └── expert_matrix_anonymised.csv ← 20 cells x 8 anonymised raters (Likert 1-5)
│
└── validation/                     ← expert rating instructions
    └── INSTRUCTIONS.txt
```

---

## Quick start

```bash
# Clone
git clone https://github.com/desmond-lartey/Knowledge-Management-Informatics.git
cd Knowledge-Management-Informatics

# Install
pip install -r requirements.txt

# Run the pipeline (Colab recommended for GPU segmentation)
jupyter notebook notebooks/GeoAI_Urban_Planner_Pipeline.ipynb
```

The full documentation, including every equation, the recommendation logic table, and the reproduction guide, is available at:

**https://desmond-lartey.github.io/Knowledge-Management-Informatics/**

---

## Reproducing the study

The complete demonstration uses NAIP aerial imagery and Google-Microsoft Open Buildings footprint data for one urban area in Alabama (3,116 grid cells), with the segmentation model trained across a multi-state dataset of 2,175 image-label tile pairs. Data acquisition, model training, spatial aggregation, and validation are documented step by step in [`docs/reproducibility.md`](docs/reproducibility.md).

Heavy stages (tile generation, model training, inference) can be skipped if their outputs already exist, so the diagnostic and validation stages can be reproduced independently from the provided intermediate outputs.

### Reproducing the results reported in the revised paper

The principal results can be reproduced from the processed data in `revision/data/` without imagery or a GPU:

```bash
pip install -r requirements.txt
python src/sensitivity.py revision/data/AL_revised_scores.csv   # Table 3: weighting and threshold stability
python revision/round2_checks.py                                 # or revision/round2_checks.ipynb (reads the Paper 4 folder via PAPER4_DIR)
```

`src/indicators.py` and `src/recommendations.py` implement the revised specification (Sections 2.3.4 to 2.4 of the paper) and reproduce the suggestions in `AL_revised_scores.csv` for all 3,116 cells. `revision/KBS_revision_analysis.ipynb` reproduces the expert statistics (acceptance, cell-bootstrap confidence interval, Krippendorff's alpha, pairwise Spearman rho) and the revised figures; set the `PAPER4_DIR` environment variable to the folder holding the grid file and the rating folders.

---

## Citation

If you use this framework, please cite:

```bibtex
@article{lartey_geoai_planning_intelligence,
  title   = {Artificial Intelligence Support for Spatial Planning: A GeoAI Decision-Support Framework for Urban Governance},
  author  = {Lartey, Desmond and Law, Kris M. Y.},
  year    = {2026},
  note    = {Manuscript under review}
}
```

See [`CITATION.cff`](CITATION.cff) for machine-readable citation metadata.

---

## Related work

This study is part of a research programme on the role of artificial intelligence in urban governance:
- Lartey, D., & Law, K. (2024). A proposed methodology for intelligent decision-making in smart cities and urban planning. Development, 23, 25.
- Lartey, D., & Law, K. M. Y. (2025). Artificial intelligence adoption in urban planning governance: A systematic review. *Landscape and Urban Planning*, 258, 105337.
- Lartey, D., & Law, K. M. Y. (2026). Governing with artificial intelligence: Mapping the knowledge systems shaping urban intelligence. *Technology in Society*, 86, 103321.

---

## License

Released under the MIT License. See [`LICENSE`](LICENSE) for details.

## Contact

Desmond Lartey , larteydesmond3@gmail.com
