# EnerVision — Frontend Architecture Specification
## Week 6: Reusable Application Layout & Client Foundation

> **Document Version:** 1.0.0  
> **Milestone:** Week 6 of 14 (Frontend Foundation & Application Layout)  
> **Target System:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Author:** Antigravity Engineering Agent  
> **Date:** October 2026  

---

## 1. Architectural Role in Three-Layer Monolith

EnerVision follows a strict **Three-Layer Monolithic Architecture** calibrated for an academic university graduation project:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER (WEEK 6 SCOPE)                    │
│   HTML5 • CSS3 Custom Design System • Bootstrap 5.3.3 • Vanilla ES6+   │
│   Reusable Shell • Responsive Sidebar • Sticky Header • Dynamic Views  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP Fetch (JSON Requests)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER (WEEK 5 BACKEND)                   │
│   Native PHP 8.2 • PDO Prepared Statements • REST Endpoints • Services │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ SQL Queries (utf8mb4)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     DATA LAYER (WEEK 4 DATABASE)                       │
│   MySQL 8.0 / MariaDB (InnoDB) • 24 Verified BDG2 Monthly Records      │
└────────────────────────────────────────────────────────────────────────┘
```

The presentation layer is decoupled from server-side rendering engines (no Blade, Twig, or Smarty) and from heavyweight enterprise JavaScript frameworks (no React, Vue, Angular). Instead, it employs **native standards-compliant HTML5, modular CSS3, Bootstrap 5.3.3, and clean vanilla JavaScript (ES6+)**. This guarantees that the project remains accessible, performant, and transparent for university academic evaluation.

---

## 2. Directory Structure

```
frontend/
│
├── css/
│   └── style.css                 # Custom design tokens, components, and layout overrides
│
├── js/
│   ├── api.js                    # Reusable HTTP client, error handler, and API resource maps
│   ├── app.js                    # Core layout routines, drawer controls, formatters, settings
│   ├── dashboard.js              # Dashboard KPI controller & dynamic SVG trend chart
│   └── energy-data.js            # Energy data table controller, search, filters & inspection modal
│
├── pages/
│   ├── dashboard.html            # Primary system overview & historical trend dashboard
│   ├── energy-data.html          # Historical monthly records table with multi-filter controls
│   ├── predictions.html          # Machine learning forecast placeholder & architecture roadmap
│   ├── reports.html              # Comparative reporting & audit export placeholder
│   └── login.html                # User authentication & developer credential portal
│
├── assets/                       # Static brand imagery, icons, and visual artifacts
│
└── index.html                    # Public landing page portal & architecture showcase
```

---

## 3. Reusable Application Layout Shell

Every internal application page (`dashboard.html`, `energy-data.html`, `predictions.html`, `reports.html`) shares an identical, battle-tested layout geometry:

```
┌────────────────────────────────────────────────────────────────────────┐
│  Accessible Skip-to-Content Link (.ev-skip-link)                       │
├───────────────────┬────────────────────────────────────────────────────┤
│                   │ TOP HEADER NAVBAR (.ev-top-navbar)                 │
│                   │ [Toggle] [Building Badge] [Health Pill] [Account ▾]│
│  SIDEBAR          ├────────────────────────────────────────────────────┤
│  (.ev-sidebar)    │ MAIN CONTENT BODY (.ev-content-body)               │
│                   │                                                    │
│  • Brand Logo     │  [Page Intro Block]                                │
│  • Overview Nav   │  [Alert Notification Containers]                   │
│  • Data & ML Nav  │  [KPI Metric Cards Grid]                           │
│  • System Nav     │  [Visualizations / Data Tables / Feature Cards]    │
│  • User Card Foot │                                                    │
│                   ├────────────────────────────────────────────────────┤
│                   │ APPLICATION FOOTER (.ev-app-footer)                │
│                   │ EnerVision Copyright &copy; 2026 • BDG2 Attribution│
└───────────────────┴────────────────────────────────────────────────────┘
```

### Layout Components

1. **Accessible Skip-to-Content Link (`.ev-skip-link`):** Hidden off-screen by default; becomes visible when focused via Tab key, allowing keyboard users to bypass navigation.
2. **Fixed Sidebar Drawer (`.ev-sidebar`):**
   * Desktop ($> 992\text{px}$): Fixed at $260\text{px}$ width on the left, dark slate finish (`#0f172a`).
   * Mobile/Tablet ($\le 991\text{px}$): Hidden off-canvas via CSS transform (`translateX(-100%)`); slides out smoothly when toggled.
   * Backdrop Overlay (`#evSidebarBackdrop`): Translucent dimmed barrier that closes the drawer on click.
3. **Sticky Top Header (`.ev-top-navbar`):**
   * Mobile hamburger toggle button.
   * Target building profile pill (`Hog_office_Betsy`).
   * Live backend connection status indicator (`#evConnectionStatus`).
   * User account dropdown menu with profile summary, settings trigger, switch account, and sign out.
