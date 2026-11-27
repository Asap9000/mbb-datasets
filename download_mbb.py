#!/usr/bin/env python3
"""
Download Men's College Basketball (MBB) datasets for 2025, 2026, 2027.
Run this script in Python to download all datasets.
"""

import requests
from pathlib import Path
import os
import tempfile

# Base URL for all datasets
BASE_URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"

# Dataset configurations: (release_tag, file_pattern)
DATASETS = {
    'pbp': ('espn_mens_college_basketball_pbp', 'play_by_play_{season}.parquet'),
    'schedule': ('espn_mens_college_basketball_schedules', 'mbb_schedule_{season}.parquet'),
    'ratings': ('mbb_ratings', 'ratings_{season}.parquet'),
    'shots': ('espn_mens_college_basketball_shots', 'shots_{season}.parquet'),
    'standings': ('espn_mens_college_basketball_standings', 'standings_{season}.parquet'),
    'rosters': ('espn_mens_college_basketball_rosters', 'rosters_{season}.parquet'),
    'officials': ('espn_mens_college_basketball_officials', 'officials_{season}.parquet'),
    'game_rosters': ('espn_mens_college_basketball_game_rosters', 'game_rosters_{season}.parquet'),
}

SEASONS = [2025, 2026, 2027]

# Global OUTPUT_DIR - declare at module level
OUTPUT_DIR = os.path.expanduser("~/mbb_data")

def create_output_dir():
    """Create output directory if it doesn't exist."""
    global OUTPUT_DIR
    
    try:
        Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
        print(f"✓ Output directory: {Path(OUTPUT_DIR).resolve()}")
        return True
    except PermissionError:
        print(f"✗ Permission denied for {OUTPUT_DIR}")
        # Try temp directory instead
        OUTPUT_DIR = os.path.join(tempfile.gettempdir(), "mbb_data")
        Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
        print(f"✓ Using temp directory: {Path(OUTPUT_DIR).resolve()}")
        return True

def download_dataset(dataset_name, season):
    """Download a single dataset for a specific season using requests."""
    release_tag, file_pattern = DATASETS[dataset_name]
    filename = file_pattern.format(season=season)
    url = f"{BASE_URL}/{release_tag}/{filename}"
    
    # Create subdirectory for dataset/season
    dataset_dir = Path(OUTPUT_DIR) / dataset_name / str(season)
    dataset_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = dataset_dir / filename
    
    # Skip if already downloaded
    if file_path.exists():
        print(f"  ⊘ {dataset_name} {season}: Already exists")
        return False
    
    try:
        print(f"  ⬇ {dataset_name} {season}: Downloading...", end=" ", flush=True)
        
        # Use requests with timeout and allow_redirects
        response = requests.get(url, timeout=30, allow_redirects=True)
        response.raise_for_status()
        
        # Write file
        file_size_mb = len(response.content) / (1024 * 1024)
        with open(file_path, 'wb') as f:
            f.write(response.content)
        
        print(f"✓ ({file_size_mb:.1f} MB)")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP Error {e.response.status_code}")
        return False
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def main():
    """Download all MBB datasets."""
    print("=" * 70)
    print("Men's College Basketball Dataset Downloader")
    print("=" * 70)
    print(f"\nSeasons: {SEASONS}")
    print(f"Datasets: {list(DATASETS.keys())}")
    print(f"Output: {OUTPUT_DIR}/\n")
    
    # Create output directory
    if not create_output_dir():
        print("✗ Failed to create output directory")
        return
    
    # Download each dataset for each season
    total_downloads = 0
    successful_downloads = 0
    
    for dataset_name in DATASETS.keys():
        print(f"\nDownloading {dataset_name.upper()}:")
        for season in SEASONS:
            total_downloads += 1
            if download_dataset(dataset_name, season):
                successful_downloads += 1
    
    # Summary
    print("\n" + "=" * 70)
    print(f"✓ Download complete!")
    print(f"  Successful: {successful_downloads}/{total_downloads}")
    print(f"  Files saved to: {Path(OUTPUT_DIR).resolve()}")
    print("=" * 70)

if __name__ == '__main__':
    main()
