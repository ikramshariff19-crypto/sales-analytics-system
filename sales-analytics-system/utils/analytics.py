from __future__ import annotations

from typing import Any


def compute_analytics(records: list[dict[str, Any]]) -> dict[str, Any]:
    total_revenue = 0.0
    total_orders = len(records)

    revenue_by_region: dict[str, float] = {}
    revenue_by_product: dict[str, float] = {}
    qty_by_product: dict[str, int] = {}
    spend_by_customer: dict[str, float] = {}

    for r in records:
        total = float(r["total"])
        total_revenue += total

        region = r["region"]
        revenue_by_region[region] = revenue_by_region.get(region, 0.0) + total

        product_key = f'{r["product_id"]} | {r["product_name"]}'
        revenue_by_product[product_key] = revenue_by_product.get(product_key, 0.0) + total
        qty_by_product[product_key] = qty_by_product.get(product_key, 0) + int(r["quantity"])

        customer = r["customer_id"]
        spend_by_customer[customer] = spend_by_customer.get(customer, 0.0) + total

    avg_order_value = round(total_revenue / total_orders, 2) if total_orders else 0.0

    def top_n(d: dict[str, Any], n: int = 5):
        return sorted(d.items(), key=lambda x: x[1], reverse=True)[:n]

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "avg_order_value": avg_order_value,
        "revenue_by_region": sorted(revenue_by_region.items(), key=lambda x: x[1], reverse=True),
        "top_products_by_revenue": top_n(revenue_by_product, 5),
        "top_products_by_quantity": top_n(qty_by_product, 5),
        "top_customers_by_spend": top_n(spend_by_customer, 5),
    }


def build_report_text(analytics: dict[str, Any], api_info_map: dict[str, dict[str, Any]]) -> str:
    lines: list[str] = []
    lines.append("SALES ANALYTICS REPORT")
    lines.append("=" * 70)
    lines.append("")
    lines.append("SUMMARY")
    lines.append("-" * 70)
    lines.append(f"Total Orders: {analytics['total_orders']}")
    lines.append(f"Total Revenue: {analytics['total_revenue']}")
    lines.append(f"Average Order Value: {analytics['avg_order_value']}")
    lines.append("")

    lines.append("REVENUE BY REGION")
    lines.append("-" * 70)
    for region, rev in analytics["revenue_by_region"]:
        lines.append(f"- {region}: {round(rev, 2)}")
    lines.append("")

    lines.append("TOP 5 PRODUCTS BY REVENUE")
    lines.append("-" * 70)
    for prod, rev in analytics["top_products_by_revenue"]:
        lines.append(f"- {prod}: {round(rev, 2)}")
    lines.append("")

    lines.append("TOP 5 PRODUCTS BY QUANTITY")
    lines.append("-" * 70)
    for prod, qty in analytics["top_products_by_quantity"]:
        lines.append(f"- {prod}: {qty} units")
    lines.append("")

    lines.append("TOP 5 CUSTOMERS BY SPEND")
    lines.append("-" * 70)
    for cust, spend in analytics["top_customers_by_spend"]:
        lines.append(f"- {cust}: {round(spend, 2)}")
    lines.append("")

    # ✅ API Integration proof: show fetched product info (sample)
    lines.append("API PRODUCT INFO (live fetch)")
    lines.append("-" * 70)
    if not api_info_map:
        lines.append("No API data fetched (network issue or product IDs not mapped).")
    else:
        # show up to 10 products to keep report readable
        count = 0
        for pid, info in api_info_map.items():
            title = info.get("api_title")
            category = info.get("api_category")
            price = info.get("api_price")
            rating = info.get("api_rating")
            lines.append(f"- {pid}: title={title} | category={category} | price={price} | rating={rating}")
            count += 1
            if count >= 10:
                break
        if len(api_info_map) > 10:
            lines.append(f"... and {len(api_info_map) - 10} more products fetched.")
    lines.append("")

    return "\n".join(lines)
