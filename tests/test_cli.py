
import json

import pandas as pd

from scripts.cli import main


def test_cli_generates_markdown_report(tmp_path, monkeypatch):
    dataset = tmp_path / "sales.csv"
    report = tmp_path / "report.md"

    pd.DataFrame({
        "Order ID": ["O1", "O2"],
        "Product": ["Laptop", "Mouse"],
        "Revenue": [50000, 1000],
        "Profit": [10000, 300],
    }).to_csv(dataset, index=False)

    monkeypatch.setattr(
        "sys.argv",
        [
            "cli",
            str(dataset),
            "--output",
            str(report),
        ],
    )

    assert main() == 0
    assert report.exists()
    assert "Business Performance" in report.read_text(
        encoding="utf-8"
    )


def test_cli_generates_json_report(tmp_path, monkeypatch):
    dataset = tmp_path / "sales.csv"
    report = tmp_path / "report.json"

    pd.DataFrame({
        "Order ID": ["O1", "O2"],
        "Product": ["Laptop", "Mouse"],
        "Revenue": [50000, 1000],
        "Profit": [10000, 300],
    }).to_csv(dataset, index=False)

    monkeypatch.setattr(
        "sys.argv",
        [
            "cli",
            str(dataset),
            "--format",
            "json",
            "--output",
            str(report),
        ],
    )

    assert main() == 0

    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["business_metrics"]["total_revenue"] == 51000


def test_cli_answers_business_question(tmp_path, monkeypatch, capsys):
    dataset = tmp_path / "sales.csv"

    pd.DataFrame({
        "Order ID": ["O1", "O2"],
        "Product": ["Laptop", "Mouse"],
        "Revenue": [50000, 1000],
        "Profit": [10000, 300],
    }).to_csv(dataset, index=False)

    monkeypatch.setattr(
        "sys.argv",
        [
            "cli",
            str(dataset),
            "--question",
            "What is the total revenue?",
        ],
    )

    assert main() == 0

    output = capsys.readouterr().out
    assert "51,000" in output
    assert "Business Question" in output


def test_cli_supports_cleaning(tmp_path, monkeypatch):
    dataset = tmp_path / "sales.csv"
    cleaned = tmp_path / "cleaned.csv"

    pd.DataFrame({
        "Order ID": ["O1", "O1", "O2"],
        "Product": ["Laptop", "Laptop", "Mouse"],
        "Revenue": [50000, 50000, 1000],
        "Profit": [10000, 10000, 300],
    }).to_csv(dataset, index=False)

    monkeypatch.setattr(
        "sys.argv",
        [
            "cli",
            str(dataset),
            "--clean",
            "--clean-output",
            str(cleaned),
        ],
    )

    assert main() == 0
    assert cleaned.exists()
    assert dataset.exists()


def test_cli_rejects_missing_dataset(tmp_path, monkeypatch):
    missing = tmp_path / "missing.csv"

    monkeypatch.setattr(
        "sys.argv",
        ["cli", str(missing)],
    )

    assert main() == 1
