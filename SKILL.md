---

name: ai-data-analyst

description: Analyze CSV and Excel business datasets locally. Profile data quality, optionally clean datasets, calculate business metrics, answer supported business questions, and generate Markdown or JSON reports.

---



# AI Data Analyst – Business Insights



## Purpose



Help users understand business datasets and turn raw data into meaningful business insights.



This skill uses Python scripts to perform deterministic data profiling, cleaning, business calculations, question answering, and report generation.



All dataset processing is performed locally in the user's environment.



## When to use this skill



Use this skill when users want to:



- Analyze CSV or Excel business datasets.

- Understand dataset structure and data quality.

- Identify missing values and duplicate records.

- Clean datasets.

- Calculate revenue, profit, and profit margins.

- Analyze products, categories, and regions.

- Ask questions about historical business performance.

- Generate business analysis reports.



## Supported formats



- CSV (.csv)

- Excel (.xlsx)



## Requirements



Python 3.10 or later is recommended.



Required Python packages:



- pandas

- openpyxl



Install dependencies using:



    pip install -r requirements.txt



## Available capabilities



### 1. Dataset profiling



Use:



    python -m scripts.cli <dataset>



Identify:



- Number of rows and columns.

- Column names and data types.

- Missing values.

- Exact duplicate rows.

- Normalized duplicate rows.

- Numeric summaries.

- Data quality warnings.



### 2. Dataset cleaning



Only clean when the user requests it.



Use:



    python -m scripts.cli <dataset> --clean --clean-output <output_file>



Cleaning operations:



- Trim unnecessary whitespace.

- Normalize common missing-value markers.

- Remove exact duplicate rows.

- Save the cleaned dataset separately.



Never overwrite the original dataset.



### 3. Business analysis



Calculate available metrics, including:



- Total revenue.

- Total profit.

- Profit margin.

- Unique orders.

- Top-performing products.

- Revenue by region.

- Revenue by category.



Only calculate metrics supported by the available dataset columns.



Never invent missing business information.



### 4. Business questions



Use:



    python -m scripts.cli <dataset> --question "Your question"



Answer supported questions using calculated historical data.



If a requested metric is unavailable or a question is unsupported, explain the limitation clearly.



Do not present unsupported forecasting or predictions as calculated results.



### 5. Business reports



Generate a Markdown report:



    python -m scripts.cli <dataset> --output report.md



Generate a JSON report:



    python -m scripts.cli <dataset> --format json --output report.json



Reports include available dataset information, business metrics, product performance, regional and category breakdowns, and data quality warnings.



## Workflow



When a user provides a dataset:



1. Identify the dataset file and confirm its format.

2. Profile the dataset.

3. Summarize its structure and data quality.

4. Ask before cleaning if cleaning is appropriate.

5. If approved, create a separate cleaned copy.

6. Perform business analysis on the selected dataset.

7. Answer the user's business questions.

8. Generate a report when requested.

9. Explain important findings and limitations.



Do not clean automatically.



## Important safety and data handling rules



- Never overwrite the original dataset.

- Never overwrite an existing output file without user approval.

- Do not delete user files.

- Do not upload datasets to external services.

- Do not transmit dataset contents over the network.

- Do not expose sensitive dataset information unnecessarily.

- Do not fabricate metrics, trends, or conclusions.

- Clearly distinguish calculated results from interpretations.



## Technical limitations



- Analysis depends on available dataset columns and data quality.

- Business question answering uses supported rule-based patterns.

- Forecasting and predictive modeling are not included.

- Only CSV and XLSX inputs are supported.

- Currency and units should be interpreted from the dataset or confirmed with the user.



## Execution



Use the scripts included in this skill package.



Run commands from the skill package root directory.



For command-line help:



    python -m scripts.cli --help



