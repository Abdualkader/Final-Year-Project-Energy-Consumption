# EnerVision — System Boundaries, Known Limitations, and Future Roadmap

> **Document:** `docs/known_limitations.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$ Commercial Office Facility)  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Academic Scope & Boundary Discipline

EnerVision was engineered as a university graduation capstone project with clear, deliberate scope boundaries. Rather than delivering a superficial, incomplete multi-building enterprise application, development focused on building a robust, fully verified, and mathematically defensible prediction system for a representative commercial office facility.

The following boundaries govern the current release:

### 1.1 Single-Building Specialization
* **Scope:** The system is explicitly configured for `Hog_office_Betsy`, a $23,175\text{ m}^2$ commercial office building from the Building Data Genome Project 2 (BDG2).
* **Rationale:** Commercial office facilities exhibit distinct weekday/weekend occupancy profiles and severe chiller-driven cooling surges that require targeted feature engineering.
* **Limitation:** The model cannot be applied to dissimilar building types (e.g., residential apartments, cold-storage warehouses, continuous 24/7 industrial manufacturing plants) without retraining on building-specific meter data.

### 1.2 Primary Meter Focus (Electricity)
* **Scope:** The predictive engine models the facility's **primary electricity meter** ($\text{kWh}$).
* **Limitation:** Secondary thermal sub-meters (such as district chilled water tons, district steam, or natural gas boiler consumption) are not included in the predictive module.

---

## 2. Machine Learning & Forecasting Limitations

### 2.1 Stationary Climatological Normal Assumption
* **Limitation:** Candidate Model v2 utilizes harmonic cyclical functions ($\sin, \cos$) to model annual seasonal heating and cooling cycles. This assumes that annual weather patterns follow stationary climatological normals.
* **Impact:** Unprecedented extreme weather events (such as a 1-in-50-year heat dome or polar vortex) will cause actual consumption to deviate from predicted baselines.
* **Future Mitigation:** Integrate live external weather station APIs (e.g., Open-Meteo or NOAA) to feed real-time dry-bulb temperature and cooling degree days (CDD) directly into the feature pipeline.

### 2.2 Forecast Horizon Boundary (12 Months Maximum)
* **Limitation:** The system strictly enforces a maximum forecast horizon of **12 calendar months** ($1$ annual planning cycle).
* **Impact:** Forecasts beyond 12 months are intentionally blocked by input validation guards. In autoregressive recursive forecasting, error bounds compound non-linearly with longer horizons. Furthermore, long-range predictions cannot account for building retrofits, changes in tenant occupancy density, or rooftop solar additions.

### 2.3 Absence of Occupancy Sensor Telemetry
* **Limitation:** Prediction relies on calendar schedules and temporal indicators rather than live PIR occupancy sensors or Wi-Fi device density logs. Unscheduled facility closures (e.g. emergency shutdowns or sudden remote-work shifts) cannot be anticipated in advance.

---

## 3. Infrastructure & Deployment Limitations

### 3.1 Local Demonstration Monolith Architecture
* **Limitation:** EnerVision is designed as a self-contained Three-Layer Monolith for standard workstation and local server execution (XAMPP Apache/PHP + MySQL + Python venv).
* **Non-Goals:** The project explicitly does not implement distributed microservices, Kubernetes clusters, Docker Swarm orchestration, or serverless functions. This was an intentional academic architectural choice to eliminate network latency, prevent configuration drift, and guarantee zero-cost reproducible demonstrations on university evaluation laptops.

### 3.2 Single-Node Database Architecture
* **Limitation:** MySQL 8.0 operates on a single local node. It does not utilize distributed Galera clustering or read-replica failover pairs. For the project's data scale (24 historical months and annual forecasts), a single optimized InnoDB database with composite indexes provides sub-millisecond query execution.

### 3.3 Batch Processing vs. Real-Time Streaming
* **Limitation:** EnerVision is designed for monthly operational budgeting, tariff analysis, and seasonal demand planning. It is not an industrial SCADA system designed for sub-second Modbus/BACnet IoT stream ingestion.

---

## 4. Academic Future Roadmap

| Horizon | Proposed Enhancement | Technical Implementation |
| :---: | :--- | :--- |
| **Short-Term** | Real-Time Weather Integration | Ingest hourly dry-bulb temperature and relative humidity via Open-Meteo REST API into the feature matrix. |
| **Short-Term** | Automated Anomaly Detection | Implement Isolation Forests or Statistical Process Control (SPC) $3\sigma$ bounds on monthly meter feeds to flag energy leaks. |
| **Medium-Term**| Multi-Meter Expansion | Extend MySQL schema and frontend charts to support dual-fuel tracking (Electricity + Chilled Water). |
| **Long-Term** | Multi-Facility Portfolio Dashboard | Introduce building grouping, energy use intensity ($\text{EUI} = \text{kWh}/\text{m}^2/\text{year}$) cross-benchmarking, and Energy Star rating projections. |

