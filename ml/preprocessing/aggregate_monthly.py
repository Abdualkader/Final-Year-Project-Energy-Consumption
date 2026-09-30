"""
EnerVision — Monthly Electricity Aggregation & EDA Pipeline
Module: ml.preprocessing.aggregate_monthly

This module transforms the cleaned hourly electricity meter readings for Hog_office_Betsy
into a verified monthly cumulative energy consumption dataset, generates ML-ready features,
and produces exploratory time-series visualizations.
"""

import os
import sys
import json
import logging
from typing import Tuple, Dict, Any
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class MonthlyEnergyAggregator:
    """
    Handles aggregation of cleaned hourly electricity data into monthly datasets
    and generates exploratory analytical figures.
    """

    def __init__(
        self,
        clean_hourly_path: str = 'data/processed/selected_building_electricity_clean.csv',
        building_id: str = 'Hog_office_Betsy',
        meter_id: str = 'electricity'
    ):
        self.clean_hourly_path = clean_hourly_path
        self.building_id = building_id
        self.meter_id = meter_id
        self.df_hourly: pd.DataFrame = pd.DataFrame()
        self.df_monthly: pd.DataFrame = pd.DataFrame()
        self.df_ml: pd.DataFrame = pd.DataFrame()
        self.audit_log: dict = {}

    def run(
        self,
        output_monthly_path: str = 'data/processed/monthly_energy_consumption.csv',
        output_ml_path: str = 'data/processed/monthly_ml_features.csv',
        figures_dir: str = 'data/exploration/'
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Executes end-to-end monthly aggregation, ML preparation, and chart generation.
        """
        logger.info("Starting monthly aggregation process...")
        
        # Step 1: Load and validate cleaned hourly data
        self.load_clean_data()
        
        # Step 2: Compute monthly aggregations
        self.aggregate_monthly()
        
        # Step 3: Validate monthly data integrity
        self.validate_monthly_data()
        
        # Step 4: Engineer ML features
        self.prepare_ml_dataset()
        
        # Step 5: Save processed datasets
        self.save_datasets(output_monthly_path, output_ml_path)
        
        # Step 6: Generate EDA charts
        self.generate_eda_charts(figures_dir)
        
        # Step 7: Persist audit report
        self.save_audit_report('data/processed/monthly_aggregation_audit.json')
        
        logger.info("Monthly aggregation pipeline completed successfully.")
        return self.df_monthly, self.df_ml

    def load_clean_data(self):
        """
        Loads the cleaned dataset produced during Week 2 and verifies integrity.
        """
        if not os.path.exists(self.clean_hourly_path):
            raise FileNotFoundError(f"Cleaned dataset not found at: {self.clean_hourly_path}")
            
        logger.info(f"Loading clean hourly data from '{self.clean_hourly_path}'...")
        self.df_hourly = pd.read_csv(self.clean_hourly_path)
        
        # Verify required columns
        required_cols = ['timestamp', 'building_id', 'meter_id', 'consumption_kwh', 'year', 'month']
        for col in required_cols:
            if col not in self.df_hourly.columns:
                raise ValueError(f"Missing required column in clean dataset: {col}")
                
        # Confirm building and meter
        unique_buildings = self.df_hourly['building_id'].unique()
        unique_meters = self.df_hourly['meter_id'].unique()
        if len(unique_buildings) != 1 or unique_buildings[0] != self.building_id:
            raise ValueError(f"Unexpected building_id: {unique_buildings}")
        if len(unique_meters) != 1 or unique_meters[0] != self.meter_id:
            raise ValueError(f"Unexpected meter_id: {unique_meters}")
            
        logger.info(f"Loaded {len(self.df_hourly):,} clean hourly observations for '{self.building_id}'.")

    def aggregate_monthly(self):
        """
        Aggregates hourly readings into monthly metrics based on measurement semantics.
        In BDG2, electricity readings represent hourly kWh (energy consumed over 1 hour).
        Monthly cumulative electricity consumption is the sum of all hourly readings in each month.
        """
        logger.info("Aggregating hourly readings into monthly statistics...")
        
        grouped = self.df_hourly.groupby(['year', 'month']).agg(
            consumption_kwh=('consumption_kwh', 'sum'),
            mean_hourly_kwh=('consumption_kwh', 'mean'),
            peak_demand_kwh=('consumption_kwh', 'max'),
            min_hourly_kwh=('consumption_kwh', 'min'),
            std_hourly_kwh=('consumption_kwh', 'std'),
            hours_count=('consumption_kwh', 'count')
        ).reset_index()
        
        # Ensure chronological ordering
        grouped = grouped.sort_values(by=['year', 'month']).reset_index(drop=True)
        
        # Format columns
        grouped['time_index'] = np.arange(1, len(grouped) + 1)
        grouped['building_id'] = self.building_id
        grouped['meter_id'] = self.meter_id
        grouped['date'] = pd.to_datetime(grouped['year'].astype(str) + '-' + grouped['month'].astype(str) + '-01').dt.strftime('%Y-%m-01')
        grouped['month_name'] = pd.to_datetime(grouped['date']).dt.strftime('%B')
        
        # Round floating values for clean presentation
        grouped['consumption_kwh'] = grouped['consumption_kwh'].round(3)
        grouped['mean_hourly_kwh'] = grouped['mean_hourly_kwh'].round(3)
        grouped['peak_demand_kwh'] = grouped['peak_demand_kwh'].round(3)
        grouped['min_hourly_kwh'] = grouped['min_hourly_kwh'].round(3)
        grouped['std_hourly_kwh'] = grouped['std_hourly_kwh'].round(3)
        
        # Reorder columns
        column_order = [
            'time_index', 'date', 'year', 'month', 'month_name',
            'building_id', 'meter_id', 'consumption_kwh',
            'mean_hourly_kwh', 'peak_demand_kwh', 'min_hourly_kwh',
            'std_hourly_kwh', 'hours_count'
        ]
        self.df_monthly = grouped[column_order]
        logger.info(f"Generated {len(self.df_monthly)} monthly records.")

    def validate_monthly_data(self):
        """
        Validates monthly records against completeness, range, and temporal criteria.
        """
        logger.info("Validating monthly data integrity...")
        m = self.df_monthly
        
        num_records = len(m)
        expected_records = 24  # 12 months in 2016 + 12 months in 2017
        if num_records != expected_records:
            raise ValueError(f"Expected {expected_records} monthly records, but found {num_records}")
            
        # Check duplicate months
        dup_months = m.duplicated(subset=['year', 'month']).sum()
        if dup_months > 0:
            raise ValueError(f"Found {dup_months} duplicate year-month pairs.")
            
        # Check total hours accounted for
        total_hours = m['hours_count'].sum()
        if total_hours != 17544:
            raise ValueError(f"Total hours accounted ({total_hours}) does not equal 17,544.")
            
        # Check non-negativity and reasonable scale
        if (m['consumption_kwh'] <= 0).any():
            raise ValueError("Found non-positive monthly consumption value.")
            
        min_c = float(m['consumption_kwh'].min())
        max_c = float(m['consumption_kwh'].max())
        mean_c = float(m['consumption_kwh'].mean())
        median_c = float(m['consumption_kwh'].median())
        std_c = float(m['consumption_kwh'].std())
        
        self.audit_log = {
            "building_id": self.building_id,
            "meter_id": self.meter_id,
            "total_monthly_records": int(num_records),
            "date_range_start": str(m['date'].min()),
            "date_range_end": str(m['date'].max()),
            "total_hours_aggregated": int(total_hours),
            "duplicate_months": int(dup_months),
            "consumption_stats": {
                "min_monthly_kwh": round(min_c, 3),
                "max_monthly_kwh": round(max_c, 3),
                "mean_monthly_kwh": round(mean_c, 3),
                "median_monthly_kwh": round(median_c, 3),
                "std_monthly_kwh": round(std_c, 3),
                "total_two_year_kwh": round(float(m['consumption_kwh'].sum()), 3)
            }
        }
        logger.info(f"Monthly stats — Mean: {mean_c:,.2f} kWh, Min: {min_c:,.2f} kWh, Max: {max_c:,.2f} kWh, Total: {m['consumption_kwh'].sum():,.2f} kWh")

    def prepare_ml_dataset(self):
        """
        Creates an ML-ready feature matrix suitable for initial Linear Regression modeling.
        """
        logger.info("Engineering machine-learning feature set...")
        m = self.df_monthly.copy()
        
        # Features for regression & time-series
        ml_df = pd.DataFrame({
            'time_index': m['time_index'],
            'year': m['year'],
            'month': m['month'],
            'quarter': ((m['month'] - 1) // 3 + 1).astype(int),
            'is_summer': m['month'].isin([6, 7, 8, 9]).astype(int),
            'sin_month': np.sin(2 * np.pi * m['month'] / 12).round(6),
            'cos_month': np.cos(2 * np.pi * m['month'] / 12).round(6),
            'hours_in_month': m['hours_count'],
            'consumption_kwh': m['consumption_kwh']
        })
        self.df_ml = ml_df

    def save_datasets(self, monthly_path: str, ml_path: str):
        """
        Saves the processed monthly and ML-ready datasets to disk.
        """
        os.makedirs(os.path.dirname(monthly_path), exist_ok=True)
        self.df_monthly.to_csv(monthly_path, index=False)
        logger.info(f"Saved monthly dataset to '{monthly_path}' ({len(self.df_monthly)} rows).")
        
        os.makedirs(os.path.dirname(ml_path), exist_ok=True)
        self.df_ml.to_csv(ml_path, index=False)
        logger.info(f"Saved ML-ready feature dataset to '{ml_path}' ({len(self.df_ml)} rows).")

    def save_audit_report(self, audit_path: str):
        """
        Persists audit metadata as JSON.
        """
        os.makedirs(os.path.dirname(audit_path), exist_ok=True)
        with open(audit_path, 'w') as f:
            json.dump(self.audit_log, f, indent=4)
        logger.info(f"Saved aggregation audit to '{audit_path}'.")

    def generate_eda_charts(self, figures_dir: str):
        """
        Generates three exploratory analysis charts.
        """
        os.makedirs(figures_dir, exist_ok=True)
        m = self.df_monthly
        
        # 1. 24-Month Chronological Trend Chart
        fig, ax = plt.subplots(figsize=(14, 6), dpi=150)
        x_labels = [f"{row['month_name'][:3]} '{str(row['year'])[2:]}" for _, row in m.iterrows()]
        
        ax.plot(range(len(m)), m['consumption_kwh'] / 1000, marker='o', linewidth=2.2, color='#0d6efd', label='Monthly Electricity (MWh)')
        ax.axhline((m['consumption_kwh'].mean() / 1000), color='#dc3545', linestyle='--', linewidth=1.5, label=f"2-Year Mean ({m['consumption_kwh'].mean()/1000:.1f} MWh)")
        
        # Shade summer cooling seasons
        ax.axvspan(4.5, 8.5, color='#ffc107', alpha=0.15, label='Summer Cooling Peak (2016)')
        ax.axvspan(16.5, 20.5, color='#ffc107', alpha=0.15, label='Summer Cooling Peak (2017)')
        
        ax.set_xticks(range(len(m)))
        ax.set_xticklabels(x_labels, rotation=45, ha='right', fontsize=9)
        ax.set_title(f"EnerVision — Monthly Electricity Consumption Trend (2016–2017)\nBuilding: {self.building_id} (Commercial Office | 23,175 sqm)", fontsize=13, fontweight='bold', pad=12)
        ax.set_xlabel("Month / Year", fontsize=10)
        ax.set_ylabel("Total Monthly Electricity (MWh = 1,000 kWh)", fontsize=10)
        ax.grid(True, linestyle='--', alpha=0.5)
        ax.legend(loc='upper left', framealpha=0.9)
        plt.tight_layout()
        
        trend_path = os.path.join(figures_dir, 'monthly_consumption_trend.png')
        plt.savefig(trend_path)
        plt.close()
        logger.info(f"Saved trend chart to '{trend_path}'.")
        
        # 2. Year-over-Year Seasonal Comparison (2016 vs 2017)
        fig, ax = plt.subplots(figsize=(12, 6), dpi=150)
        m_2016 = m[m['year'] == 2016].set_index('month')
        m_2017 = m[m['year'] == 2017].set_index('month')
        
        months = range(1, 13)
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        bar_width = 0.38
        
        r1 = [x - bar_width/2 for x in months]
        r2 = [x + bar_width/2 for x in months]
        
        ax.bar(r1, m_2016.loc[months, 'consumption_kwh'] / 1000, width=bar_width, color='#0d6efd', label='2016 Consumption', edgecolor='black', alpha=0.85)
        ax.bar(r2, m_2017.loc[months, 'consumption_kwh'] / 1000, width=bar_width, color='#fd7e14', label='2017 Consumption', edgecolor='black', alpha=0.85)
        
        ax.set_xticks(months)
        ax.set_xticklabels(month_names, fontsize=10)
        ax.set_title(f"EnerVision — Seasonal Consumption Comparison: 2016 vs. 2017\nBuilding: {self.building_id}", fontsize=13, fontweight='bold', pad=12)
        ax.set_xlabel("Calendar Month", fontsize=10)
        ax.set_ylabel("Monthly Electricity (MWh)", fontsize=10)
        ax.grid(True, linestyle='--', alpha=0.5, axis='y')
        ax.legend(loc='upper right', framealpha=0.9)
        plt.tight_layout()
        
        comp_path = os.path.join(figures_dir, 'monthly_seasonal_comparison.png')
        plt.savefig(comp_path)
        plt.close()
        logger.info(f"Saved seasonal comparison chart to '{comp_path}'.")
        
        # 3. Monthly Total Consumption vs. Peak Hourly Demand & Distribution
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=150)
        
        # Scatter: Peak demand (kW) vs Monthly Total (MWh)
        ax1.scatter(m['peak_demand_kwh'], m['consumption_kwh'] / 1000, color='#6f42c1', s=70, alpha=0.85, edgecolors='black')
        # Regression trend line
        z = np.polyfit(m['peak_demand_kwh'], m['consumption_kwh'] / 1000, 1)
        p = np.poly1d(z)
        x_vals = np.linspace(m['peak_demand_kwh'].min(), m['peak_demand_kwh'].max(), 50)
        ax1.plot(x_vals, p(x_vals), color='#d63384', linestyle='--', linewidth=1.5, label='Trend Line')
        
        ax1.set_title("Peak Hourly Demand vs. Monthly Total Energy", fontsize=11, fontweight='bold')
        ax1.set_xlabel("Monthly Peak Demand (kW / Hourly Peak kWh)", fontsize=10)
        ax1.set_ylabel("Monthly Total Consumption (MWh)", fontsize=10)
        ax1.grid(True, linestyle='--', alpha=0.5)
        ax1.legend(loc='upper left')
        
        # Histogram / Boxplot of monthly consumption distribution
        ax2.boxplot(m['consumption_kwh'] / 1000, orientation='vertical', patch_artist=True,
                    tick_labels=[f"{self.building_id} (n=24)"],
                    boxprops=dict(facecolor='#20c997', color='black', alpha=0.7),
                    medianprops=dict(color='red', linewidth=2),
                    whiskerprops=dict(color='black'),
                    capprops=dict(color='black'))
        ax2.set_title("Distribution of Monthly Energy Consumption", fontsize=11, fontweight='bold')
        ax2.set_ylabel("Monthly Consumption (MWh)", fontsize=10)
        ax2.grid(True, linestyle='--', alpha=0.5, axis='y')
        
        plt.tight_layout()
        breakdown_path = os.path.join(figures_dir, 'monthly_consumption_breakdown.png')
        plt.savefig(breakdown_path)
        plt.close()
        logger.info(f"Saved consumption breakdown chart to '{breakdown_path}'.")


def main():
    aggregator = MonthlyEnergyAggregator(
        clean_hourly_path='data/processed/selected_building_electricity_clean.csv',
        building_id='Hog_office_Betsy',
        meter_id='electricity'
    )
    df_monthly, df_ml = aggregator.run(
        output_monthly_path='data/processed/monthly_energy_consumption.csv',
        output_ml_path='data/processed/monthly_ml_features.csv',
        figures_dir='data/exploration/'
    )
    print("\n--- FINAL MONTHLY ENERGY CONSUMPTION DATASET (24 MONTHS) ---")
    print(df_monthly[['time_index', 'year', 'month', 'month_name', 'consumption_kwh', 'mean_hourly_kwh', 'peak_demand_kwh']].to_string())
    print("\n--- ML-READY FEATURE SET (SAMPLE) ---")
    print(df_ml.head().to_string())


if __name__ == '__main__':
    main()
