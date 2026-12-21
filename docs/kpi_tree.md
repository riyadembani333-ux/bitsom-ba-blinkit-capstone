# KPI Tree — Blinkit 10-Minute Delivery SLA

## Visual Hierarchy

- **North Star:** On-Time Delivery Rate (`on_time_pct` = **77.9025%**)
  - **Influencing Metrics (Operational Drivers)**
    - Evening Peak Order Share (`evening_peak_orders / rows_clean` = **31.5663%**)
    - Fruits & Vegetables Order Share (`fruits_veg_orders / rows_clean` = **21.6510%**)
    - Mean Delivery Time (`mean_delivery_min` = **8.7362 min**)
    - Daily Order Volume (`rows_clean / distinct_order_dates` = **311.9286 orders/day**)
  - **Guardrail Metrics (Do Not Harm)**
    - Strict On-Time Delivery Rate (`on_time_pct_strict` = **65.0905%**)
    - Median Delivery Time (`median_delivery_min` = **9.0000 min**)
    - Blank Delivery Time Share (`blank_delivery_min / rows_after_dedupe` = **2.9556%**)

---

## Metric Definitions, Values, Owners & Mechanics

| Level | Metric | Exact Formula / Output Key | Value (from `outputs/part_a_results.txt`) | Owning Team (Single Role) | How It Moves the North Star / How Pushing the North Star Could Harm It |
|---|---|---|---|---|---|
| **North Star** | On-Time Delivery Rate | `on_time_pct` (`mean(delivery_min <= 10) * 100`) | **77.9025%** | Head of Delivery Operations | Measures the share of cleaned orders (`rows_clean = 8,734`) delivered within the fixed 10-minute SLA promise. |
| **Influencing** | Evening Peak Order Share | `evening_peak_orders / rows_clean * 100` | **31.5663%** (`2,757 / 8,734`) | Demand & Pricing Operations Manager | Concentrating nearly a third of orders into the 19:00–22:59 evening window strains dark-store packing and rider availability, directly pulling `on_time_pct` down unless demand is smoothed or peak shifts are reinforced. |
| **Influencing** | Fruits & Vegetables Order Share | `fruits_veg_orders / rows_clean * 100` | **21.6510%** (`1,891 / 8,734`) | Fresh Category & Dark-Store Fulfillment Manager | Fresh produce requires manual weighing, quality checks, and careful bagging in the dark store, so a higher share of Fruits & Vegetables orders lengthens prep time and lowers `on_time_pct`. |
| **Influencing** | Mean Delivery Time | `mean_delivery_min` (mean of cleaned `delivery_min`) | **8.7362 min** | Last-Mile Dispatch & Fleet Manager | Lowering average door-to-door delivery time through faster picking, dispatch, and routing shifts the overall delivery distribution left, pushing more orders under the 10-minute SLA threshold and raising `on_time_pct`. |
| **Influencing** | Daily Order Volume | `rows_clean / distinct_order_dates` | **311.9286 orders/day** (`8,734 / 28`) | City Capacity & Growth Operations Manager | Higher daily order volume increases queue pressure on dark-store pickers and available riders, which can erode `on_time_pct` whenever order intake outpaces staffing and fleet capacity. |
| **Guardrail** | Strict On-Time Delivery Rate | `on_time_pct_strict` (`mean(delivery_min < 10) * 100`) | **65.0905%** | Service Quality & SLA Governance Lead | Pushing teams solely to clear the `<= 10` minute cutoff encourages "gaming the buzzer" by letting deliveries bunch right at 10 minutes, which can inflate `on_time_pct` while leaving `on_time_pct_strict` flat or worse. |
| **Guardrail** | Median Delivery Time | `median_delivery_min` (median of cleaned `delivery_min`) | **9.0000 min** | Customer Experience & Fulfillment Quality Lead | Optimizing strictly for the 10-minute pass/fail boundary can cause dispatchers to batch or delay already-fast orders just to rescue borderline ones, pushing the typical customer's `median_delivery_min` closer to 10 minutes. |
| **Guardrail** | Blank Delivery Time Share | `blank_delivery_min / rows_after_dedupe * 100` | **2.9556%** (`266 / 9,000`) | Rider App & Data Engineering Lead | Aggressive SLA targets can incentivize riders or store teams to skip logging completion timestamps on late orders (or ignore telemetry failures), making `on_time_pct` look artificially higher while increasing the share of unrecorded deliveries. |

---

## Analytics Maturity & Role of Part C

This KPI tree is **descriptive** because it summarises what already happened across the 28-day historical window using Part A outputs, whereas Part C adds the **prescriptive** layer by translating the diagnostic findings into concrete operational recommendations and quantified actions for what Blinkit should do next to improve on-time delivery.