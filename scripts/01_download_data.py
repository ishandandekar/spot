#!/usr/bin/env python3
"""Phase 1: Download all required datasets."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import click

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.download_solar import SolarDownloader
from utils.paths import ensure_directories


@click.command()
@click.option(
    "--solar/--no-solar",
    default=True,
    help="Download solar data from Global Solar Atlas",
)
@click.option(
    "--wind/--no-wind",
    default=False,
    help="Skip wind data (manual download required)",
)
@click.option(
    "--extract/--no-extract",
    default=True,
    help="Extract downloaded zip files",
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
    extract: bool,
    config: str,
) -> None:
    """SPOT Phase 1: Download renewable energy datasets.

    Downloads solar data from Global Solar Atlas. Wind data requires
    manual download - see data/raw/wind/README.md for instructions.
    """
    print("🚀 SPOT Phase 1: Data Ingestion")
    print("=" * 60)

    # Ensure directory structure exists
    print("\n📁 Setting up directories...")
    ensure_directories(config)

    success = True

    # Download solar data
    if solar:
        print("\n" + "=" * 60)
        print("🌞 Downloading Solar Data")
        print("=" * 60)
        try:
            downloader = SolarDownloader(config)
            downloaded = asyncio.run(downloader.download_all())
            print(f"\n✅ Downloaded {len(downloaded)} solar archives")

            if extract:
                print("\n📦 Extracting archives...")
                extracted = downloader.extract_all()
                print(f"✅ Extracted {len(extracted)} GeoTIFF files")

        except Exception as e:
            print(f"\n❌ Solar download failed: {e}")
            success = False

    # Wind data notice
    if wind:
        print("\n" + "=" * 60)
        print("🌬️  Wind Data")
        print("=" * 60)
        print("⚠️  Wind data requires manual download.")
        print("   Please follow the instructions at:")
        print("   data/raw/wind/README.md")
        print("\n   Steps:")
        print("   1. Visit: https://globalwindatlas.info/en/download/gis-files")
        print("   2. Select 'Morocco'")
        print("   3. Download wind speed, power density, and capacity factor at 100m")
        print("   4. Place files in: data/raw/wind/")

    print("\n" + "=" * 60)
    if success:
        print("🎉 Phase 1 Complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("   1. Download wind data manually (see data/raw/wind/README.md)")
        print("   2. Verify downloads: python scripts/verify_data.py --wind")
        print("   3. Run Phase 2: python scripts/02_preprocess_data.py")
    else:
        print("⚠️  Phase 1 completed with errors")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
