from datetime import datetime
from typing import List, Dict, Any
from utils.data_processor import (
    calculate_total_revenue, calculate_total_transactions, calculate_average_order_value,
    region_wise_sales, top_selling_products, customer_analysis,
    daily_sales_trend, find_peak_sales_day, low_performing_products
)

def _fmt_currency(num: float) -> str:
    return f"₹{num:,.2f}"

def _line(char: str = "=", n: int = 60) -> str:
    return char * n

def generate_sales_report(transactions: List[Dict[str, Any]],
                          enriched_transactions: List[Dict[str, Any]],
                          output_file: str = "output/sales_report.txt") -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    total_revenue = float(calculate_total_revenue(transactions))
    total_tx = int(calculate_total_transactions(transactions))
    avg_order = float(calculate_average_order_value(transactions))

    dates = sorted({t.get("date") for t in transactions if t.get("date")})
    date_range = f"{dates[0]} to {dates[-1]}" if dates else "N/A"

    # Region stats
    reg = region_wise_sales(transactions)

    # Top products & customers
    top_products = top_selling_products(transactions, n=5)
    cust = customer_analysis(transactions)
    top_customers = list(cust.items())[:5]

    # Daily trend
    trend = daily_sales_trend(transactions)
    peak_day = find_peak_sales_day(transactions)

    # Low performers
    low_perf = low_performing_products(transactions, threshold=10)

    # Average transaction value per region
    avg_txn_by_region = {}
    for r, s in reg.items():
        cnt = s["transaction_count"] or 1
        avg_txn_by_region[r] = round(s["total_sales"] / cnt, 2)

    # API enrichment summary
    total_checked = len(enriched_transactions)
    success = sum(1 for t in enriched_transactions if t.get("API_Match") is True)
    success_rate = (success / total_checked * 100) if total_checked else 0.0
    not_enriched_ids = sorted({t.get("ProductID") for t in enriched_transactions if not t.get("API_Match")})

    lines = []
    # 1) HEADER
    lines.append(_line("="))
    lines.append("           SALES ANALYTICS REPORT")
    lines.append(f"         Generated: {now}")
    lines.append(f"         Records Processed: {total_tx}")
    lines.append(_line("="))
    lines.append("")

    # 2) OVERALL SUMMARY
    lines.append("OVERALL SUMMARY")
    lines.append(_line("-"))
    lines.append(f"Total Revenue:        {_fmt_currency(total_revenue)}")
    lines.append(f"Total Transactions:   {total_tx}")
    lines.append(f"Average Order Value:  {_fmt_currency(avg_order)}")
    lines.append(f"Date Range:           {date_range}")
    lines.append("")

    # 3) REGION-WISE PERFORMANCE
    lines.append("REGION-WISE PERFORMANCE")
    lines.append(_line("-"))
    lines.append(f"{'Region':<10}{'Sales':>18}{'% of Total':>12}{'Transactions':>14}")
    for region, s in reg.items():
        lines.append(f"{region:<10}{_fmt_currency(s['total_sales']):>18}{(str(s['percentage'])+'%'):>12}{s['transaction_count']:>14}")
    lines.append("")

    # 4) TOP 5 PRODUCTS
    lines.append("TOP 5 PRODUCTS")
    lines.append(_line("-"))
    lines.append(f"{'Rank':<6}{'Product Name':<28}{'Qty':>6}{'Revenue':>18}")
    for i, (name, qty, rev) in enumerate(top_products, start=1):
        lines.append(f"{i:<6}{name[:27]:<28}{qty:>6}{_fmt_currency(rev):>18}")
    lines.append("")

    # 5) TOP 5 CUSTOMERS
    lines.append("TOP 5 CUSTOMERS")
    lines.append(_line("-"))
    lines.append(f"{'Rank':<6}{'Customer ID':<14}{'Total Spent':>18}{'Orders':>10}")
    for i, (cid, s) in enumerate(top_customers, start=1):
        lines.append(f"{i:<6}{cid:<14}{_fmt_currency(s['total_spent']):>18}{s['purchase_count']:>10}")
    lines.append("")

    # 6) DAILY SALES TREND
    lines.append("DAILY SALES TREND")
    lines.append(_line("-"))
    lines.append(f"{'Date':<12}{'Revenue':>18}{'Transactions':>14}{'Unique Cust':>14}")
    for d, s in trend.items():
        lines.append(f"{d:<12}{_fmt_currency(s['revenue']):>18}{s['transaction_count']:>14}{s['unique_customers']:>14}")
    lines.append("")

    # 7) PRODUCT PERFORMANCE ANALYSIS
    lines.append("PRODUCT PERFORMANCE ANALYSIS")
    lines.append(_line("-"))
    lines.append(f"Best selling day: {peak_day[0]} | Revenue: {_fmt_currency(peak_day[1])} | Transactions: {peak_day[2]}")
    lines.append("")
    if low_perf:
        lines.append("Low performing products (qty < 10):")
        for name, qty, rev in low_perf:
            lines.append(f" - {name}: {qty} units | {_fmt_currency(rev)}")
    else:
        lines.append("Low performing products: None")
    lines.append("")
    lines.append("Average transaction value per region:")
    for region, avg_val in avg_txn_by_region.items():
        lines.append(f" - {region}: {_fmt_currency(avg_val)}")
    lines.append("")

    # 8) API ENRICHMENT SUMMARY
    lines.append("API ENRICHMENT SUMMARY")
    lines.append(_line("-"))
    lines.append(f"Total products enriched: {success}/{total_checked}")
    lines.append(f"Success rate: {success_rate:.2f}%")
    if not_enriched_ids:
        lines.append("Products that couldn't be enriched (sample): " + ", ".join(not_enriched_ids[:15]))
    else:
        lines.append("All products were enriched successfully.")
    lines.append("")

    # Write report
    import os
    os.makedirs("output", exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✓ Report saved to: {output_file}")
