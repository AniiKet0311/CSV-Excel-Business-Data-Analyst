import argparse
import json
import re
import sys
from pathlib import Path


def _format_number(value) -> str:
    return f"{float(value):,.2f}".rstrip("0").rstrip(".")


def answer_business_question(question: str, analysis: dict) -> dict:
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

    if any(term in normalized_question for term in forecasting_terms):
        return response(
            "Future predictions are not currently supported. "
            "This engine provides analysis based on existing dataset records.",
            "unsupported",
        )

    # Revenue questions
    if any(term in normalized_question for term in [
        "revenue", "sales", "turnover",
    ]):
        value = analysis.get("total_revenue")

        if value is None:
            return response(
                "Revenue information is unavailable in this dataset.",
                "unavailable",
            )

        if any(term in normalized_question for term in [
            "highest", "top", "best", "which product", "top product",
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
        "order", "orders", "invoice",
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
        "region", "area", "territory",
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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Answer business questions using an analysis JSON file."
    )

    parser.add_argument(
        "--analysis",
        required=True,
        help="Path to the business analysis JSON file.",
    )

    parser.add_argument(
        "--question",
        required=True,
        help="Business question to answer.",
    )

    parser.add_argument(
        "--output",
        help="Optional JSON output file.",
    )

    args = parser.parse_args()

    try:
        analysis_path = Path(args.analysis)

        if not analysis_path.exists() or not analysis_path.is_file():
            raise FileNotFoundError(
                f"Analysis file not found: {analysis_path}"
            )

        if analysis_path.suffix.lower() != ".json":
            raise ValueError("Analysis input must be a JSON file.")

        analysis = json.loads(
            analysis_path.read_text(encoding="utf-8")
        )

        result = answer_business_question(
            args.question,
            analysis,
        )

        output_json = json.dumps(
            result,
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
                raise ValueError("Output file must use the .json extension.")

            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(output_json, encoding="utf-8")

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