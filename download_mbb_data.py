#!/usr/bin/env python3
"""
Download Men's College Basketball (MBB) datasets from sportsdataverse-data releases.

This script downloads multiple MBB datasets (PBP, Schedule, Ratings, Shots, etc.)
for seasons 2025, 2026, and 2027 from GitHub releases.

Requires: pandas, polars, pyarrow
"""

import os
import sys
from pathlib import Path
from typing import List, Optional
import logging

try:
    import pandas as pd
except ImportError:
    print("Error: pandas is required. Install with: pip install pandas")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MBBDataDownloader:
    """Download Men's College Basketball datasets from sportsdataverse releases."""

    BASE_URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
    
    # Dataset configurations: (release_tag, file_pattern)
    DATASETS = {
        'pbp': ('espn_mens_college_basketball_pbp', 'play_by_play_{season}.parquet'),
        'schedule': ('espn_mens_college_basketball_schedules', 'schedules_{season}.parquet'),
        'ratings': ('mbb_ratings', 'ratings_{season}.parquet'),
        'shots': ('espn_mens_college_basketball_shots', 'shots_{season}.parquet'),
        'standings': ('espn_mens_college_basketball_standings', 'standings_{season}.parquet'),
        'rosters': ('espn_mens_college_basketball_rosters', 'rosters_{season}.parquet'),
        'officials': ('espn_mens_college_basketball_officials', 'officials_{season}.parquet'),
        'game_rosters': ('espn_mens_college_basketball_game_rosters', 'game_rosters_{season}.parquet'),
    }

    def __init__(self, output_dir: str = 'data'):
        """
        Initialize downloader.
        
        Args:
            output_dir: Directory to save downloaded files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Output directory: {self.output_dir.resolve()}")

    def _build_url(self, release_tag: str, filename: str) -> str:
        """Build GitHub release download URL."""
        return f"{self.BASE_URL}/{release_tag}/{filename}"

    def download_dataset(
        self,
        dataset_name: str,
        seasons: List[int],
        save_csv: bool = False,
        force: bool = False
    ) -> dict:
        """
        Download a specific dataset for multiple seasons.
        
        Args:
            dataset_name: Name of dataset (e.g., 'pbp', 'schedule')
            seasons: List of seasons to download (e.g., [2025, 2026, 2027])
            save_csv: Also save as CSV format
            force: Force download even if file exists
            
        Returns:
            Dictionary with download results for each season
        """
        if dataset_name not in self.DATASETS:
            logger.error(f"Unknown dataset: {dataset_name}")
            logger.info(f"Available datasets: {list(self.DATASETS.keys())}")
            return {}

        release_tag, file_pattern = self.DATASETS[dataset_name]
        results = {}

        for season in seasons:
            filename = file_pattern.format(season=season)
            url = self._build_url(release_tag, filename)
            
            # Create season-specific subdirectory
            season_dir = self.output_dir / dataset_name / str(season)
            season_dir.mkdir(parents=True, exist_ok=True)
            
            parquet_path = season_dir / filename
            
            # Skip if file exists and force=False
            if parquet_path.exists() and not force:
                logger.info(f"✓ {dataset_name} {season} already exists: {parquet_path}")
                results[season] = {'status': 'skipped', 'path': str(parquet_path)}
                continue

            try:
                logger.info(f"Downloading {dataset_name} {season}...")
                df = pd.read_parquet(url)
                
                # Save parquet file
                df.to_parquet(parquet_path, compression='snappy')
                logger.info(f"✓ Saved: {parquet_path} ({len(df):,} rows)")
                
                # Optionally save as CSV
                if save_csv:
                    csv_path = season_dir / filename.replace('.parquet', '.csv')
                    df.to_csv(csv_path, index=False)
                    logger.info(f"✓ CSV saved: {csv_path}")
                
                results[season] = {
                    'status': 'success',
                    'path': str(parquet_path),
                    'rows': len(df),
                    'columns': len(df.columns)
                }
                
            except Exception as e:
                logger.error(f"✗ Failed to download {dataset_name} {season}: {str(e)}")
                results[season] = {'status': 'failed', 'error': str(e)}

        return results

    def download_all(
        self,
        seasons: List[int],
        datasets: Optional[List[str]] = None,
        save_csv: bool = False,
        force: bool = False
    ) -> dict:
        """
        Download all or specified datasets for multiple seasons.
        
        Args:
            seasons: List of seasons to download
            datasets: List of dataset names to download (None = all)
            save_csv: Also save as CSV format
            force: Force download even if file exists
            
        Returns:
            Dictionary with results for all downloads
        """
        if datasets is None:
            datasets = list(self.DATASETS.keys())

        all_results = {}
        
        for dataset_name in datasets:
            logger.info(f"\n{'='*60}")
            logger.info(f"Downloading {dataset_name.upper()}")
            logger.info(f"{'='*60}")
            
            results = self.download_dataset(
                dataset_name,
                seasons,
                save_csv=save_csv,
                force=force
            )
            all_results[dataset_name] = results

        return all_results

    def print_summary(self, results: dict):
        """Print download summary."""
        logger.info(f"\n{'='*60}")
        logger.info("DOWNLOAD SUMMARY")
        logger.info(f"{'='*60}")
        
        for dataset_name, season_results in results.items():
            logger.info(f"\n{dataset_name.upper()}:")
            for season, result in season_results.items():
                status = result['status'].upper()
                if status == 'SUCCESS':
                    logger.info(
                        f"  {season}: ✓ ({result['rows']:,} rows, "
                        f"{result['columns']} columns)"
                    )
                elif status == 'SKIPPED':
                    logger.info(f"  {season}: ⊘ (Already exists)")
                else:
                    logger.info(f"  {season}: ✗ ({result.get('error', 'Unknown error')})")


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Download Men\'s College Basketball datasets from sportsdataverse'
    )
    parser.add_argument(
        '--output-dir',
        default='data',
        help='Output directory for downloaded files (default: data)'
    )
    parser.add_argument(
        '--seasons',
        nargs='+',
        type=int,
        default=[2025, 2026, 2027],
        help='Seasons to download (default: 2025 2026 2027)'
    )
    parser.add_argument(
        '--datasets',
        nargs='+',
        default=None,
        help='Specific datasets to download (default: all). '
             'Options: pbp, schedule, ratings, shots, standings, rosters, officials, game_rosters'
    )
    parser.add_argument(
        '--save-csv',
        action='store_true',
        help='Also save datasets as CSV format'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Force download even if files already exist'
    )
    
    args = parser.parse_args()
    
    # Initialize downloader
    downloader = MBBDataDownloader(output_dir=args.output_dir)
    
    # Download datasets
    results = downloader.download_all(
        seasons=args.seasons,
        datasets=args.datasets,
        save_csv=args.save_csv,
        force=args.force
    )
    
    # Print summary
    downloader.print_summary(results)
    
    logger.info(f"\n✓ All downloads complete! Files saved to: {downloader.output_dir.resolve()}")


if __name__ == '__main__':
    main()
