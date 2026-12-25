
import re


def _format_number(value) -> str:
    """Format a numeric value for business-friendly answers."""
    return f"{float(value):,.2f}".rstrip("0").rstrip(".")


def answer_business_question(question: str, analysis: dict) -> dict:
    """
    Answer supported business questions using calculated analysis.

    This module does not generate or estimate missing business metrics.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("question cannot be empty")

    if not isinstance(analysis, dict):
        raise ValueError("analysis must be a dictionary")

    normalized_question = re.sub(
        r"\s+",
        " ",
        question.strip().casefold(),
    )

    def response(answer: str, status: str = "answered") -> dict:
        return {
            "question": question,
            "answer": answer,
            "status": status,
        }

	
    # Reject forecasting questions because this engine
    # currently supports historical business analysis only.
    forecasting_terms = [
        "next year",
        "next month",
        "next week",
        "future",
        "forecast",
        "predict",
        "prediction",
        "will my",
        "will be",
        "expected sales",
    ]

    if any(
        term in normalized_question
        for term in forecasting_terms
    ):
        return response(
            "Future predictions are not currently supported. "
            "This engine provides analysis based on existing dataset 			records.",
            "unsupported",
        )


    # Revenue questions
    if any(term in normalized_question for term in [
        "revenue",
        "sales",
        "turnover",
    ]):
        value = analysis.get("total_revenue")

        if value is None:
            return response(
                "Revenue information is unavailable in this dataset.",
                "unavailable",
            )

        if any(term in normalized_question for term in [
            "highest",
            "top",
            "best",
            "which product",
            "top product",
        ]):
            products = analysis.get("top_products", [])

            if products:
                top_product = products[0]

                return response(
                    f"{top_product['product']} generated the highest "
                    f"revenue of {_format_number(top_product['revenue'])}."
                )

            regions = analysis.get("revenue_by_region", {})

            if regions:
                region, amount = max(
                    regions.items(),
                    key=lambda item: item[1],
                )

                return response(
                    f"{region} generated the highest regional revenue "
                    f"of {_format_number(amount)}."
                )

        return response(
            f"Your total revenue is {_format_number(value)}."
        )

    # Profit margin questions
    if "margin" in normalized_question:
        value = analysis.get("profit_margin_percentage")

        if value is None:
            return response(
                "Profit margin information is unavailable in this dataset.",
                "unavailable",
            )

        return response(
            f"Your overall profit margin is {_format_number(value)}%."
        )

    # Profit questions
    if "profit" in normalized_question:
        value = analysis.get("total_profit")

        if value is None:
            return response(
                "Profit information is unavailable in this dataset.",
                "unavailable",
            )

        return response(
            f"Your total profit is {_format_number(value)}."
        )

    # Order count questions
    if any(term in normalized_question for term in [
        "order",
        "orders",
        "invoice",
    ]):
        value = analysis.get("total_orders")

        if value is None:
            return response(
                "Order information is unavailable because "
                "the dataset does not contain a recognized order ID column.",
                "unavailable",
            )

        return response(
            f"You have {value:,} unique orders."
        )

    # Region questions
    if any(term in normalized_question for term in [
        "region",
        "area",
        "territory",
    ]):
        regions = analysis.get("revenue_by_region", {})

        if not regions:
            return response(
                "Regional revenue information is unavailable in this dataset.",
                "unavailable",
            )

        region, amount = max(
            regions.items(),
            key=lambda item: item[1],
        )

        return response(
            f"{region} is the top-performing region with revenue "
            f"of {_format_number(amount)}."
        )

    # Category questions
    if "categor" in normalized_question:
        categories = analysis.get("revenue_by_category", {})

        if not categories:
            return response(
                "Category revenue information is unavailable in this dataset.",
                "unavailable",
            )

        category, amount = max(
            categories.items(),
            key=lambda item: item[1],
        )

        return response(
            f"{category} is the top-performing category with revenue "
            f"of {_format_number(amount)}."
        )

    return response(
        "I cannot answer this question with the currently supported "
        "business metrics. Try asking about revenue, profit, profit "
        "margin, orders, products, regions, or categories.",
        "unsupported",
    )
