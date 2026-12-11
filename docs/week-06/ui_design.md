# EnerVision — UI Design & Component System Specification
## Week 6: Visual Hierarchy, Design Tokens & User Experience

> **Document Version:** 1.0.0  
> **Milestone:** Week 6 of 14 (Frontend Foundation & Application Layout)  
> **Target System:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Author:** Antigravity Engineering Agent  
> **Date:** October 2026  

---

## 1. Visual Language & Brand Philosophy

EnerVision’s visual language is tailored to communicate:
* **Energy & Sustainability:** Fresh teal and emerald tones evoke environmental efficiency and clean electricity management.
* **Technology & Data:** Structured tabular typography, crisp line grids, and high-contrast data cards.
* **Reliability & Simplicity:** A clean slate sidebar, calm light background, and generous whitespace ensure non-technical facility managers can digest information effortlessly without visual fatigue.

---

## 2. Design Tokens & Color Palette

All design variables are centralized as CSS custom properties in `frontend/css/style.css`:

| Token | CSS Variable | Hex Value | Semantic Purpose |
| :--- | :--- | :--- | :--- |
| **Primary Teal** | `--ev-primary` | `#0d9488` | Main brand accent, primary buttons, active nav indicators |
| **Primary Hover** | `--ev-primary-hover` | `#0f766e` | Interactive hover/focus state for primary controls |
| **Primary Subtle** | `--ev-primary-light` | `#ccfbf1` | Building profile pill, soft icon containers |
| **Accent Sky** | `--ev-accent` | `#0284c7` | Secondary metrics, informational links, focus rings |
| **Dark Slate** | `--ev-dark` | `#0f172a` | Fixed sidebar background, strong brand headers |
| **Dark Surface** | `--ev-dark-surface` | `#1e293b` | Sidebar hover state, dark container fills |
| **Body Canvas** | `--ev-body-bg` | `#f8fafc` | Main application background (low-glare off-white) |
| **Card Surface** | `--ev-card-bg` | `#ffffff` | Elevated data cards, tables, modal surfaces |
| **Border Gray** | `--ev-border` | `#e2e8f0` | Dividers, table gridlines, card borders |
| **Text Main** | `--ev-text` | `#1e293b` | High-contrast headings and body text (meets WCAG AA) |
| **Text Muted** | `--ev-text-muted` | `#64748b` | Subtitles, labels, tabular units |
| **Success** | `--ev-success` | `#10b981` | Online status indicator, summer peak highlights |
| **Warning / Notice** | `--ev-warning` | `#f59e0b` | Roadmap badges, upcoming feature alerts |
| **Danger** | `--ev-danger` | `#ef4444` | Peak demand highlights, error notification banners |

### Typography & Spacing
* **Font Family:** `system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`
* **Tabular Numbers:** Applied to numeric values (`font-variant-numeric: tabular-nums`) to ensure vertical alignment in tables and KPI stat cards.
* **Border Radii:** `--ev-radius-sm: 8px`, `--ev-radius-md: 12px`, `--ev-radius-lg: 16px`.
* **Elevations:**
  * `--ev-shadow-sm`: `0 1px 3px rgba(15, 23, 42, 0.05)` (Default card rest)
  * `--ev-shadow-md`: `0 4px 6px -1px rgba(15, 23, 42, 0.07)` (Card hover / active modals)
  * `--ev-shadow-lg`: `0 10px 15px -3px rgba(15, 23, 42, 0.08)` (Dropdown menus)

---

## 3. Reusable UI Components Catalog

### 3.1. Cards (`.ev-card`)
The fundamental container for all content blocks.
* Features clean 1px border (`#e2e8f0`), rounded corners (`12px`), and subtle elevation.
* Includes `.ev-card-header` (flexbox with title and actions) and `.ev-card-body` (padded content canvas).

### 3.2. Stat Metric Cards (`.ev-stat-card`)
Specialized KPI cards designed for executive summary numbers:
* Features a prominent $3\text{px}$ colored top border accent.
* Accents: Primary Teal (Total Energy), Sky Blue (Monthly Average), Emerald (Latest Month), Amber (Dataset Record Count).
* Displays a large $1.75\text{rem}$ bold metric value, descriptive subtitle, and circular icon badge.

### 3.3. Buttons
* **`.btn-ev-primary`:** Solid teal background with white text; elevates slightly with shadow on hover.
* **`.btn-ev-outline`:** White background with subtle slate border and dark text; provides accessible secondary actions.

