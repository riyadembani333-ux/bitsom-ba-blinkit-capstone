import sys
sys.path.insert(0, ".")

import os
import pandas as pd
from helpers import load_csv, drop_exact_duplicates, count_distinct, fmt


# --- Helper functions for Step 3 (Standardise text) and Step 6 (Derived columns) ---

def clean_cluster(val):
    key = str(val).strip().lower()
    mapping = {
        "andheri": "Andheri",
        "andheri w": "Andheri",
        "powai": "Powai",
        "thane": "Thane",
        "koramangala": "Koramangala",
        "kormangala": "Koramangala",
        "whitefield": "Whitefield",
        "white field": "Whitefield",
        "hsr": "HSR Layout",
        "hsr layout": "HSR Layout",
    }
    return mapping[key]


def clean_category(val):
    return str(val).strip().lower().replace("and", "&").title()


def extract_hour(ts):
    return int(str(ts)[11:13])


def map_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 14:
        return "Lunch"
    elif 15 <= hour <= 18:
        return "Afternoon"
    else:
        return "Evening"


# --- Main cleaning pipeline (reusable by Part B and Part C) ---

def load_and_clean():
    raw_df = load_csv("data/orders_raw.csv")

    # Record fingerprint from the raw file
    fingerprint = {
        "orders_raw.csv rows": int(len(raw_df)),
        "sum of items": int(raw_df["items"].sum()),
        "sum of store_id": int(raw_df["store_id"].sum()),
    }

    # Rule 1: Duplicates
    raw_rows = int(len(raw_df))
    df = drop_exact_duplicates(raw_df).copy()
    rows_after_dedupe = int(len(df))
    duplicate_rows = int(raw_rows - rows_after_dedupe)

    # Rule 2: Count defects (after dedupe, before any replacement)
    blank_delivery_min = int(df["delivery_min"].isna().sum())
    impossible_delivery = int((df["delivery_min"] > 90).sum())
    impossible_distance = int((df["distance_km"] > 10).sum())
    distinct_cluster_spellings_before = count_distinct(df["cluster"])
    distinct_category_spellings_before = count_distinct(df["category"])

    # Rule 3: Standardise text
    df["cluster"] = df["cluster"].map(clean_cluster)
    df["category"] = df["category"].map(clean_category)
    distinct_cluster_after = count_distinct(df["cluster"])
    distinct_category_after = count_distinct(df["category"])

    # Rule 4: Impossible values (compute medians BEFORE replacing anything)
    median_valid_delivery = float(df.loc[df["delivery_min"] <= 90, "delivery_min"].median())
    median_valid_distance = float(df.loc[df["distance_km"] <= 10, "distance_km"].median())
    df.loc[df["delivery_min"] > 90, "delivery_min"] = median_valid_delivery
    df.loc[df["distance_km"] > 10, "distance_km"] = median_valid_distance

    # Rule 5: Blank delivery times
    df = df.dropna().copy()
    rows_clean = int(len(df))

    # Rule 6: Derived columns
    df["order_date"] = pd.to_datetime(df["order_ts"]).dt.normalize()
    df["order_hour"] = df["order_ts"].map(extract_hour)
    df["band"] = df["order_hour"].map(map_band)
    df["on_time"] = (df["delivery_min"] <= 10).astype(int)
    df["on_time_strict"] = (df["delivery_min"] < 10).astype(int)
    df["fruits_veg"] = (df["category"] == "Fruits & Vegetables").astype(int)
    df["evening_peak"] = (df["band"] == "Evening").astype(int)

    # Collect all 22 required keys in the exact order specified
    results = {s
        "raw_rows": raw_rows,
        "duplicate_rows": duplicate_rows,
        "rows_after_dedupe": rows_after_dedupe,
        "blank_delivery_min": blank_delivery_min,
        "impossible_delivery": impossible_delivery,
        "impossible_distance": impossible_distance,
        "distinct_cluster_spellings_before": distinct_cluster_spellings_before,
        "distinct_category_spellings_before": distinct_category_spellings_before,
        "distinct_cluster_after": distinct_cluster_after,
        "distinct_category_after": distinct_category_after,
        "median_valid_delivery": median_valid_delivery,
        "median_valid_distance": median_valid_distance,
        "rows_clean": rows_clean,
        "distinct_order_dates": count_distinct(df["order_date"]),
        "orders_mumbai": int((df["city"] == "Mumbai").sum()),
        "orders_bengaluru": int((df["city"] == "Bengaluru").sum()),
        "on_time_pct": float(df["on_time"].mean() * 100),
        "on_time_pct_strict": float(df["on_time_strict"].mean() * 100),
        "mean_delivery_min": float(df["delivery_min"].mean()),
        "median_delivery_min": float(df["delivery_min"].median()),
        "fruits_veg_orders": int(df["fruits_veg"].sum()),
        "evening_peak_orders": int(df["evening_peak"].sum()),
    }

    return df, results, fingerprint


# --- Write output files ONLY when part_a.py is run directly ---

if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    df_clean, results, fingerprint = load_and_clean()

    with open("outputs/fingerprint.txt", "w") as f:
        for k, v in fingerprint.items():
            f.write(f"{k} = {v}\n")

    with open("outputs/part_a_results.txt", "w") as f:
        for k, v in results.items():
            f.write(f"{k} = {fmt(v)}\n")

    print("Part A complete! Check outputs/fingerprint.txt and outputs/part_a_results.txt")