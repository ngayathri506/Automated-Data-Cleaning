# Automated Sales Data Cleaning & Reporting

## Internship task
Data Cleaning & Reporting Automation: clean missing, duplicate, inconsistent data; automate reporting; produce visual summaries.

## Data provenance
**Synthetic dataset**, generated for demonstration. It is not a real business dataset. Includes intentional blanks, duplicates, mixed-case labels, inconsistent dates and invalid quantities. All insights are illustrative.

## Files
- `data/raw_sales.csv`: original synthetic dataset, unchanged by pipeline
- `src/automate.py`: reusable cleaning, charting and PDF reporting script
- `output/cleaned_sales.csv`: processed data
- `output/quality_summary.csv`: audit metrics
- `output/missing_values_audit.csv`: original missing-value counts
- `output/sales_by_category.csv`, `sales_by_region.csv`, `monthly_sales.csv`: aggregated reports
- `output/*.png`: three charts
- `output/automated_report.pdf`: automated visual report

## Run
1. Install Python 3.10+.
2. Open a terminal in this project folder.
3. `pip install -r requirements.txt`
4. `python src/automate.py --input data/raw_sales.csv --output output`
5. Open `output/automated_report.pdf`.

To rerun, replace the CSV with another dataset having these columns: `order_id,order_date,category,product,quantity,unit_price,region`. Then supply its path using `--input`. The workflow overwrites previous files in the selected output folder.

## Cleaning policy
- Strip whitespace and standardize text labels to title case.
- Remove exact duplicate records after trimming whitespace.
- Fill missing categorical fields with `Unknown`.
- Parse dates and numeric values; discard rows with invalid/missing order IDs, dates, quantities or prices; disallow nonpositive quantities and negative prices.
- Compute `total_sales = quantity * unit_price` (INR).
- Keep an audit of original missing cells and excluded rows. Note: duplicate order IDs with differing fields are retained, as they may represent distinct lines; this demo only removes exact duplicate records.

## Demonstration script (2 minutes)
1. Show the raw CSV and identify blank cells, duplicate rows, and inconsistent formatting.
2. Show `src/automate.py` and explain how it cleans data and creates outputs.
3. Run the command above and show the success message.
4. Open `cleaned_sales.csv`, `quality_summary.csv`, and `automated_report.pdf`.
5. Explain that rerunning on another compatible CSV automatically regenerates reports.

## Limitations
This is a synthetic teaching example, not validated production financial reporting. Dates and currency are illustrative. Category/region names are standardized with basic title case only. Invalid essential records are excluded rather than imputed to avoid fabricating sales values.
