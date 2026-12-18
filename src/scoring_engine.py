import numpy as np
import pandas as pd

CRITERIA = [
    "modality_completeness", "patient_eye_linkage", "visits_spacing",
    "temporal_alignment", "labels", "size_diversity",
    "missing_data_transparency", "access_licence", "documentation"
]
WEIGHTS = np.array([0.15, 0.15, 0.15, 0.10, 0.10, 0.10, 0.10, 0.08, 0.07])

def calculate_suitability(scores_df):
    matrix = scores_df[CRITERIA].to_numpy(dtype=float)
    values = (matrix @ (WEIGHTS / WEIGHTS.sum())) / 2.0 * 100
    result = scores_df[["dataset"]].copy()
    result["suitability_index"] = np.round(values, 1)
    result["rank"] = result["suitability_index"].rank(method="min", ascending=False).astype(int)
    return result.sort_values(["rank", "dataset"]).reset_index(drop=True)

def criterion_long_table(scores_df):
    return scores_df.melt(id_vars="dataset", value_vars=CRITERIA,
                          var_name="criterion", value_name="score")

def calculate_gates(scores_df):
    # The four gates follow the presentation: access, documentation/metadata,
    # patient-eye linkage, and repeated visits.
    rows = []
    for _, row in scores_df.iterrows():
        checks = {
            "access": row["access_licence"] >= 2,
            "metadata_transparency": row["missing_data_transparency"] >= 2,
            "patient_eye_linkage": row["patient_eye_linkage"] >= 2,
            "visits": row["visits_spacing"] >= 2
        }
        rows.append({
            "dataset": row["dataset"],
            **{f"{k}_gate": bool(v) for k, v in checks.items()},
            "gates_passed": int(sum(checks.values())),
            "all_gates_passed": bool(all(checks.values()))
        })
    return pd.DataFrame(rows)

def task_scenarios(scores_df):
    matrix = scores_df[CRITERIA].to_numpy(dtype=float)
    # Cross-sectional: temporal criteria receive zero weight.
    cross_w = WEIGHTS.copy()
    cross_w[2] = 0.0
    cross_w[3] = 0.0
    # Progression: temporal criteria are doubled, then normalised.
    progression_w = WEIGHTS.copy()
    progression_w[2] *= 2
    progression_w[3] *= 2
    equal_w = np.ones(len(CRITERIA), dtype=float)
    def score(w):
        return (matrix @ (w / w.sum())) / 2.0 * 100
    out = pd.DataFrame({
        "dataset": scores_df["dataset"],
        "proposed_weights": score(WEIGHTS),
        "equal_weights": score(equal_w),
        "cross_sectional": score(cross_w),
        "progression": score(progression_w)
    })
    return out.round(1)

def run_sensitivity(scores_df, simulations=10000, seed=42):
    matrix = scores_df[CRITERIA].to_numpy(dtype=float)
    rng = np.random.default_rng(seed)
    sampled_weights = rng.dirichlet(WEIGHTS * 50, size=simulations)
    # scores shape: simulations x datasets
    sampled_scores = (sampled_weights @ matrix.T) / 2.0 * 100
    order = np.argsort(-sampled_scores, axis=1)
    ranks = np.empty_like(order)
    row_idx = np.arange(simulations)[:, None]
    ranks[row_idx, order] = np.arange(1, matrix.shape[0] + 1)[None, :]
    result = pd.DataFrame({
        "dataset": scores_df["dataset"],
        "mean_rank": ranks.mean(axis=0),
        "probability_rank_1_pct": (ranks == 1).mean(axis=0) * 100,
        "probability_top_2_pct": (ranks <= 2).mean(axis=0) * 100
    })
    result[["mean_rank", "probability_rank_1_pct", "probability_top_2_pct"]] = result[
        ["mean_rank", "probability_rank_1_pct", "probability_top_2_pct"]
    ].round(1)
    return result.sort_values("mean_rank").reset_index(drop=True)

def leave_one_out(scores_df):
    matrix = scores_df[CRITERIA].to_numpy(dtype=float)
    names = scores_df["dataset"].tolist()
    rows = []
    for i, criterion in enumerate(CRITERIA):
        w = WEIGHTS.copy()
        w[i] = 0
        values = (matrix @ (w / w.sum())) / 2.0 * 100
        winner = names[int(np.argmax(values))]
        rows.append({"removed_criterion": criterion, "winner": winner,
                     "winner_score": round(float(np.max(values)), 1)})
    return pd.DataFrame(rows)
