
import pandas as pd
import pytest

from scripts.clean_dataset import clean_dataset


def test_clean_dataset_removes_duplicates_and_cleans_text(tmp_path):
    input_file = tmp_path / "dirty_sales.csv"

    input_file.write_text(
        "Order ID,Product,Revenue,Region\n"
        "ORD001, Laptop ,100, West \n"
        "ORD001,Laptop,100,West\n"
        "ORD002,unknown,200,East\n"
        "ORD003,Mouse,300,West\n",
        encoding="utf-8",
    )

    output_file = tmp_path / "cleaned_sales.csv"

    result = clean_dataset(input_file, output_file)

    cleaned_df = pd.read_csv(output_file)

    assert result["original_rows"] == 4
    assert result["cleaned_rows"] == 3
    assert result["duplicates_removed"] == 1

    assert cleaned_df.loc[0, "Product"] == "Laptop"
    assert cleaned_df.loc[0, "Region"] == "West"

    assert pd.isna(cleaned_df.loc[1, "Product"])

    assert input_file.exists()
    assert result["output_file"] == str(output_file)


def test_clean_dataset_preserves_original_file(tmp_path):
    input_file = tmp_path / "sales.csv"
    original_content = (
        "Product,Revenue\n"
        " Laptop ,1000\n"
        "Mouse,500\n"
    )
    input_file.write_text(original_content, encoding="utf-8")

    output_file = tmp_path / "cleaned_sales.csv"

    clean_dataset(input_file, output_file)

    assert input_file.read_text(encoding="utf-8") == original_content
    assert output_file.exists()


def test_clean_dataset_supports_xlsx(tmp_path):
    input_file = tmp_path / "sales.xlsx"

    pd.DataFrame({
        "Product": [" Laptop ", "Mouse"],
        "Revenue": [1000, 500],
    }).to_excel(input_file, index=False)

    output_file = tmp_path / "cleaned_sales.xlsx"

    result = clean_dataset(input_file, output_file)

    cleaned_df = pd.read_excel(output_file)

    assert result["original_rows"] == 2
    assert result["cleaned_rows"] == 2
    assert cleaned_df.loc[0, "Product"] == "Laptop"


def test_clean_dataset_rejects_missing_file(tmp_path):
    output_file = tmp_path / "cleaned.csv"

    with pytest.raises(FileNotFoundError):
        clean_dataset(tmp_path / "missing.csv", output_file)


def test_clean_dataset_rejects_unsupported_format(tmp_path):
    input_file = tmp_path / "sales.txt"
    input_file.write_text("sample data", encoding="utf-8")

    output_file = tmp_path / "cleaned.txt"

    with pytest.raises(ValueError, match="Unsupported file format"):
        clean_dataset(input_file, output_file)
