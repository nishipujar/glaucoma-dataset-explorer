from pathlib import Path
import json
import sys

from src.data_loader import load_catalogue, load_scores, validate_inputs
from src.scoring_engine import (
    calculate_suitability, calculate_gates, task_scenarios,
    run_sensitivity, leave_one_out
)
from src.coverage_analysis import calculate_coverage
from src.visualization import create_all_charts

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
CHARTS = RESULTS / "charts"
REPORTS = RESULTS / "reports"

def main():
    RESULTS.mkdir(exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    catalogue = load_catalogue()
    scores = load_scores()
    validate_inputs(catalogue, scores)

    ranking = calculate_suitability(scores)
    gates = calculate_gates(scores)
    scenarios = task_scenarios(scores)
    sensitivity = run_sensitivity(scores, simulations=10000, seed=42)
    loo = leave_one_out(scores)
    coverage = calculate_coverage()

    catalogue.to_csv(RESULTS / "catalogue.csv", index=False)
    ranking.to_csv(RESULTS / "scores.csv", index=False)
    gates.to_csv(RESULTS / "decision_gates.csv", index=False)
    scenarios.to_csv(RESULTS / "task_scenarios.csv", index=False)
    sensitivity.to_csv(RESULTS / "sensitivity_results.csv", index=False)
    loo.to_csv(RESULTS / "leave_one_out.csv", index=False)
    coverage.to_csv(RESULTS / "gap_validation.csv", index=False)

    create_all_charts(ranking, scores, sensitivity, coverage, CHARTS)

    report = {
        "project": "Exploration and Analysis of Scientific Datasets for Glaucoma Research",
        "simulation_count": 10000,
        "random_seed": 42,
        "scoring_scale": "0=not reported, 1=partial, 2=documented",
        "suitability_ranking": ranking.to_dict(orient="records"),
        "decision_gates": gates.to_dict(orient="records"),
        "task_scenarios": scenarios.to_dict(orient="records"),
        "sensitivity": sensitivity.to_dict(orient="records"),
        "leave_one_out": loo.to_dict(orient="records"),
        "coverage": coverage.to_dict(orient="records"),
        "interpretation": "Scores measure documentation-based dataset suitability, not diagnostic accuracy."
    }
    with open(REPORTS / "results.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("\nANALYSIS COMPLETED SUCCESSFULLY")
    print("\nSuitability ranking:")
    print(ranking.to_string(index=False))
    print("\nDecision gates:")
    print(gates.to_string(index=False))
    print("\nSensitivity analysis:")
    print(sensitivity.to_string(index=False))
    print(f"\nOutputs saved under: {RESULTS}")

if __name__ == "__main__":
    main()
