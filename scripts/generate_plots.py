import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

def generate_visualizations():
    os.makedirs('data/exploration', exist_ok=True)
    df_elec = pd.read_csv('data/raw/electricity.csv')
    df_meta = pd.read_csv('data/raw/metadata.csv')
    
    timestamps = pd.to_datetime(df_elec['timestamp'])
    
    # 1. Top Candidate Detailed Plot: Hog_office_Betsy (Office Building)
    target_bld = 'Hog_office_Betsy'
    target_series = df_elec[target_bld]
    rolling_7d = target_series.rolling(window=24*7, center=True).mean()
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), dpi=150, sharex=True)
    
    # Raw hourly readings
    ax1.plot(timestamps, target_series, color='#0d6efd', linewidth=0.4, alpha=0.7, label='Hourly Electricity Consumption (kWh)')
    ax1.plot(timestamps, rolling_7d, color='#d63384', linewidth=1.6, label='7-Day Rolling Trend')
    ax1.set_title(f"EnerVision — Primary Candidate: {target_bld} (Office | 23,175 sqm)", fontsize=13, fontweight='bold', pad=10)
    ax1.set_ylabel("Electricity (kWh)", fontsize=10)
    ax1.grid(True, linestyle='--', alpha=0.5)
    ax1.legend(loc='upper right')
    
    # 2. Detailed 2-week zoom to show diurnal (day/night & weekday/weekend) patterns
    two_weeks_mask = (timestamps >= '2016-05-02') & (timestamps < '2016-05-16')
    ax2.plot(timestamps[two_weeks_mask], target_series[two_weeks_mask], color='#198754', linewidth=1.2, marker='o', markersize=2, label='14-Day Hourly Profile (May 2–15, 2016)')
    ax2.set_title("Two-Week Diurnal Cycle: Demonstrating Predictable Business Hours & Weekend Drops", fontsize=11, fontweight='bold', pad=8)
    ax2.set_xlabel("Timestamp", fontsize=10)
    ax2.set_ylabel("Electricity (kWh)", fontsize=10)
    ax2.grid(True, linestyle='--', alpha=0.5)
    ax2.legend(loc='upper right')
    
    plt.tight_layout()
    plt.savefig('data/exploration/candidate_building_consumption.png')
    plt.close()
    print("Saved candidate_building_consumption.png")
    
    # 2. Comparative Plot: Office (Hog_office_Betsy) vs Education (Hog_education_Casandra)
    fig, ax = plt.subplots(figsize=(14, 6), dpi=150)
    
    s_office = df_elec['Hog_office_Betsy'].rolling(window=24*7, center=True).mean()
    s_edu = df_elec['Hog_education_Casandra'].rolling(window=24*7, center=True).mean()
    
    ax.plot(timestamps, s_office, color='#0d6efd', linewidth=1.5, label='Hog_office_Betsy (Office — 7-Day Trend)')
    ax.plot(timestamps, s_edu, color='#fd7e14', linewidth=1.5, label='Hog_education_Casandra (Education/Lab — 7-Day Trend)')
    
    ax.set_title("EnerVision — Top Non-Residential Candidates Comparison (7-Day Rolling Average)", fontsize=13, fontweight='bold', pad=12)
    ax.set_xlabel("Timestamp", fontsize=10)
    ax.set_ylabel("Electricity Consumption (kWh)", fontsize=10)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(loc='upper right')
    
    plt.tight_layout()
    plt.savefig('data/exploration/candidate_comparison_plot.png')
    plt.close()
    print("Saved candidate_comparison_plot.png")
    
    # 3. Overall BDG2 Data Quality Distribution across all 1578 electricity meters
    missing_summary = pd.read_csv('data/exploration/missing_values_summary.csv')
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), dpi=150)
    
    # Missing percentage histogram
    ax1.hist(missing_summary['missing_pct'], bins=30, color='#6c757d', edgecolor='black', alpha=0.7)
    ax1.set_title("BDG2 Electricity Meters: Missing Value Percentage", fontsize=11, fontweight='bold')
    ax1.set_xlabel("Missing Percentage (%)", fontsize=10)
    ax1.set_ylabel("Number of Meters", fontsize=10)
    ax1.grid(True, linestyle='--', alpha=0.5)
    
    # Zero readings percentage histogram
    ax2.hist(missing_summary['zero_pct'], bins=30, color='#0dcaf0', edgecolor='black', alpha=0.7)
    ax2.set_title("BDG2 Electricity Meters: Zero Readings Percentage", fontsize=11, fontweight='bold')
    ax2.set_xlabel("Zero Reading Percentage (%)", fontsize=10)
    ax2.set_ylabel("Number of Meters", fontsize=10)
    ax2.grid(True, linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    plt.savefig('data/exploration/data_quality_distribution.png')
    plt.close()
    print("Saved data_quality_distribution.png")

if __name__ == '__main__':
    generate_visualizations()
