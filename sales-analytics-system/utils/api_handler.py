import requests
import re
import os
import csv
from typing import List, Dict, Any

BASE_URL = "https://dummyjson.com/products"

def fetch_all_products(limit: int = 100) -> List[Dict[str, Any]]:
    url = f"{BASE_URL}?limit={limit}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        products = data.get("products", [])
        print(f"Fetched {len(products)} products from API.")
        return products
    except requests.RequestException as e:
        print(f"Failed to fetch products from API: {e}")
        return []
    except ValueError as e:
        print(f"Invalid JSON received from API: {e}")
        return []

def create_product_mapping(api_products: List[Dict[str, Any]]) -> Dict[int, Dict[str, Any]]:
    mapping: Dict[int, Dict[str, Any]] = {}
    for p in api_products:
        try:
            pid = int(p.get("id"))
        except Exception:
            continue
        mapping[pid] = {
            "title": p.get("title"),
            "category": p.get("category"),
            "brand": p.get("brand"),
            "price": p.get("price"),
            "rating": p.get("rating")
        }
    return mapping

def _extract_numeric_product_id(product_id_str: str) -> int | None:
    if not product_id_str:
        return None
    m = re.search(r'(\d+)', str(product_id_str))
    if not m:
        return None
    try:
        return int(m.group(1))
    except ValueError:
        return None

def enrich_sales_data(transactions: List[Dict[str, Any]],
                      product_mapping: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
    enriched: List[Dict[str, Any]] = []
    for t in transactions:
        txn_id = t.get("TransactionID") or t.get("transaction_id") or ""
        date = t.get("Date") or t.get("date") or ""
        product_id_str = t.get("ProductID") or t.get("product_id") or ""
        product_name = t.get("ProductName") or t.get("product_name") or ""
        quantity = t.get("Quantity") or t.get("quantity") or 0
        unit_price = t.get("UnitPrice") or t.get("unit_price") or 0.0
        customer_id = t.get("CustomerID") or t.get("customer_id") or ""
        region = t.get("Region") or t.get("region") or ""

        api_category = None
        api_brand = None
        api_rating = None
        api_match = False

        numeric_id = _extract_numeric_product_id(product_id_str)
        if numeric_id is not None and numeric_id in product_mapping:
            info = product_mapping[numeric_id]
            api_category = info.get("category")
            api_brand = info.get("brand")
            api_rating = info.get("rating")
            api_match = True

        enriched_rec = {
            "TransactionID": txn_id,
            "Date": date,
            "ProductID": product_id_str,
            "ProductName": product_name,
            "Quantity": int(quantity) if quantity != "" else 0,
            "UnitPrice": float(unit_price) if unit_price != "" else 0.0,
            "CustomerID": customer_id,
            "Region": region,
            "API_Category": api_category,
            "API_Brand": api_brand,
            "API_Rating": api_rating,
            "API_Match": api_match
        }
        enriched.append(enriched_rec)

    return enriched

def save_enriched_data(enriched_transactions: List[Dict[str, Any]],
                       filename: str = "data/enriched_sales_data.txt") -> None:
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    headers = [
        "TransactionID", "Date", "ProductID", "ProductName", "Quantity", "UnitPrice",
        "CustomerID", "Region", "API_Category", "API_Brand", "API_Rating", "API_Match"
    ]
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="|")
        writer.writerow(headers)
        for rec in enriched_transactions:
            row = [
                rec.get("TransactionID", ""),
                rec.get("Date", ""),
                rec.get("ProductID", ""),
                rec.get("ProductName", ""),
                str(rec.get("Quantity", "")),
                str(rec.get("UnitPrice", "")),
                rec.get("CustomerID", ""),
                rec.get("Region", ""),
                rec.get("API_Category", "") if rec.get("API_Category") is not None else "",
                rec.get("API_Brand", "") if rec.get("API_Brand") is not None else "",
                str(rec.get("API_Rating", "")) if rec.get("API_Rating") is not None else "",
                "True" if rec.get("API_Match") else "False"
            ]
            writer.writerow(row)
    print(f"Enriched data saved to {filename}")

# Helper: load local mapping if API failed
def load_local_mapping(path: str = "q4/local_product_mapping.py") -> Dict[int, Dict[str, Any]]:
    if not os.path.exists(path):
        return {}
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("local_map", path)
        local = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(local)  # type: ignore
        mapping = getattr(local, "PRODUCT_MAPPING", {})
        return mapping
    except Exception as e:
        print("Failed to load local mapping:", e)
        return {}
