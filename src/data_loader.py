from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "dataset"

def load_catalogue():
    path = DATA_DIR / "dataset_catalogue.csv"
    df = pd.read_csv(path)
    return df

def load_scores():
    path = DATA_DIR / "criterion_scores.csv"
    df = pd.read_csv(path)
    return df

def validate_inputs(catalogue, scores):
    required_score_cols = [
        "dataset", "modality_completeness", "patient_eye_linkage",
        "visits_spacing", "temporal_alignment", "labels", "size_diversity",
        "missing_data_transparency", "access_licence", "documentation"
    ]
    missing = [c for c in required_score_cols if c not in scores.columns]
    if missing:
        raise ValueError(f"Missing scoring columns: {missing}")
    if scores[required_score_cols[1:]].isna().any().any():
        raise ValueError("Criterion scores contain missing values.")
    values = scores[required_score_cols[1:]].to_numpy()
    if not ((values >= 0) & (values <= 2)).all():
        raise ValueError("Criterion scores must be between 0 and 2.")
    if set(scores["dataset"]) != set(catalogue["dataset"]):
        raise ValueError("Dataset names do not match between catalogue and scores.")
    return True
