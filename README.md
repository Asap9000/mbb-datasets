# Men's College Basketball Datasets (2025, 2026, 2027)

Download and process Men's College Basketball (MBB) datasets from sportsdataverse releases.

## Datasets Included

- **PBP** - Play-by-play data
- **Schedule** - Game schedules
- **Ratings** - Team ratings and efficiency metrics
- **Shots** - Shot data with coordinates
- **Standings** - Conference and league standings
- **Rosters** - Team rosters
- **Officials** - Game officials data
- **Game Rosters** - Game-specific roster information

## Installation

```bash
# Clone the repository
git clone https://github.com/Asap9000/mbb-datasets.git
cd mbb-datasets

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Download All Datasets (2025, 2026, 2027)

```bash
python download_mbb_data.py
```

This will download all datasets for 2025, 2026, and 2027 into the `data/` directory.

### Download Specific Datasets

```bash
# Download only PBP and Schedule data
python download_mbb_data.py --datasets pbp schedule

# Download for specific seasons
python download_mbb_data.py --seasons 2025 2026
```

### Advanced Options

```bash
# Save as CSV format as well
python download_mbb_data.py --save-csv

# Force re-download even if files exist
python download_mbb_data.py --force

# Custom output directory
python download_mbb_data.py --output-dir ./datasets
```

## Available Datasets

```
pbp              - Play-by-play data
schedule         - Game schedules
ratings          - Team ratings
shots            - Shot data with coordinates
standings        - Conference/league standings
rosters          - Team rosters
officials        - Game officials
game_rosters     - Game-specific rosters
```

## Example Usage in Python

```python
from download_mbb_data import MBBDataDownloader

# Initialize downloader
downloader = MBBDataDownloader(output_dir='data')

# Download PBP data for 2025
results = downloader.download_dataset('pbp', seasons=[2025])

# Download all data for all seasons
all_results = downloader.download_all(
    seasons=[2025, 2026, 2027],
    save_csv=True
)

# Print summary
downloader.print_summary(all_results)
```

## File Structure

```
data/
├── pbp/
│   ├── 2025/
│   │   └── play_by_play_2025.parquet
│   ├── 2026/
│   │   └── play_by_play_2026.parquet
│   └── 2027/
│       └── play_by_play_2027.parquet
├── schedule/
│   ├── 2025/
│   ├── 2026/
│   └── 2027/
└── [other datasets...]
```

## Reading the Downloaded Data

```python
import pandas as pd

# Load parquet file
df = pd.read_parquet('data/pbp/2025/play_by_play_2025.parquet')

# Display info
print(df.shape)
print(df.columns)
print(df.head())
```

## Notes

- Files are downloaded in Parquet format (efficient columnar storage)
- All downloads are sourced from official sportsdataverse releases
- Files are organized by dataset type and season
- Original filenames are preserved for clarity

## Data Source

Data is downloaded from:
https://github.com/sportsdataverse/sportsdataverse-data/releases

## License

Please refer to the original sportsdataverse project for data licensing information.
