# EnerVision — Time-Aware Evaluation Strategy (Week 10)

> **Document:** `docs/week-10/evaluation_strategy.md`  
> **System:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` (Building Data Genome Project 2)  
> **Evaluation Horizons:** Fixed Holdout ($h=12$) vs. Walk-Forward Expanding Window ($h=1$)  

---

## 1. Why Standard Cross-Validation Fails for Time Series

In traditional machine-learning applications (e.g., image classification or tabular credit scoring), data points are assumed to be independent and identically distributed ($i.i.d.$). Under this assumption, $k$-fold cross-validation with random shuffling is the gold standard.

However, in temporal energy forecasting, **observations possess strong temporal autocorrelation**:
1. **Target Leakage:** Shuffling observations allows the model to train on July 2017 to predict June 2017. The model would effectively "peek" into the future, learning seasonal heat waves and operational anomalies that were not available at forecast time.
2. **Artificial Metric Inflation:** Random cross-validation yields falsely optimistic $R^2$ scores that collapse when the model is deployed in real-world sequential operations.

Therefore, **random shuffling is strictly prohibited** in EnerVision. All evaluation protocols enforce strict temporal ordering: training observations must strictly precede validation observations.

---

## 2. Dual Time-Aware Validation Protocols

To evaluate models rigorously from both long-term budgeting and short-term operational perspectives, EnerVision implements two complementary validation paradigms:

```
Protocol A: Fixed Chronological Holdout (Long-Term Budget Horizon)
[── 2016 Training Window (Months 1–12) ──] │ [── 2017 Validation Set (Months 13–24) ──]
                                           ▲
                                      Cutoff Date: 2017-01-01

Protocol B: Walk-Forward Expanding Window (Monthly Operational Updates)
Step 1:  [ Train: Months 1–12 ]  ──► Predict Month 13 (Jan 2017)
Step 2:  [ Train: Months 1–13 ]  ──► Predict Month 14 (Feb 2017)
...
Step 12: [ Train: Months 1–23 ]  ──► Predict Month 24 (Dec 2017)
```

### 2.1 Protocol A: Fixed Chronological Holdout (Annual Budgeting)
- **Training Window:** 2016-01-01 to 2016-12-01 ($N_{\text{train}} = 12$ monthly records).
- **Validation Window:** 2017-01-01 to 2017-12-01 ($N_{\text{val}} = 12$ monthly records).
- **Simulated Real-World Use Case:** A facility director creating the annual electricity budget for Year 2017 in December 2016. The model must project an entire 12-month annual cycle without mid-year corrections.

### 2.2 Protocol B: Walk-Forward Expanding Window (Operational Forecasting)
- **Initial Training Window:** Months 1–12 ($t = 1 \dots 12$).
- **Horizon:** 1 month ahead ($h = 1$).
- **Update Frequency:** As each monthly utility bill arrives in 2017, the observation is appended to the historical training set ($t \gets t + 1$), model parameters are refitted, and the subsequent month $t+1$ is forecast.
- **Simulated Real-World Use Case:** Monthly operational monitoring where facility managers review consumption targets monthly and adjust HVAC schedules based on updated forecasts.

---

## 3. Dataset Constraints and Small Sample Considerations

| Constraint | Observation | Impact on Modeling Strategy |
| :--- | :--- | :--- |
| **Total Time Span** | 24 Continuous Months | Precludes multi-year rolling folds (e.g., 5-year cross-validation). |
| **Sample Size ($N$)** | 24 Monthly Records | High degrees-of-freedom sensitivity; complex estimators (deep neural nets, multi-layer trees) risk overfitting. |
| **Inter-annual Shift** | Year 2017 total was 11.0% lower than 2016 | Tests whether models generalize when the validation year exhibits milder weather than the training year. |

### Small-Sample Mitigation Strategy
1. **Parsimonious Features:** Limit model features to 3–4 robust attributes ($\le 33\%$ of training sample size).
2. **Harmonic Trigonometric Encoding:** Smooth cyclical manifold prevents extrapolation spikes.
3. **No Target Peeking:** Zero leakage between training and validation sets.

---
*EnerVision Graduation Project — Machine Learning Documentation*
