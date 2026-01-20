import traceback
from utils.file_handler import read_sales_data, read_sales_file
from utils.data_processor import parse_transactions, validate_and_filter
from utils.api_handler import fetch_all_products, create_product_mapping, enrich_sales_data, save_enriched_data
from utils.reporting import generate_sales_report

def main():
    try:
        print("=" * 40)
        print("SALES ANALYTICS SYSTEM")
        print("=" * 40)

        print("\n[1/10] Reading sales data...")
        raw_lines = read_sales_data("data/sales_data.txt")
        print(f"✓ Successfully read {len(raw_lines)} transactions")

        print("\n[2/10] Parsing and cleaning data...")
        parsed = parse_transactions(raw_lines)
        print(f"✓ Parsed {len(parsed)} records")

        print("\n[3/10] Filter Options Available:")
        # Show options before filtering
        regions = sorted({t["Region"] for t in parsed if t.get("Region")})
        amounts = [(t["Quantity"] * float(t["UnitPrice"])) for t in parsed if t.get("Quantity") and t.get("UnitPrice")]
        min_amt = min(amounts) if amounts else 0
        max_amt = max(amounts) if amounts else 0
        print("Regions:", ", ".join(regions))
        print(f"Amount Range: ₹{min_amt:.2f} - ₹{max_amt:.2f}")

        use_filter = input("\nDo you want to filter data? (y/n): ").strip().lower()

        region_filter = None
        min_amount = None
        max_amount = None

        if use_filter == "y":
            region_filter = input("Enter Region (or leave blank): ").strip() or None
            min_str = input("Enter min amount (or leave blank): ").strip()
            max_str = input("Enter max amount (or leave blank): ").strip()
            min_amount = float(min_str) if min_str else None
            max_amount = float(max_str) if max_str else None

        print("\n[4/10] Validating transactions...")
        valid, invalid_count, summary = validate_and_filter(parsed, region=region_filter, min_amount=min_amount, max_amount=max_amount)
        print(f"✓ Valid: {summary['final_count']} | Invalid: {summary['invalid']}")

        # Convert valid (TitleCase keys) to the lower-case format used by your Part 2 functions
        final_transactions = []
        for t in valid:
            total = round(t["Quantity"] * float(t["UnitPrice"]), 2)
            final_transactions.append({
                "transaction_id": t["TransactionID"],
                "date": t["Date"],
                "product_id": t["ProductID"],
                "product_name": t["ProductName"],
                "quantity": t["Quantity"],
                "unit_price": float(t["UnitPrice"]),
                "customer_id": t["CustomerID"],
                "region": t["Region"],
                "total": total
            })

        print("\n[5/10] Analyzing sales data...")
        print("✓ Analysis complete")

        print("\n[6/10] Fetching product data from API...")
        api_products = fetch_all_products(limit=200)
        product_mapping = create_product_mapping(api_products)
        print(f"✓ Fetched {len(product_mapping)} products")

        print("\n[7/10] Enriching sales data...")
        enriched = enrich_sales_data(final_transactions, product_mapping)
        matched = sum(1 for x in enriched if x.get("API_Match"))
        rate = (matched / len(enriched) * 100) if enriched else 0.0
        print(f"✓ Enriched {matched}/{len(enriched)} transactions ({rate:.1f}%)")

        print("\n[8/10] Saving enriched data...")
        save_enriched_data(enriched, filename="data/enriched_sales_data.txt")
        print("✓ Saved to: data/enriched_sales_data.txt")

        print("\n[9/10] Generating report...")
        generate_sales_report(final_transactions, enriched, output_file="output/sales_report.txt")

        print("\n[10/10] Process Complete!")
        print("=" * 40)

    except Exception:
        print("\n❌ Error occurred. Details below:")
        traceback.print_exc()

if __name__ == "__main__":
    main()
