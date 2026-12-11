# EnerVision — Week 6 Summary Report
## Frontend Foundation & Application Layout

> **Project:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 6 of 14  
> **Date:** October 2026  
> **Status:** Completed & Empirically Verified  

---

## 1. Executive Summary

During **Week 6**, the **frontend foundation and reusable application layout** for EnerVision were fully constructed and verified against the PHP backend and MySQL database established in prior weeks.

### Key Accomplishments
1. **Reusable Application Shell:** Implemented a unified desktop/tablet/mobile layout consisting of a fixed dark slate sidebar (`.ev-sidebar`), sticky top navbar (`.ev-top-navbar`), fluid content area, and informative application footer (`.ev-app-footer`).
2. **Standard Tech Stack (Zero Bloat):** Built strictly with **HTML5, CSS3, Bootstrap 5.3.3, and vanilla JavaScript (ES6+)** without React, Vue, or heavy dependencies, tailored for academic clarity and high performance.
3. **Responsive Navigation:** Created clean, intuitive navigation covering **Dashboard, Energy Data, Predictions, Reports, Settings, and Logout**, complete with visually distinct active page indicators and mobile drawer toggle.
4. **Dashboard Page:** Built the primary system overview featuring 4 KPI metric cards, a dynamic SVG 24-month trend chart with seasonal summer peak highlighting, an honest upcoming ML forecast card (clearly badged without fabricated predictions), and a recent 5-month records activity table.
5. **Energy Data Page:** Built the historical data exploration page featuring a full data table, instant multi-parameter filtering (year, month, text search, and chronological sort), client pagination, empty state fallback, and a single-record inspection modal.
6. **Reusable Component System:** Implemented consistent design tokens, custom cards, stat cards, tables, badges, skeleton loading states, empty state containers, alert banners with retry triggers, and a System Settings & Preferences modal.
7. **Modular JavaScript Architecture:** Created `ApiClient` (`frontend/js/api.js`) with automatic base URL detection, standardized JSON envelope handling, loading listeners, and unified error dispatching.
8. **Accessibility & Responsive Design:** Enforced WCAG 2.1 AA practices, including an accessible skip link (`.ev-skip-link`), visible focus outlines, semantic landmark tags, and responsive viewport breakpoints ($< 768\text{px}$, $768–991\text{px}$, and $\ge 992\text{px}$).
9. **Rigorous Verification:** Executed **8 automated Pytest suite tests** (`tests/test_frontend.py`) and **33 PHP backend tests** (`tests/test_backend.php`), achieving a **100% pass rate** with **zero regressions**.

---

## 2. Frontend Structure

```
frontend/
├── assets/                     # Brand icons and static visual assets
├── css/
│   └── style.css               # Design tokens, components, responsive layout
├── js/
│   ├── api.js                  # Reusable HTTP client, error handler, resource APIs
│   ├── app.js                  # Drawer controls, live health check, formatters, settings
│   ├── dashboard.js            # Dashboard KPI metrics, dynamic SVG trend chart
│   └── energy-data.js          # Table filtering, pagination, inspection modal
├── pages/
│   ├── dashboard.html          # Overview dashboard with live KPIs and SVG trend
│   ├── energy-data.html        # Historical records table with multi-filter controls
│   ├── predictions.html        # ML forecasting roadmap & interface preview
│   ├── reports.html            # Comparative reporting & audit export preview
│   └── login.html              # Authentication portal with dev credentials hint
└── index.html                  # Public landing portal & architecture showcase
```

---

## 3. Pages Created & Configured

| Page | File | Purpose | Backend Integration |
| :--- | :--- | :--- | :--- |
| **Landing Portal** | [`frontend/index.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/index.html) | Public project overview, building overview card (`Hog_office_Betsy`), architecture pillars | Static & link navigation |
| **System Dashboard** | [`frontend/pages/dashboard.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/dashboard.html) | High-level energy KPI cards, 24-month SVG chart, recent activity table | Live fetch: `/backend/api/energy/index.php` |
| **Energy Data** | [`frontend/pages/energy-data.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/energy-data.html) | Full historical observations table, multi-filter toolbar, pagination, record detail modal | Live fetch: `/backend/api/energy/index.php` and `get.php` |
| **Predictions Placeholder** | [`frontend/pages/predictions.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/predictions.html) | Honest ML forecast placeholder badged as upcoming in Weeks 9–12; Scikit-learn Linear Regression roadmap | Client-side navigation & roadmap preview |
| **Reports Placeholder** | [`frontend/pages/reports.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/reports.html) | Honest comparative reporting placeholder badged as upcoming in Week 13; export format previews | Client-side navigation & roadmap preview |
| **User Authentication** | [`frontend/pages/login.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/login.html) | Account login view, password visibility toggle, client validation, local test credentials hint | Client validation & redirect to dashboard |

