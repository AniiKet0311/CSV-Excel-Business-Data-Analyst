
import argparse
import json
import sys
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


def _clean_text_values(df: pd.DataFrame) -> pd.DataFrame:
    """Trim whitespace and normalize common missing-value markers."""

    cleaned_df = df.copy()

    for column in cleaned_df.columns:
        if (
            pd.api.types.is_object_dtype(cleaned_df[column])
            or pd.api.types.is_string_dtype(cleaned_df[column])
        ):
            cleaned_df[column] = cleaned_df[column].map(
                lambda value: (
                    value.strip() if isinstance(value, str) else value
                )
            )

            cleaned_df[column] = cleaned_df[column].map(
                lambda value: (
                    pd.NA
                    if isinstance(value, str)
                    and value.casefold() in MISSING_VALUE_MARKERS
                    else value
                )
            )

    return cleaned_df


def clean_dataset(
    input_file: str | Path,
    output_file: str | Path,
) -> dict:
    """Clean a dataset and save it separately."""

    source_path = Path(input_file)
    destination_path = Path(output_file)

    if not source_path.exists():
        raise FileNotFoundError(f"Dataset not found: {source_path}")

    if not source_path.is_file():
        raise ValueError(f"Dataset path is not a file: {source_path}")

    if source_path.suffix.lower() not in {".csv", ".xlsx"}:
        raise ValueError(
            f"Unsupported file format: {source_path.suffix}. "
            "Supported formats are CSV and XLSX."
        )

    if destination_path.suffix.lower() != source_path.suffix.lower():
        raise ValueError(
            "Input and output files must have the same format."
        )

    if source_path.resolve() == destination_path.resolve():
        raise ValueError(
            "Output file must be different from the original file."
        )

    if destination_path.exists():
        raise FileExistsError(
            f"Output file already exists: {destination_path}"
        )

    df = _load_dataset(source_path)
    original_rows = len(df)

    cleaned_df = _clean_text_values(df)

    duplicates_removed = int(cleaned_df.duplicated().sum())
    cleaned_df = cleaned_df.drop_duplicates().reset_index(drop=True)

    destination_path.parent.mkdir(parents=True, exist_ok=True)

    if destination_path.suffix.lower() == ".csv":
        cleaned_df.to_csv(destination_path, index=False)
    else:
        cleaned_df.to_excel(
            destination_path,
            index=False,
            engine="openpyxl",
        )

    return {
        "input_file": str(source_path),
        "output_file": str(destination_path),
        "original_rows": int(original_rows),
        "cleaned_rows": int(len(cleaned_df)),
        "duplicates_removed": duplicates_removed,
        "rows_removed": int(original_rows - len(cleaned_df)),
        "columns": int(len(cleaned_df.columns)),
        "total_missing_values": int(cleaned_df.isna().sum().sum()),
        "status": "success",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Clean a CSV or XLSX business dataset."
    )

    parser.add_argument("input_file", help="Input CSV or XLSX file.")
    parser.add_argument("output_file", help="Separate cleaned output file.")

    args = parser.parse_args()

    try:
        result = clean_dataset(
            args.input_file,
            args.output_file,
        )

        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    except Exception as exc:
        print(
            json.dumps({"status": "error", "error": str(exc)}, indent=2),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
