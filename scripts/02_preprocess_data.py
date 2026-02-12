#!/usr/bin/env python3
"""Phase 2: Preprocess and harmonize all data."""

from __future__ import annotations

import sys
from pathlib import Path

import click

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from preprocessing.harmonize import harmonize_rasters
from preprocessing.extract_features import extract_features
from utils.paths import ensure_directories


@click.command()
@click.option(
    "--solar/--no-solar",
    default=True,
    help="Process solar rasters",
)
@click.option(
    "--wind/--no-wind",
    default=True,
    help="Process wind rasters (if available)",
)
@click.option(
    "--features/--no-features",
    default=True,
    help="Extract feature table from harmonized rasters",
)
@click.option(
    "--config",
    default="config.yaml",
    type=click.Path(exists=True),
    help="Path to configuration file",
)
def main(
    solar: bool,
    wind: bool,
    features: bool,
    config: str,
) -> None:
    """SPOT Phase 2: Preprocessing and harmonization.

    Reprojects, clips, and aligns all rasters to a common grid (0.05°).
    Then extracts features into a tabular format for analysis.
    """
    print("🔄 SPOT Phase 2: Preprocessing & Harmonization")
    print("=" * 60)

    # Ensure directory structure exists
    print("\n📁 Setting up directories...")
    ensure_directories(config)

    success = True

    # Harmonize rasters
    print("\n" + "=" * 60)
    print("🔄 Harmonizing Rasters")
    print("=" * 60)

    solar_dir = Path("data/raw/solar") if solar else None
    wind_dir = Path("data/raw/wind") if wind else None

    try:
        harmonized = harmonize_rasters(
            solar_dir=solar_dir,
            wind_dir=wind_dir,
            config_path=config,
        )
        print(f"\n✅ Harmonized {len(harmonized)} raster files")

        if not harmonized:
            print("⚠️  No rasters were harmonized. Check that data exists in data/raw/")
            success = False

    except Exception as e:
        print(f"\n❌ Harmonization failed: {e}")
        success = False

    # Extract features
    if features and success:
        print("\n" + "=" * 60)
        print("📊 Extracting Features")
        print("=" * 60)

        try:
            df = extract_features(config_path=config)
            print(f"\n✅ Feature extraction complete!")
            print(f"   Grid cells: {len(df):,}")
            print(f"   Features: {len(df.columns)}")
            print(f"   Output: data/processed/features.parquet")

        except Exception as e:
            print(f"\n❌ Feature extraction failed: {e}")
            success = False

    print("\n" + "=" * 60)
    if success:
        print("🎉 Phase 2 Complete!")
        print("=" * 60)
        print("\nOutputs:")
        print("   📁 Harmonized rasters: data/interim/")
        print("   📊 Feature table: data/processed/features.parquet")
        print("\nNext steps:")
        print("   - Analyze features for renewable energy suitability")
        print("   - Visualize results (Phase 3+)")
    else:
        print("⚠️  Phase 2 completed with errors")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
