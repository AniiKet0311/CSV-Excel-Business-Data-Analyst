
import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.business_analysis import analyze_business_data


def test_analyze_business_data_calculates_business_metrics(tmp_path):
    input_file = tmp_path / "sales.csv"

    input_file.write_text(
        "Order ID,Product,Category,Region,Revenue,Profit\n"
        "ORD001,Laptop,Electronics,West,600,150\n"
        "ORD001,Laptop,Electronics,West,400,100\n"
        "ORD002,Mouse,Accessories,East,300,50\n"
        "ORD003,Mouse,Accessories,West,200,50\n",
        encoding="utf-8",
    )

    result = analyze_business_data(input_file)

    assert result["total_revenue"] == 1500
    assert result["total_profit"] == 350
    assert result["profit_margin_percentage"] == 23.33
    assert result["total_orders"] == 3

    assert result["top_products"][0]["product"] == "Laptop"
    assert result["top_products"][0]["revenue"] == 1000

    assert result["revenue_by_region"]["West"] == 1200
    assert result["revenue_by_region"]["East"] == 300


def test_analysis_does_not_invent_unavailable_metrics(tmp_path):
    input_file = tmp_path / "products.csv"

    input_file.write_text(
        "Product,Revenue\n"
        "Laptop,1000\n"
        "Mouse,500\n",
        encoding="utf-8",
    )

    result = analyze_business_data(input_file)

    assert result["total_revenue"] == 1500
    assert result["total_profit"] is None
    assert result["profit_margin_percentage"] is None
    assert result["total_orders"] is None

    assert result["top_products"][0]["product"] == "Laptop"

    assert any(
        "profit" in warning.lower()
        for warning in result["warnings"]
    )


def test_analysis_supports_xlsx(tmp_path):
    import pandas as pd

    input_file = tmp_path / "sales.xlsx"

    pd.DataFrame({
        "Product": ["Laptop", "Mouse"],
        "Revenue": [1000, 500],
        "Profit": [200, 100],
    }).to_excel(input_file, index=False)

    result = analyze_business_data(input_file)

    assert result["total_revenue"] == 1500
    assert result["total_profit"] == 300
    assert result["profit_margin_percentage"] == 20.0


def test_analysis_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        analyze_business_data(tmp_path / "missing.csv")


def test_analysis_rejects_unsupported_format(tmp_path):
    input_file = tmp_path / "sales.txt"
    input_file.write_text("sample data", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        analyze_business_data(input_file)
