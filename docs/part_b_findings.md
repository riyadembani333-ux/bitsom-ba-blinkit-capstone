# Part B Findings — Where the 10-Minute Promise Breaks

### (a) The Three Bottleneck Patterns and the Gap to the Fourth-Lowest Cell
Across all 24 cluster-and-time-band cells (`cells_with_150_or_more = 24`), the three worst-performing bottleneck cells account for **1,323** of the **8,734** clean orders (`1,323 / 8,734 * 100 = 15.1477%`) and sit sharply below the rest of the network:

1. **`Andheri | Evening`**: **8.2627%** on-time delivery rate
2. **`Koramangala | Evening`**: **30.5785%** on-time delivery rate
3. **`Whitefield | Lunch`**: **51.4986%** on-time delivery rate

The fourth-lowest cell is **`Powai | Evening`** at **70.1717%**, which sits **18.6731 percentage points** higher than `Whitefield | Lunch` (`70.1717 - 51.4986 = 18.6731`), **39.5932 percentage points** higher than `Koramangala | Evening` (`70.1717 - 30.5785 = 39.5932`), and **61.9090 percentage points** higher than `Andheri | Evening` (`70.1717 - 8.2627 = 61.9090`), confirming a clear cliff between the three bottleneck cells and the rest of the network.

---

### (b) Lowest Band, Category, and Cluster — and What Cluster Averages Hide
Looking at one dimension at a time, the weakest segments are:
- **Lowest time band:** `Evening` at **54.2256%** on-time
- **Lowest product category:** `Fruits & Vegetables` at **62.8239%** on-time
- **Lowest cluster:** `Andheri` at **64.9351%** on-time

Relying on cluster-level averages alone would have hidden severe time-specific breakdowns: **Whitefield** averages **76.5722%** overall—only **1.3303 percentage points** below the company-wide rate of **77.9025%** (`77.9025 - 76.5722 = 1.3303`)—which masks its `Whitefield | Lunch` failure at **51.4986%** (`76.5722 - 51.4986 = 25.0736` percentage points worse than its own cluster average). Similarly, **Andheri**'s overall **64.9351%** hides a near-total collapse during `Andheri | Evening` at **8.2627%** (`64.9351 - 8.2627 = 56.6724` percentage points lower), and **Koramangala**'s **71.8623%** hides `Koramangala | Evening` at **30.5785%** (`71.8623 - 30.5785 = 41.2838` percentage points lower).

---

### (c) The Boundary Note (`on_time_pct` vs. `on_time_pct_strict`)
Using the inclusive rule (`delivery_min <= 10`), the overall on-time rate is **`on_time_pct = 77.9025%`**, whereas the strict rule (`delivery_min < 10`) drops it to **`on_time_pct_strict = 65.0905%`**—a gap of **12.8120 percentage points** (`77.9025 - 65.0905 = 12.8120`) made up entirely of orders delivered in exactly 10 minutes. Because changing that single boundary shifts the headline SLA by **12.8120 percentage points**, "within 10 minutes" must always be written explicitly as `<= 10` or `< 10` so operations, leadership, and customer-facing promises are measuring the exact same standard.

---

### (d) Test 1 — Bottleneck Cells vs. All Other Orders
- **Hypotheses (one-tailed Welch's t-test, `alpha = 0.05`):**
  - **$H_0$:** `mean(a) >= mean(b)` (non-bottleneck orders `a` take at least as long on average as bottleneck orders `b`).
  - **$H_1$:** `mean(a) < mean(b)` (non-bottleneck orders `a` are faster on average than bottleneck orders `b`).
- **Results & Decision:** Non-bottleneck orders average **`test1_mean_a = 8.1374` minutes** compared to **`test1_mean_b = 12.0907` minutes** inside the three bottleneck cells—a difference of **3.9533 minutes** (`12.0907 - 8.1374 = 3.9533`), with `test1_t = -52.8482`, `test1_df = 1676.2445`, and **`test1_p_one_tail = 0.0000`**. Because `0.0000 < 0.05`, we **reject $H_0$** (`test1_reject_h0 = yes`).
- **Business meaning of a Type I error:** A Type I error (false positive) would mean concluding these three cells are genuinely slower when they are actually no worse than the rest, leading Blinkit to waste budget and management focus by shifting extra riders, dark-store pickers, or incentives into cells that do not truly need them.
- **Why the p-value overstates the evidence:** Because the three bottleneck cells were hand-picked *after* scanning this exact dataset for the lowest `on_time_pct` values, testing them on the same data is a post-selection comparison rather than a fair, pre-specified test, which makes the resulting p-value artificially extreme.

---

### (e) Test 2 — Control Comparison (Thane vs. Powai)
- **Hypotheses (one-tailed Welch's t-test, `alpha = 0.05`):**
  - **$H_0$:** `mean(a) >= mean(b)` (Thane orders `a` take at least as long on average as Powai orders `b`).
  - **$H_1$:** `mean(a) < mean(b)` (Thane orders `a` are faster on average than Powai orders `b`).
- **Results & Decision:** Thane averages **`test2_mean_a = 8.2602` minutes** and Powai averages **`test2_mean_b = 8.3104` minutes** (a difference of `8.3104 - 8.2602 = 0.0502` minutes), yielding `test2_t = -0.6139`, `test2_df = 2882.7790`, and **`test2_p_one_tail = 0.2697`**. Because `0.2697 >= 0.05`, we **fail to reject $H_0$** (`test2_reject_h0 = no`).
- **Why failing to reject $H_0$ does not prove equality:** Failing to reject $H_0$ only means our sample did not provide strong enough evidence at `alpha = 0.05` to conclude Thane is faster than Powai—it does not prove the two clusters have identical true mean delivery times, since a small real difference could easily remain hidden inside sampling noise.
- **Business meaning of a Type II error:** A Type II error (false negative) would mean missing a genuine speed advantage in Thane (or a real operational drag in Powai) when one actually exists, causing operations to treat both clusters as identical and miss an opportunity to replicate Thane's practices or fix an early slowdown in Powai.

---

### (f) Correlation, Not Causation
Finding that a specific cluster-and-time cell has a low `on_time_pct` only pinpoints *where and when* the 10-minute promise correlates with delays rather than proving the neighbourhood or clock hour itself *causes* them, because a lurking variable such as **local rider supply shortages (`riders_per_open_order`)** during those exact windows could be the true driver behind the slower deliveries.