### 3.4. Tables (`.ev-table`)
* Wrapped inside `.ev-table-wrapper` for seamless horizontal scrolling on small viewports.
* Header row (`th`): Uppercase, muted slate, subtle bottom border.
* Row hover effect: Gentle background change to `#f1f5f9`.
* Aligned columns: Text left-aligned; numeric kWh and kW measurements right-aligned or bolded.

### 3.5. State Containers
1. **Loading State:**
   * CSS Skeleton loaders (`.ev-skeleton`): Smooth shimmering pulse gradient simulating content during API fetch.
   * Bootstrap spinner indicators for buttons and initial page loads.
2. **Empty State (`.ev-state-box`):**
   * Centered icon in circular muted container (`.ev-state-icon.empty`).
   * Explanatory title and clear recommendation text.
   * Action button (e.g., "Reset Filters").
3. **Error State:**
   * Bootstrap alert banner with danger icon (`bi-exclamation-triangle-fill`).
   * Actionable retry button allowing non-technical users to reload without full browser refresh.
4. **Upcoming Feature Notice (`.ev-upcoming-card`):**
   * Dashed border with subtle background fill.
   * Amber pill badge: "In Development: Weeks 9–12".
   * Explicitly details planned functionality without generating fake figures.

### 3.6. Modals
* **Record Inspection Modal (`#recordDetailModal`):** Accessible Bootstrap modal displaying all 11 attributes of a selected monthly observation (building, meter, date, kWh, mean, peak, minimum, standard deviation, observation hours, and time index).
* **System Settings Modal (`#settingsModal`):** Allows users to inspect active architectural settings (monolith layer details, MySQL database status, target building constraints) and customize the display consumption unit (kWh vs. MWh).

---

## 4. Responsive Design & Viewport Adaptability

The layout adapts across three primary screen classes:

```
┌─────────────────────────────────┬─────────────────┬──────────────────────────────────┐
│ Viewport Class                  │ Width           │ Adaptation Strategy              │
├─────────────────────────────────┼─────────────────┼──────────────────────────────────┤
│ **Desktop / Large Screens**     │ $\ge 992\text{px}$ │ Fixed left sidebar ($260\text{px}$),│
│                                 │                 │ fluid main content area, 4-col   │
│                                 │                 │ metric card grid, side-by-side   │
│                                 │                 │ chart and preview cards.         │
├─────────────────────────────────┼─────────────────┼──────────────────────────────────┤
│ **Tablets / Medium Screens**    │ $768\text{px} - 991\text{px}$│ Collapsed off-canvas sidebar,   │
│                                 │                 │ visible hamburger toggle button, │
│                                 │                 │ 2-column metric cards grid,      │
│                                 │                 │ stacked chart and roadmap blocks.│
├─────────────────────────────────┼─────────────────┼──────────────────────────────────┤
│ **Mobile / Small Screens**      │ $< 768\text{px}$│ Single-column stacked cards,     │
│                                 │                 │ horizontally scrollable table,   │
│                                 │                 │ compact header with icon buttons,│
│                                 │                 │ slide-over drawer navigation.    │
└─────────────────────────────────┴─────────────────┴──────────────────────────────────┘
```

---

## 5. Accessibility (WCAG 2.1 AA Compliance)

1. **Semantic Structure:** Native `<header>`, `<nav>`, `<aside>`, `<main>`, `<section>`, and `<footer>` elements provide standard landmarks for assistive screen readers.
2. **Keyboard Navigation & Skip Link:**
   * `.ev-skip-link` enables keyboard users to skip directly to `#mainContent`.
   * Visible focus indicators (`outline: 2px solid var(--ev-border-focus)`) on all interactive buttons, inputs, links, and modal triggers.
   * `Escape` key closes the mobile sidebar drawer.
3. **Color Contrast:**
   * Headings and body text maintain a contrast ratio exceeding $7:1$ against the light background (`#1e293b` on `#f8fafc`).
   * Primary button text (`#ffffff` on `#0d9488`) exceeds $4.5:1$.
4. **Descriptive Text & ARIA Attributes:**
   * Every form input has an explicitly associated `<label for="...">`.
   * Decorative icons are hidden from assistive technology with `aria-hidden="true"`.
   * Dynamic loading indicators include `.visually-hidden` accessible text.
   * Live connection badge is marked with `role="status"` and `aria-live="polite"`.
