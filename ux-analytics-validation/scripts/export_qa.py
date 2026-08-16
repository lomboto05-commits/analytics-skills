"""
QA a Contentsquare (or similar) Excel export before analysing it.

Why: analytics-tool exports are positional spreadsheets. Reading them by fixed
cell coordinates silently breaks when the vendor changes the layout. This
module extracts metrics by LABEL and asserts the label is unique, so a layout
change fails loudly instead of feeding a wrong number into a report.

Usage:
    python export_qa.py "Key Performance Metrics-08_15_2026-Contentsquare.xlsx"          # KPI mode
    python export_qa.py "New dashboard-08_15_2026-Contentsquare.xlsx" funnel        # funnel mode
"""
import sys
import pandas as pd


class ExportQAError(Exception):
    pass


def read_metric(df: pd.DataFrame, label: str, label_col: int = 0, value_col: int = 1):
    """Find `label` in label_col and return the adjacent value.

    Raises if the label is missing or ambiguous. An ambiguous label usually
    means the export contains both a KPI row and a chart-header row with the
    same text; in that case, narrow the search or slice the widget block first.
    """
    matches = df.index[df[label_col].astype(str).str.strip().eq(label)]
    if len(matches) == 0:
        raise ExportQAError(f"Label not found: {label!r}. Layout may have changed.")
    if len(matches) > 1:
        raise ExportQAError(
            f"Label {label!r} matches {len(matches)} rows ({list(matches)}). "
            "Refusing to guess; disambiguate before extracting."
        )
    value = df.loc[matches[0], value_col]
    if pd.isna(value):
        raise ExportQAError(f"Label {label!r} found but adjacent value is empty.")
    return value


def qa_kpi_export(path: str) -> dict:
    df = pd.read_excel(path, sheet_name="Dashboard", header=None)
    metrics = {
        "sessions": read_metric(df, "Number of sessions"),
        "bounce_rate": read_metric(df, "Bounce rate"),
    }
    # Sanity bounds: fail loudly on impossible values
    if not (0 <= float(metrics["bounce_rate"]) <= 100):
        raise ExportQAError(f"Bounce rate out of range: {metrics['bounce_rate']}")
    if float(metrics["sessions"]) < 0 or float(metrics["sessions"]) % 1 != 0:
        raise ExportQAError(f"Session count not a non-negative integer: {metrics['sessions']}")
    return metrics


def qa_funnel_export(path: str) -> "pd.DataFrame":
    """Validate a Contentsquare funnel export against its own arithmetic.

    Reads the Step rows (Step 0 - Homepage, Step 1 - ..., etc.), then:
      1. asserts session counts never increase down the funnel,
      2. recomputes step conversion and drop-off from the session counts,
      3. compares the recomputed values to the export's own columns.
    Any disagreement means the export was misread or the tool's definition
    differs from yours; either way, stop before quoting the numbers.
    """
    df = pd.read_excel(path, sheet_name="Dashboard", header=None)
    steps = df[df[0].astype(str).str.startswith("Step ")].iloc[:, :5].copy()
    if steps.empty:
        raise ExportQAError("No 'Step ' rows found. Funnel layout may have changed.")
    steps.columns = ["step", "sessions", "conv_rate", "dropoff_sessions", "dropoff_rate"]
    steps["sessions"] = pd.to_numeric(steps["sessions"])

    sessions = steps["sessions"].tolist()
    for i in range(1, len(sessions)):
        if sessions[i] > sessions[i - 1]:
            raise ExportQAError(
                f"Sessions increase at {steps.iloc[i]['step']!r} "
                f"({sessions[i-1]} -> {sessions[i]}). A funnel cannot gain sessions."
            )
        expected_conv = round(sessions[i] / sessions[i - 1] * 100, 2) if sessions[i - 1] else 0.0
        reported_conv = round(float(steps.iloc[i]["conv_rate"]), 2)
        if abs(expected_conv - reported_conv) > 0.1:
            raise ExportQAError(
                f"Conversion mismatch at {steps.iloc[i]['step']!r}: "
                f"recomputed {expected_conv}% vs export {reported_conv}%."
            )
        expected_drop = sessions[i - 1] - sessions[i]
        reported_drop = pd.to_numeric(steps.iloc[i]["dropoff_sessions"], errors="coerce")
        if pd.notna(reported_drop) and int(reported_drop) != expected_drop:
            raise ExportQAError(
                f"Drop-off mismatch at {steps.iloc[i]['step']!r}: "
                f"recomputed {expected_drop} vs export {int(reported_drop)}."
            )
    return steps



if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    mode = sys.argv[2] if len(sys.argv) > 2 else "kpi"
    try:
        if mode == "funnel":
            steps = qa_funnel_export(sys.argv[1])
            print(steps.to_string(index=False))
            print("Funnel export QA passed: sessions monotonic, conversion and drop-off recompute correctly.")
        else:
            result = qa_kpi_export(sys.argv[1])
            for k, v in result.items():
                print(f"{k}: {v}")
            print("KPI export QA passed.")
    except ExportQAError as e:
        print(f"EXPORT QA FAILED: {e}")
        sys.exit(2)
