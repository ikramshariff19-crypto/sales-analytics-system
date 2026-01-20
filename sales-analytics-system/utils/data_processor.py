from typing import List, Dict, Tuple, Any


def _clean_number_field(value: str) -> str:
    return str(value).replace(",", "").strip()


def parse_transactions(raw_lines: List[str]) -> List[Dict[str, Any]]:
    parsed: List[Dict[str, Any]] = []
    for ln in raw_lines:
        line = ln.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 8:
            continue

        txn_id, date, product_id, product_name, qty_str, price_str, customer_id, region = parts

        cleaned_name = " ".join(product_name.replace(",", " ").split())

        try:
            quantity = int(_clean_number_field(qty_str))
            unit_price = float(_clean_number_field(price_str))
        except ValueError:
            continue

        parsed.append({
            "TransactionID": txn_id,
            "Date": date,
            "ProductID": product_id,
            "ProductName": cleaned_name,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "CustomerID": customer_id,
            "Region": region
        })

    return parsed


def validate_and_filter(
    transactions: List[Dict[str, Any]],
    region: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None
) -> Tuple[List[Dict[str, Any]], int, Dict[str, int]]:

    total_input = len(transactions)
    valid: List[Dict[str, Any]] = []
    invalid = 0

    for t in transactions:
        if not t["TransactionID"].startswith("T"):
            invalid += 1
            continue
        if not t["ProductID"].startswith("P"):
            invalid += 1
            continue
        if not t["CustomerID"] or not t["CustomerID"].startswith("C"):
            invalid += 1
            continue
        if not t["Region"]:
            invalid += 1
            continue
        if t["Quantity"] <= 0:
            invalid += 1
            continue
        if t["UnitPrice"] <= 0:
            invalid += 1
            continue

        valid.append(t)

    summary = {
        "total_input": total_input,
        "invalid": invalid,
        "filtered_by_region": 0,
        "filtered_by_amount": 0,
        "final_count": len(valid)
    }

    return valid, invalid, summary


def clean_and_parse_transactions(lines: List[str]) -> Tuple[List[Dict[str, Any]], List[str]]:
    parsed = parse_transactions(lines)
    valid: List[Dict[str, Any]] = []
    invalid_raw: List[str] = []

    for p in parsed:
        # REQUIRED validation rules
        if not p["TransactionID"].startswith("T"):
            invalid_raw.append(str(p))
            continue
        if not p["ProductID"].startswith("P"):
            invalid_raw.append(str(p))
            continue
        if not p["CustomerID"]:
            invalid_raw.append(str(p))
            continue
        if not p["CustomerID"].startswith("C"):
            invalid_raw.append(str(p))
            continue
        if not p["Region"]:
            invalid_raw.append(str(p))
            continue
        if p["Quantity"] <= 0:
            invalid_raw.append(str(p))
            continue
        if p["UnitPrice"] <= 0:
            invalid_raw.append(str(p))
            continue

        total = round(p["Quantity"] * p["UnitPrice"], 2)

        valid.append({
            "transaction_id": p["TransactionID"],
            "date": p["Date"],
            "product_id": p["ProductID"],
            "product_name": p["ProductName"],
            "quantity": p["Quantity"],
            "unit_price": p["UnitPrice"],
            "customer_id": p["CustomerID"],
            "region": p["Region"],
            "total": total
        })

    print(f"Total records parsed: {len(valid) + len(invalid_raw)}")
    print(f"Invalid records removed: {len(invalid_raw)}")
    print(f"Valid records after cleaning: {len(valid)}")

    return valid, invalid_raw

# ===============================
# Part 2 — Additional analytics
# Functions: revenue, region-wise, top products, customer analysis,
# daily trends, peak day, low-performing products
# Assumes transactions list items have keys:
# transaction_id, date, product_id, product_name, quantity, unit_price, customer_id, region, total
# ===============================

from collections import defaultdict
from typing import List, Dict, Tuple, Any


def calculate_total_revenue(transactions: List[Dict[str, Any]]) -> float:
    total = 0.0
    for t in transactions:
        total += float(t.get("total", 0.0))
    return round(total, 2)


