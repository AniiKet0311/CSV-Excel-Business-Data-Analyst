
import pandas as pd
import pytest
import json
import subprocess
import sys

from scripts.profile_dataset import profile_dataset
from pathlib import Path


def test_profile_csv_detects_dataset_structure_and_quality(tmp_path):
    csv_file = tmp_path / "dirty_sales.csv"

    csv_file.write_text(
        "Order ID,Product,Revenue,Region\n"
        "ORD001,\u00a0Laptop\u00a0,100,West\n"
        "ORD001,Laptop,100,West\n"
        "ORD002,unknown,200,East\n"
        "ORD003,Mouse,300,West\n"
        "ORD003,Mouse,300,West\n",
        encoding="utf-8",
    )

    result = profile_dataset(csv_file)

    assert result["file_name"] == "dirty_sales.csv"
    assert result["rows"] == 5
    assert result["columns"] == 4

    assert result["exact_duplicate_rows"] == 1
    assert result["normalized_duplicate_rows"] == 1

    assert result["column_profiles"]["Product"]["missing_values"] == 1
    assert result["column_profiles"]["Revenue"]["missing_values"] == 0

    revenue = result["numeric_summary"]["Revenue"]

    assert revenue["count"] == 5
    assert revenue["sum"] == 1000
    assert revenue["min"] == 100
    assert revenue["max"] == 300
    assert revenue["mean"] == 200
    assert revenue["median"] == 200

    assert any(
        "missing" in warning.lower()
        for warning in result["warnings"]
    )


def test_profile_xlsx_file(tmp_path):
    excel_file = tmp_path / "sales.xlsx"

    df = pd.DataFrame({
        "Product": ["Laptop", "Mouse", "Keyboard"],
        "Revenue": [1000, 500, 300],
    })

    df.to_excel(excel_file, index=False)

    result = profile_dataset(excel_file)

    assert result["file_name"] == "sales.xlsx"
    assert result["rows"] == 3
    assert result["columns"] == 2
    assert result["numeric_summary"]["Revenue"]["sum"] == 1800


def test_profile_rejects_unsupported_file_format(tmp_path):
    file_path = tmp_path / "sales.txt"
    file_path.write_text("sample data", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        profile_dataset(file_path)


def test_profile_rejects_missing_file():
    with pytest.raises(FileNotFoundError):
        profile_dataset("missing_dataset.csv")

def test_profile_script_runs_from_command_line(tmp_path):
    csv_file = tmp_path / "sales.csv"
    csv_file.write_text(
        "Product,Revenue\n"
        "Laptop,1000\n"
        "Mouse,500\n",
        encoding="utf-8",
    )

    script_path = (
        Path(__file__).resolve().parents[1]
        / "scripts"
        / "profile_dataset.py"
    )

    result = subprocess.run(
        [sys.executable, str(script_path), str(csv_file)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0

    report = json.loads(result.stdout)

    assert report["rows"] == 2
    assert report["columns"] == 2
    assert report["numeric_summary"]["Revenue"]["sum"] == 1500
