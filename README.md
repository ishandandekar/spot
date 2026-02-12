# SPOT - Solar & Power Optimization Thingy

Geospatial renewable energy site selection for Morocco.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -e .
```

### 2. Setup Directories

```bash
python scripts/setup.py
```

### 3. Download Data (Phase 1)

```bash
python scripts/01_download_data.py
```

This downloads all solar data from Global Solar Atlas (~2GB).

### 4. Download Wind Data (Manual)

Follow instructions in `data/raw/wind/README.md`

### 5. Preprocess Data (Phase 2)

```bash
python scripts/02_preprocess_data.py
```

This harmonizes all rasters to 0.05° resolution and creates a feature table.

## 📁 Project Structure

```
spot/
├── src/
│   ├── data/              # Download scripts
│   ├── preprocessing/     # Harmonization and feature extraction
│   └── utils/            # Utilities
├── scripts/
│   ├── 01_download_data.py      # Phase 1 entry point
│   ├── 02_preprocess_data.py    # Phase 2 entry point
│   └── setup.py                 # Directory setup
├── data/
│   ├── raw/              # Downloaded data
│   ├── interim/          # Harmonized rasters
│   └── processed/        # Feature tables
├── config.yaml           # Configuration
└── pyproject.toml       # Dependencies

```

## 🌍 Target Region

**Morocco**: -13° to -1°W, 28° to 36°N

## 📊 Data Sources

- **Solar**: Global Solar Atlas (World Bank)
- **Wind**: Global Wind Atlas (Manual download)
- **Resolution**: Harmonized to 0.05° (~5km)

## 🛠️ Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/ scripts/
ruff check src/ scripts/
```

## 📝 License

MIT License - See LICENSE file

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Contact

For questions or issues, please open a GitHub issue.
