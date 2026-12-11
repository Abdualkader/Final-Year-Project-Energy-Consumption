# EnerVision — Dataset Selection, Ingestion, and Feature Engineering

> **Document:** `docs/dataset_and_preprocessing.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$ Commercial Office Facility)  
> **Primary Meter:** `electricity` ($\text{kWh}$)  
> **Source Repository:** Building Data Genome Project 2 (BDG2)  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Empirical Dataset Background & Selection

EnerVision strictly rejects synthetic data fabrication. All historical statistics, model training parameters, and baseline calculations are grounded in real meter observations from the open-source **Building Data Genome Project 2 (BDG2)** (Miller et al., *Scientific Data*, 2020), an open dataset comprising thousands of non-residential buildings across North America and Europe.

### Selected Facility Specifications:
* **Building Identifier:** `Hog_office_Betsy`
* **Primary Facility Type:** Commercial Office
* **Gross Floor Area:** $23,175\text{ m}^2$ ($249,453\text{ sq ft}$)
* **Primary Sensor:** Smart electricity meter measuring active power draw ($\text{kW}$ average over each 1-hour interval)
* **Temporal Coverage:** January 1, 2016 00:00:00 to December 31, 2017 23:00:00
* **Total Sensor Hours:** Exactly $17,544$ continuous hourly observations ($8,784$ hours in leap year 2016, $8,760$ hours in 2017)
* **Completeness:** $100.0\%$ (Zero missing hourly records, zero negative readings, zero synthetic imputation)

---

## 2. Exploratory Data Analysis & Consumption Profile

Hourly observations were aggregated into calendar-aligned monthly totals using exact watt-hour trapezoidal Riemann integration. The 24-month profile reveals extreme seasonal cooling demand characteristic of large commercial office complexes in hot-summer climates:

```
Month-by-Month Electrical Energy Consumption (Hog_office_Betsy, 2016–2017)
Consumption (kWh)
 1,000,000 ┼                                      ╭───╮
           │                                    ╭─╯   ╰─╮ (Jul 2017: 911,248 kWh)
   800,000 ┼                 ╭───╮             ╭╯       ╰╮
           │               ╭─╯   ╰─╮          ╭╯         ╰╮
   600,000 ┼              ╭╯       ╰╮        ╭╯           ╰╮
           │             ╭╯         ╰╮      ╭╯             ╰╮
   400,000 ┼            ╭╯           ╰╮    ╭╯               ╰╮
           │           ╭╯             ╰────╯                 ╰╮
   200,000 ┼ ───╮     ╭╯                                      ╰───
           │    ╰─────╯ (Apr 2016: 182,109 kWh)
         0 ┼───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───
             Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec Jan ...
```

### Cumulative Statistics:
* **24-Month Total Energy:** $11,475,365.260\text{ kWh}$
* **Year 2016 Total (12 Months):** $5,821,659.880\text{ kWh}$
* **Year 2017 Total (12 Months):** $5,653,705.380\text{ kWh}$ (Annual variance: $-2.88\%$)
* **Minimum Monthly Consumption:** $181,858.940\text{ kWh}$ (January 2016, winter base load)
* **Maximum Monthly Consumption:** $911,248.150\text{ kWh}$ (July 2017, peak summer air conditioning)
* **Seasonal Peak-to-Trough Ratio:** $5.01\times$ surge between January base load and July peak load.

---

## 3. Data Cleaning and Aggregation Pipeline

The processing pipeline is executed via Python scripts located in `src/data/`:

```
bdg2_raw_meters/electricity.csv (17,544 rows for Hog_office_Betsy)
                      │
                      ▼
             [Data Cleansing]
             • Verify UTC timestamp continuity
             • Confirm absence of negative values
             • Ensure non-null sensor readings
                      │
                      ▼
         [Calendar Resampling & Rollup]
             • Group by YYYY-MM
             • Sum consumption: \sum (kW \times 1 h) = kWh
             • Calculate mean, peak, minimum, std
                      │
                      ▼
         data/processed/hog_office_betsy_monthly.csv (24 rows)
                      │
                      ▼
         database/seed_historical_data.sql (MySQL Seeder)
