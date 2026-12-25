
import pytest

from scripts.business_qa import answer_business_question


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


def test_answers_total_revenue_question():
    result = answer_business_question(
        "What is my total revenue?",
        SAMPLE_ANALYSIS,
    )

    assert "1,500" in result["answer"]
    assert result["status"] == "answered"


def test_answers_total_profit_question():
    result = answer_business_question(
        "How much profit did I make?",
        SAMPLE_ANALYSIS,
    )

    assert "350" in result["answer"]
    assert result["status"] == "answered"


def test_answers_top_product_question():
    result = answer_business_question(
        "Which product generated the highest revenue?",
        SAMPLE_ANALYSIS,
    )

    assert "Laptop" in result["answer"]
    assert "1,000" in result["answer"]
    assert result["status"] == "answered"


def test_answers_best_region_question():
    result = answer_business_question(
        "Which region performed best?",
        SAMPLE_ANALYSIS,
    )

    assert "West" in result["answer"]
    assert result["status"] == "answered"


def test_answers_order_count_question():
    result = answer_business_question(
        "How many orders do I have?",
        SAMPLE_ANALYSIS,
    )

    assert "3" in result["answer"]
    assert result["status"] == "answered"


def test_unavailable_metric_is_not_invented():
    analysis = SAMPLE_ANALYSIS.copy()
    analysis["total_profit"] = None
    analysis["profit_margin_percentage"] = None

    result = answer_business_question(
        "What is my total profit?",
        analysis,
    )

    assert result["status"] == "unavailable"
    assert "unavailable" in result["answer"].lower()


def test_handles_unsupported_question():
    result = answer_business_question(
        "What will my sales be next year?",
        SAMPLE_ANALYSIS,
    )

    assert result["status"] == "unsupported"
    assert result["answer"]


def test_rejects_empty_question():
    with pytest.raises(ValueError, match="question cannot be empty"):
        answer_business_question("", SAMPLE_ANALYSIS)
