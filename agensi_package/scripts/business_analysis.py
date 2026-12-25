import argparse
import json
import sys
from pathlib import Path

import pandas as pd


def _load_dataset(file_path: Path) -> pd.DataFrame:
    suffix = file_path.suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(file_path)

    if suffix == ".xlsx":
        return pd.read_excel(file_path, engine="openpyxl")

    raise ValueError(
        f"Unsupported file format: {suffix}. "
        "Supported formats are CSV and XLSX."
    )


def _find_column(df: pd.DataFrame, candidates: list[str]):
    normalized_columns = {
        str(column).strip().casefold(): column
        for column in df.columns
    }

    for candidate in candidates:
        column = normalized_columns.get(candidate.casefold())

        if column is not None:
            return column

    return None


def _numeric_series(df: pd.DataFrame, column) -> pd.Series:
    return pd.to_numeric(
        df[column],
        errors="coerce",
    ).fillna(0)


def analyze_business_data(file_path: str | Path) -> dict:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    if not path.is_file():
        raise ValueError(f"Dataset path is not a file: {path}")

    if path.suffix.lower() not in {".csv", ".xlsx"}:
        raise ValueError(
            f"Unsupported file format: {path.suffix}. "
            "Supported formats are CSV and XLSX."
        )

    df = _load_dataset(path)

    if df.empty:
        raise ValueError("The dataset contains no data rows.")

    warnings = []

    revenue_column = _find_column(
        df,
        ["revenue", "sales", "total sales", "sales amount"],
    )

    profit_column = _find_column(
        df,
        ["profit", "net profit", "total profit"],
    )

    order_column = _find_column(
        df,
        ["order id", "order_id", "order number", "invoice id"],
    )

    product_column = _find_column(
        df,
        ["product", "product name", "item", "item name"],
    )

    region_column = _find_column(
        df,
        ["region", "area", "territory"],
    )

    category_column = _find_column(
        df,
        ["category", "product category"],
    )

    result = {
        "file_name": path.name,
        "total_rows": int(len(df)),
        "total_revenue": None,
        "total_profit": None,
        "profit_margin_percentage": None,
        "total_orders": None,
        "top_products": [],
        "revenue_by_region": {},
        "revenue_by_category": {},
        "warnings": warnings,
    }

    if revenue_column is None:
        warnings.append(
            "Revenue analysis unavailable: no recognized revenue column."
        )
        return result

    revenue = _numeric_series(df, revenue_column)
    total_revenue = float(revenue.sum())

    result["total_revenue"] = round(total_revenue, 2)

    if profit_column is not None:
        profit = _numeric_series(df, profit_column)
        total_profit = float(profit.sum())

        result["total_profit"] = round(total_profit, 2)

        if total_revenue != 0:
            result["profit_margin_percentage"] = round(
                (total_profit / total_revenue) * 100,
                2,
            )
        else:
            warnings.append(
                "Profit margin unavailable because total revenue is zero."
            )
    else:
        warnings.append(
            "Profit analysis unavailable: no recognized profit column."
        )

    if order_column is not None:
        valid_orders = (
            df[order_column]
            .astype("string")
            .str.strip()
        )

        valid_orders = valid_orders[
            valid_orders.notna() & valid_orders.ne("")
        ]

        result["total_orders"] = int(valid_orders.nunique())
    else:
        warnings.append(
            "Order analysis unavailable: no recognized order ID column."
        )

    if product_column is not None:
        product_data = pd.DataFrame({
            "product": df[product_column],
            "revenue": revenue,
        })

        product_data["product"] = (
            product_data["product"].astype("string").str.strip()
        )

        product_data = product_data[
            product_data["product"].notna()
            & product_data["product"].ne("")
        ]

        top_products = (
            product_data
            .groupby("product", as_index=False)["revenue"]
            .sum()
            .sort_values("revenue", ascending=False)
            .head(5)
        )

        result["top_products"] = [
            {
                "product": str(row["product"]),
                "revenue": round(float(row["revenue"]), 2),
            }
            for _, row in top_products.iterrows()
        ]
    else:
        warnings.append(
            "Product analysis unavailable: no recognized product column."
        )

    if region_column is not None:
        region_data = pd.DataFrame({
            "region": df[region_column],
            "revenue": revenue,
        })

        region_data["region"] = (
            region_data["region"].astype("string").str.strip()
        )

        region_data = region_data[
            region_data["region"].notna()
            & region_data["region"].ne("")
        ]

        region_summary = (
            region_data
            .groupby("region")["revenue"]
            .sum()
            .sort_values(ascending=False)
        )

        result["revenue_by_region"] = {
            str(region): round(float(amount), 2)
            for region, amount in region_summary.items()
        }

    if category_column is not None:
        category_data = pd.DataFrame({
            "category": df[category_column],
            "revenue": revenue,
        })

        category_data["category"] = (
            category_data["category"].astype("string").str.strip()
        )

        category_data = category_data[
            category_data["category"].notna()
            & category_data["category"].ne("")
        ]

        category_summary = (
            category_data
            .groupby("category")["revenue"]
            .sum()
            .sort_values(ascending=False)
        )

        result["revenue_by_category"] = {
            str(category): round(float(amount), 2)
            for category, amount in category_summary.items()
        }

    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Calculate business metrics from a CSV or XLSX dataset."
    )

    parser.add_argument(
        "input_file",
        help="Input CSV or XLSX dataset.",
    )

    parser.add_argument(
        "--output",
        help="Optional JSON output file.",
    )

    args = parser.parse_args()

    try:
        result = analyze_business_data(args.input_file)
        output_json = json.dumps(result, indent=2, ensure_ascii=False)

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