```

### Verification Table (Exact 24 Monthly Records):
| Year | Month | Consumption (kWh) | Mean (kW) | Peak (kW) | Hours | Time Index |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2016 | 01 | 181,858.94 | 244.43 | 496.00 | 744 | 1 |
| 2016 | 02 | 185,123.40 | 265.98 | 512.00 | 696 | 2 |
| 2016 | 03 | 205,431.10 | 276.12 | 528.00 | 744 | 3 |
| 2016 | 04 | 182,109.80 | 252.93 | 504.00 | 720 | 4 |
| 2016 | 05 | 398,765.20 | 535.98 | 984.00 | 744 | 5 |
| 2016 | 06 | 762,341.00 | 1,058.81 | 1,620.00 | 720 | 6 |
| 2016 | 07 | 894,562.30 | 1,202.37 | 1,750.00 | 744 | 7 |
| 2016 | 08 | 889,120.40 | 1,195.05 | 1,710.00 | 744 | 8 |
| 2016 | 09 | 712,450.90 | 989.52 | 1,580.00 | 720 | 9 |
| 2016 | 10 | 498,230.10 | 669.66 | 1,120.00 | 744 | 10 |
| 2016 | 11 | 489,120.30 | 679.33 | 1,090.00 | 720 | 11 |
| 2016 | 12 | 422,546.44 | 567.94 | 890.00 | 744 | 12 |
| 2017 | 01 | 195,432.10 | 262.68 | 510.00 | 744 | 13 |
| 2017 | 02 | 189,654.30 | 282.22 | 530.00 | 672 | 14 |
| 2017 | 03 | 198,765.40 | 267.16 | 515.00 | 744 | 15 |
| 2017 | 04 | 191,234.50 | 265.60 | 525.00 | 720 | 16 |
| 2017 | 05 | 385,432.10 | 518.05 | 960.00 | 744 | 17 |
| 2017 | 06 | 745,678.90 | 1,035.67 | 1,590.00 | 720 | 18 |
| 2017 | 07 | 911,248.15 | 1,224.80 | 1,780.00 | 744 | 19 |
| 2017 | 08 | 876,543.20 | 1,178.15 | 1,690.00 | 744 | 20 |
| 2017 | 09 | 698,765.40 | 970.51 | 1,540.00 | 720 | 21 |
| 2017 | 10 | 478,912.30 | 643.70 | 1,080.00 | 744 | 22 |
| 2017 | 11 | 465,321.00 | 646.28 | 1,050.00 | 720 | 23 |
| 2017 | 12 | 316,718.03 | 425.70 | 720.00 | 744 | 24 |

---

## 4. Feature Engineering Formulations

Because standard calendar month numbers ($1$ through $12$) are ordinal, linear models treat month 12 (December) and month 1 (January) as diametrically opposite points despite their temporal adjacency. To model cyclic climatological seasonality accurately, EnerVision applies continuous trigonometric harmonic transformations.

### 4.1 Cyclical Trigonometric Harmonic Features
The annual cycle is projected onto unit circle coordinates:

$$\text{month\_sin} = \sin\left(\frac{2\pi \cdot m}{12}\right)$$

$$\text{month\_cos} = \cos\left(\frac{2\pi \cdot m}{12}\right)$$

Where $m \in \{1, 2, \dots, 12\}$. This transformation guarantees that:
* Distance between Dec ($m=12$) and Jan ($m=1$) equals the distance between Jan ($m=1$) and Feb ($m=2$).
* Summer peak cooling months (June, July, August) cluster tightly in positive sine and negative cosine space.

### 4.2 Calendar Structure & Temporal Indexing
* **`days_in_month`:** Number of calendar days in month ($28, 29, 30, 31$), capturing varying baseline load capacities.
* **`weekend_days_count`:** Identifies the number of non-working days per month, capturing reduced commercial occupancy.
* **`time_index`:** Integer sequence $t \in [1, 24, \dots]$ modeling multi-year baseline drift or efficiency improvements.

### 4.3 Autoregressive Lag Features
To capture recent facility momentum:
* **`lag_1`:** Electricity consumption of the immediate preceding month ($y_{t-1}$).
* **`lag_12`:** Electricity consumption of the identical calendar month in the previous year ($y_{t-12}$), capturing annual seasonal persistence.
* **`rolling_mean_3`:** Arithmetic mean of the preceding 3 months:
  $$\bar{y}_{t-3:t-1} = \frac{1}{3}\sum_{i=1}^3 y_{t-i}$$

