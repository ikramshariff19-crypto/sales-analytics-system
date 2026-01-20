# Sales Analytics System

This project is a Python-based Sales Data Analytics System built as part of Module 3.

## Features
- Reads and cleans messy sales transaction data
- Handles non-UTF-8 encoded files
- Fixes formatting issues (commas in product names and numeric values)
- Removes invalid records based on defined data quality rules
- Analyzes sales patterns and customer behavior
- Fetches real-time product information from an external API
- Generates cleaned data and a detailed sales analytics report

## Project Structure
sales-analytics-system/
├── main.py
├── README.md
├── requirements.txt
├── utils/
│   ├── file_handler.py
│   ├── data_processor.py
│   ├── analytics.py
│   └── api_handler.py
├── data/
│   └── sales_data.txt
└── output/
    ├── clean_sales_data.csv
    └── sales_report.txt

## How to Run

1. Ensure Python 3 is installed
2. Navigate to the project directory
3. Run the application:

```bash
python3 main.py

