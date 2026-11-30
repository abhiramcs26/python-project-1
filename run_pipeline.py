"""Learning scaffold for the Kerala monsoon project; NOT submission-ready.

Q1-Q2 use the earlier clean_rainfall(input_file, output_dir) interface,
which must be checked against the final committed ingestion.py. The remaining
OOP/Pandas and visualization adapters are not connected. The course requires
independently authored code.
"""
import argparse
from pathlib import Path
import sys


def parse_args():
    parser = argparse.ArgumentParser(description="Kerala monsoon analysis pipeline (integration scaffold)")
    parser.add_argument("--input", type=Path, default=Path("data/raw/Kerala-Rainfall-Historical.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--report-dir", type=Path, default=Path("reports"))
    return parser.parse_args()


def ingest(input_path, output_dir):
    # Provisional interface from our earlier Q1-Q2 discussion. Confirm that
    # the committed module exports this function with these two arguments.
    import csv
    from tempfile import TemporaryDirectory
    from src.ingestion.ingestion import clean_rainfall

    def count_records(path):
        with path.open(newline="", encoding="utf-8-sig") as file:
            reader = csv.reader(file)
            next(reader, None)  # Skip header.
            return sum(1 for row in reader if any(value.strip() for value in row))

    # The historical CSV has one annual record per data row. The counts
    # below assume one output row per accepted input row and no expansion.
    raw_count = count_records(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    # Use a fresh directory so old outputs cannot masquerade as new results.
    with TemporaryDirectory(dir=output_dir) as tmp:
        fresh_dir = Path(tmp)
        clean_rainfall(str(input_path), str(fresh_dir))
        clean = fresh_dir / "clean_kerala_monsoon.csv"
        audit = fresh_dir / "monsoon_ingestion_audit.log"
        for path in (clean, audit):
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"Ingestion did not create {path.name}")
        valid_count = count_records(clean)
        if not 0 < valid_count <= raw_count:
            raise ValueError("Unexpected number of cleaned records.")
        for path in (clean, audit):
            path.replace(output_dir / path.name)
    return valid_count, raw_count - valid_count


def analyze_remaining(clean_path, df):
    # Q3: locate MonsoonEpochAnalyzer in the merged source. Instantiate it,
    # load clean_path, compute_spi(window_years=30), print summary_report().
    # Q7-Q9: call the existing rolling, epoch and melt functions using df.
    # Check their signatures in src/analysis/analyzer.py before wiring them.
    raise NotImplementedError("Connect the team's Q3 and Q7-Q9 APIs here.")


def visualize(df, report_dir):
    # Q10-Q12: import the team's functions from src.visualization.visualizer.
    # Pass df and the requested output paths; generate static figures and HTML.
    raise NotImplementedError("Connect the team's Q10-Q12 visualization API here.")


def analyze_numpy(df):
    # Names confirmed in the Q4-Q6 source supplied during conflict resolution.
    from src.analyzer import (
        comparator, standardize_annual, get_drought_years,
        get_extreme_years, find_peak_anomaly_decade,
        build_design_matrix, fit_june_ols,
    )
    checks = comparator(df)
    print("Seasonal verification:", checks)
    if not all(checks.values()):
        raise ValueError("Q4 totals do not match the clean CSV.")
    years = df["YEAR"].to_numpy(dtype=int)
    scores = standardize_annual(df["ANNUAL"].to_numpy(dtype=float))
    print("Flood years:", sorted(years[scores > 1.5].tolist()))
    print("Drought years:", sorted(get_drought_years(years, scores)))
    extreme = get_extreme_years(years, scores)
    if extreme:
        decade, count = find_peak_anomaly_decade(extreme)
        print(f"Peak anomaly decade: {decade}s ({count} years)")
    else:
        print("No extreme anomaly years")
    b0, b1 = fit_june_ols(build_design_matrix(years), df["JUN"].to_numpy(dtype=float))
    print(f"June OLS: intercept={b0:.4f}, slope={b1:.4f} mm/year, {10*b1:.4f} mm/decade")


def main():
    args = parse_args()
    try:
        import pandas as pd
        if not args.input.is_file():
            raise FileNotFoundError(args.input)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.report_dir / "figures").mkdir(parents=True, exist_ok=True)
        clean_path = args.output_dir / "clean_kerala_monsoon.csv"
        audit_path = args.output_dir / "monsoon_ingestion_audit.log"
        print("[1/4] Validating raw records and exporting cleaned data")
        valid, rejected = ingest(args.input, args.output_dir)
        print(f"Valid: {valid}; rejected: {rejected}")
        if not clean_path.is_file() or not audit_path.is_file():
            raise RuntimeError("Ingestion did not produce the required files.")
        df = pd.read_csv(clean_path).sort_values("YEAR").reset_index(drop=True)
        if df.empty or len(df) != valid:
            raise ValueError("Clean data is empty or the valid record count does not match.")
        print("[2/4] Running NumPy analysis (Q4-Q6)")
        analyze_numpy(df)
        print("[3/4] Running OOP and Pandas analysis (Q3, Q7-Q9)")
        analyze_remaining(clean_path, df)
        print("[4/4] Generating visualizations (Q10-Q12)")
        visualize(df, args.report_dir)
        expected = [args.report_dir / "figures" / name for name in (
            "primary_envelope.png", "correlation_heatmap.png", "distribution_regimes.png")]
        expected.append(args.report_dir / "interactive_dashboard.html")
        for path in expected:
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"Missing or empty artifact: {path}")
        # A fresh output directory is needed to prove these files were generated
        # in this execution rather than left over from an earlier run.
        print("Pipeline completed successfully.")
        return 0
    except Exception as exc:
        print(f"Pipeline failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
