# Exploration and Analysis of Scientific Datasets for Glaucoma Research

## 1. Project overview
This project implements a documentation-based framework to catalogue, compare and evaluate six glaucoma dataset groups for suitability in multimodal and longitudinal AI research.

It is a dataset exploration and evaluation project, not a glaucoma diagnostic model.

## 2. Dataset groups
- GAMMA
- PAPILA
- GRAPE
- Harvard-GDP
- REFUGE/REFUGE2
- Gaze datasets

The catalogue and criterion scores are based on the case-study presentation and its cited dataset literature. Verify each entry against the original publication and current dataset documentation before publication or reuse.

## 3. Implemented modules
- M1: Dataset catalogue and coding
- M2: Nine-criterion scoring
- M3: Weighted suitability index
- M4: Four decision gates
- M5: 10,000-run sensitivity analysis, equal weights, leave-one-out and task scenarios
- M6: Five-dimension coverage and research-gap analysis

## 4. Requirements
- Python 3.12 recommended
- NumPy
- Pandas
- Matplotlib
- Seaborn
- Streamlit
- Pillow

## 5. Installation on Windows
Open a terminal in the project directory:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 6. Run the analysis
```bash
python suitability_analysis.py
```

Generated outputs are saved in `results/`:
- `catalogue.csv`
- `scores.csv`
- `decision_gates.csv`
- `task_scenarios.csv`
- `sensitivity_results.csv`
- `leave_one_out.csv`
- `gap_validation.csv`
- `reports/results.json`
- High-resolution charts in `charts/`

## 7. Run the dashboard
```bash
streamlit run app.py
```

## 8. Scoring
Nine criteria use a desk-review scale:
- 0 = not reported in the reviewed source
- 1 = partial
- 2 = documented

The proposed weights are:
0.15, 0.15, 0.15, 0.10, 0.10, 0.10, 0.10, 0.08, 0.07.

The suitability index is the weighted score divided by 2 and multiplied by 100.

A score of 3 (complete and verified) is not assigned because file-level verification is outside this documentation-based implementation.

## 9. Important interpretation
The suitability index is not diagnostic accuracy, sensitivity, specificity, AUC or model performance. It is a criteria-based desk-review score for the stated research objective. “Not reported” does not mean that information is definitely absent.

Dataset counts use different units (patients, eyes, pairs, images, eye-visits and samples); do not compare them as if they were equivalent.

## 10. Limitations and future work
- Verify GRAPE and Harvard-GDP at file level.
- Extract patient, eye and visit identifiers and missingness from downloaded data where access permits.
- Verify dataset licences and access conditions before reuse.
- Complete the systematic search and profile the guide-suggested gaze dataset.
- Conduct a later time-aware multimodal fusion experiment only after dataset verification.

## 11. References
Consult the complete reference list in the accompanying case-study presentations and cite the original dataset descriptor papers.


## 12. Interpretation check before presentation
The cross-sectional scenario calculation gives GRAPE and PAPILA the same score (93.3) under the implemented matrix because the temporal criteria are both assigned zero weight and their remaining criterion scores match. The presentation text describes PAPILA as the winner; report this as a tie unless an explicitly documented tie-break rule is added. The gaze cohorts are kept separate in the catalogue and are not summed into one patient count.


## Updated dashboard interface

The Streamlit interface has been redesigned with a research-workspace layout, a dark navigation sidebar, overview metric cards, dataset profiles, comparison views, suitability ranking, decision-gate summaries, robustness charts, research-gap coverage and a methodology/reproducibility page. The dashboard remains documentation-based and does not process original medical image pixels or produce diagnostic predictions.


## Interactive Evaluation Mode (M7)

The Streamlit dashboard now includes an **Interactive Evaluation** page for scenario testing across the same six dataset groups already defined in this study. It does not add a seventh dataset or change the original evidence-based research results.

### What you can do
- Edit the nine criterion scores (0, 1 or 2) for each of the six existing datasets.
- Adjust criterion weights; the dashboard normalises the weights automatically.
- Recalculate and view the interactive weighted ranking.
- Recalculate the four decision gates from the edited scores.
- Compare cross-sectional and progression-oriented scenario scores.
- Optionally run a 10,000-draw sensitivity analysis using the edited scores and weights.
- Upload a CSV containing exactly the six existing dataset names and all nine criterion columns.
- Download the edited score matrix, interactive ranking and decision-gate results.
- Reset the interactive workspace to the original documented scores.

### Important research-integrity distinction
The original research scores in `dataset/criterion_scores.csv` remain unchanged. Interactive edits are temporary user-defined scenarios held in the dashboard session. They are not verified new facts about a dataset. Use them to demonstrate how assumptions influence ranking; do not replace the original research results unless the underlying dataset documentation has been rechecked and the evidence record updated.

### CSV format for uploading revised scores
The uploaded CSV must contain these columns:
`dataset, modality_completeness, patient_eye_linkage, visits_spacing, temporal_alignment, labels, size_diversity, missing_data_transparency, access_licence, documentation`

It must contain each of the following dataset names exactly once:
`GRAPE, Harvard-GDP, PAPILA, GAMMA, Gaze datasets, REFUGE/REFUGE2`

Each criterion value must be a whole number: `0`, `1`, or `2`. New dataset names are intentionally rejected because the current case-study scope is restricted to these six dataset groups.

### Run the dashboard
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
