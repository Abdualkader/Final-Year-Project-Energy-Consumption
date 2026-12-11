# EnerVision — Feature Engineering & Selection Analysis (Week 9)

> **Document:** `docs/week-09/feature_engineering.md`  
> **Module:** `ml.preprocessing.features`  
> **Pipeline Class:** `FeatureEngineeringPipeline`  

---

## 1. Feature Space Overview

In monthly energy modeling with limited sample depth ($N = 24$), feature engineering must strike a delicate balance between **expressive capability** (capturing complex climate-driven non-linearities) and **parsimony** (preventing degrees-of-freedom exhaustion and catastrophic extrapolation).

The EnerVision feature pipeline constructs deterministic, leak-free representations from temporal indices.

---

## 2. Core Feature Set (Robust Harmonic Seasonal)

The default feature set selected for model training comprises 3 carefully engineered variables:

### 2.1 Trigonometric Cyclical Encoding (`sin_month`, `cos_month`)

Calendar month numbers ($1, 2, \dots, 12$) possess a discrete circular geometry: December ($12$) is immediately adjacent to January ($1$). Passing raw integers to a linear regression implies that December and January are separated by the maximal possible distance of 11 units, leading to false discontinuity.

To map calendar months into a smooth, continuous cyclical manifold, we project the month onto the 2D Cartesian unit circle:

$$\theta_m = \frac{2\pi \cdot m}{12}$$
$$\text{sin\_month} = \sin(\theta_m)$$
$$\text{cos\_month} = \cos(\theta_m)$$

| Month | $\theta$ (Radians) | $\sin(\theta)$ | $\cos(\theta)$ | Seasonal Context |
| :---: | :---: | :---: | :---: | :--- |
| **Jan (1)** | $\pi / 6 \approx 0.5236$ | $+0.5000$ | $+0.8660$ | Deep Winter (Base Heating/Lighting) |
| **Apr (4)** | $2\pi / 3 \approx 2.0944$ | $+0.8660$ | $-0.5000$ | Spring Transition |
| **Jul (7)** | $7\pi / 6 \approx 3.6652$ | $-0.5000$ | $-0.8660$ | Peak Summer Cooling Surge |
| **Oct (10)**| $5\pi / 3 \approx 5.2360$ | $-0.8660$ | $+0.5000$ | Autumn Transition |
| **Dec (12)**| $2\pi \approx 6.2832$ | $0.0000$ | $+1.0000$ | Deep Winter (Minimum Load) |

### 2.2 Summer Cooling Surge Flag (`is_summer`)

In non-residential commercial office buildings located in warm or temperate climate zones (such as `Hog_office_Betsy`), chiller and air handling unit (AHU) electricity consumption increases sharply between June and September.

$$\text{is\_summer} = \begin{cases} 1 & \text{if } m \in \{6, 7, 8, 9\} \\ 0 & \text{otherwise} \end{cases}$$

This binary step feature provides the linear estimator with an explicit degrees-of-freedom bump to accommodate the asymmetric non-linear peak of summer cooling without distorting the smooth winter trough.

---

## 3. The Trend Overfitting Phenomenon (Academic Case Study)

An essential finding of our Week 9 experimental evaluation is the catastrophic breakdown that occurs when fitting continuous linear trend features on short time series.

### Experimental Comparison

We evaluated two candidate model configurations on the 2016 (Train) $\to$ 2017 (Validation) chronological split:

| Configuration | Features Used | Train MAE | Val MAE | Val $R^2$ | Val MAPE |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **A. Harmonic Seasonal (Default)** | `['sin_month', 'cos_month', 'is_summer']` | 33,636.95 kWh | **49,534.19 kWh** | **+0.9304** | **12.02%** |
| **B. Unconstrained Trend (Overfit)** | `['time_index', 'quarter', 'is_summer', 'sin_month', 'cos_month', 'hours_in_month']` | 27,250.77 kWh | **325,033.82 kWh** | **-0.7080** | **97.61%** |

### Mathematical Root Cause Analysis

1. **Collinearity and Negative Coefficient Assignment:**
   In 2016, consumption in January was 229,489.6 kWh, rose to 1,002,230.3 kWh in July, and concluded at 225,584.7 kWh in December. Because the terminal point (Month 12) was marginally lower than Month 1, and the model had 6 parameters to fit only 12 data points, ordinary least squares assigned a large negative slope to `time_index`:
   $$\beta_{\text{time\_index}} = -30,027.65 \text{ kWh/month}$$

2. **Extrapolation Collapse:**
   In the training year (months $1 \dots 12$), the negative slope was counterbalanced by positive coefficients on `quarter` ($+111,952.23$) and `is_summer` ($+363,343.80$). However, when evaluated on year 2017 (months $13 \dots 24$), the term $\beta_{\text{time\_index}} \times t$ accumulated to $-720,663.60$ kWh, dragging predicted values below zero and destroying predictive validity.

3. **Engineering Conclusion:**
   For university graduation project defense, this case study clearly demonstrates the importance of domain-guided feature engineering over unconstrained brute-force regression. Restricting the feature set to cyclical harmonics completely eliminates extrapolation drift and delivers state-of-the-art stability ($R^2 = 0.9304$).

---

## 4. Extended Feature Candidates Evaluated

| Feature Name | Description | Selected? | Rationale |
| :--- | :--- | :---: | :--- |
| `time_index` | Monotonic month index ($1 \dots 24$) | **No** | Causes trend extrapolation failure on short series. |
| `quarter` | Fiscal/calendar quarter ($1 \dots 4$) | **No** | Redundant with trigonometric cyclical features. |
| `hours_in_month` | Total monthly hours ($672 \dots 744$) | **No** | Minimal variance (720 vs 744 hours, ~3.3%); adds collinearity. |
| `lag_1_consumption` | Prior month consumption ($y_{t-1}$) | **Optional** | Drops first training observation; creates recursive error accumulation during multi-step forecasts. |

---
*EnerVision Graduation Project — Machine Learning Documentation*
