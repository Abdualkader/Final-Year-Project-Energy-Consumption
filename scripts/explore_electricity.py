import pandas as pd
import numpy as np
import json
import time

def explore_electricity():
    print("Loading data/raw/electricity.csv...")
    start_time = time.time()
    
    # Read timestamp column first to check time coverage
    df = pd.read_csv('data/raw/electricity.csv')
    print(f"Loaded electricity.csv in {time.time()-start_time:.2f}s. Shape: {df.shape}")
    
    # Analyze timestamp column
    timestamps = pd.to_datetime(df['timestamp'])
    num_rows = len(df)
    num_cols = df.shape[1]
    building_cols = [c for c in df.columns if c != 'timestamp']
    num_buildings = len(building_cols)
    
    min_date = timestamps.min()
    max_date = timestamps.max()
    date_diff = timestamps.diff()
    hourly_steps = (date_diff[1:] == pd.Timedelta(hours=1)).sum()
    duplicate_timestamps = timestamps.duplicated().sum()
    
    print("\n--- TIME COVERAGE ---")
    print(f"Start: {min_date}")
    print(f"End: {max_date}")
    print(f"Total time steps: {num_rows}")
    print(f"Expected hourly steps (2016 leap year 8784 + 2017 8760 = 17544): 17,544")
    print(f"Actual rows: {num_rows}")
    print(f"Duplicate timestamps: {duplicate_timestamps}")
    print(f"Regular 1-hour steps: {hourly_steps} / {num_rows - 1}")

    # Save time coverage info
    time_coverage = {
        "start_timestamp": str(min_date),
        "end_timestamp": str(max_date),
        "total_observations": int(num_rows),
        "total_columns": int(num_cols),
        "total_building_meters": int(num_buildings),
        "duplicate_timestamps": int(duplicate_timestamps),
        "is_hourly_frequency": bool(hourly_steps == num_rows - 1)
    }
    with open('data/exploration/time_coverage.json', 'w') as f:
        json.dump(time_coverage, f, indent=4)
    print("Saved time_coverage.json to data/exploration/")

    # Save dataset overview
    dataset_overview = {
        "dataset_name": "Building Data Genome Project 2 (BDG2)",
        "source": "Building and Urban Data Science (BUDS) Lab, National University of Singapore",
        "citation": "Miller, C. et al. Sci Data 7, 368 (2020). https://doi.org/10.1038/s41597-020-00712-x",
        "file_analyzed": "electricity.csv",
        "rows": int(num_rows),
        "columns": int(num_cols),
        "time_range": f"{min_date} to {max_date}",
        "measurement_frequency": "Hourly",
        "measurement_unit": "kWh (kilowatt-hours)"
    }
    with open('data/exploration/dataset_overview.json', 'w') as f:
        json.dump(dataset_overview, f, indent=4)
    print("Saved dataset_overview.json to data/exploration/")

if __name__ == '__main__':
    explore_electricity()