def region_wise_sales(transactions: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    revenue_by_region: Dict[str, float] = defaultdict(float)
    count_by_region: Dict[str, int] = defaultdict(int)

    for t in transactions:
        region = t.get("region") or "Unknown"
        revenue_by_region[region] += float(t.get("total", 0.0))
        count_by_region[region] += 1

    total_revenue = sum(revenue_by_region.values()) or 1.0

    result: Dict[str, Dict[str, Any]] = {}
    for region, rev in revenue_by_region.items():
        cnt = count_by_region.get(region, 0)
        percentage = (rev / total_revenue) * 100 if total_revenue else 0.0
        result[region] = {
            "total_sales": round(rev, 2),
            "transaction_count": cnt,
            "percentage": round(percentage, 2)
        }

    # sort by total_sales descending and return as dict preserving order
    sorted_items = sorted(result.items(), key=lambda x: x[1]["total_sales"], reverse=True)
    return {k: v for k, v in sorted_items}


def top_selling_products(transactions: List[Dict[str, Any]], n: int = 5) -> List[Tuple[str, int, float]]:
    qty_by_product: Dict[str, int] = defaultdict(int)
    rev_by_product: Dict[str, float] = defaultdict(float)

    for t in transactions:
        name = t.get("product_name") or t.get("product_id") or "Unknown"
        qty_by_product[name] += int(t.get("quantity", 0))
        rev_by_product[name] += float(t.get("total", 0.0))

    products = []
    for name, qty in qty_by_product.items():
        products.append((name, qty, round(rev_by_product.get(name, 0.0), 2)))

    products_sorted = sorted(products, key=lambda x: x[1], reverse=True)
    return products_sorted[:n]


def customer_analysis(transactions: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    spend_by_customer: Dict[str, float] = defaultdict(float)
    count_by_customer: Dict[str, int] = defaultdict(int)
    products_by_customer: Dict[str, set] = defaultdict(set)

    for t in transactions:
        cid = t.get("customer_id") or "Unknown"
        amt = float(t.get("total", 0.0))
        spend_by_customer[cid] += amt
        count_by_customer[cid] += 1
        pname = t.get("product_name") or t.get("product_id") or ""
        if pname:
            products_by_customer[cid].add(pname)

    customers = []
    for cid, total_spent in spend_by_customer.items():
        cnt = count_by_customer.get(cid, 0)
        avg = round(total_spent / cnt, 2) if cnt else 0.0
        products = sorted(products_by_customer.get(cid, []))
        customers.append((cid, {
            "total_spent": round(total_spent, 2),
            "purchase_count": cnt,
            "avg_order_value": avg,
            "products_bought": products
        }))

    # sort by total_spent descending and return as dict
    customers_sorted = sorted(customers, key=lambda x: x[1]["total_spent"], reverse=True)
    return {cid: stats for cid, stats in customers_sorted}


def daily_sales_trend(transactions: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    rev_by_date: Dict[str, float] = defaultdict(float)
    count_by_date: Dict[str, int] = defaultdict(int)
    customers_by_date: Dict[str, set] = defaultdict(set)

    for t in transactions:
        d = t.get("date")
        if not d:
            continue
        rev_by_date[d] += float(t.get("total", 0.0))
        count_by_date[d] += 1
        cid = t.get("customer_id") or ""
        if cid:
            customers_by_date[d].add(cid)

    dates_sorted = sorted(rev_by_date.keys())
    result: Dict[str, Dict[str, Any]] = {}
    for d in dates_sorted:
        result[d] = {
            "revenue": round(rev_by_date[d], 2),
            "transaction_count": count_by_date[d],
            "unique_customers": len(customers_by_date.get(d, set()))
        }
    return result


def find_peak_sales_day(transactions: List[Dict[str, Any]]) -> Tuple[str, float, int]:
    trend = daily_sales_trend(transactions)
    if not trend:
        return ("", 0.0, 0)
    peak_date, stats = max(trend.items(), key=lambda x: x[1]["revenue"])
    return (peak_date, stats["revenue"], stats["transaction_count"])


def low_performing_products(transactions: List[Dict[str, Any]], threshold: int = 10) -> List[Tuple[str, int, float]]:
    qty_by_product: Dict[str, int] = defaultdict(int)
    rev_by_product: Dict[str, float] = defaultdict(float)

    for t in transactions:
        name = t.get("product_name") or t.get("product_id") or "Unknown"
        qty_by_product[name] += int(t.get("quantity", 0))
        rev_by_product[name] += float(t.get("total", 0.0))

    low = []
    for name, qty in qty_by_product.items():
        if qty < threshold:
            low.append((name, qty, round(rev_by_product.get(name, 0.0), 2)))

    low_sorted = sorted(low, key=lambda x: x[1])
    return low_sorted

# -------------------------------
# Helper functions required by reporting
# -------------------------------

def calculate_total_transactions(transactions):
    """
    Returns total number of transactions
    """
    return len(transactions)


def calculate_average_order_value(transactions):
    """
    Returns average order value
    """
    if not transactions:
        return 0.0
    total = calculate_total_revenue(transactions)
    return total / len(transactions)
