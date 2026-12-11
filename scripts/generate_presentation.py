#!/usr/bin/env python3
"""
EnerVision — Mid-Term Evaluation Presentation Generator
Generates a professional 16:9 widescreen PowerPoint deck (.pptx)
with authentic project metrics, charts, tables, and speaker notes.
"""

import os
import pptx
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

# Color Palette Constants
BG_DARK = RGBColor(11, 19, 43)        # #0B132B Deep Navy
CARD_BG = RGBColor(28, 37, 65)        # #1C2541 Slate Navy
CARD_BORDER = RGBColor(58, 80, 107)   # #3A506B Soft Navy Border
CYAN_ACCENT = RGBColor(56, 189, 248)  # #38BDF8 Sky Cyan
GREEN_ACCENT = RGBColor(16, 185, 129) # #10B981 Emerald
AMBER_ACCENT = RGBColor(245, 158, 11) # #F59E0B Amber
TEXT_WHITE = RGBColor(248, 250, 252)  # #F8FAFC Pure Light
TEXT_MUTED = RGBColor(148, 163, 184)  # #94A3B8 Slate Gray
TEXT_BODY = RGBColor(226, 232, 240)   # #E2E8F0 Soft Light
HEADER_BG = RGBColor(15, 23, 42)      # #0F172A

FONT_TITLE = "Segoe UI"
FONT_BODY = "Segoe UI"


