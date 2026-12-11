# EnerVision — Historical Energy Dashboard Design (Week 8)

## 1. System Context & Overview

The **Historical Energy Dashboard** is the analytical core of EnerVision. It transforms 24 months of validated electricity consumption data from the **Building Data Genome Project 2 (BDG2)** for commercial building **Hog_office_Betsy** into intuitive, actionable visualizations and metrics.

In compliance with academic project constraints, Week 8 strictly focuses on **historical data analytics and visualization**, without fabricating data or introducing early machine learning forecasts.

```mermaid
flowchart TD
    subgraph Data Layer ["MySQL Database (InnoDB)"]
        DB[(energy_data Table<br/>24 Monthly Observations)]
    end

    subgraph Service Layer ["PHP Backend (Native PDO)"]
        EDS[EnergyDataService]
        DAPI[GET /backend/api/dashboard/index.php]
    end

    subgraph Presentation Layer ["Bootstrap 5 Frontend + Chart.js"]
        Cards[5 Summary KPI Cards<br/>Total, Mean, Peak, Trough, Months]
        Filter[Filter Toolbar<br/>Year, Date Range, Reset]
        LineChart[Historical Trend Chart<br/>Chronological Month &rarr; kWh]
        BarChart[Seasonal Comparison Chart<br/>Jan&ndash;Dec 2016 vs 2017 Overlay]
        Table[Historical Records Table<br/>Instant Client-side Search]
    end

    DB -->|Prepared PDO SQL| EDS
    EDS -->|Summary, Timeline, Matrix| DAPI
    DAPI -->|JSON Envelope| Filter
    Filter -->|Dynamic Reactive Re-render| Cards
    Filter -->|Dynamic Reactive Re-render| LineChart
    Filter -->|Dynamic Reactive Re-render| BarChart
    Filter -->|Dynamic Reactive Re-render| Table
```

---

## 2. Information Architecture & Dashboard Components

The dashboard layout is engineered in an accessible, top-down hierarchy:

### 2.1 Navigation & Global Status Header
- **Sidebar Navigation:** Context-aware active link on Dashboard with badges indicating available historical records (24 Mo) and honest milestones for upcoming ML features (Weeks 9–12).
- **Sticky Top Bar:** Displays active commercial building profile (`Hog_office_Betsy (Office)`), backend connection status badge, quick link to full energy records management, and user account actions.
- **Page Title & Active Date Span:** Displays canonical date boundaries (`2016-01-01 to 2017-12-01`) dynamically synced with database records.

### 2.2 Interactive Filter Toolbar
- **Calendar Year Dropdown:** Options for "All Available Years (2016 – 2017)", "2016", and "2017" dynamically populated from backend query `getAvailableYears()`.
- **Date Range Inputs:** HTML5 date pickers (`start_date`, `end_date`) bounded by `min="2016-01-01"` and `max="2017-12-01"`.
- **Action Buttons:** "Apply Filter" executes backend query without page reload; "Reset" restores full 24-month baseline.
- **Validation Container:** Accessible warning banner (`role="alert"`) informing users if start date is after end date or dates are incomplete.

### 2.3 Summary KPI Cards (5 Metrics)
All metrics are computed from verified MySQL records:
1. **Total Consumption:** Cumulative electricity across the active window (`11,475,365.26 kWh` for 2 years).
2. **Monthly Average:** Arithmetic mean monthly base load (`478,140.22 kWh`).
3. **Highest Monthly Load:** Summer peak with value and date badge (`1,002,230.32 kWh`, badge: `Jul 2016`).
4. **Lowest Monthly Load:** Winter trough with value and date badge (`202,201.65 kWh`, badge: `Dec 2017`).
5. **Observation Coverage & Trend:** Count of months (`24 Months`) with dynamic Year-Over-Year percentage badge (`YoY: -7.76%`).

### 2.4 Data Visualizations (Two Complementary Perspectives)
- **Historical Monthly Consumption Trend (Line Chart):** Continuous 24-month chronological progression revealing cyclical patterns, baseline energy draw, and extreme weather peaks.
- **Monthly Seasonal Comparison (Bar Chart):** 12-month calendar overlay (Jan – Dec) placing 2016 and 2017 side-by-side to highlight year-over-year operational shifts and seasonal cooling surges.

### 2.5 Scope Guard: Upcoming Machine Learning Module
- A distinct, honest informational card explaining that the historical baseline is now validated and ready for Scikit-learn Linear Regression modeling in Weeks 9–12.

### 2.6 Historical Data Table
- A summarized view of the underlying records showing Billing Month, Canonical Date, Consumption (kWh), Mean Hourly Load (kW), Peak Demand (kW), and BDG2 Validation Status.
- Includes an instant, zero-latency client-side search input and direct link to the CRUD module in `energy-data.html`.

---

## 3. UI/UX & Responsive Layout Rules

| Breakpoint | Layout Adaptations |
|---|---|
| **Mobile (<576px)** | Single-column stack: Filter inputs wrap vertically, KPI cards stack 1 per row, charts maintain 260px height with horizontal touch scrolling, table scrolls within an accessible `.ev-table-wrapper`. |
| **Tablet (576px – 991px)** | Filter inputs arrange in 2x2 grid, KPI cards arrange 2 per row, line chart and bar chart stack vertically with full width. |
| **Desktop (&ge;992px)** | Filter toolbar renders in single horizontal row, 5 KPI cards arrange evenly across the row, line chart occupies 7 columns (`col-xl-7`) and seasonal bar chart occupies 5 columns (`col-xl-5`). |

---

## 4. Accessibility (WCAG 2.1 AA Compliance)

1. **Skip to Content Link:** Primary navigation bypass link (`.ev-skip-link`) active on keyboard focus (`Tab`).
2. **Semantic Structure:** Single `<h1>` page heading with logical `<h2>` and `<h3>` nested headings.
3. **Chart Accessibility:**
   - `<canvas>` elements equipped with `role="img"` and descriptive `aria-label` tags.
   - Interactive Chart.js tooltips provide exact numerical readings.
   - High-contrast colors: Teal (`#0d9488`) and Sky Blue (`#0284c7`) backed by distinct text descriptions and visual legends.
   - All chart data is completely mirrored in the historical table for screen reader users and users with visual impairments.
4. **Form Controls:** Every filter element has a semantic `<label for="...">` with keyboard visible focus indicators.
