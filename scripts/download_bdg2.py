"""
Script to download BDG2 (Building Data Genome Project 2) raw electricity meter data.
Source: Building and Urban Data Science (BUDS) Lab, National University of Singapore
Repository: https://github.com/buds-lab/building-data-genome-project-2
"""
import os
import sys
import time
import requests

def download_file(url: str, dest_path: str):
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 1000:
        print(f"File already exists: {dest_path} ({os.path.getsize(dest_path):,} bytes). Skipping download.")
        return

    print(f"Downloading from: {url}")
    print(f"Destination: {dest_path}")
    start_time = time.time()
    
    response = requests.get(url, stream=True, timeout=60)
    response.raise_for_status()
    total_size = int(response.headers.get('content-length', 0))
    
    downloaded = 0
    last_print = 0
    with open(dest_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024): # 1MB chunks
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                current_time = time.time()
                if current_time - last_print > 3 or downloaded == total_size:
                    pct = (downloaded / total_size * 100) if total_size else 0
                    mb = downloaded / (1024 * 1024)
                    speed = mb / (current_time - start_time + 0.001)
                    print(f"Progress: {mb:.1f} MB / {total_size/(1024*1024):.1f} MB ({pct:.1f}%) at {speed:.2f} MB/s")
                    last_print = current_time

    duration = time.time() - start_time
    print(f"Successfully downloaded {dest_path} ({downloaded:,} bytes) in {duration:.1f}s.")

if __name__ == '__main__':
    os.makedirs('data/raw', exist_ok=True)
    # Download raw electricity file (174 MB)
    elec_url = 'https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/data/meters/raw/electricity.csv'
    download_file(elec_url, 'data/raw/electricity.csv')
