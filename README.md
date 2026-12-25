# AI Data Analyst – Business Insights

A local Python-based data analysis skill for CSV and Excel business datasets.

## Features

- Dataset profiling and data quality checks.
- Optional dataset cleaning.
- Revenue, profit, and profit margin calculations.
- Product, category, and regional analysis.
- Rule-based business question answering.
- Markdown and JSON report generation.

## Requirements

- Python 3.10 or later.
- pandas
- openpyxl

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run commands from the project root.

### Display help

```bash
python -m scripts.cli --help
```

### Analyze a dataset

```bash
python -m scripts.cli examples/sample_sales.csv
```

### Clean a dataset

```bash
python -m scripts.cli examples/sample_sales.csv --clean --clean-output examples/cleaned_sales.csv
```

### Ask a business question

```bash
python -m scripts.cli examples/sample_sales.csv --question "Which product generated the highest revenue?"
```

### Generate a Markdown report

```bash
python -m scripts.cli examples/sample_sales.csv --output examples/report.md
```

### Generate a JSON report

```bash
python -m scripts.cli examples/sample_sales.csv --format json --output examples/report.json
```

## Data Safety

- Original datasets are never modified by the cleaning workflow.
- Processing is performed locally.
- No external API or cloud service is required by the analysis scripts.
- Existing output files are not overwritten by the CLI.

## Limitations

- Supports CSV and XLSX input files.
- Business Q&A supports defined question patterns.
- Predictive forecasting is not included.
- Results depend on the columns and quality of the supplied dataset.

---

## 🚀 Try the Skill on Agensi

This skill is officially published on Agensi.

**CSV & Excel Business Data Analyst**

Analyze CSV and Excel datasets, identify data quality issues, calculate business metrics, and generate clear business reports using Python.

🔗 **[View and Try the Skill on Agensi](https://www.agensi.io/skills/csv-excel-business-data-analyst)**