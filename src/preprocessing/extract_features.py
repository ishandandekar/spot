"""Feature extraction: Sample harmonized rasters to create feature table."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import rasterio
import yaml
from rasterio.sample import sample_gen
from tqdm import tqdm


class FeatureExtractor:
    """Extracts features from harmonized rasters into a tabular format."""

    # Parameter name mapping from filenames to column names
    PARAMETER_MAP = {
        "GHI": "GHI",
        "DNI": "DNI",
        "DIF": "DIF",
        "GTI": "GTI",
        "PVOUT": "PVOUT",
        "OPTA": "OPTA",
        "TEMP": "TEMP",
        "ELE": "ELE",
        "wind_speed": "wind_speed_100m",
        "power_density": "power_density_100m",
        "capacity_factor": "capacity_factor_100m",
    }

    def __init__(self, config_path: str | Path = "config.yaml") -> None:
        """Initialize feature extractor with configuration.

        Args:
            config_path: Path to configuration YAML file
        """
        self.config = self._load_config(config_path)
        self.bounds = self.config["region"]["bounds"]
        self.target_res = self.config["resolution"]["target_degree"]
        self.interim_dir = Path(self.config["paths"]["interim"])
        self.processed_dir = Path(self.config["paths"]["processed"])
        self.processed_dir.mkdir(parents=True, exist_ok=True)

    def _load_config(self, config_path: str | Path) -> dict[str, Any]:
        """Load configuration from YAML file."""
        with open(config_path) as f:
            return yaml.safe_load(f)

    def create_grid_points(self) -> list[tuple[float, float]]:
        """Create grid of sampling points for Morocco region.

        Returns:
            List of (lon, lat) coordinate tuples
        """
        min_lon = self.bounds["min_lon"]
        max_lon = self.bounds["max_lon"]
        min_lat = self.bounds["min_lat"]
        max_lat = self.bounds["max_lat"]

        # Create grid at target resolution
        lons = np.arange(min_lon, max_lon, self.target_res)
        lats = np.arange(min_lat, max_lat, self.target_res)

        # Generate all grid points
        points = []
        for lat in lats:
            for lon in lons:
                points.append((lon, lat))

        return points

    def extract_features(
        self,
        raster_paths: list[Path] | None = None,
        output_path: Path | None = None,
    ) -> pd.DataFrame:
        """Extract features from all harmonized rasters.

        Args:
            raster_paths: List of raster files to sample (None = auto-discover)
            output_path: Path for output parquet file (None = auto-generated)

        Returns:
            DataFrame with features for each grid cell
        """
        if raster_paths is None:
            raster_paths = self._discover_rasters()

        if not raster_paths:
            raise ValueError("No harmonized rasters found. Run harmonization first.")

        print(f"\n📊 Extracting features from {len(raster_paths)} rasters...")

        # Create grid points
        grid_points = self.create_grid_points()
        print(f"   Grid size: {len(grid_points)} cells")

        # Initialize dataframe with coordinates
        df = pd.DataFrame(
            {
                "lon": [p[0] for p in grid_points],
                "lat": [p[1] for p in grid_points],
            }
        )

        # Sample each raster
        for raster_path in tqdm(raster_paths, desc="Sampling rasters"):
            try:
                column_name = self._get_column_name(raster_path)
                values = self._sample_raster(raster_path, grid_points)
                df[column_name] = values
            except Exception as e:
                print(f"❌ Failed to sample {raster_path.name}: {e}")

        # Add placeholder columns for features not yet implemented
        df["pop_density"] = np.nan  # TODO: Add population data
        df["dist_to_grid"] = np.nan  # TODO: Add infrastructure data
        df["urban_flag"] = 0  # Default: not urban

        # Save to parquet
        if output_path is None:
            output_path = self.processed_dir / "features.parquet"

        df.to_parquet(output_path, compression="zstd")
        print(f"\n✅ Feature table saved: {output_path}")
        print(f"   Shape: {df.shape}")
        print(f"   Columns: {list(df.columns)}")

        return df

    def _discover_rasters(self) -> list[Path]:
        """Auto-discover harmonized rasters in interim directory."""
        if not self.interim_dir.exists():
            return []

        return sorted(self.interim_dir.glob("*_harmonized.tif"))

    def _get_column_name(self, raster_path: Path) -> str:
        """Map raster filename to column name."""
        stem = raster_path.stem

        # Remove '_harmonized' suffix
        if "_harmonized" in stem:
            stem = stem.replace("_harmonized", "")

        # Try to match known parameters
        for key, value in self.PARAMETER_MAP.items():
            if key.lower() in stem.lower():
                return value

        # Fallback: use filename stem
        return stem.lower()

    def _sample_raster(
        self,
        raster_path: Path,
        coordinates: list[tuple[float, float]],
    ) -> np.ndarray:
        """Sample raster values at given coordinates.

        Args:
            raster_path: Path to GeoTIFF
            coordinates: List of (lon, lat) tuples

        Returns:
            Array of sampled values
        """
        with rasterio.open(raster_path) as src:
            # Sample returns list of arrays (one per band)
            samples = list(sample_gen(src, coordinates))
            # Extract first band values
            values = np.array([s[0] if s else np.nan for s in samples])

            # Replace nodata values with nan
            if src.nodata is not None:
                values = np.where(values == src.nodata, np.nan, values)

            return values


def extract_features(
    raster_paths: list[Path] | None = None,
    output_path: Path | None = None,
    config_path: str = "config.yaml",
) -> pd.DataFrame:
    """Convenience function to extract features.

    Args:
        raster_paths: List of rasters to sample (None = auto-discover)
        output_path: Output parquet path (None = auto-generated)
        config_path: Path to config file

    Returns:
        DataFrame with extracted features
    """
    extractor = FeatureExtractor(config_path)
    return extractor.extract_features(raster_paths, output_path)


def main() -> None:
    """CLI entry point for feature extraction."""
    import argparse

    parser = argparse.ArgumentParser(description="Extract features from rasters")
    parser.add_argument("--rasters", nargs="+", type=Path, help="Raster files to sample")
    parser.add_argument("--output", type=Path, help="Output parquet path")
    parser.add_argument("--config", default="config.yaml", help="Config file path")

    args = parser.parse_args()

    print("📊 SPOT Feature Extraction")
    print("=" * 50)

    df = extract_features(
        raster_paths=args.rasters,
        output_path=args.output,
        config_path=args.config,
    )

    print(f"\n🎉 Feature extraction complete!")
    print(f"   Total features: {len(df.columns)}")
    print(f"   Total grid cells: {len(df)}")


if __name__ == "__main__":
    main()
