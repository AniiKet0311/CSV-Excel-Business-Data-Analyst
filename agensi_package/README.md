# AI Data Analyst – Business Insights

A local Python-based data analysis skill for CSV and Excel business datasets.

It helps users inspect data quality, clean datasets, calculate business metrics, answer supported business questions, and generate structured reports.

## Features

- **Dataset profiling:** rows, columns, data types, missing values, duplicates, and numeric summaries.
- **Data cleaning:** whitespace trimming, missing-value normalization, and duplicate removal.
- **Business analysis:** revenue, profit, profit margin, top products, regional performance, and category performance.
- **Business Q&A:** rule-based answers to supported historical business questions.
- **Report generation:** Markdown and JSON formats.

## Requirements

- Python 3.10 or later recommended.
- pandas >= 2.0
- openpyxl >= 3.1

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run commands from the skill package directory.

### 1. Profile a dataset

```bash
python scripts/profile_dataset.py examples/sample_sales.csv --output profile.json
```

### 2. Clean a dataset

```bash
python scripts/clean_dataset.py examples/sample_sales.csv cleaned_sales.csv
```

The original dataset is preserved. Cleaning creates a separate output file.

### 3. Analyze business data

```bash
python scripts/business_analysis.py examples/sample_sales.csv --output analysis.json
```

### 4. Ask a business question

```bash
python scripts/business_qa.py --analysis analysis.json --question "What is my total revenue?"
```

### 5. Generate a Markdown report

```bash
python scripts/business_report.py --profile profile.json --analysis analysis.json --format markdown --output report.md
```

### 6. Generate a JSON report

```bash
python scripts/business_report.py --profile profile.json --analysis analysis.json --format json --output report.json
```

## Example dataset

The package includes `examples/sample_sales.csv` for testing the scripts.

## Design

- Standalone scripts that can be executed independently.
- Local dataset processing.
- JSON outputs for passing results between scripts.
- No external API or cloud-service dependency.
- Existing files are protected from accidental overwriting.

## Limitations

- CSV and XLSX input formats only.
- Business metrics depend on available columns and data quality.
- Question answering is rule-based, not a general-purpose AI model.
- Predictive forecasting is not supported.

## Project

**Skill name:** AI Data Analyst – Business Insights

**Author:** Aniket More

**GitHub:** https://github.com/AniiKet0311