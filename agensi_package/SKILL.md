---
name: ai-data-analyst
description: Analyze CSV and Excel business datasets locally. Profile data quality, clean datasets when requested, calculate business metrics, answer supported business questions, and generate Markdown or JSON reports.
---

# AI Data Analyst – Business Insights

## Purpose

Help users understand business datasets and turn raw data into meaningful business insights.

This skill uses Python scripts to perform data profiling, optional cleaning, business calculations, rule-based question answering, and report generation.

All dataset processing is performed locally.

## When to use this skill

Use this skill when users want to:

- Analyze CSV or Excel datasets.
- Understand data quality, missing values, and duplicates.
- Clean datasets.
- Calculate revenue, profit, and profit margins.
- Analyze products, categories, and regions.
- Ask questions about historical business data.
- Generate Markdown or JSON business reports.

## Supported formats

- CSV (`.csv`)
- Excel (`.xlsx`)

## Requirements

- Python 3.10 or later recommended.
- `pandas >= 2.0`
- `openpyxl >= 3.1`

Install dependencies using:

`pip install -r requirements.txt`

## Available scripts

All scripts are standalone. Execute each script independently and pass required input paths and arguments.

### 1. Dataset profiling

Script: `scripts/profile_dataset.py`

Example:

`python scripts/profile_dataset.py sales.csv --output profile.json`

Identifies:

- Number of rows and columns.
- Column names and data types.
- Missing values and percentages.
- Unique values.
- Exact duplicate rows.
- Normalized duplicate rows.
- Numeric summaries.
- Data quality warnings.

### 2. Dataset cleaning

Script: `scripts/clean_dataset.py`

Example:

`python scripts/clean_dataset.py sales.csv cleaned_sales.csv`

Cleaning operations:

- Trim unnecessary whitespace from text values.
- Normalize common missing-value markers.
- Remove exact duplicate rows.
- Save the cleaned dataset to a separate file.

Never overwrite the original dataset. Ask for confirmation before cleaning unless the user has explicitly requested it.

### 3. Business analysis

Script: `scripts/business_analysis.py`

Example:

`python scripts/business_analysis.py sales.csv --output analysis.json`

Calculates available business metrics, including:

- Total revenue.
- Total profit.
- Profit margin.
- Unique orders.
- Top-performing products.
- Revenue by region.
- Revenue by category.

Only calculate metrics supported by the available columns.

### 4. Business question answering

Script: `scripts/business_qa.py`

Example:

`python scripts/business_qa.py --analysis analysis.json --question "What is my total revenue?"`

Answers supported questions using calculated analysis results.

If a question requires unsupported information, clearly explain the limitation instead of inventing an answer.

### 5. Business report generation

Script: `scripts/business_report.py`

Markdown report:

`python scripts/business_report.py --profile profile.json --analysis analysis.json --format markdown --output report.md`

JSON report:

`python scripts/business_report.py --profile profile.json --analysis analysis.json --format json --output report.json`

Reports include dataset information, business metrics, product performance, regional and category performance, and data quality warnings.

## Recommended workflow

1. Identify the user's input dataset.
2. Confirm the file format is supported.
3. Profile the original dataset.
4. Summarize its structure and data quality.
5. If cleaning is requested, create a separate cleaned file.
6. Analyze the original or approved cleaned dataset.
7. Answer supported business questions using the analysis results.
8. Generate a report when requested.

Use the JSON output from profiling and business analysis as inputs to report generation.

Use unique output filenames and do not overwrite existing files without user approval.

## Safety and data handling

- Never modify or overwrite the original dataset.
- Never delete user files.
- Do not overwrite existing output files without approval.
- Do not upload datasets or transmit their contents over a network.
- Avoid exposing sensitive information from the dataset.
- Do not fabricate metrics or conclusions.
- Clearly distinguish calculated results from interpretations.
- Ask for clarification when column meanings or business units are unclear.

## Limitations

- Supports CSV and XLSX files only.
- Business metrics depend on the available columns and data quality.
- Question answering is rule-based and supports a defined set of business questions.
- Does not provide predictive forecasting or claim to use machine learning.
- Currency and measurement units must be inferred from the data only when clear; otherwise, ask the user.