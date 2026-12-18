import pandas as pd

def calculate_coverage():
    # Coverage values are transcribed from the presentation's five-dimension table.
    rows = [
        ["GRAPE", 1, 1, 1, 1, 0],
        ["Harvard-GDP", 1, 1, 0.5, 0.5, 0],
        ["PAPILA", 1, 0.5, 1, 0, 0],
        ["GAMMA", 1, 0.5, 0, 0, 0],
        ["Gaze datasets", 0, 0.5, 1, 0, 1],
        ["REFUGE/REFUGE2", 1, 0, 0, 0, 0],
    ]
    df = pd.DataFrame(rows, columns=[
        "dataset", "structural", "functional", "clinical", "temporal", "behavioural"
    ])
    dimensions = ["structural", "functional", "clinical", "temporal", "behavioural"]
    df["coverage_out_of_5"] = df[dimensions].sum(axis=1)
    return df
