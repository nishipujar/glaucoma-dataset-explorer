from pathlib import Path
import sys
import pandas as pd
import numpy as np
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.data_loader import load_catalogue, load_scores, validate_inputs
from src.scoring_engine import (
    calculate_suitability, calculate_gates, task_scenarios,
    run_sensitivity, criterion_long_table, CRITERIA, WEIGHTS
)
from src.coverage_analysis import calculate_coverage

st.set_page_config(
    page_title="Glaucoma Dataset Explorer",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Theme -----------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root {
  --ink:#172B4D; --muted:#64748B; --teal:#087E8B; --teal2:#DFF3F2;
  --paper:#F5F8FC; --line:#E3EAF2; --white:#FFFFFF; --green:#147D64;
}
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:var(--paper); }
[data-testid="stHeader"] { background:rgba(245,248,252,.92); }
.block-container { padding-top:1.6rem; padding-bottom:3rem; max-width:1440px; }
section[data-testid="stSidebar"] { background:#10243E; border-right:1px solid #233B59; }
section[data-testid="stSidebar"] * { color:#EAF2FA !important; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label { 
  background:rgba(255,255,255,.045); padding:.48rem .7rem; border-radius:9px; margin:.12rem 0;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.12); }
section[data-testid="stSidebar"] hr { border-color:#2B405B; }
.hero {
  background:linear-gradient(115deg,#10243E 0%,#164B65 58%,#087E8B 100%);
  padding:1.65rem 1.8rem; border-radius:18px; color:white; margin-bottom:1.2rem;
  box-shadow:0 10px 28px rgba(16,36,62,.13);
}
.hero h1 { font-family:'Manrope',sans-serif; font-size:2rem; line-height:1.15; margin:0 0 .45rem 0; color:white; }
.hero p { color:#D7E8F2; margin:0; font-size:1rem; }
.eyebrow { text-transform:uppercase; letter-spacing:.13em; font-size:.7rem; font-weight:700; color:#9FE4DF; margin-bottom:.55rem; }
.section-title { font-family:'Manrope',sans-serif; color:var(--ink); font-weight:800; font-size:1.22rem; margin:.8rem 0 .25rem; }
.section-sub { color:var(--muted); font-size:.9rem; margin-bottom:.8rem; }
.metric-card {
  background:white; border:1px solid var(--line); border-radius:14px; padding:1rem 1.05rem;
  box-shadow:0 3px 12px rgba(23,43,77,.035); min-height:104px;
}
.metric-label { color:#64748B; font-size:.78rem; font-weight:600; margin-bottom:.35rem; }
.metric-value { color:var(--ink); font-family:'Manrope',sans-serif; font-size:1.75rem; font-weight:800; line-height:1.1; }
.metric-note { color:#8391A5; font-size:.72rem; margin-top:.35rem; }
.panel {
  background:white; border:1px solid var(--line); border-radius:15px; padding:1.1rem 1.2rem;
  box-shadow:0 3px 12px rgba(23,43,77,.035); margin-bottom:.8rem;
}
.pill { display:inline-block; padding:.25rem .62rem; border-radius:999px; font-size:.72rem; font-weight:700; background:#E4F5F2; color:#087E6F; }
.note {
  background:#EAF5F8; border-left:4px solid #087E8B; padding:.8rem 1rem; border-radius:8px;
  color:#23465A; font-size:.88rem; margin:.6rem 0 1rem;
}
.warning {
  background:#FFF6E8; border-left:4px solid #D28A2E; padding:.8rem 1rem; border-radius:8px;
  color:#72501D; font-size:.86rem; margin:.6rem 0 1rem;
}
div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:10px; overflow:hidden; }
.stButton button, .stDownloadButton button { border-radius:9px; font-weight:700; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--ink); }
[data-testid="stTabs"] button { font-weight:700; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

# ----------------------------- Data ------------------------------------------
@st.cache_data(show_spinner=False)
def get_data():
    cat = load_catalogue()
    scr = load_scores()
    validate_inputs(cat, scr)
    return cat, scr

catalogue, scores = get_data()
ranking = calculate_suitability(scores)
gates = calculate_gates(scores)
scenarios = task_scenarios(scores)
sensitivity = run_sensitivity(scores)
coverage = calculate_coverage()

# Ensure consistent ordering across views
ranking = ranking.sort_values("rank").reset_index(drop=True)
dataset_names = catalogue["dataset"].tolist()

# ----------------------------- Sidebar ---------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="padding:.5rem .2rem 1rem">
      <div style="font-size:2rem">🔬</div>
      <div style="font-family:Manrope;font-weight:800;font-size:1.1rem;color:white">GLAUCOMA<br>DATASET EXPLORER</div>
      <div style="font-size:.72rem;color:#AFC4D9;margin-top:.35rem">Research evaluation workspace</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("WORKSPACE", [
        "Overview", "Dataset Explorer", "Dataset Comparison",
        "Suitability Ranking", "Decision Gates",
        "Robustness Analysis", "Research Gaps", "Interactive Evaluation", "Methodology"
    ], label_visibility="visible")
    st.markdown("---")
    st.markdown("**STUDY SCOPE**")
    st.caption("Six dataset groups · Nine criteria · Six evaluation modules")
    st.markdown('<div style="font-size:.72rem;color:#AFC4D9;margin-top:1.2rem">Documentation-based analysis<br>Not a diagnostic system</div>', unsafe_allow_html=True)

# ----------------------------- Helpers ---------------------------------------
def hero(kicker, title, subtitle):
    st.markdown(f'<div class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def metric(label, value, note=""):
    st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>', unsafe_allow_html=True)

def heading(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)

def panel_note(text, warning=False):
    cls = "warning" if warning else "note"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)

def download_df(df, filename, label="Download CSV"):
    st.download_button(label, data=df.to_csv(index=False).encode("utf-8"),
                       file_name=filename, mime="text/csv")

# ----------------------------- Pages -----------------------------------------
if page == "Overview":
    hero("RESEARCH WORKSPACE  /  PROJECT OVERVIEW",
         "Explore the glaucoma dataset landscape",
         "A transparent framework to compare documented dataset suitability for multimodal and longitudinal research.")
    a,b,c,d = st.columns(4)
    with a: metric("Dataset groups", f"{len(catalogue)}", "Reviewed dataset families")
    with b: metric("Evaluation criteria", "09", "Common scoring dimensions")
    with c: metric("Decision gates", "04", "Essential requirements")
    with d: metric("Weight simulations", "10,000", "Sensitivity experiment · seed 42")
    st.write("")
    left,right = st.columns([1.45,1])
    with left:
        heading("Suitability leaderboard", "Weighted index based on the documented evidence rubric.")
        chart = ranking.set_index("dataset")[["suitability_index"]]
        st.bar_chart(chart, color="#087E8B", height=280)
        st.dataframe(ranking.rename(columns={"dataset":"Dataset","suitability_index":"Suitability index","rank":"Rank"}),
                     use_container_width=True, hide_index=True)
    with right:
        heading("What this project evaluates", "The framework focuses on dataset readiness—not disease prediction.")
        st.markdown("""
        <div class="panel">
          <span class="pill">M1–M6 IMPLEMENTED</span>
          <p><b>Catalogue & scoring</b><br><span style="color:#64748B">Structure the published evidence and score nine criteria.</span></p>
          <p><b>Ranking & decision gates</b><br><span style="color:#64748B">Calculate suitability and test essential requirements.</span></p>
          <p><b>Robustness & research gaps</b><br><span style="color:#64748B">Test ranking stability and five-dimension coverage.</span></p>
        </div>
        """, unsafe_allow_html=True)
        panel_note("Key finding: GRAPE ranks first under the proposed weights and is the only dataset group to pass all four decision gates.")
    panel_note("Scope note: current scores and counts are transcribed from published dataset descriptions. Original medical image files have not yet been downloaded or pixel-inspected.", warning=True)

elif page == "Dataset Explorer":
    hero("M1  /  DATASET CATALOGUE", "Dataset explorer", "Inspect each dataset's documented profile, modality coverage, counts and limitations.")
    selected = st.selectbox("Choose a dataset", dataset_names)
    row = catalogue[catalogue.dataset == selected].iloc[0]
    score_row = scores[scores.dataset == selected].iloc[0]
    rank_row = ranking[ranking.dataset == selected].iloc[0]
    x1,x2,x3 = st.columns(3)
    with x1: metric("Suitability index", f"{rank_row.suitability_index:.1f}%", f"Rank {int(rank_row['rank'])} of {len(ranking)}")
    with x2: metric("Patients reported", "Not reported" if pd.isna(row.patients) else f"{int(row.patients):,}", "As stated in source paper")
    with x3: metric("Record unit", str(row.unit_of_record), "Do not compare unlike units")
    tab1,tab2,tab3 = st.tabs(["Profile","Criterion scores","Research notes"])
    with tab1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.write("**Source / host**", row.source)
        st.write("**Population**", row.population)
        st.write("**Access / licence**", row.access_licence)
        st.write("**Research use**", row.research_use)
        st.markdown("</div>", unsafe_allow_html=True)
        modality = pd.DataFrame({"Modality":["Fundus","OCT","Visual field","Clinical","Longitudinal","Bilateral","Gaze"],
            "Documented availability":[row.fundus,row.oct,row.visual_field,row.clinical,row.longitudinal,row.bilateral,row.gaze]})
        st.dataframe(modality, use_container_width=True, hide_index=True)
    with tab2:
        score_view = score_row.drop(labels=["dataset"]).rename("Score").to_frame()
        score_view.index = score_view.index.str.replace("_"," ").str.title()
        st.dataframe(score_view, use_container_width=True)
        st.caption("Scores: 0 = not reported, 1 = partially documented, 2 = documented.")
    with tab3:
        st.markdown(f'<div class="panel"><b>Limitations reported</b><p>{row.limitations}</p></div>', unsafe_allow_html=True)
        st.write("**Record counts**")
        st.json({"patients":None if pd.isna(row.patients) else int(row.patients),
                 "eyes":None if pd.isna(row.eyes) else int(row.eyes),
                 "records":None if pd.isna(row.records) else int(row.records),
                 "unit_of_record":row.unit_of_record})
    download_df(catalogue[catalogue.dataset == selected], f"{selected.lower().replace('/','_').replace(' ','_')}_profile.csv", "Download this dataset profile")

elif page == "Dataset Comparison":
    hero("M1 + M2  /  SIDE-BY-SIDE REVIEW", "Compare dataset characteristics", "Compare documented modality coverage and criterion-level evidence across all six dataset groups.")
    tab1,tab2 = st.tabs(["Dataset catalogue","Scoring matrix"])
    with tab1:
        cols=["dataset","unit_of_record","patients","eyes","records","fundus","oct","visual_field","clinical","longitudinal","bilateral","gaze"]
        st.dataframe(catalogue[cols], use_container_width=True, hide_index=True)
        download_df(catalogue, "dataset_catalogue.csv")
    with tab2:
        heat=scores.set_index("dataset")
        st.dataframe(heat.style.background_gradient(cmap="GnBu",vmin=0,vmax=2).format("{:.0f}"),
                     use_container_width=True)
        download_df(scores, "criterion_scores.csv")
    panel_note("Important: counts use different units (patients, eyes, pairs, eye-visits and participants). They must not be summed into a single image total.", warning=True)

elif page == "Suitability Ranking":
    hero("M3  /  WEIGHTED SUITABILITY INDEX", "Suitability ranking", "A weighted 0–100 index summarises how completely each dataset is documented against the selected criteria.")
    st.markdown('<div class="panel"><b>Index formula</b><br><code>SI = [Σ(weightᵢ × scoreᵢ) / 2] × 100</code><br><span style="color:#64748B;font-size:.85rem">Criterion scores range from 0 to 2; weights sum to 1.</span></div>', unsafe_allow_html=True)
    st.bar_chart(ranking.set_index("dataset")[["suitability_index"]], color="#087E8B", height=340)
    st.dataframe(ranking, use_container_width=True, hide_index=True)
    download_df(ranking, "suitability_ranking.csv")
    panel_note("The suitability index is not glaucoma detection accuracy, sensitivity, specificity or model performance.", warning=True)

elif page == "Decision Gates":
    hero("M4  /  ESSENTIAL REQUIREMENTS", "Decision gate evaluation", "Four non-compensatory checks identify datasets that meet the minimum documentation requirements.")
    gate_cols=["access_gate","metadata_transparency_gate","patient_eye_linkage_gate","visits_gate"]
    display=gates.copy()
    display[gate_cols]=display[gate_cols].replace({True:"PASS",False:"NOT PASS"})
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.bar_chart(gates.set_index("dataset")[["gates_passed"]], color="#087E8B", height=280)
    st.markdown('<div class="panel"><b>Gate rules</b><ul><li>Access / licence documented</li><li>Missing-data transparency documented</li><li>Patient–eye linkage documented</li><li>Repeated visits documented</li></ul><span style="color:#64748B">Each gate passes at a criterion score of at least 2.</span></div>', unsafe_allow_html=True)
    download_df(gates, "decision_gate_results.csv")

elif page == "Robustness Analysis":
    hero("M5  /  RANKING STABILITY", "Robustness and task scenarios", "Check whether the ranking remains stable under alternative criterion weights and research objectives.")
    st.markdown('<div class="note">10,000 Dirichlet-distributed weight sets were sampled with random seed 42. This tests sensitivity to the chosen weights; it does not validate the underlying literature-derived scores.</div>', unsafe_allow_html=True)
    left,right=st.columns(2)
    with left:
        heading("Probability of ranking in top two")
        st.bar_chart(sensitivity.set_index("dataset")[["probability_top_2_pct"]],color="#087E8B",height=280)
    with right:
        heading("Probability of ranking first")
        st.bar_chart(sensitivity.set_index("dataset")[["probability_rank_1_pct"]],color="#3B82A0",height=280)
    st.dataframe(sensitivity, use_container_width=True, hide_index=True)
    heading("Task-specific scenarios", "Scores under equal, cross-sectional and progression-oriented weights.")
    st.dataframe(scenarios, use_container_width=True, hide_index=True)
    download_df(sensitivity, "sensitivity_results.csv")
    download_df(scenarios, "task_scenarios.csv")

elif page == "Research Gaps":
    hero("M6  /  FIVE-DIMENSION COVERAGE", "Research gap analysis", "Compare structural, functional, clinical, temporal and behavioural coverage in the reviewed dataset profiles.")
    dims=["structural","functional","clinical","temporal","behavioural"]
    st.bar_chart(coverage.set_index("dataset")[dims],height=350)
    st.dataframe(coverage, use_container_width=True, hide_index=True)
    best=coverage.loc[coverage.coverage_out_of_5.idxmax()]
    metric_cols=st.columns(2)
    with metric_cols[0]: metric("Maximum coverage",f"{best.coverage_out_of_5:.1f} / 5",str(best.dataset))
    with metric_cols[1]: metric("Complete five-dimension coverage","0 datasets","Within the reviewed profiles")
    panel_note("No reviewed dataset group covers all five dimensions. Coverage is based on the documented profiles and should be revisited after raw-file verification.", warning=True)
    download_df(coverage, "research_gap_coverage.csv")


elif page == "Interactive Evaluation":
    hero("M7  /  INTERACTIVE SCENARIO TESTING", "Interactive dataset evaluation",
         "Modify the documented scores or criterion weights for the same six datasets and instantly explore how the suitability results change.")

    criterion_labels = {
        "modality_completeness":"Modality completeness",
        "patient_eye_linkage":"Patient-eye linkage",
        "visits_spacing":"Visits and spacing",
        "temporal_alignment":"Temporal alignment",
        "labels":"Labels",
        "size_diversity":"Size and diversity",
        "missing_data_transparency":"Missing-data transparency",
        "access_licence":"Access and licence",
        "documentation":"Documentation",
    }
    fixed_names = catalogue["dataset"].tolist()

    if "interactive_scores" not in st.session_state:
        st.session_state["interactive_scores"] = scores.copy()
    if "interactive_weights" not in st.session_state:
        st.session_state["interactive_weights"] = WEIGHTS.astype(float).copy()
    if "interactive_revision" not in st.session_state:
        st.session_state["interactive_revision"] = 0

    st.markdown("""
    <div class="note"><b>How this mode works:</b> The original research scores remain unchanged. This workspace creates an editable scenario using only the six datasets already included in the study. A changed score is a user-defined scenario, not new verified evidence about the dataset.</div>
    """, unsafe_allow_html=True)

    # CSV import is restricted to the six existing dataset names and nine score columns.
    upload_col, reset_col = st.columns([2,1])
    with upload_col:
        uploaded = st.file_uploader("Upload a revised score CSV (optional)", type=["csv"],
                                    help="The CSV must contain exactly the six existing dataset names and the nine criterion columns.")
    with reset_col:
        st.write("")
        st.write("")
        if st.button("Reset to original research scores", use_container_width=True):
            st.session_state["interactive_scores"] = scores.copy()
            st.session_state["interactive_weights"] = WEIGHTS.astype(float).copy()
            st.session_state["interactive_revision"] += 1
            st.success("Interactive values reset to the original documented scores.")

    if uploaded is not None:
        try:
            uploaded_df = pd.read_csv(uploaded)
            required = ["dataset"] + CRITERIA
            missing_cols = [c for c in required if c not in uploaded_df.columns]
            uploaded_names = uploaded_df["dataset"].astype(str).tolist() if "dataset" in uploaded_df.columns else []
            valid_names = len(uploaded_names) == len(fixed_names) and set(uploaded_names) == set(fixed_names)
            valid_values = False
            if not missing_cols:
                numeric = uploaded_df[CRITERIA].apply(pd.to_numeric, errors="coerce")
                valid_values = (not numeric.isna().any().any() and
                                ((numeric >= 0) & (numeric <= 2) & (numeric % 1 == 0)).all().all())
            if missing_cols:
                st.error("CSV is missing required columns: " + ", ".join(missing_cols))
            elif not valid_names:
                st.error("CSV must contain each of the six existing dataset names exactly once. Adding or removing datasets is disabled for this study.")
            elif not valid_values:
                st.error("All nine criterion values must be whole numbers: 0, 1 or 2.")
            elif st.button("Load uploaded scores into interactive workspace"):
                st.session_state["interactive_scores"] = uploaded_df[required].copy()
                st.session_state["interactive_revision"] += 1
                st.success("Uploaded scores loaded as an interactive scenario. Original research scores are unchanged.")
        except Exception as exc:
            st.error(f"Could not read the uploaded CSV: {exc}")

    current = st.session_state["interactive_scores"].copy()
    # Keep the required six-dataset scope and criterion order.
    current = current[["dataset"] + CRITERIA]
    st.subheader("1. Edit criterion scores")
    st.caption("Use 0 = not reported, 1 = partially documented, and 2 = documented. Edit one or more cells, then review the live scenario results below.")
    edited = st.data_editor(
        current,
        key=f"interactive_score_editor_{st.session_state['interactive_revision']}",
        use_container_width=True,
        hide_index=True,
        disabled=["dataset"],
        column_config={
            "dataset": st.column_config.TextColumn("Dataset", help="Fixed dataset catalogue; dataset names cannot be changed."),
            **{c: st.column_config.NumberColumn(criterion_labels[c], min_value=0, max_value=2, step=1, format="%d") for c in CRITERIA}
        },
        num_rows="fixed"
    )

    st.subheader("2. Adjust criterion importance")
    st.caption("Weights are normalised automatically, so they do not need to add up to 100%. Set a criterion to zero to exclude it from the weighted index.")
    weight_cols = st.columns(3)
    new_weights = []
    for i, criterion in enumerate(CRITERIA):
        with weight_cols[i % 3]:
            val = st.number_input(
                criterion_labels[criterion],
                min_value=0.0, max_value=1.0, step=0.01,
                value=float(st.session_state["interactive_weights"][i]),
                key=f"interactive_weight_{st.session_state['interactive_revision']}_{i}",
                format="%.2f"
            )
            new_weights.append(val)
    if sum(new_weights) <= 0:
        st.error("At least one criterion weight must be greater than zero.")
        new_weights = WEIGHTS.astype(float).tolist()

    # Validate edited values before calculating.
    numeric_edited = edited[CRITERIA].apply(pd.to_numeric, errors="coerce")
    valid_editor = (not numeric_edited.isna().any().any() and
                    ((numeric_edited >= 0) & (numeric_edited <= 2) &
                     (numeric_edited % 1 == 0)).all().all() and
                    edited["dataset"].tolist() == fixed_names)

    if not valid_editor:
        st.error("Please use only whole-number scores 0, 1 or 2. Dataset rows and names must remain unchanged.")
    elif sum(new_weights) <= 0:
        st.warning("Using the original weights until at least one non-zero weight is selected.")
    else:
        # Save current scenario values separately from immutable baseline inputs.
        st.session_state["interactive_scores"] = edited[["dataset"] + CRITERIA].copy()
        st.session_state["interactive_weights"] = (np.array(new_weights, dtype=float) / sum(new_weights))

        matrix = numeric_edited.to_numpy(dtype=float)
        normalised_weights = np.array(new_weights, dtype=float) / sum(new_weights)
        scenario_scores = (matrix @ normalised_weights) / 2.0 * 100.0
        scenario_ranking = pd.DataFrame({
            "dataset": edited["dataset"].tolist(),
            "suitability_index": np.round(scenario_scores, 1)
        })
        scenario_ranking["rank"] = scenario_ranking["suitability_index"].rank(
            method="min", ascending=False
        ).astype(int)
        scenario_ranking = scenario_ranking.sort_values(
            ["rank", "dataset"]
        ).reset_index(drop=True)

        # Decision gates are recalculated from the edited criterion scores.
        gate_rules = {
            "access_gate": "access_licence",
            "metadata_transparency_gate": "missing_data_transparency",
            "patient_eye_linkage_gate": "patient_eye_linkage",
            "visits_gate": "visits_spacing",
        }
        scenario_gates = pd.DataFrame({"dataset": edited["dataset"].tolist()})
        for gate_name, criterion in gate_rules.items():
            scenario_gates[gate_name] = numeric_edited[criterion].to_numpy() >= 2
        scenario_gates["gates_passed"] = scenario_gates[list(gate_rules)].sum(axis=1)
        scenario_gates["all_gates_passed"] = scenario_gates["gates_passed"] == 4

        # Task-specific scenario scores use the same task definitions as the baseline analysis.
        cross_weights = normalised_weights.copy()
        cross_weights[2] = 0.0
        cross_weights[3] = 0.0
        progression_weights = normalised_weights.copy()
        progression_weights[2] *= 2.0
        progression_weights[3] *= 2.0
        equal_weights = np.ones(len(CRITERIA), dtype=float)
        def weighted_score(w):
            if w.sum() == 0:
                return np.zeros(matrix.shape[0])
            return (matrix @ (w / w.sum())) / 2.0 * 100.0
        task_results = pd.DataFrame({
            "dataset": edited["dataset"].tolist(),
            "interactive_weighted": np.round(weighted_score(normalised_weights), 1),
            "equal_weights": np.round(weighted_score(equal_weights), 1),
            "cross_sectional": np.round(weighted_score(cross_weights), 1),
            "progression": np.round(weighted_score(progression_weights), 1),
        })

        st.divider()
        st.subheader("3. Updated scenario results")
        m1, m2, m3 = st.columns(3)
        winner = scenario_ranking.iloc[0]
        with m1: metric("Top-ranked dataset", winner["dataset"], f"Scenario score {winner['suitability_index']:.1f}/100")
        with m2: metric("Highest gate count", f"{int(scenario_gates.gates_passed.max())}/4", "Across the six datasets")
        with m3: metric("Active criteria", f"{int((normalised_weights > 0).sum())}/9", "Non-zero weights")
        st.markdown("**Dynamic suitability ranking**")
        st.bar_chart(scenario_ranking.set_index("dataset")[["suitability_index"]], color="#087E8B", height=300)
        st.dataframe(scenario_ranking, use_container_width=True, hide_index=True)
        st.markdown("**Updated decision gates**")
        gate_display = scenario_gates.copy()
        gate_display[list(gate_rules)] = gate_display[list(gate_rules)].replace({True:"PASS",False:"NOT PASS"})
        st.dataframe(gate_display, use_container_width=True, hide_index=True)
        st.markdown("**Task-specific scenario comparison**")
        st.dataframe(task_results, use_container_width=True, hide_index=True)

        # Sensitivity analysis uses the active interactive weights and current scores.
        if st.checkbox("Run sensitivity analysis for this edited scenario (10,000 simulations)", value=False):
            rng = np.random.default_rng(42)
            concentration = np.maximum(normalised_weights, 1e-6) * 50.0
            sampled_weights = rng.dirichlet(concentration, size=10000)
            sampled_scores = (sampled_weights @ matrix.T) / 2.0 * 100.0
            order = np.argsort(-sampled_scores, axis=1)
            ranks = np.empty_like(order)
            ranks[np.arange(10000)[:, None], order] = np.arange(1, matrix.shape[0] + 1)[None, :]
            sens = pd.DataFrame({
                "dataset": edited["dataset"].tolist(),
                "mean_rank": np.round(ranks.mean(axis=0), 2),
                "probability_rank_1_pct": np.round((ranks == 1).mean(axis=0)*100, 1),
                "probability_top_2_pct": np.round((ranks <= 2).mean(axis=0)*100, 1)
            }).sort_values("mean_rank")
            st.dataframe(sens, use_container_width=True, hide_index=True)
            st.bar_chart(sens.set_index("dataset")[["probability_top_2_pct"]], color="#087E8B")

        # Download scenario outputs for reproducibility.
        st.markdown("**Export this scenario**")
        d1, d2, d3 = st.columns(3)
        with d1:
            st.download_button("Download edited scores", edited.to_csv(index=False).encode("utf-8"),
                               "interactive_criterion_scores.csv", "text/csv")
        with d2:
            st.download_button("Download ranking", scenario_ranking.to_csv(index=False).encode("utf-8"),
                               "interactive_suitability_ranking.csv", "text/csv")
        with d3:
            st.download_button("Download gate results", scenario_gates.to_csv(index=False).encode("utf-8"),
                               "interactive_decision_gates.csv", "text/csv")
        st.markdown('<div class="warning">Interpretation safeguard: these are scenario outputs generated from manually adjusted scores and weights. They must not replace the original evidence-based results in the research report unless the underlying source evidence is rechecked and documented.</div>', unsafe_allow_html=True)

else:
    hero("PROJECT DOCUMENTATION  /  REPRODUCIBILITY", "Methodology and interpretation", "A transparent record of how the catalogue, scores and outputs should be interpreted.")
    heading("Evaluation criteria")
    criterion_labels = {
        "modality_completeness":"Modality completeness",
        "patient_eye_linkage":"Patient–eye linkage",
        "visits_spacing":"Visits and spacing",
        "temporal_alignment":"Temporal alignment",
        "labels":"Labels",
        "size_diversity":"Size and diversity",
        "missing_data_transparency":"Missing-data transparency",
        "access_licence":"Access and licence",
        "documentation":"Documentation",
    }
    st.write(pd.DataFrame({"Criterion":list(criterion_labels.values()),"Code":list(criterion_labels.keys())}))
    heading("Scoring scale")
    st.dataframe(pd.DataFrame({"Score":[0,1,2,3],"Interpretation":["Not reported","Partially documented","Documented","Complete and verified (not assigned in this implementation)"]}),hide_index=True,use_container_width=True)
    heading("Reproducibility")
    st.markdown("""
    <div class="panel">
      <b>Inputs</b><br>dataset/dataset_catalogue.csv · dataset/criterion_scores.csv · dataset/evidence.json
      <hr>
      <b>Core implementation</b><br>suitability_analysis.py · src/data_loader.py · src/scoring_engine.py · src/coverage_analysis.py · src/visualization.py
      <hr>
      <b>Dashboard</b><br>app.py (Streamlit)
      <hr>
      <b>Outputs</b><br>CSV tables · results.json · PNG figures
    </div>
    """, unsafe_allow_html=True)
    panel_note("Research integrity: no original medical images were directly processed; no diagnostic model was trained; no accuracy claims are made.", warning=True)

st.markdown("<div style='text-align:center;color:#8A99AB;font-size:.75rem;padding:1.2rem 0 .3rem'>GLAUCOMA DATASET EXPLORER · RESEARCH PROTOTYPE · DOCUMENTATION-BASED EVALUATION</div>", unsafe_allow_html=True)
