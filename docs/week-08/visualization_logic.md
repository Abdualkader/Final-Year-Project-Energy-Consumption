# EnerVision — Visualization Logic & Statistical Calculations (Week 8)

## 1. Objective & Charting Rationale

The primary analytical goal of the EnerVision dashboard is to render commercial electricity consumption patterns immediately understandable to both technical facility managers and non-technical stakeholders.

Rather than relying on bloated charting frameworks with excessive dependencies, the dashboard incorporates **Chart.js 4.4 UMD** via CDN:
- **Lightweight & High-Performance:** Canvas-based rendering with hardware acceleration.
- **Responsive:** Automatically resizes with window geometry changes without chart distortion.
- **Accessible & Interactive:** Crisp hover tooltips, keyboard navigability, and legend toggling.
- **Zero Build Step:** Fully compatible with the clean Three-Layer Monolith architecture.

---

## 2. Statistical Formulas & Metric Calculations

All metrics displayed on the dashboard are calculated dynamically from verified database records.

### 2.1 Total Electricity Consumption ($E_{\text{total}}$)
The cumulative electricity consumption over the selected $N$ observation months:
$$E_{\text{total}} = \sum_{i=1}^{N} C_i \quad [\text{kWh}]$$
*Benchmark Value (24 Months):* **11,475,365.26 kWh**

### 2.2 Monthly Average Base Load ($\bar{E}$)
The arithmetic mean monthly consumption:
$$\bar{E} = \frac{1}{N} \sum_{i=1}^{N} C_i \quad [\text{kWh/month}]$$
*Benchmark Value (24 Months):* **478,140.22 kWh**

### 2.3 Maximum Consumption Peak ($E_{\text{max}}$)
$$E_{\text{max}} = \max_{1 \le i \le N} (C_i)$$
Identified Record: **Month 7 (July 2016)** with **1,002,230.32 kWh**.  
*Domain Explanation:* Driven by intensive commercial HVAC chiller loads during extreme summer heatwaves.

### 2.4 Minimum Consumption Trough ($E_{\text{min}}$)
$$E_{\text{min}} = \min_{1 \le i \le N} (C_i)$$
Identified Record: **Month 12 (December 2017)** with **202,201.65 kWh**.  
*Domain Explanation:* Driven by reduced commercial office occupancy, holiday curtailment, and mild winter weather.

### 2.5 Year-Over-Year Percentage Change ($\Delta \text{YoY}$)
Comparing annual totals between consecutive calendar years ($Y_2 = 2017$ vs $Y_1 = 2016$):
$$\Delta \text{YoY} = \left( \frac{E_{2017} - E_{2016}}{E_{2016}} \right) \times 100$$
- $E_{2016} = 5,969,299.86\text{ kWh}$
- $E_{2017} = 5,506,065.40\text{ kWh}$
- Difference: $-463,234.46\text{ kWh}$
$$\Delta \text{YoY} = \left( \frac{5,506,065.40 - 5,969,299.86}{5,969,299.86} \right) \times 100 = -7.76\%$$
A negative percentage represents **energy conservation / consumption reduction** from 2016 to 2017, styled with a green reduction badge.

---

## 3. Visualization 1: Historical Monthly Consumption Trend (Line Chart)

### Chart Configuration & Properties
- **Type:** `line`
- **X-Axis:** Chronological billing month labels (`Jan 2016`, `Feb 2016`, ..., `Dec 2017`).
- **Y-Axis:** Electricity Consumption in kilowatt-hours (kWh) formatted with thousand-separators (`k kWh`).
- **Aesthetic Styling:**
  - Line color: `#0d9488` (Teal primary brand).
  - Area Fill: Linear vertical gradient from `rgba(13, 148, 136, 0.28)` at the curve apex fading to `rgba(13, 148, 136, 0.0)` at the baseline.
  - Curve smoothing: Cubic spline interpolation with tension `0.35`.
  - Point styling: White border ring with 3.5px–5px solid teal disc, enlarging to 7px on hover.
- **Multidimensional Tooltip:**
  When hovering over any data point, the tooltip exposes:
  1. Billing Month & Year
  2. Total Monthly Electricity: `formatKwh(val)`
  3. Peak Demand: `record.peak_demand_kwh` kW
  4. Mean Hourly Load: `record.mean_hourly_kwh` kW

---

## 4. Visualization 2: Monthly Seasonal Comparison (Bar Chart)

### Chart Configuration & Properties
- **Type:** `bar`
- **X-Axis:** Calendar months 1 through 12 (`Jan`, `Feb`, `Mar`, `Apr`, `May`, `Jun`, `Jul`, `Aug`, `Sep`, `Oct`, `Nov`, `Dec`).
- **Y-Axis:** Monthly Electricity Consumption (kWh) starting from 0 to provide authentic proportionality.
- **Dataset Structure (Multi-Year Side-by-Side):**
  - **Year 2016 Bar:** Sky Blue (`rgba(56, 189, 248, 0.85)` with `#0284c7` border).
  - **Year 2017 Bar:** Deep Teal (`rgba(13, 148, 136, 0.85)` with `#0f766e` border).
  - Corner radius: `borderRadius: 4`.
  - Max bar thickness: `24px` to avoid oversized bars on wide screens.
- **Seasonal Analysis Value:**
  This visualization clearly demonstrates that both 2016 and 2017 exhibit identical seasonal profiles:
  - Moderate baseline loads from January through April (~240k – 290k kWh).
  - Massive summer cooling surge starting in May and peaking in July/August (reaching ~900k – 1,002k kWh).
  - Sharp autumn drop in October and winter taper in November/December.

---

## 5. Chart Lifecycle & State Management

To prevent browser memory leaks and ensure smooth interactions:
1. **Destruction & Recreation:** Whenever filters are applied or reset, existing Chart.js instances (`this.trendChart`, `this.comparisonChart`) are explicitly destroyed via `.destroy()` before new instances are bound to the canvas context.
2. **Empty-State Handling:** If a filter matches 0 records, the `<canvas>` element is hidden via CSS `.d-none` and a dedicated `.ev-state-box` displays an accessible message: *"No records match the selected filter criteria."*
3. **Single Record Handling:** If a filter matches exactly 1 record, Chart.js renders a clean isolated data point with appropriate axis padding.
4. **Error Handling:** If an API or network fault occurs, an error alert with a *"Retry"* button is rendered, allowing immediate recovery without losing page context.
