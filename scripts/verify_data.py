#!/usr/bin/env python3
"""Data verification script for SPOT project."""

from __future__ import annotations

import sys
from pathlib import Path

import rasterio
import click

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from utils.paths import get_project_paths


@click.command()
@click.option(
    "--solar",
    is_flag=True,
    help="Verify solar data downloads",
)
@click.option(
    "--wind",
    is_flag=True,
    help="Verify wind data downloads",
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
    config: str,
) -> None:
    """Verify SPOT data downloads and file integrity.

    Checks for file existence, expected naming patterns, and basic GeoTIFF properties.
    """
    print("🔍 SPOT Data Verification")
    print("=" * 50)

    if not solar and not wind:
        print("Please specify --solar or --wind (or both)")
        return

    success = True

    if solar:
        success &= verify_solar_data(config)

    if wind:
        success &= verify_wind_data(config)

    print("\n" + "=" * 50)
    if success:
        print("✅ All verifications passed!")
        print("   Ready for preprocessing: python scripts/02_preprocess_data.py")
    else:
        print("❌ Some verifications failed")
        print("   Please address issues before proceeding to preprocessing")
        sys.exit(1)


def verify_solar_data(config_path: str) -> bool:
    """Verify solar data downloads."""
    print("\n🌞 Verifying Solar Data")
    print("-" * 30)

    paths = get_project_paths(config_path)
    solar_dir = paths["solar_raw"]

    if not solar_dir.exists():
        print("❌ Solar directory not found")
        return False

    # Expected parameters from config
    with open(config_path) as f:
        config = __import__("yaml").safe_load(f)

    expected_params = [p["name"] for p in config["solar_data"]["parameters"]]
    print(f"Looking for {len(expected_params)} solar parameters...")

    success = True
    found_params = set()

    # Search for extracted GeoTIFFs
    for tif_file in solar_dir.rglob("*.tif"):
        for param in expected_params:
            if param.lower() in tif_file.name.lower():
                found_params.add(param)
                print(f"  ✅ {param}: {tif_file.name}")

                # Verify basic GeoTIFF properties
                try:
                    with rasterio.open(tif_file) as src:
                        print(f"     📊 {src.width}x{src.height} pixels, CRS: {src.crs}")
                except Exception as e:
                    print(f"     ⚠️  Error reading: {e}")
                break

    missing_params = set(expected_params) - found_params
    for param in missing_params:
        print(f"  ❌ {param}: Not found")
        success = False

    print(f"\n📈 Solar Data Status: {len(found_params)}/{len(expected_params)} parameters found")
    return success


def verify_wind_data(config_path: str) -> bool:
    """Verify wind data downloads."""
    print("\n🌬️ Verifying Wind Data")
    print("-" * 30)

    paths = get_project_paths(config_path)
    wind_dir = paths["wind_raw"]

    if not wind_dir.exists():
        print("❌ Wind directory not found")
        print("   Please see: data/raw/wind/README.md")
        return False

    # Expected files
    expected_files = ["wind_speed_100m", "power_density_100m", "capacity_factor_iec3_100m"]

    print(f"Looking for {len(expected_files)} wind parameters...")

    tif_files = list(wind_dir.glob("*.tif"))
    if not tif_files:
        print("❌ No .tif files found in wind directory")
        print("   Please download wind data manually")
        return False

    found_files = set()
    success = True

    for tif_file in tif_files:
        filename = tif_file.name.lower()

        for expected in expected_files:
            if expected.replace("_100m", "").replace("_iec3", "") in filename:
                found_files.add(expected)
                print(f"  ✅ Found: {tif_file.name}")

                # Verify basic GeoTIFF properties
                try:
                    with rasterio.open(tif_file) as src:
                        print(f"     📊 {src.width}x{src.height} pixels, CRS: {src.crs}")
                        print(f"     🌍 Bounds: {src.bounds}")
                except Exception as e:
                    print(f"     ⚠️  Error reading: {e}")
                break

    missing_files = set(expected_files) - found_files
    for missing in missing_files:
        print(f"  ❌ Missing: {missing}")
        success = False

    print(f"\n📈 Wind Data Status: {len(found_files)}/{len(expected_files)} parameters found")

    if len(found_files) == len(expected_files):
        print("   ✅ All wind parameters ready for preprocessing!")

    return success


if __name__ == "__main__":
    main()