---

## 4. Reusable UI Components Implemented

1. **Cards & Containers:**
   * `.ev-card`: Standardized card container with header and body.
   * `.ev-stat-card`: Elevated metric card with colored top accent border (`accent-blue`, `accent-amber`, `accent-emerald`), large numeric value ($1.75\text{rem}$), and circular icon wrapper.
2. **Buttons:**
   * `.btn-ev-primary`: Brand teal primary action button with shadow elevation.
   * `.btn-ev-outline`: Crisp slate outline button for secondary actions.
3. **Data Tables:**
   * `.ev-table`: Clean table styling with uppercase header cells, alternating hover row backgrounds, and tabular numbers for kWh and kW measurements.
   * `.ev-table-wrapper`: Responsive overflow container for mobile horizontal scrolling.
4. **State Indicators & Feedback:**
   * `.ev-skeleton`: Smooth animated gradient pulse simulating content during asynchronous data loading.
   * `.ev-state-box`: Clean empty state and error state container with circular icon and actionable buttons.
   * Alert banners with retry button for seamless error recovery.
5. **Modals:**
   * `#recordDetailModal`: Inspection modal displaying 11 attributes of any selected historical observation.
   * `#settingsModal`: System preferences modal managing display units (`kWh` vs. `MWh`) and displaying verified monolith environment details.

---

## 5. JavaScript API Client Architecture

The JavaScript client layer in `frontend/js/` provides an enterprise-quality abstraction while remaining 100% vanilla JavaScript:

```javascript
// Example: Consuming authentic BDG2 metrics from frontend
const summaryResp = await EnergyApi.getSummary();
const summary = summaryResp.data;
console.log(summary.total_consumption_kwh); // 11475365.26

// Example: Filtered records
const recordsResp = await EnergyApi.getAll({ year: 2016, sort: 'asc' });
const records = recordsResp.data; // 12 monthly records
```

* **Dynamic Origin Detection:** `_detectBaseUrl()` automatically detects whether the app is hosted under a root server (`http://127.0.0.1:8000/`) or an Apache subfolder (`http://localhost/enervision/`).
* **HTTP Method Support:** Standardized methods for `GET`, `POST`, `PUT`, and `DELETE`.
* **Safe Error Propagation:** Catches HTTP status errors and network dropouts, emitting user-friendly error messages through `ApiError`.

---

## 6. Verification & Test Summary

* **Automated Frontend Test Suite (`tests/test_frontend.py`):** **8 Passed, 0 Failed**
  * Directory and file structure verified.
  * Semantic HTML, heading hierarchy, and accessible skip link verified.
  * Layout shell and navigation consistency verified across all views.
  * CSS design tokens and responsive utilities verified.
  * JavaScript API client and page controllers verified.
  * Live HTTP asset availability verified on local server.
  * Authentic BDG2 backend API response payload consumption verified.
* **Backend Regression Suite (`tests/test_backend.php`):** **33 Passed, 0 Failed**
  * Database connectivity, PDO prepared statement emulation disabled verified.
  * All 24 historical monthly energy records verified.
  * Single record lookup, date range, and year range filters verified.
  * User credentials verification and BCrypt hashing verified.
  * Prediction persistence schema readiness verified.
  * Auth middleware session management verified.

---

## 7. Scope Discipline Confirmation

In strict compliance with the Week 6 prompt and Master Reference rules:
* ❌ No CSV file upload was implemented early (reserved for Week 7).
* ❌ No full authentication database sessions were enforced yet (reserved for later weeks).
* ❌ No machine learning models, prediction algorithms, or Python scripts were integrated early (reserved for Weeks 9–12).
* ❌ Zero fabricated predictions, synthetic buildings, or fake meter readings were added.
* ❌ No complex frontend frameworks (React, Vue, Vite, Tailwind) were introduced.

---

## 8. Readiness for Week 7

The system is in a verified state to begin **Week 7: Data Management UI**:
* **UI Foundation Ready:** The Energy Data page has disabled placeholder buttons (`Add Record`, `Upload CSV`) with `Week 7` badges, ready to be activated.
* **Backend API Ready:** The backend already has verified endpoints for creating records (`create.php`), updating records (`update.php`), and deleting records (`delete.php`).
* **Modal & Form Framework Ready:** The reusable modal, form styling, and validation classes are in place to support the manual data entry modal and CSV upload dropzone in Week 7.
