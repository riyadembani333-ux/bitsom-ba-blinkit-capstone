import os
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "code")

from helpers import fmt, welch_test
from part_a import load_and_clean


def make_summary_table(df, group_col, min_orders=None):
    table = (
        df.groupby(group_col, as_index=False)
        .agg(
            orders=("on_time", "size"),
            on_time_pct=("on_time", lambda s: s.mean() * 100),
            mean_delivery_min=("delivery_min", "mean"),
        )
    )
    table["orders"] = table["orders"].astype(int)
    if min_orders is not None:
        table = table[table["orders"] >= min_orders].copy()
    table = table.sort_values("on_time_pct", ascending=True).reset_index(drop=True)
    return table


def run_part_b():
    df, _, _ = load_and_clean()
    df = df.copy()
    df["cell"] = df["cluster"] + " | " + df["band"]

    # B.1: Four summary tables (sorted worst-first by on_time_pct ascending)
    cell_table = make_summary_table(df, "cell", min_orders=150)
    band_table = make_summary_table(df, "band")
    category_table = make_summary_table(df, "category")
    cluster_table = make_summary_table(df, "cluster")

    top3_cells = cell_table["cell"].iloc[:3].tolist()
    in_bottleneck = df["cell"].isin(top3_cells)
    bottleneck_orders = int(in_bottleneck.sum())

    # B.2: One-tailed Welch t-tests (alpha = 0.05; H1: mean(a) < mean(b))
    alpha = 0.05

    # Test 1: non-bottleneck orders (a) vs. bottleneck orders (b)
    t1_a = df.loc[~in_bottleneck, "delivery_min"]
    t1_b = df.loc[in_bottleneck, "delivery_min"]
    t1_mean_a, t1_mean_b, t1_t, t1_df, t1_p = welch_test(t1_a, t1_b)
    t1_reject = "yes" if t1_p < alpha else "no"

    # Test 2 (control): Thane orders (a) vs. Powai orders (b)
    t2_a = df.loc[df["cluster"] == "Thane", "delivery_min"]
    t2_b = df.loc[df["cluster"] == "Powai", "delivery_min"]
    t2_mean_a, t2_mean_b, t2_t, t2_df, t2_p = welch_test(t2_a, t2_b)
    t2_reject = "yes" if t2_p < alpha else "no"

    results = {
        "cells_with_150_or_more": int(len(cell_table)),
        "bottleneck_1": str(cell_table.loc[0, "cell"]),
        "bottleneck_1_on_time_pct": float(cell_table.loc[0, "on_time_pct"]),
        "bottleneck_2": str(cell_table.loc[1, "cell"]),
        "bottleneck_2_on_time_pct": float(cell_table.loc[1, "on_time_pct"]),
        "bottleneck_3": str(cell_table.loc[2, "cell"]),
        "bottleneck_3_on_time_pct": float(cell_table.loc[2, "on_time_pct"]),
        "fourth_lowest_cell": str(cell_table.loc[3, "cell"]),
        "fourth_lowest_on_time_pct": float(cell_table.loc[3, "on_time_pct"]),
        "lowest_band": str(band_table.loc[0, "band"]),
        "lowest_band_on_time_pct": float(band_table.loc[0, "on_time_pct"]),
        "lowest_category": str(category_table.loc[0, "category"]),
        "lowest_category_on_time_pct": float(category_table.loc[0, "on_time_pct"]),
        "lowest_cluster": str(cluster_table.loc[0, "cluster"]),
        "lowest_cluster_on_time_pct": float(cluster_table.loc[0, "on_time_pct"]),
        "bottleneck_orders": bottleneck_orders,
        "test1_mean_a": float(t1_mean_a),
        "test1_mean_b": float(t1_mean_b),
        "test1_t": float(t1_t),
        "test1_df": float(t1_df),
        "test1_p_one_tail": float(t1_p),
        "test1_reject_h0": t1_reject,
        "test2_mean_a": float(t2_mean_a),
        "test2_mean_b": float(t2_mean_b),
        "test2_t": float(t2_t),
        "test2_df": float(t2_df),
        "test2_p_one_tail": float(t2_p),
        "test2_reject_h0": t2_reject,
    }

    tables = {
        "cell": cell_table,
        "band": band_table,
        "category": category_table,
        "cluster": cluster_table,
    }
    return results, tables


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    results, tables = run_part_b()

    tables["cell"].to_csv("outputs/part_b_cell_table.csv", index=False, float_format="%.4f")
    tables["band"].to_csv("outputs/part_b_band_table.csv", index=False, float_format="%.4f")
    tables["category"].to_csv("outputs/part_b_category_table.csv", index=False, float_format="%.4f")
    tables["cluster"].to_csv("outputs/part_b_cluster_table.csv", index=False, float_format="%.4f")

    with open("outputs/part_b_results.txt", "w") as f:
        for k, v in results.items():
            f.write(f"{k} = {fmt(v)}\n")

    print("Part B complete! Check outputs/part_b_results.txt and the 4 CSV tables in outputs/")