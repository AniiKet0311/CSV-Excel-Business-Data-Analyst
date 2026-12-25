
import json

import pytest

from scripts.business_report import generate_business_report


SAMPLE_PROFILE = {
    "file_name": "sales.csv",
    "rows": 4,
    "columns": 6,
    "column_names": [
        "Order ID",
        "Product",
        "Category",
        "Region",
        "Revenue",
        "Profit",
    ],
    "exact_duplicate_rows": 0,
    "normalized_duplicate_rows": 0,
    "total_missing_values": 0,
    "warnings": [],
}


SAMPLE_ANALYSIS = {
    "file_name": "sales.csv",
    "total_rows": 4,
    "total_revenue": 1500.0,
    "total_profit": 350.0,
    "profit_margin_percentage": 23.33,
    "total_orders": 3,
    "top_products": [
        {"product": "Laptop", "revenue": 1000.0},
        {"product": "Mouse", "revenue": 500.0},
    ],
    "revenue_by_region": {
        "West": 1200.0,
        "East": 300.0,
    },
    "revenue_by_category": {
        "Electronics": 1000.0,
        "Accessories": 500.0,
    },
    "warnings": [],
}


def test_generates_markdown_business_report():
    result = generate_business_report(
        SAMPLE_PROFILE,
        SAMPLE_ANALYSIS,
        output_format="markdown",
    )

    assert result["status"] == "success"
    assert "# Business Analysis Report" in result["content"]
    assert "1,500" in result["content"]
    assert "Laptop" in result["content"]
    assert "West" in result["content"]


def test_generates_json_business_report():
    result = generate_business_report(
        SAMPLE_PROFILE,
        SAMPLE_ANALYSIS,
        output_format="json",
    )

    report = json.loads(result["content"])

    assert result["status"] == "success"
    assert report["dataset"]["file_name"] == "sales.csv"
    assert report["business_metrics"]["total_revenue"] == 1500.0
    assert report["business_metrics"]["total_profit"] == 350.0


def test_report_includes_data_quality_warnings():
    profile = SAMPLE_PROFILE.copy()
    profile["warnings"] = [
        "Missing values detected in: Product"
    ]

    result = generate_business_report(
        profile,
        SAMPLE_ANALYSIS,
        output_format="markdown",
    )

    assert "Data Quality" in result["content"]
    assert "Missing values detected" in result["content"]


def test_report_handles_unavailable_metrics():
    analysis = SAMPLE_ANALYSIS.copy()
    analysis["total_profit"] = None
    analysis["profit_margin_percentage"] = None
    analysis["total_orders"] = None

    result = generate_business_report(
        SAMPLE_PROFILE,
        analysis,
        output_format="markdown",
    )

    assert "Not available" in result["content"]


def test_rejects_unsupported_report_format():
    with pytest.raises(ValueError, match="Unsupported report format"):
        generate_business_report(
            SAMPLE_PROFILE,
            SAMPLE_ANALYSIS,
            output_format="pdf",
        )


def test_rejects_invalid_profile():
    with pytest.raises(ValueError, match="profile must be a dictionary"):
        generate_business_report(
            None,
            SAMPLE_ANALYSIS,
            output_format="markdown",
        )


def test_rejects_invalid_analysis():
    with pytest.raises(ValueError, match="analysis must be a dictionary"):
        generate_business_report(
            SAMPLE_PROFILE,
            None,
            output_format="markdown",
        )