4. **Content Canvas (`.ev-content-body`):** Fluid, responsive container with consistent 1.75rem padding.
5. **Application Footer (`.ev-app-footer`):** Clean metadata ribbon displaying academic project details, dataset attribution, and architecture notes.

---

## 4. JavaScript Communication & Service Architecture

Client-side communication is consolidated into reusable, modular classes in `frontend/js/`:

### 4.1. Reusable API Client (`frontend/js/api.js`)

* **`ApiClient` Class:**
  * **Auto Base URL Detection (`_detectBaseUrl`):** Dynamically determines API location across both XAMPP subfolder deployments (`http://localhost/enervision/backend/api`) and direct root local development servers (`http://127.0.0.1:8000/backend/api`).
  * **Unified Method Dispatcher (`request`):** Supports `GET`, `POST`, `PUT`, `PATCH`, and `DELETE`.
  * **JSON Envelope Normalization:** Automatically parses backend responses matching `{ success: bool, message: string, data: mixed, errors?: object }`.
  * **Global Loading State Listener (`onLoading`):** Dispatches active request count for spinner toggling.
  * **Safe Error Wrapping (`ApiError`):** Translates network anomalies or HTTP errors ($400, 404, 422, 500$) into structured JavaScript exceptions without exposing raw PHP stack traces.
* **Resource API Singletons:**
  * `EnergyApi`: Methods `getSummary(year, buildingId)`, `getAll(filters)`, `getById(id)`, `create(data)`, `update(data)`, `delete(id)`.
  * `UserApi`: Methods `getAll()`, `getById(id)`, `getByEmail(email)`, `create(data)`.
  * `PredictionApi`: Prepared methods `getAll()`, `save(data)`.

### 4.2. Common UI Helper (`frontend/js/app.js`)

* **Drawer Navigation:** Controls mobile sidebar open/close, backdrop clicks, and keyboard `Escape` dismissals.
* **Live Health Check (`setupConnectionIndicator`):** Sends a lightweight background request to `/backend/api/energy/index.php?summary=1` upon page initialization. Displays green "Backend Online" or amber "Backend Offline".
* **Formatting Utilities:**
  * `formatKwh(num)`: Formats numbers as localized comma-separated strings with 2 decimals followed by ` kWh`.
  * `formatNumber(num, decimals)`: General numeric formatting.
  * `getMonthName(monthNum)`: Converts month integer ($1–12$) to English name ($January–December$).
* **System Settings Preferences (`setupSettingsModal`):** Manages modal preferences, persists preferred energy display units (`kWh` vs. `MWh`) to browser `localStorage`, and displays instant user feedback.

### 4.3. Dashboard Controller (`frontend/js/dashboard.js`)

* **Asynchronous Data Hydration:** Queries `EnergyApi.getSummary()` and `EnergyApi.getAll()` concurrently.
* **KPI Card Population:** Hydrates Total 2-Year Consumption ($11,475,365.26\text{ kWh}$), Monthly Average ($478,140.22\text{ kWh}$), Latest Recorded Month ($442,504.60\text{ kWh}$ in Dec 2017), and Dataset Total ($24\text{ Months}$).
* **Dynamic SVG Trend Visualization:** Constructs a responsive SVG bar chart directly from 24 authentic monthly readings. Highlights seasonal summer cooling peaks (June–August) in teal and standard baseline load in sky blue.
* **Recent Activity Table:** Displays latest 5 historical monthly records in reverse chronological order.

### 4.4. Energy Data Controller (`frontend/js/energy-data.js`)

* **Client Filter Pipeline:** Instant multi-parameter filtering by calendar year, month, search query, and chronological sorting.
* **Pagination Engine:** Handles client-side pagination with 10 records per page, dynamic page numbered links, and record counter (`Showing 1–10 of 24 records`).
* **Record Inspection Modal:** Retrieves record attributes via `EnergyApi.getById(id)` and populates detailed modal breakdown.
* **Robust State Containers:** Toggles skeleton loaders during fetch, user-friendly empty state when search filters yield zero rows, and error banners with retry triggers.

---

## 5. Security & Academic Scope Discipline

1. **Zero Data Fabrication:** All presented metrics are retrieved from the MySQL database populated with verified BDG2 recordings.
2. **XSS Protection:** Content injection strictly uses `textContent` and safe DOM manipulation, avoiding dangerous `innerHTML` concatenation on unvalidated user strings.
3. **Error Isolation:** Backend fatal errors are caught and transformed into user-friendly notices; technical database credentials or server paths are never surfaced.
4. **Strict Scope Discipline:** CSV upload and ML forecasting features are badged honestly as scheduled for future development phases (Weeks 7 and 9–12), with buttons properly disabled.
