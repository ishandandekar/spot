# SPOT - Solar Place Optimization Thingy

Find the best places for solar and wind energy in Morocco.

## What is SPOT?
SPOT identifies and ranks geographic locations best suited for solar and wind energy installations. It scores each location based on solar irradiance, wind speed, and proximity to infrastructure.

## Who is this for?
- Renewable energy developers
- Energy researchers
- Policy makers planning clean energy transitions

## How does it work?
1. Download solar and wind data for your region
2. Process and harmonize to consistent resolution
3. Score locations based on resources + penalties
4. Get ranked list of best sites

## Quick Start
```bash
pip install -e .
python scripts/setup.py
python scripts/01_download_data.py
python scripts/02_preprocess_data.py
python scripts/03_calculate_scores.py
```

## Output
- `data/processed/scored_features.parquet` - Full scored dataset
- `data/processed/figures/` - Visualization plots

## Extending to other regions
Edit `config.yaml` with your target coordinates and bounds.
