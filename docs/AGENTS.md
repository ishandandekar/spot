# SPOT - Agent Knowledge Base

## Project Overview
- **Name**: SPOT (Solar Place Optimization Thingy)
- **Purpose**: Geospatial renewable energy site selection for Morocco
- **Python**: >=3.12
- **Package manager**: uv

## Project Structure
```
spot/
├── scripts/           # Entry point scripts
│   ├── 01_download_data.py
│   ├── 02_preprocess_data.py
│   ├── 03_calculate_scores.py
│   ├── 04_generate_figures.py
│   └── setup.py
├── src/
│   ├── preprocessing/ # Harmonization & feature extraction
│   ├── scoring/       # Scoring logic
│   └── utils/         # Utilities
├── data/
│   ├── raw/           # Downloaded data (solar, wind)
│   ├── interim/       # Harmonized rasters
│   └── processed/     # Parquet files & figures
├── config.yaml        # All configuration
└── pyproject.toml    # Dependencies
```

## Pipeline Phases
| Phase | Script | Description |
|-------|--------|-------------|
| 1 | `01_download_data.py` | Download solar data from Global Solar Atlas |
| 2 | `02_preprocess_data.py` | Harmonize rasters + extract features (parallel) |
| 3 | `03_calculate_scores.py` | Score and rank sites |
| 4 | `04_generate_figures.py` | Generate visualizations |

## Code Standards
- **Formatting**: black (line-length 100)
- **Linting**: ruff
- **Testing**: pytest
- **Type checking**: mypy
- **Python version**: 3.12+

## Dependencies
- Managed in `pyproject.toml`
- **Install**: `uv pip install -e .`
- **Add package**: `uv pip install <package>`
- **Parquet**: pyarrow (not fastparquet)

## Configuration
All settings in `config.yaml`:
- Region bounds (Morocco: -13° to -1°W, 28° to 36°N)
- Resolution (0.05° ≈ 5km)
- Scoring weights (solar: 65%, wind: 35%)
- File paths

## Key Commands
```bash
# Install
uv pip install -e .

# Full pipeline (phases 1-4)
python scripts/01_download_data.py
python scripts/02_preprocess_data.py
python scripts/03_calculate_scores.py
python scripts/04_generate_figures.py

# Format & lint
black src/ scripts/
ruff check src/ scripts/

# Test
pytest tests/
```

## Output Files
| File | Description |
|------|-------------|
| `data/processed/features.parquet` | Feature table (38,400 rows) |
| `data/processed/scored_features.parquet` | Scored & ranked sites (15,629 rows) |
| `data/processed/figures/*.png` | 5 visualization plots |

## Important Notes
- **Wind data**: Requires manual download (see `data/raw/wind/README.md`)
- **Phase 2**: Uses parallel processing (ProcessPoolExecutor with all CPUs)
- **Urban exclusion**: Sites with pop density >1000/km² are excluded
- **Grid penalty**: Distance to grid reduces score by up to 50%

## Performance
- Phase 2 (preprocessing): ~1m 35s (parallelized, 12 workers)
- Phase 3 (scoring): ~0.7s
- Phase 4 (figures): ~2.5s
- **Total**: ~1m 40s

## Data Sources
- **Solar**: Global Solar Atlas (World Bank) - auto-downloaded
- **Wind**: Global Wind Atlas - manual download required
- **Resolution**: Harmonized to 0.05° (~5km grid)
