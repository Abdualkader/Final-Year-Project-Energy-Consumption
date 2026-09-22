import pandas as pd
import numpy as np
import json
import os

def explore_metadata():
    metadata_path = 'data/raw/metadata.csv'
    df_meta = pd.read_csv(metadata_path)
    
    print("--- METADATA SHAPE ---")
    print(f"Rows: {df_meta.shape[0]}, Columns: {df_meta.shape[1]}")
    
    print("\n--- METADATA COLUMNS & TYPES ---")
    print(df_meta.dtypes)
    
    print("\n--- PRIMARY SPACE USAGE VALUE COUNTS ---")
    print(df_meta['primaryspaceusage'].value_counts())
    
    print("\n--- METER AVAILABILITY SUMMARY ---")
    meter_cols = ['electricity', 'hotwater', 'chilledwater', 'steam', 'water', 'irrigation', 'solar', 'gas']
    for m in meter_cols:
        count = (df_meta[m] == 'Yes').sum() if m in df_meta.columns else 0
        print(f"Meter '{m}': {count} buildings ({count/len(df_meta)*100:.1f}%)")
        
    print("\n--- SITES ---")
    print(df_meta['site_id'].value_counts())
    
    # Save meter types summary
    meter_summary = []
    for m in meter_cols:
        count = int((df_meta[m] == 'Yes').sum()) if m in df_meta.columns else 0
        meter_summary.append({
            "meter_type": m,
            "buildings_count": count,
            "percentage": round(count / len(df_meta) * 100, 2)
        })
    pd.DataFrame(meter_summary).to_csv('data/exploration/meter_types.csv', index=False)
    print("\nSaved meter_types.csv to data/exploration/")

if __name__ == '__main__':
    os.makedirs('data/exploration', exist_ok=True)
    explore_metadata()
