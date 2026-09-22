import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt

def analyze_candidates():
    print("Loading metadata and electricity data...")
    df_meta = pd.read_csv('data/raw/metadata.csv')
    df_elec = pd.read_csv('data/raw/electricity.csv')
    
    # Filter metadata for buildings present in electricity.csv
    elec_buildings = [c for c in df_elec.columns if c != 'timestamp']
    meta_elec = df_meta[df_meta['building_id'].isin(elec_buildings)].copy()
    
    print(f"Total buildings in metadata: {len(df_meta)}")
    print(f"Buildings with electricity column: {len(elec_buildings)}")
    
    # We focus on non-residential buildings, specifically 'Office' and 'Education'
    non_res_types = ['Office', 'Education', 'Public services', 'Entertainment/public assembly']
    candidates_meta = meta_elec[meta_elec['primaryspaceusage'].isin(non_res_types)].copy()
    print(f"Non-residential candidate buildings: {len(candidates_meta)}")
    
    # Quality metrics evaluation for candidate buildings
    results = []
    
    print("Evaluating data quality across non-residential candidates...")
    for idx, row in candidates_meta.iterrows():
        b_id = row['building_id']
        series = df_elec[b_id]
        
        total_count = len(series)
        missing_count = series.isna().sum()
        missing_pct = (missing_count / total_count) * 100
        
        valid_series = series.dropna()
        if len(valid_series) > 0:
            zero_count = (valid_series == 0).sum()
            zero_pct = (zero_count / total_count) * 100
            negative_count = (valid_series < 0).sum()
            min_val = valid_series.min()
            max_val = valid_series.max()
            mean_val = valid_series.mean()
            median_val = valid_series.median()
            std_val = valid_series.std()
        else:
            zero_count = 0
            zero_pct = 0
            negative_count = 0
            min_val = 0
            max_val = 0
            mean_val = 0
            median_val = 0
            std_val = 0
            
        results.append({
            'building_id': b_id,
            'site_id': row['site_id'],
            'primaryspaceusage': row['primaryspaceusage'],
            'sub_primaryspaceusage': row['sub_primaryspaceusage'],
            'sqm': row['sqm'],
            'sqft': row['sqft'],
            'timezone': row['timezone'],
            'yearbuilt': row['yearbuilt'],
            'total_observations': total_count,
            'missing_count': missing_count,
            'missing_pct': round(missing_pct, 2),
            'zero_count': zero_count,
            'zero_pct': round(zero_pct, 2),
            'negative_count': negative_count,
            'min_kwh': round(min_val, 2),
            'max_kwh': round(max_val, 2),
            'mean_kwh': round(mean_val, 2),
            'median_kwh': round(median_val, 2),
            'std_kwh': round(std_val, 2)
        })
        
    df_results = pd.DataFrame(results)
    
    # Overall missing values summary across all 1578 electricity meters
    missing_summary = []
    for b_id in elec_buildings:
        s = df_elec[b_id]
        m_cnt = s.isna().sum()
        missing_summary.append({
            'building_id': b_id,
            'missing_count': m_cnt,
            'missing_pct': round(m_cnt / len(s) * 100, 2),
            'zero_count': (s == 0).sum(),
            'zero_pct': round((s == 0).sum() / len(s) * 100, 2),
            'negative_count': (s < 0).sum()
        })
    df_missing_all = pd.DataFrame(missing_summary)
    df_missing_all.to_csv('data/exploration/missing_values_summary.csv', index=False)
    print("Saved missing_values_summary.csv")
    
    # Filter for high-quality candidates:
    # 1. 0% missing values (or < 0.1%)
    # 2. 0 negative values
    # 3. low zero percentage (< 2% - indicates reliable active meter without long outages)
    # 4. mean_kwh > 10 (sufficient energy scale for meaningful monthly aggregation)
    # 5. primaryspaceusage == 'Office' or 'Education'
    ideal_candidates = df_results[
        (df_results['missing_pct'] == 0.0) &
        (df_results['negative_count'] == 0) &
        (df_results['zero_pct'] < 1.0) &
        (df_results['mean_kwh'] >= 20.0) &
        (df_results['primaryspaceusage'].isin(['Office', 'Education']))
    ].sort_values(by=['zero_pct', 'mean_kwh'], ascending=[True, False]).copy()
    
    print(f"\nFound {len(ideal_candidates)} ideal candidates with 0 missing values, 0 negatives, <1% zeros, and realistic load:")
    print(ideal_candidates[['building_id', 'primaryspaceusage', 'sqm', 'missing_pct', 'zero_pct', 'mean_kwh', 'max_kwh']].head(10))
    
    ideal_candidates.to_csv('data/exploration/candidate_buildings.csv', index=False)
    print("Saved candidate_buildings.csv")
    
    # Select top candidate for detailed inspection and plotting
    # Bear_office_Mindy or Fox_office_Marilyn or Panther_office_Hannah or similar
    top_candidate = ideal_candidates.iloc[0]['building_id']
    print(f"\nTop Candidate Building Selected for Inspection: {top_candidate}")
    top_meta = ideal_candidates.iloc[0]
    print(top_meta)
    
    # Extract candidate series and compute consumption statistics
    ts = pd.to_datetime(df_elec['timestamp'])
    top_series = df_elec[top_candidate]
    
    stats_df = pd.DataFrame([{
        'metric': 'Total Observations',
        'value': len(top_series)
    }, {
        'metric': 'Date Range Start',
        'value': str(ts.min())
    }, {
        'metric': 'Date Range End',
        'value': str(ts.max())
    }, {
        'metric': 'Missing Readings',
        'value': top_series.isna().sum()
    }, {
        'metric': 'Zero Readings',
        'value': (top_series == 0).sum()
    }, {
        'metric': 'Negative Readings',
        'value': (top_series < 0).sum()
    }, {
        'metric': 'Minimum (kWh)',
        'value': round(top_series.min(), 3)
    }, {
        'metric': 'Maximum (kWh)',
        'value': round(top_series.max(), 3)
    }, {
        'metric': 'Mean (kWh)',
        'value': round(top_series.mean(), 3)
    }, {
        'metric': 'Median (kWh)',
        'value': round(top_series.median(), 3)
    }, {
        'metric': 'Standard Deviation (kWh)',
        'value': round(top_series.std(), 3)
    }, {
        'metric': '25th Percentile (kWh)',
        'value': round(top_series.quantile(0.25), 3)
    }, {
        'metric': '75th Percentile (kWh)',
        'value': round(top_series.quantile(0.75), 3)
    }])
    stats_df.to_csv('data/exploration/consumption_statistics.csv', index=False)
    print("Saved consumption_statistics.csv")
    
    # Plot consumption timeseries for the candidate building
    plt.figure(figsize=(14, 6), dpi=150)
    plt.plot(ts, top_series, color='#0d6efd', linewidth=0.5, alpha=0.8, label=f'{top_candidate} (Hourly kWh)')
    # Add 7-day rolling average to show seasonality and trends clearly
    rolling_7d = top_series.rolling(window=24*7, center=True).mean()
    plt.plot(ts, rolling_7d, color='#dc3545', linewidth=1.5, label='7-Day Moving Average')
    
    plt.title(f"EnerVision — Initial Exploration: Hourly Electricity Consumption (2016–2017)\nBuilding: {top_candidate} ({top_meta['primaryspaceusage']} - {top_meta['sub_primaryspaceusage']})", fontsize=12, fontweight='bold', pad=12)
    plt.xlabel("Timestamp (Hourly)", fontsize=10)
    plt.ylabel("Electricity Consumption (kWh)", fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='upper right')
    plt.tight_layout()
    
    plot_path = 'data/exploration/candidate_building_consumption.png'
    plt.savefig(plot_path)
    plt.close()
    print(f"Saved initial exploration plot to {plot_path}")

if __name__ == '__main__':
    os.makedirs('data/exploration', exist_ok=True)
    analyze_candidates()
