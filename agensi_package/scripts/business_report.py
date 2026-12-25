import argparse
import json
import sys
from pathlib import Path


def _format_number(value) -> str:
    return f"{float(value):,.2f}".rstrip("0").rstrip(".")


def _format_metric(value, suffix="") -> str:
    if value is None:
        return "Not available"

    return f"{_format_number(value)}{suffix}"


def _build_markdown_report(profile: dict, analysis: dict) -> str:
    lines = [
        "# Business Analysis Report",
        "",
        "## 1. Dataset Overview",
        "",
        f"- **File:** {profile.get('file_name', 'Not available')}",
        f"- **Rows:** {profile.get('rows', 'Not available')}",
        f"- **Columns:** {profile.get('columns', 'Not available')}",
        f"- **Missing values:** {profile.get('total_missing_values', 'Not available')}",
        f"- **Exact duplicate rows:** {profile.get('exact_duplicate_rows', 'Not available')}",
        f"- **Normalized duplicate rows:** {profile.get('normalized_duplicate_rows', 'Not available')}",
        "",
        "## 2. Business Performance",
        "",
        f"- **Total Revenue:** {_format_metric(analysis.get('total_revenue'))}",
        f"- **Total Profit:** {_format_metric(analysis.get('total_profit'))}",
        f"- **Profit Margin:** {_format_metric(analysis.get('profit_margin_percentage'), '%')}",
        f"- **Unique Orders:** {_format_metric(analysis.get('total_orders'))}",
        "",
        "## 3. Top Products",
        "",
    ]

    top_products = analysis.get("top_products", [])

    if top_products:
        lines.extend([
            "| Product | Revenue |",
            "|---|---:|",
        ])

        for product in top_products:
            lines.append(
                f"| {product.get('product', 'Unknown')} "
                f"| {_format_metric(product.get('revenue'))} |"
            )
    else:
        lines.append("Product performance information is not available.")

    lines.extend([
        "",
        "## 4. Regional Performance",
        "",
    ])

    regions = analysis.get("revenue_by_region", {})

    if regions:
        lines.extend([
            "| Region | Revenue |",
            "|---|---:|",
        ])

        for region, revenue in regions.items():
            lines.append(
                f"| {region} | {_format_metric(revenue)} |"
            )
    else:
        lines.append("Regional performance information is not available.")

    lines.extend([
        "",
        "## 5. Category Performance",
        "",
    ])

    categories = analysis.get("revenue_by_category", {})

    if categories:
        lines.extend([
            "| Category | Revenue |",
            "|---|---:|",
        ])

        for category, revenue in categories.items():
            lines.append(
                f"| {category} | {_format_metric(revenue)} |"
            )
    else:
        lines.append("Category performance information is not available.")

    lines.extend([
        "",
        "## 6. Data Quality",
        "",
    ])

    warnings = list(profile.get("warnings", []))
    warnings.extend(analysis.get("warnings", []))

    if warnings:
        for warning in dict.fromkeys(warnings):
            lines.append(f"- {warning}")
    else:
        lines.append("No data quality warnings were reported.")

    lines.extend([
        "",
        "---",
        "Report generated from the supplied dataset and calculated metrics.",
    ])

    return "\n".join(lines)


def generate_business_report(
    profile: dict,
    analysis: dict,
    output_format: str = "markdown",
) -> dict:

    if not isinstance(profile, dict):
        raise ValueError("profile must be a dictionary")

    if not isinstance(analysis, dict):
        raise ValueError("analysis must be a dictionary")

    if not isinstance(output_format, str):
        raise ValueError("output_format must be a string")

    normalized_format = output_format.strip().lower()

    if normalized_format not in {"markdown", "json"}:
        raise ValueError(
            f"Unsupported report format: {output_format}. "
            "Supported formats are markdown and json."
        )

    report_data = {
        "dataset": {
            "file_name": profile.get("file_name"),
            "rows": profile.get("rows"),
            "columns": profile.get("columns"),
            "missing_values": profile.get("total_missing_values"),
            "exact_duplicate_rows": profile.get("exact_duplicate_rows"),
            "normalized_duplicate_rows": profile.get(
                "normalized_duplicate_rows"
            ),
        },
        "business_metrics": {
            "total_revenue": analysis.get("total_revenue"),
            "total_profit": analysis.get("total_profit"),
            "profit_margin_percentage": analysis.get(
                "profit_margin_percentage"
            ),
            "total_orders": analysis.get("total_orders"),
        },
        "top_products": analysis.get("top_products", []),
        "revenue_by_region": analysis.get("revenue_by_region", {}),
        "revenue_by_category": analysis.get(
            "revenue_by_category", {}
        ),
        "warnings": list(dict.fromkeys(
            list(profile.get("warnings", []))
            + list(analysis.get("warnings", []))
        )),
    }

    if normalized_format == "markdown":
        content = _build_markdown_report(profile, analysis)
    else:
        content = json.dumps(
            report_data,
            indent=2,
            ensure_ascii=False,
        )

    return {
        "status": "success",
        "format": normalized_format,
        "content": content,
        "report_data": report_data,
    }


def _load_json_file(file_path: str) -> dict:
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    if path.suffix.lower() != ".json":
        raise ValueError(f"Input must be a JSON file: {path}")

    data = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(data, dict):
        raise ValueError(f"JSON input must contain an object: {path}")

    return data


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Markdown or JSON business reports."
    )

    parser.add_argument(
        "--profile",
        required=True,
        help="Path to the dataset profile JSON file.",
    )

    parser.add_argument(
        "--analysis",
        required=True,
        help="Path to the business analysis JSON file.",
    )

    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Report format (default: markdown).",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output report file.",
    )

    args = parser.parse_args()

    try:
        profile = _load_json_file(args.profile)
        analysis = _load_json_file(args.analysis)

        expected_suffix = ".md" if args.format == "markdown" else ".json"
        output_path = Path(args.output)

        if output_path.suffix.lower() != expected_suffix:
            raise ValueError(
                f"{args.format} reports must use the {expected_suffix} extension."
            )

        if output_path.exists():
            raise FileExistsError(
                f"Output file already exists: {output_path}"
            )

        result = generate_business_report(
            profile,
            analysis,
            args.format,
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            result["content"],
            encoding="utf-8",
        )

        print(json.dumps({
            "status": result["status"],
            "format": result["format"],
            "output_file": str(output_path),
        }, indent=2))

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