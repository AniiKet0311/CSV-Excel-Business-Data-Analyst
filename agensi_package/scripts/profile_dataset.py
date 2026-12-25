from pathlib import Path
import pandas as pd


MISSING_VALUE_MARKERS = {
    "",
    "n/a",
    "na",
    "null",
    "none",
    "nan",
    "unknown",
    "?",
    "#n/a",
}


def _load_dataset(file_path: Path) -> pd.DataFrame:
    """Load a supported CSV or XLSX dataset."""
    suffix = file_path.suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(file_path)

    if suffix == ".xlsx":
        return pd.read_excel(file_path, engine="openpyxl")

    raise ValueError(
        f"Unsupported file format: {suffix}. "
        "Supported formats are CSV and XLSX."
    )


def _missing_mask(series: pd.Series) -> pd.Series:
    """Identify actual nulls and common text missing-value markers."""
    normalized = (
        series.astype("string")
        .str.strip()
        .str.casefold()
    )

    return series.isna() | normalized.isin(MISSING_VALUE_MARKERS)


def _normalize_for_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize text values before checking for duplicate rows."""
    normalized_df = df.copy()

    for column in normalized_df.columns:
        normalized_df[column] = normalized_df[column].map(
            lambda value: (
                value.strip().casefold()
                if isinstance(value, str)
                else value
            )
        )

    return normalized_df


def _build_column_profiles(df: pd.DataFrame) -> dict:
    """Generate a quality profile for every column."""
    profiles = {}

    for column in df.columns:
        series = df[column]
        missing_count = int(_missing_mask(series).sum())

        profiles[str(column)] = {
            "data_type": str(series.dtype),
            "missing_values": missing_count,
            "missing_percentage": round(
                (missing_count / len(df)) * 100, 2
            ) if len(df) else 0.0,
            "unique_values": int(series.nunique(dropna=True)),
        }

    return profiles


def _build_numeric_summary(df: pd.DataFrame) -> dict:
    """Calculate descriptive statistics for numeric columns."""
    summaries = {}

    for column in df.select_dtypes(include="number").columns:
        series = df[column].dropna()

        if series.empty:
            continue

        summaries[str(column)] = {
            "count": int(series.count()),
            "sum": float(series.sum()),
            "min": float(series.min()),
            "max": float(series.max()),
            "mean": float(series.mean()),
            "median": float(series.median()),
        }

    return summaries


def profile_dataset(file_path: str | Path) -> dict:
    """
    Profile a CSV or XLSX dataset without modifying the source file.

    Returns dataset dimensions, column quality information,
    duplicate counts, numerical statistics and warnings.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    if not path.is_file():
        raise ValueError(f"Dataset path is not a file: {path}")

    df = _load_dataset(path)

    exact_duplicates = int(df.duplicated().sum())

    normalized_df = _normalize_for_duplicates(df)
    normalized_duplicates = int(normalized_df.duplicated().sum())

    additional_normalized_duplicates = max(
        0,
        normalized_duplicates - exact_duplicates,
    )

    column_profiles = _build_column_profiles(df)
    numeric_summary = _build_numeric_summary(df)

    warnings = []

    if df.empty:
        warnings.append("The dataset contains no data rows.")

    if len(df.columns) == 0:
        warnings.append("The dataset contains no columns.")

    missing_columns = [
        column
        for column, profile in column_profiles.items()
        if profile["missing_values"] > 0
    ]

    if missing_columns:
        warnings.append(
            "Missing values detected in: "
            + ", ".join(missing_columns)
        )

    if exact_duplicates > 0:
        warnings.append(
            f"{exact_duplicates} exact duplicate row(s) detected."
        )

    if additional_normalized_duplicates > 0:
        warnings.append(
            f"{additional_normalized_duplicates} additional "
            "duplicate row(s) detected after text normalization."
        )

    return {
        "file_name": path.name,
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": [str(column) for column in df.columns],
        "column_profiles": column_profiles,
        "exact_duplicate_rows": exact_duplicates,
        "normalized_duplicate_rows": additional_normalized_duplicates,
        "total_missing_values": sum(
            profile["missing_values"]
            for profile in column_profiles.values()
        ),
        "numeric_summary": numeric_summary,
        "warnings": warnings,
    }



import argparse
import json
import sys


def main() -> int:
    """Run the dataset profiler from the command line."""

    parser = argparse.ArgumentParser(
        description="Profile a CSV or XLSX dataset."
    )

    parser.add_argument(
        "file",
        help="Path to the CSV or XLSX dataset.",
    )

    parser.add_argument(
        "--output",
        help="Optional JSON output file.",
    )

    args = parser.parse_args()

    try:
        report = profile_dataset(args.file)

        output_json = json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
        )

        if args.output:
            output_path = Path(args.output)

            if output_path.exists():
                raise FileExistsError(
                    f"Output file already exists: {output_path}"
                )

            if output_path.suffix.lower() != ".json":
                raise ValueError(
                    "Output file must use the .json extension."
                )

            output_path.parent.mkdir(parents=True, exist_ok=True)

            output_path.write_text(
                output_json,
                encoding="utf-8",
            )

        print(output_json)
        return 0

    except Exception as exc:
        print(
            json.dumps({
                "status": "error",
                "error": str(exc),
            }, indent=2),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())