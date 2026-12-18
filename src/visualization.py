from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

def _save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Exact 1920x1080 output: 16x9 inches at 120 dpi.
    fig.savefig(path, dpi=120, facecolor="white")
    plt.close(fig)

def create_all_charts(ranking, scores, sensitivity, coverage, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    fig, ax = plt.subplots(figsize=(16, 9))
    plot = ranking.sort_values("suitability_index", ascending=True)
    ax.barh(plot["dataset"], plot["suitability_index"])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Suitability index (% of documentation-review ceiling)")
    ax.set_title("Glaucoma Dataset Suitability Ranking", fontsize=20)
    for i, v in enumerate(plot["suitability_index"]):
        ax.text(v + 1, i, f"{v:.1f}", va="center")
    fig.tight_layout()
    _save(fig, output_dir / "suitability_ranking.png")

    criterion_cols = [c for c in scores.columns if c != "dataset"]
    fig, ax = plt.subplots(figsize=(16, 9))
    sns.heatmap(scores.set_index("dataset")[criterion_cols], annot=True,
                cmap="YlGnBu", vmin=0, vmax=2, linewidths=.5, ax=ax)
    ax.set_title("Criterion-Level Dataset Score Heatmap", fontsize=20)
    ax.set_xlabel("Evaluation criteria")
    ax.set_ylabel("Dataset")
    fig.tight_layout()
    _save(fig, output_dir / "criterion_heatmap.png")

    dimensions = ["structural", "functional", "clinical", "temporal", "behavioural"]
    fig, ax = plt.subplots(figsize=(16, 9))
    coverage.set_index("dataset")[dimensions].plot(kind="bar", stacked=True, ax=ax)
    ax.set_title("Coverage of Five Research Dimensions", fontsize=20)
    ax.set_ylabel("Coverage contribution")
    ax.set_xlabel("Dataset")
    ax.legend(title="Dimension", loc="upper right")
    fig.tight_layout()
    _save(fig, output_dir / "dimension_coverage.png")

    fig, ax = plt.subplots(figsize=(16, 9))
    plot = sensitivity.sort_values("probability_top_2_pct", ascending=True)
    ax.barh(plot["dataset"], plot["probability_top_2_pct"])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Probability of ranking in top two (%)")
    ax.set_title("Sensitivity Analysis: Top-Two Ranking Probability", fontsize=20)
    for i, v in enumerate(plot["probability_top_2_pct"]):
        ax.text(v + 1, i, f"{v:.1f}%", va="center")
    fig.tight_layout()
    _save(fig, output_dir / "sensitivity_analysis.png")

    task_cols = ["proposed_weights", "equal_weights", "cross_sectional", "progression"]
    fig, ax = plt.subplots(figsize=(16, 9))
    coverage_task = None
    # task scenario chart is created by the main script when available.
