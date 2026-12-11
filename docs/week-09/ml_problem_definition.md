# EnerVision — ML Problem Definition (Week 9)

> **Document:** `docs/week-09/ml_problem_definition.md`  
> **System:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` (Building Data Genome Project 2)  
> **Target Meter:** Primary Electricity Meter (`electricity`)  
> **Target Unit:** Kilowatt-Hours (kWh)  

---

## 1. Problem Formulation

The core machine-learning objective of EnerVision is to predict future monthly electricity consumption for commercial facility management. In commercial office environments, electricity consumption exhibits strong seasonal variations driven primarily by weather-dependent heating, ventilation, and air conditioning (HVAC) cooling loads, combined with regular occupancy schedules.

Mathematically, the problem is framed as a supervised regression task:

$$\hat{y}_{t+h} = f(\mathbf{x}_{t+h}, \mathbf{\theta})$$

Where:
- $y$ represents monthly electricity consumption in **kilowatt-hours (kWh)**.
- $t$ represents the current time step (month/year).
- $h \ge 1$ represents the forecast horizon in months.
- $\mathbf{x}_{t+h}$ represents the feature vector known at forecast time.
- $\mathbf{\theta}$ represents the learned model parameter vector.
- $f(\cdot)$ represents the regression mapping function (initially Ordinary Least Squares Linear Regression).

---

## 2. Target Variable Specifications

| Attribute | Specification | Verification Source |
| :--- | :--- | :--- |
| **Variable Name** | `consumption_kwh` | `data/processed/monthly_energy_consumption.csv` |
| **Physical Unit** | Kilowatt-Hours (kWh) | BDG2 hourly meter aggregation ($\sum \text{meter\_reading}$) |
| **Temporal Frequency** | Monthly aggregated totals | Calendar month start (`YYYY-MM-01`) |
| **Minimum Observed Value** | 202,201.65 kWh | December 2017 |
| **Maximum Observed Value** | 1,002,230.32 kWh | July 2016 |
| **Historical Average** | 478,140.22 kWh | 24-month dataset mean |
| **Physical Constraints** | $y \ge 0$ (Strictly non-negative) | Clamped at inference: $\max(0, \hat{y})$ |

---

## 3. Horizon and Operational Assumptions

1. **Prediction Horizon:**
   - Single-step monthly forecast ($h = 1$ month ahead).
   - Multi-step horizon planning ($h \in [1, 12]$ months ahead) for university energy budgeting.

2. **Temporal Resolution Justification:**
   - University facility operators, utility billing departments, and municipal energy planners operate on monthly fiscal cycles.
   - Aggregating hourly meter readings into monthly totals reduces high-frequency stochastic noise (individual occupant appliance use, brief sensor anomalies) while highlighting macroeconomic, climate, and seasonal demand trajectories.

3. **Data Availability Constraints:**
   - The verified BDG2 dataset for `Hog_office_Betsy` spans 24 complete chronological months from January 1, 2016 to December 31, 2017 (17,544 validated hourly readings).
   - Consequently, the machine-learning pipeline operates under realistic small-sample conditions ($N = 24$), requiring high model parsimony to prevent overfitting.

---

## 4. Prevention of Target Leakage

To guarantee scientific and academic integrity, the ML pipeline strictly prohibits data leakage:

1. **No Future Consumption in Feature Vector:**
   The primary feature set derives exclusively from deterministic calendar and astronomical temporal attributes ($\sin(2\pi m / 12)$, $\cos(2\pi m / 12)$, and seasonal indicators). These features are identically known for any future year and month without requiring access to unobserved consumption data.

2. **Strict Chronological Data Split:**
   Random shuffling or standard $k$-fold cross-validation is strictly forbidden. The dataset is partitioned chronologically:
   - **Training Set:** Year 2016 ($t = 1 \dots 12$)
   - **Validation Set:** Year 2017 ($t = 13 \dots 24$)
   This ensures that the validation set tests the model's true capability to forecast an entire unseen annual seasonal cycle.

---
*EnerVision Graduation Project — Machine Learning Documentation*