class PresentationBuilder:
    def __init__(self, output_path: str):
        self.prs = pptx.Presentation()
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
        self.blank_layout = self.prs.slide_layouts[6]
        self.output_path = output_path
        self.slide_count = 0

    def _set_slide_background(self, slide):
        bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5)
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_DARK
        bg.line.fill.background()
        return bg

    def _add_header(self, slide, category: str, title: str):
        # Header banner container
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.1))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        # Category/Breadcrumb
        p_cat = tf.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.name = FONT_TITLE
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = CYAN_ACCENT
        p_cat.space_after = Pt(4)

        # Main Title
        p_title = tf.add_paragraph()
        p_title.text = title
        p_title.font.name = FONT_TITLE
        p_title.font.size = Pt(24)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_WHITE

    def _add_footer(self, slide):
        self.slide_count += 1
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.0), Inches(11.7), Inches(0.35))
        tf = footer_box.text_frame
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = f"EnerVision  |  Mid-Term Evaluation  |  Week 6 Complete  |  Slide {self.slide_count:02d}"
        p.font.name = FONT_BODY
        p.font.size = Pt(9)
        p.font.color.rgb = TEXT_MUTED

    def _add_card(self, slide, left, top, width, height, title: str = "", fill_color=CARD_BG, border_color=CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = fill_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1)

        if title:
            tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.15), width - Inches(0.4), Inches(0.4))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.text = title
            p.font.name = FONT_TITLE
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = CYAN_ACCENT

        return card

    def _add_kpi(self, slide, left, top, width, height, number_str: str, label_str: str, accent_color=CYAN_ACCENT):
        self._add_card(slide, left, top, width, height, fill_color=CARD_BG)
        tb = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.15), width - Inches(0.3), height - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p_num = tf.paragraphs[0]
        p_num.text = number_str
        p_num.font.name = FONT_TITLE
        p_num.font.size = Pt(26)
        p_num.font.bold = True
        p_num.font.color.rgb = accent_color
        p_num.alignment = PP_ALIGN.CENTER
        p_num.space_after = Pt(2)

        p_lbl = tf.add_paragraph()
        p_lbl.text = label_str
        p_lbl.font.name = FONT_BODY
        p_lbl.font.size = Pt(10)
        p_lbl.font.color.rgb = TEXT_MUTED
        p_lbl.alignment = PP_ALIGN.CENTER

    def _set_speaker_notes(self, slide, text: str):
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = text

    # ==================== SLIDE BUILDERS ====================

    def create_title_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)

        # Center hero panel
        hero = self._add_card(slide, Inches(1.0), Inches(1.2), Inches(11.333), Inches(5.1), fill_color=CARD_BG)

        # Title text frame
        tb = slide.shapes.add_textbox(Inches(1.5), Inches(1.6), Inches(10.333), Inches(4.2))
        tf = tb.text_frame
        tf.word_wrap = True

        p_badge = tf.paragraphs[0]
        p_badge.text = "SENIOR GRADUATION PROJECT  |  MID-TERM EVALUATION"
        p_badge.font.name = FONT_TITLE
        p_badge.font.size = Pt(13)
        p_badge.font.bold = True
        p_badge.font.color.rgb = CYAN_ACCENT
        p_badge.space_after = Pt(12)

        p_title = tf.add_paragraph()
        p_title.text = "EnerVision"
        p_title.font.name = FONT_TITLE
        p_title.font.size = Pt(48)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_WHITE
        p_title.space_after = Pt(8)

        p_sub = tf.add_paragraph()
        p_sub.text = "Smart Web-Based Energy Consumption Prediction System"
        p_sub.font.name = FONT_BODY
        p_sub.font.size = Pt(20)
        p_sub.font.color.rgb = GREEN_ACCENT
        p_sub.space_after = Pt(24)

        p_details = tf.add_paragraph()
        p_details.text = (
            "Target Facility: Hog_office_Betsy (23,175.3 m² Commercial Office, BDG2 Dataset)\n"
            "Architecture: Three-Layer Monolith (Bootstrap 5 • PHP 8.2 PDO • MySQL 8 • Python 3.13 Scikit-learn)\n"
            "Status: Milestone 50% Delivered (Weeks 1 to 6 Complete • 66/66 Automated Tests Passing)"
        )
        p_details.font.name = FONT_BODY
        p_details.font.size = Pt(12)
        p_details.font.color.rgb = TEXT_MUTED

        self._set_speaker_notes(
            slide,
            "Good morning esteemed committee members and supervisor. I am proud to present the mid-term evaluation for EnerVision, a smart web-based energy consumption prediction system developed for our graduation project. Over the past six weeks, we established a solid, academically disciplined foundation—transforming authentic building energy data into an operational three-tier web application backed by an automated 66-test verification harness."
        )

    def create_overview_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Project Foundations", "Project Overview & Academic Discipline")

        # 4 KPI cards
        self._add_kpi(slide, Inches(0.8), Inches(1.6), Inches(2.7), Inches(1.1), "1 Building", "Hog_office_Betsy (Office)", CYAN_ACCENT)
        self._add_kpi(slide, Inches(3.8), Inches(1.6), Inches(2.7), Inches(1.1), "17,544", "Continuous Hourly Rows", GREEN_ACCENT)
        self._add_kpi(slide, Inches(6.8), Inches(1.6), Inches(2.7), Inches(1.1), "11.48 GWh", "2-Year Electricity Sum", AMBER_ACCENT)
        self._add_kpi(slide, Inches(9.8), Inches(1.6), Inches(2.7), Inches(1.1), "0.0%", "Missing / Fabricated Data", CYAN_ACCENT)

        # Card 1: Problem & Solution
        self._add_card(slide, Inches(0.8), Inches(2.9), Inches(5.7), Inches(3.9), "Problem & EnerVision Solution")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(3.4), Inches(5.3), Inches(3.2))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        bullets1 = [
            ("The Problem: ", "Building managers lack accessible, local, explainable tools to track electricity demand and forecast future utility budgets without complex enterprise subscriptions."),
            ("The Solution: ", "A lightweight web platform enabling monthly energy management, interactive historical trends, and machine-learning predictions."),
            ("Real-World Foundation: ", "Built on the peer-reviewed Building Data Genome Project 2 (BDG2, Miller et al., Nature Scientific Data, 2020)."),
            ("Turnkey Execution: ", "Runs locally on standard university workstation infrastructure (Apache, MySQL, PHP, Python).")
        ]
        for idx, (b_title, b_text) in enumerate(bullets1):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run()
            r1.text = b_title
            r1.font.bold = True
            r1.font.size = Pt(11)
            r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run()
            r2.text = b_text
            r2.font.size = Pt(11)
            r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        # Card 2: Academic Scope Discipline
        self._add_card(slide, Inches(6.8), Inches(2.9), Inches(5.7), Inches(3.9), "Academic Scope Discipline (Boundaries)")
        tb2 = slide.shapes.add_textbox(Inches(7.0), Inches(3.4), Inches(5.3), Inches(3.2))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        bullets2 = [
            ("Strictly ONE Building: ", "Focus is strictly on Hog_office_Betsy and its primary electricity meter. Multi-building enterprise sprawl is prohibited."),
            ("Zero Synthetic Data: ", "Never invent sensor readings, building attributes, or model metrics. All figures stem from authentic BDG2 records."),
            ("No Microservices Bloat: ", "Prohibits Kubernetes, distributed systems, and cloud-only dependencies. Clean Three-Layer Monolith architecture."),
            ("Explainable ML Models: ", "Prioritizes interpretable classical regression (Linear Regression) before complex deep learning black-boxes.")
        ]
        for idx, (b_title, b_text) in enumerate(bullets2):
            p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            r1 = p.add_run()
            r1.text = b_title
            r1.font.bold = True
            r1.font.size = Pt(11)
            r1.font.color.rgb = GREEN_ACCENT
            r2 = p.add_run()
            r2.text = b_text
            r2.font.size = Pt(11)
            r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "To maintain academic rigor and project feasibility, EnerVision strictly avoids enterprise over-engineering. We deliberately selected one authentic commercial office building from the BDG2 dataset: Hog_office_Betsy. We enforce a zero-fabrication rule—every number shown in our system represents actual measured electricity consumption. The architecture is a clean, local monolith designed for standard university environments."
        )

    def create_architecture_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 1: System Architecture", "Three-Layer Monolith Architecture & Design")

        # Three vertical layer cards
        layer_width = Inches(3.7)
        gap = Inches(0.3)

        # Layer 1: Presentation
        self._add_card(slide, Inches(0.8), Inches(1.6), layer_width, Inches(5.2), "1. Presentation Layer")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), layer_width - Inches(0.4), Inches(4.5))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        items1 = [
            ("Technologies:", " HTML5, CSS3, ES6 JavaScript, Bootstrap 5, Chart.js."),
            ("UI Modules:", " Executive Dashboard, Energy Data CRUD, Predictions View, Reports."),
            ("Client Logic:", " Modular scripts (api.js, app.js, dashboard.js, energy-data.js)."),
            ("Asynchronous Flow:", " AJAX Fetch API with dynamic loading states and error toasts."),
            ("Rationale:", " Lightweight, zero Node build steps required, 100% browser native.")
        ]
        for idx, (t, d) in enumerate(items1):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        # Layer 2: Application
        self._add_card(slide, Inches(0.8) + layer_width + gap, Inches(1.6), layer_width, Inches(5.2), "2. Application Layer")
        tb2 = slide.shapes.add_textbox(Inches(1.0) + layer_width + gap, Inches(2.1), layer_width - Inches(0.4), Inches(4.5))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        items2 = [
            ("Technologies:", " PHP 8.2 (Clean OOP & MVC pattern)."),
            ("Domain Models:", " User.php, EnergyData.php, Prediction.php entities."),
            ("Service Pattern:", " EnergyDataService, UserService, PredictionService."),
            ("Security & Guards:", " AuthMiddleware session handling, BCrypt hashing, Validation engine."),
            ("Standard Response:", " Uniform JSON response envelopes {success, data, error}."),
            ("ML Subprocess:", " Python 3.13 Scikit-learn executed via decoupled CLI/JSON bridge.")
        ]
        for idx, (t, d) in enumerate(items2):
            p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = GREEN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        # Layer 3: Data
        self._add_card(slide, Inches(0.8) + (layer_width + gap) * 2, Inches(1.6), layer_width, Inches(5.2), "3. Data Layer")
        tb3 = slide.shapes.add_textbox(Inches(1.0) + (layer_width + gap) * 2, Inches(2.1), layer_width - Inches(0.4), Inches(4.5))
        tf3 = tb3.text_frame
        tf3.word_wrap = True
        items3 = [
            ("Database Engine:", " MySQL 8.0 / MariaDB 10.4.32 (InnoDB)."),
            ("Character Set:", " utf8mb4 / utf8mb4_unicode_ci collation."),
            ("Database Access:", " PDO with ATTR_EMULATE_PREPARES=false (100% native SQL prepares)."),
            ("Relational Tables:", " users, energy_data, predictions, reports."),
            ("Data Integrity:", " Unique composite keys (building_id, meter_id, year, month)."),
            ("Seeder:", " Verified seed_database.php populating 24 monthly periods.")
        ]
        for idx, (t, d) in enumerate(items3):
            p = tf3.paragraphs[0] if idx == 0 else tf3.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = AMBER_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "Our architectural design strictly follows a classical Three-Layer Monolithic pattern. We deliberately avoided heavy framework overhead to retain maximum auditability and performance. The presentation layer uses Bootstrap 5 and Chart.js. The application layer features object-oriented PHP with domain models and services. The data layer uses MySQL InnoDB with native prepared statements. Crucially, the Python ML module is decoupled from the web server, communicating through a clean CLI JSON subprocess bridge."
        )

    def create_core_functionality_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 2: Core Functionality", "Data Preprocessing & Monthly Aggregation Pipeline")

        # Left side: Explanation & Stats
        self._add_card(slide, Inches(0.8), Inches(1.6), Inches(5.5), Inches(5.2), "Empirical Pipeline Highlights")
        tb = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(5.1), Inches(4.5))
        tf = tb.text_frame
        tf.word_wrap = True

        bullets = [
            ("Building Selection: ", "Screened 1,636 buildings; selected Hog_office_Betsy (Gross area: 23,175.3 m²). High data completeness with 17,544 continuous hourly measurements."),
            ("Data Quality Audit: ", "Empirically verified 0 missing values (0.0%), 0 zero values (0.0%), and 0 negative values."),
            ("Monthly Aggregation: ", "Aggregated 17,544 hourly points into 24 discrete monthly totals based on physical meter semantics (kWh = sum of hourly kWh)."),
            ("Total 2-Year Energy: ", "11,475,365.26 kWh (11.48 GWh). Mean monthly demand: 478,140 kWh."),
            ("Summer Cooling Peak: ", "July 2016 peaked at 1,002,230 kWh vs December 2017 baseline of 202,201 kWh (4.5x surge driven by mechanical air conditioning)."),
            ("ML Feature Engineering: ", "Added cyclical features (sin_month, cos_month), seasonal quarters, and time index in ml/preprocessing/aggregate_monthly.py.")
        ]
        for idx, (b_t, b_d) in enumerate(bullets):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            r1 = p.add_run(); r1.text = b_t; r1.font.bold = True; r1.font.size = Pt(10); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = b_d; r2.font.size = Pt(9.5); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(6)

        # Right side: Chart Image
        chart_path = "data/exploration/monthly_consumption_trend.png"
        if os.path.exists(chart_path):
            self._add_card(slide, Inches(6.6), Inches(1.6), Inches(5.9), Inches(5.2), "Monthly Energy Consumption Trend (2016–2017)")
            slide.shapes.add_picture(chart_path, Inches(6.8), Inches(2.2), width=Inches(5.5))
        else:
            self._add_card(slide, Inches(6.6), Inches(1.6), Inches(5.9), Inches(5.2), "Trend Chart Placeholder")

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "In terms of core analytical functionality, our progress is rooted in empirical data science. In Weeks 1 through 3, we extracted and validated 17,544 continuous hourly readings for Hog_office_Betsy. We aggregated these readings into 24 distinct monthly periods totaling approximately 11.48 gigawatt-hours. The chart on the right illustrates the clear annual bell curve: electricity demand surges by 4.5 times in summer due to cooling loads, proving the dataset's high predictability for regression modeling."
        )

    def create_backend_database_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 3: Backend & Database", "Backend Service Pattern & MySQL Database Implementation")

        # Left Column: MySQL Schema
        self._add_card(slide, Inches(0.8), Inches(1.6), Inches(5.7), Inches(5.2), "MySQL Relational Schema (InnoDB)")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(5.3), Inches(4.5))
        tf1 = tb1.text_frame
        tf1.word_wrap = True

        schema_items = [
            ("users Table: ", "id (PK), name, email (UK), password (BCrypt hash), role ('admin'/'user'), timestamps."),
            ("energy_data Table: ", "id (PK), building_id, meter_id, record_date, year, month, consumption_kwh (DECIMAL 12,3), min/max demand stats. Composite UK: (building_id, meter_id, year, month)."),
            ("predictions Table: ", "id (PK), building_id, meter_id, prediction_year, prediction_month, predicted_consumption_kwh, model_name, notes, created_at."),
            ("reports Table: ", "id (PK), user_id (FK -> users.id CASCADE), report_title, file_path, created_at."),
            ("Integrity Directives: ", "Foreign key cascade rules, performance composite indexing, utf8mb4 collation.")
        ]
        for idx, (t, d) in enumerate(schema_items):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        # Right Column: Backend Services & APIs
        self._add_card(slide, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2), "PHP Backend Services & REST APIs")
        tb2 = slide.shapes.add_textbox(Inches(7.0), Inches(2.1), Inches(5.3), Inches(4.5))
        tf2 = tb2.text_frame
        tf2.word_wrap = True

        api_items = [
            ("Singleton Database: ", "backend/config/database.php enforces ATTR_EMULATE_PREPARES=false and ERRMODE_EXCEPTION. Zero SQL injection vulnerability."),
            ("EnergyDataService: ", "Handles getAll(), getByYear(), getByMonth(), getSummaryMetrics(), and full transactional CRUD."),
            ("UserService: ", "Manages authentication, secure registration, and BCrypt password verification."),
            ("AuthMiddleware: ", "Guards endpoints via session checking, HTTP-only session cookies, and role authorization."),
            ("REST Endpoints: ", "/backend/api/energy/ (index, get, create, update, delete) and /backend/api/users/ (get, create) returning uniform JSON envelopes.")
        ]
        for idx, (t, d) in enumerate(api_items):
            p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = GREEN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "Our database schema is fully normalized into four InnoDB tables with foreign key cascades and composite unique constraints to prevent data duplication. On the backend, we implemented a pure object-oriented PHP service layer with native server-side prepared statements, eliminating SQL injection. The service layer handles transactions, validation, and uniform JSON envelope formatting."
        )

    def create_frontend_ui_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 4: Frontend Implementation", "Responsive Web Dashboard & User Interface")

        # 3 Cards representing views
        w = Inches(3.7)
        g = Inches(0.3)

        # View 1: Dashboard
        self._add_card(slide, Inches(0.8), Inches(1.6), w, Inches(5.2), "Executive Dashboard")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), w - Inches(0.4), Inches(4.5))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        v1 = [
            ("View File:", " frontend/pages/dashboard.html"),
            ("Real-Time KPIs:", " 4 interactive metric cards displaying total cumulative consumption, peak demand, building metadata, and active records."),
            ("Chart.js Trend:", " Interactive time-series chart showing the 24-month seasonal curve with hover tooltips and year filtering."),
            ("Quick Breakdown:", " Annual comparison bar graph (2016 vs. 2017) showing year-over-year operational stability.")
        ]
        for idx, (t, d) in enumerate(v1):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        # View 2: Energy Data Management
        self._add_card(slide, Inches(0.8) + w + g, Inches(1.6), w, Inches(5.2), "Data Management View")
        tb2 = slide.shapes.add_textbox(Inches(1.0) + w + g, Inches(2.1), w - Inches(0.4), Inches(4.5))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        v2 = [
            ("View File:", " frontend/pages/energy-data.html"),
            ("Tabular View:", " Interactive data table listing monthly energy readings with column sorting and search filtering."),
            ("Range Filtering:", " Year selector (All, 2016, 2017) dynamically updating table rows without full page reloads."),
            ("CRUD Operations:", " Modal forms for manual record insertion and modification with client-side validation rules.")
        ]
        for idx, (t, d) in enumerate(v2):
            p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = GREEN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        # View 3: Predictions & Reports
        self._add_card(slide, Inches(0.8) + (w + g) * 2, Inches(1.6), w, Inches(5.2), "Predictions & Reports")
        tb3 = slide.shapes.add_textbox(Inches(1.0) + (w + g) * 2, Inches(2.1), w - Inches(0.4), Inches(4.5))
        tf3 = tb3.text_frame
        tf3.word_wrap = True
        v3 = [
            ("Predictions Page:", " frontend/pages/predictions.html. Pre-wired UI layout to trigger ML forecasts and display confidence metrics."),
            ("Reports Page:", " frontend/pages/reports.html. Comparative historical vs predicted reporting layout."),
            ("Authentication:", " frontend/pages/login.html with role-based session status indicators."),
            ("Architecture:", " Modular vanilla JS (api.js, dashboard.js) communicating with backend APIs.")
        ]
        for idx, (t, d) in enumerate(v3):
            p = tf3.paragraphs[0] if idx == 0 else tf3.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = AMBER_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "For the user interface, we developed a responsive, lightweight dashboard using Bootstrap 5 and Chart.js. The Dashboard provides operators with instant situational awareness, displaying key metrics and interactive monthly consumption curves. The Energy Data management page provides a searchable, filterable table for reviewing and managing records asynchronously via AJAX."
        )

    def create_testing_strategy_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 5: Testing Strategy", "Dual-Tier Automated Testing Methodology")

        # Top 4 Test KPI cards
        self._add_kpi(slide, Inches(0.8), Inches(1.6), Inches(2.7), Inches(1.1), "66 Tests", "Total Automated Coverage", CYAN_ACCENT)
        self._add_kpi(slide, Inches(3.8), Inches(1.6), Inches(2.7), Inches(1.1), "100%", "Empirical Pass Rate", GREEN_ACCENT)
        self._add_kpi(slide, Inches(6.8), Inches(1.6), Inches(2.7), Inches(1.1), "0 Failures", "Zero Regressions", CYAN_ACCENT)
        self._add_kpi(slide, Inches(9.8), Inches(1.6), Inches(2.7), Inches(1.1), "< 5.0 s", "Full Suite Execution", AMBER_ACCENT)

        # Table of Test Suites
        self._add_card(slide, Inches(0.8), Inches(2.9), Inches(11.7), Inches(3.9), "Automated Testing Matrix Across System Layers")

        # Create Table Shape
        rows, cols = 6, 4
        left, top, width, height = Inches(1.0), Inches(3.4), Inches(11.3), Inches(3.2)
        table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
        table = table_shape.table

        # Column widths
        table.columns[0].width = Inches(3.2)
        table.columns[1].width = Inches(1.8)
        table.columns[2].width = Inches(4.5)
        table.columns[3].width = Inches(1.8)

        headers = ["Test Suite File", "Test Runner", "Verification Scope", "Test Count"]
        data = [
            ["tests/test_backend.php", "PHP CLI / PDO", "Backend Services, CRUD Mutations, Auth, Session Guards", "33 Tests (PASS)"],
            ["tests/test_backend_api.py", "Python Pytest", "HTTP REST API Endpoints over Apache Server (200, 201, 422)", "10 Tests (PASS)"],
            ["tests/test_database.py", "Python Pytest", "MySQL InnoDB Schema, Constraints, Seeder Idempotency", "8 Tests (PASS)"],
            ["tests/test_monthly_aggregation.py", "Python Pytest", "Monthly Math Summation, Leap Year Hours, Feature Logic", "7 Tests (PASS)"],
            ["tests/test_preprocessing.py", "Python Pytest", "BDG2 Data Extraction, Timestamp Continuity, Cleansing", "8 Tests (PASS)"]
        ]

        for col_idx, h_text in enumerate(headers):
            cell = table.cell(0, col_idx)
            cell.text = h_text
            cell.fill.solid()
            cell.fill.fore_color.rgb = HEADER_BG
            p = cell.text_frame.paragraphs[0]
            p.font.name = FONT_TITLE
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = CYAN_ACCENT

        for row_idx, row_data in enumerate(data):
            for col_idx, cell_text in enumerate(row_data):
                cell = table.cell(row_idx + 1, col_idx)
                cell.text = cell_text
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_BG
                p = cell.text_frame.paragraphs[0]
                p.font.name = FONT_BODY
                p.font.size = Pt(10)
                p.font.color.rgb = GREEN_ACCENT if "PASS" in cell_text else TEXT_BODY

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "Quality assurance is a core strength of EnerVision. Rather than relying on manual checks, we designed a dual-tier testing matrix combining Python Pytest for data science math and HTTP API validation with native PHP test suites for backend services and database transactions. All 66 tests run via automated CLI commands, ensuring total regression prevention."
        )

    def create_testing_results_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 6: Testing Results & Bug Fixing", "Empirical Test Outcomes & Remediated Defects")

        # Left Column: Bug fixes
        self._add_card(slide, Inches(0.8), Inches(1.6), Inches(5.7), Inches(5.2), "Key Defects Remediated During Weeks 1–6")
        tb = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(5.3), Inches(4.5))
        tf = tb.text_frame
        tf.word_wrap = True

        bugs = [
            ("1. Duplicate Energy Record Insertion: ", "Concurrent POST requests could insert duplicate year/month rows. Remediated by adding a composite UNIQUE constraint (building_id, meter_id, year, month) and service-level duplicate pre-checks."),
            ("2. PDO Numeric Type Coercion: ", "Decimals and integers were originally hydrated as strings in PHP. Remediated by setting ATTR_EMULATE_PREPARES=false and adding strict type-casting in domain models."),
            ("3. Leap Year Hour Summation Discrepancy: ", "2016 contained 8,784 hours (leap year) versus 8,760 in 2017. Hardcoded 24-hour day multiples produced discrepancies in February. Remediated by using calendar-aware monthly boundaries."),
            ("4. Input Boundary & Range Enforcement: ", "Initially allowed invalid months (<1 or >12) and negative kWh. Remediated by building a fluent Validation engine with strict numerical bounds.")
        ]
        for idx, (b_t, b_d) in enumerate(bugs):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            r1 = p.add_run(); r1.text = b_t; r1.font.bold = True; r1.font.size = Pt(10.5); r1.font.color.rgb = AMBER_ACCENT
            r2 = p.add_run(); r2.text = b_d; r2.font.size = Pt(9.5); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(8)

        # Right Column: Visual Verification Chart
        chart_path = "data/exploration/monthly_seasonal_comparison.png"
        if os.path.exists(chart_path):
            self._add_card(slide, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2), "Seasonal Comparison Verification Chart")
            slide.shapes.add_picture(chart_path, Inches(7.0), Inches(2.3), width=Inches(5.3))
        else:
            self._add_card(slide, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2), "Chart Placeholder")

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "Our automated test suite achieved a 100% pass rate across all 66 tests. Continuous testing allowed us to identify and resolve several subtle defects early in the lifecycle—including leap year calculation adjustments, database duplicate constraints, and PDO type coercion. Because of these fixes, our mid-term codebase is highly stable."
        )

    def create_integration_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 7: System Integration Status", "Subsystem Interconnectivity & End-to-End Status")

        # 3 horizontal integration status cards
        card_h = Inches(1.5)

        # Card 1: Frontend to Backend
        self._add_card(slide, Inches(0.8), Inches(1.6), Inches(11.7), card_h, "1. Frontend  <--->  PHP Backend API (Status: 100% Active)")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.3), Inches(0.9))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        p1 = tf1.paragraphs[0]
        p1.text = "Bootstrap 5 UI components initiate asynchronous AJAX fetch requests to REST endpoints (/backend/api/energy/, /backend/api/users/). The backend processes input parameters, checks session authentication via AuthMiddleware, and returns uniform JSON response envelopes {success: true, data: [...]} with appropriate HTTP status codes."
        p1.font.size = Pt(10)
        p1.font.color.rgb = TEXT_BODY

        # Card 2: Backend to Database
        self._add_card(slide, Inches(0.8), Inches(3.3), Inches(11.7), card_h, "2. PHP Backend  <--->  MySQL Database (Status: 100% Active)")
        tb2 = slide.shapes.add_textbox(Inches(1.0), Inches(3.7), Inches(11.3), Inches(0.9))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = "PHP PDO singleton connection executes parameterized server-side prepared queries against InnoDB tables. Domain service classes (EnergyDataService, UserService) manage transactions, constraint validations, and attribute hydration without raw SQL string concatenation."
        p2.font.size = Pt(10)
        p2.font.color.rgb = TEXT_BODY

        # Card 3: Backend to Python ML
        self._add_card(slide, Inches(0.8), Inches(5.0), Inches(11.7), card_h, "3. PHP Backend  <--->  Python ML Predictor (Status: Prepared for Weeks 11–12)")
        tb3 = slide.shapes.add_textbox(Inches(1.0), Inches(5.4), Inches(11.3), Inches(0.9))
        tf3 = tb3.text_frame
        tf3.word_wrap = True
        p3 = tf3.paragraphs[0]
        p3.text = "The predictions table schema and backend PredictionService are already deployed. In Weeks 11 and 12, the PHP backend will invoke the standalone Python ML predictor script via CLI subprocess, passing target forecast parameters and capturing structured JSON predictions for storage and dashboard display."
        p3.font.size = Pt(10)
        p3.font.color.rgb = TEXT_BODY

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "Regarding system integration, all completed layers are fully interconnected. The frontend communicates with the backend via REST endpoints, and the PHP backend communicates seamlessly with MySQL using secure PDO queries. The pipeline feeding data into MySQL via automated seeders is also operational. The upcoming integration in Weeks 11 and 12 will connect the PHP backend to the Python machine learning predictor via a secure CLI subprocess."
        )

    def create_deployment_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 8: Deployment Readiness", "Turnkey Local Deployment & Environmental Verification")

        # 4 Tech Stack Verification Cards
        self._add_kpi(slide, Inches(0.8), Inches(1.6), Inches(2.7), Inches(1.1), "Apache 2.4", "HTTP Web Server (Port 80)", CYAN_ACCENT)
        self._add_kpi(slide, Inches(3.8), Inches(1.6), Inches(2.7), Inches(1.1), "MariaDB / MySQL", "InnoDB Engine (Port 3306)", GREEN_ACCENT)
        self._add_kpi(slide, Inches(6.8), Inches(1.6), Inches(2.7), Inches(1.1), "PHP 8.2", "PDO MySQL Active", AMBER_ACCENT)
        self._add_kpi(slide, Inches(9.8), Inches(1.6), Inches(2.7), Inches(1.1), "Python 3.13", "Scikit-learn, Pandas, Pytest", CYAN_ACCENT)

        # Card 1: Portability
        self._add_card(slide, Inches(0.8), Inches(2.9), Inches(5.7), Inches(3.9), "Zero Cloud Lock-In & Portability")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(3.4), Inches(5.3), Inches(3.2))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        p1_items = [
            ("No External Cloud Dependencies: ", "Operates without AWS, GCP, Azure, or third-party paid subscriptions. 100% self-contained."),
            ("No Container Overhead: ", "Runs directly on standard XAMPP environments without requiring Docker or Kubernetes."),
            ("Academic Feasibility: ", "Allows evaluation committee members to clone and run the repository on any standard student laptop or university PC.")
        ]
        for idx, (t, d) in enumerate(p1_items):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(11); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10.5); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(10)

        # Card 2: Reproducibility
        self._add_card(slide, Inches(6.8), Inches(2.9), Inches(5.7), Inches(3.9), "Reproducible Setup Steps")
        tb2 = slide.shapes.add_textbox(Inches(7.0), Inches(3.4), Inches(5.3), Inches(3.2))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        p2_items = [
            ("1. Database Schema DDL: ", "Run database/schema/create_tables.sql to generate tables, keys, and indexes in seconds."),
            ("2. Automated Seeder: ", "Execute php database/seeds/seed_database.php to import authentic 24-month energy records and seed admin users."),
            ("3. Test Suite Verification: ", "Run php tests/test_backend.php and pytest tests/ to verify zero regression."),
            ("4. Live Prototype: ", "Access http://localhost/enervision/ to launch the interactive dashboard.")
        ]
        for idx, (t, d) in enumerate(p2_items):
            p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(11); r1.font.color.rgb = GREEN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10.5); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(10)

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "EnerVision is completely deployment-ready for local evaluation. Calibrated specifically for academic review, the system runs locally on standard XAMPP environments without requiring external cloud accounts or complex deployment tools. Any evaluator can clone the repository, run the database creation script, execute the seeder, and have the full application operational within minutes."
        )

    def create_milestones_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 9: Achieved Milestones", "Achieved Milestones & 50% Lifecycle Delivery")

        # Two Column Milestone Comparison
        col_w = Inches(5.7)

        # Left Column: Weeks 1 to 3
        self._add_card(slide, Inches(0.8), Inches(1.6), col_w, Inches(5.2), "Weeks 1–3: Data Science Foundations (Completed)")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), col_w - Inches(0.4), Inches(4.5))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        w13 = [
            ("Week 1: Dataset Exploration", "Screened 1,636 buildings; selected Hog_office_Betsy (Office, 23,175.3 m²). Established zero-fabrication protocol. Verified 17,544 continuous hourly measurements."),
            ("Week 2: Data Cleaning & Preprocessing", "Automated pipeline removing anomalies, verifying timestamp continuity, and validating physical kilowatt-hour semantics."),
            ("Week 3: Monthly Aggregation & Feature Engineering", "Aggregated hourly points into 24 discrete monthly totals (11.48 GWh). Created cyclical sin/cos features. Produced exploratory trend charts.")
        ]
        for idx, (t, d) in enumerate(w13):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run(); r1.text = t + "\n"; r1.font.bold = True; r1.font.size = Pt(11); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(10)

        # Right Column: Weeks 4 to 6
        self._add_card(slide, Inches(6.8), Inches(1.6), col_w, Inches(5.2), "Weeks 4–6: Web Application Foundations (Completed)")
        tb2 = slide.shapes.add_textbox(Inches(7.0), Inches(2.1), col_w - Inches(0.4), Inches(4.5))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        w46 = [
            ("Week 4: Database Environment & DDL", "Configured MySQL InnoDB schema (users, energy_data, predictions, reports) with foreign keys and seeders. Passed 16 database unit tests."),
            ("Week 5: PHP PDO Backend & REST APIs", "Engineered OOP service architecture (EnergyDataService, UserService), AuthMiddleware, validation engine, and REST endpoints. Passed 33 PHP tests."),
            ("Week 6: Bootstrap 5 Frontend UI", "Built responsive views (Dashboard, Energy Data, Predictions, Reports, Login) and integrated Chart.js seasonal trend charts.")
        ]
        for idx, (t, d) in enumerate(w46):
            p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            r1 = p.add_run(); r1.text = t + "\n"; r1.font.bold = True; r1.font.size = Pt(11); r1.font.color.rgb = GREEN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(10)

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "Looking at our graduation project timeline, we have completed the first six weeks exactly on schedule, representing 50% of our 14-week lifecycle. In the first half of the project, we established the foundational infrastructure: data engineering, relational database schemas, secure backend services, and interactive user interfaces. Every planned milestone has been delivered and empirically verified."
        )

    def create_remaining_work_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Topic 10: Plan to Completion", "Remaining Work Roadmap (Weeks 7 to 14)")

        # Two Column Roadmap
        col_w = Inches(5.7)

        # Left Column: Weeks 7 to 10
        self._add_card(slide, Inches(0.8), Inches(1.6), col_w, Inches(5.2), "Phase 3: Data Management & ML Modeling (Weeks 7–10)")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), col_w - Inches(0.4), Inches(4.5))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        p_items1 = [
            ("Week 7: Data Management UI Completion", "Implement secure CSV file upload parser and modal for manual monthly record entry with duplicate checks."),
            ("Week 8: Historical Dashboard Polish", "Refine multi-year Chart.js comparisons, interactive search, pagination, and KPI metric aggregators."),
            ("Week 9: Initial ML Model Training", "Implement chronological train/test split (2016 Train -> 2017 Test) and train baseline Linear Regression model in Python."),
            ("Week 10: Model Evaluation & Benchmarking", "Compute regression metrics (MAE, RMSE, R²). Benchmark against Ridge / Lasso. Serialize model artifact (.joblib).")
        ]
        for idx, (t, d) in enumerate(p_items1):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run(); r1.text = t + "\n"; r1.font.bold = True; r1.font.size = Pt(11); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(10)

        # Right Column: Weeks 11 to 14
        self._add_card(slide, Inches(6.8), Inches(1.6), col_w, Inches(5.2), "Phase 4: Integration, Testing & Defense (Weeks 11–14)")
        tb2 = slide.shapes.add_textbox(Inches(7.0), Inches(2.1), col_w - Inches(0.4), Inches(4.5))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        p_items2 = [
            ("Week 11: Python Predictor CLI Module", "Build standalone inference service script accepting input parameters and emitting structured JSON forecasts."),
            ("Week 12: Full System Integration", "Connect PHP backend PredictionService to the Python ML predictor via subprocess. Persist predictions into MySQL."),
            ("Week 13: Comprehensive Verification", "Execute end-to-end user journey tests, boundary checks, and security auditing across all system tiers."),
            ("Week 14: Final Documentation & Defense", "Finalize academic thesis documentation, generate comparative research figures, and deliver final defense.")
        ]
        for idx, (t, d) in enumerate(p_items2):
            p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            r1 = p.add_run(); r1.text = t + "\n"; r1.font.bold = True; r1.font.size = Pt(11); r1.font.color.rgb = GREEN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(10)

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "Our roadmap to final completion is well structured. Over the next two weeks, we will finalize data ingestion UI features. In Weeks 9 through 12, we will train and evaluate our regression models and integrate the inference bridge. The final two weeks are dedicated to end-to-end verification, thesis documentation, and final defense preparation. We are fully confident in delivering the complete system on time."
        )

    def create_conclusion_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Conclusion & Defense Discussion", "Mid-Term Evaluation Summary & Live Demonstration")

        # Left Column: Key Highlights
        self._add_card(slide, Inches(0.8), Inches(1.6), Inches(6.5), Inches(5.2), "Summary of Mid-Term Achievements")
        tb1 = slide.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(6.1), Inches(4.5))
        tf1 = tb1.text_frame
        tf1.word_wrap = True

        recap = [
            ("Empirical Rigor: ", "Zero data fabrication; 17,544 real hourly observations from BDG2 transformed into 24 verified monthly periods totaling 11.48 GWh."),
            ("Solid Architecture: ", "Clean Three-Layer Monolith with clear boundaries (Bootstrap 5 + PHP PDO + MySQL InnoDB + Python Scikit-learn)."),
            ("High Quality Assurance: ", "66 automated tests passing with 100% success rate across data preprocessing, database schema, backend services, and REST APIs."),
            ("Clear Remaining Path: ", "Structured 14-week milestone schedule with machine learning forecasting scheduled for Weeks 9 to 12."),
            ("Academic Feasibility: ", "Turnkey local execution on standard university workstation software (XAMPP + Python).")
        ]
        for idx, (t, d) in enumerate(recap):
            p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            r1 = p.add_run(); r1.text = t; r1.font.bold = True; r1.font.size = Pt(11); r1.font.color.rgb = CYAN_ACCENT
            r2 = p.add_run(); r2.text = d; r2.font.size = Pt(10.5); r2.font.color.rgb = TEXT_BODY
            p.space_after = Pt(10)

        # Right Column: Q&A Hero Box
        self._add_card(slide, Inches(7.6), Inches(1.6), Inches(4.9), Inches(5.2), fill_color=CARD_BG, border_color=CYAN_ACCENT)
        tb2 = slide.shapes.add_textbox(Inches(7.8), Inches(2.2), Inches(4.5), Inches(4.0))
        tf2 = tb2.text_frame
        tf2.word_wrap = True

        p_qa_badge = tf2.paragraphs[0]
        p_qa_badge.text = "LIVE SYSTEM DEMONSTRATION"
        p_qa_badge.font.name = FONT_TITLE
        p_qa_badge.font.size = Pt(12)
        p_qa_badge.font.bold = True
        p_qa_badge.font.color.rgb = GREEN_ACCENT
        p_qa_badge.space_after = Pt(14)

        p_qa_title = tf2.add_paragraph()
        p_qa_title.text = "Thank You!\nQuestions & Discussion"
        p_qa_title.font.name = FONT_TITLE
        p_qa_title.font.size = Pt(28)
        p_qa_title.font.bold = True
        p_qa_title.font.color.rgb = TEXT_WHITE
        p_qa_title.space_after = Pt(16)

        p_qa_desc = tf2.add_paragraph()
        p_qa_desc.text = (
            "The EnerVision prototype is running live locally on Apache and MySQL.\n\n"
            "We welcome the committee's questions, feedback, and guidance for our upcoming ML integration phase."
        )
        p_qa_desc.font.name = FONT_BODY
        p_qa_desc.font.size = Pt(11)
        p_qa_desc.font.color.rgb = TEXT_MUTED

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "In summary, EnerVision is on track, architecturally sound, and backed by verifiable empirical data. We have built an operational, secure, and thoroughly tested three-layer system that is ready for the integration of our machine learning forecasting engine. We invite the committee to inspect our live running prototype and welcome your questions and guidance. Thank you."
        )

    def create_appendix_slide(self):
        slide = self.prs.slides.add_slide(self.blank_layout)
        self._set_slide_background(slide)
        self._add_header(slide, "Appendix: Quick Reference", "Defense Fact Sheet & System Parameters")

        # Table with Quick Reference Facts
        rows, cols = 8, 2
        left, top, width, height = Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2)
        table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
        table = table_shape.table

        table.columns[0].width = Inches(3.5)
        table.columns[1].width = Inches(8.2)

        data = [
            ["Dataset Name & Citation", "Building Data Genome Project 2 (BDG2), Miller et al., Nature Scientific Data (2020), NUS BUDS Lab"],
            ["Selected Building & Site", "Hog_office_Betsy (Commercial Office Building), Site: Hog, Timezone: US/Central"],
            ["Gross Floor Area", "23,175.3 m² (249,457 sqft), Primary Electricity Meter (kWh)"],
            ["Temporal Coverage", "2 full calendar years: Jan 1, 2016 00:00 to Dec 31, 2017 23:00 (17,544 continuous hourly measurements)"],
            ["Total 2-Year Electricity", "11,475,365.26 kWh across 24 monthly periods. Mean: 478,140 kWh/mo (July peak: 1.002 GWh)"],
            ["Database Engine & Schema", "MySQL 8 / MariaDB 10.4.32 (InnoDB), tables: users, energy_data, predictions, reports"],
            ["Security & Preparedness", "BCrypt password hashing, session tokens, native PDO server-side prepared statements (no emulation)"],
            ["Automated Test Verification", "66 automated tests passing (33 PHP PDO service tests + 33 Python Pytest tests, 100% pass rate)"]
        ]

        for row_idx, (k, v) in enumerate(data):
            cell_k = table.cell(row_idx, 0)
            cell_k.text = k
            cell_k.fill.solid()
            cell_k.fill.fore_color.rgb = HEADER_BG
            pk = cell_k.text_frame.paragraphs[0]
            pk.font.name = FONT_TITLE
            pk.font.size = Pt(10.5)
            pk.font.bold = True
            pk.font.color.rgb = CYAN_ACCENT

            cell_v = table.cell(row_idx, 1)
            cell_v.text = v
            cell_v.fill.solid()
            cell_v.fill.fore_color.rgb = CARD_BG
            pv = cell_v.text_frame.paragraphs[0]
            pv.font.name = FONT_BODY
            pv.font.size = Pt(10)
            pv.font.color.rgb = TEXT_BODY

        self._add_footer(slide)
        self._set_speaker_notes(
            slide,
            "This appendix slide provides a quick reference summary of all empirical parameters, dataset citations, and database metrics for answering specific committee questions during defense."
        )

    def generate_all(self):
        print(f"Generating presentation with {14} slides...")
        self.create_title_slide()
        self.create_overview_slide()
        self.create_architecture_slide()
        self.create_core_functionality_slide()
        self.create_backend_database_slide()
        self.create_frontend_ui_slide()
        self.create_testing_strategy_slide()
        self.create_testing_results_slide()
        self.create_integration_slide()
        self.create_deployment_slide()
        self.create_milestones_slide()
        self.create_remaining_work_slide()
        self.create_conclusion_slide()
        self.create_appendix_slide()

        os.makedirs(os.path.dirname(os.path.abspath(self.output_path)), exist_ok=True)
        self.prs.save(self.output_path)
        print(f"Presentation saved successfully to: {self.output_path}")


if __name__ == "__main__":
    out_file = os.path.join("docs", "EnerVision_MidTerm_Presentation.pptx")
    builder = PresentationBuilder(out_file)
    builder.generate_all()
