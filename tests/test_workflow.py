
from pathlib import Path

import pandas as pd
import pytest

from scripts.run_analysis import run_analysis


@pytest.fixture
def sample_dataset(tmp_path):
    file_path = tmp_path / "sales.csv"

    df = pd.DataFrame({
        "Order ID": ["ORD001", "ORD002", "ORD003", "ORD004"],
        "Product": ["Laptop", "Mouse", "Laptop", "Keyboard"],
        "Revenue": [50000, 1000, 45000, 2000],
        "Profit": [10000, 300, 9000, 500],
    })

    df.to_csv(file_path, index=False)
    return file_path


def test_complete_analysis_workflow(sample_dataset):
    result = run_analysis(sample_dataset)

    assert result["status"] == "success"
    assert result["profile"] is not None
    assert result["analysis"]["total_revenue"] == 98000
    assert result["analysis"]["total_orders"] == 4
    assert result["report"]["status"] == "success"
    assert result["cleaning"] is None


def test_workflow_with_cleaning(sample_dataset, tmp_path):
    cleaned_file = tmp_path / "cleaned_sales.csv"

    result = run_analysis(
        sample_dataset,
        clean=True,
        clean_output_file=cleaned_file,
    )

    assert result["status"] == "success"
    assert result["cleaning"]["status"] == "success"
    assert cleaned_file.exists()
    assert sample_dataset.exists()
    assert result["analysis"]["total_revenue"] == 98000


def test_cleaning_requires_output_path(sample_dataset):
    with pytest.raises(ValueError):
        run_analysis(sample_dataset, clean=True)


def test_workflow_rejects_missing_file(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises((FileNotFoundError, ValueError)):
        run_analysis(missing_file)


def test_workflow_supports_json_report(sample_dataset):
    result = run_analysis(
        sample_dataset,
        report_format="json",
    )

    assert result["status"] == "success"
    assert result["report"]["format"] == "json"
