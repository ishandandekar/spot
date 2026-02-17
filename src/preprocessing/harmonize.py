"""Raster preprocessing: reproject, clip, and align to common grid."""

from __future__ import annotations

import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
import yaml
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.mask import mask
from shapely.geometry import box


class RasterHarmonizer:
    """Harmonizes multiple rasters to common CRS, extent, and resolution."""

    def __init__(self, config_path: str | Path = "config.yaml") -> None:
        """Initialize harmonizer with configuration.

        Args:
            config_path: Path to configuration YAML file
        """
        self.config = self._load_config(config_path)
        self.bounds = self.config["region"]["bounds"]
        self.target_crs = self.config["region"]["target_crs"]
        self.target_res = self.config["resolution"]["target_degree"]
        self.interim_dir = Path(self.config["paths"]["interim"])
        self.interim_dir.mkdir(parents=True, exist_ok=True)

    def _load_config(self, config_path: str | Path) -> dict[str, Any]:
        """Load configuration from YAML file."""
        with open(config_path) as f:
            return yaml.safe_load(f)

    def harmonize_raster(
        self,
        input_path: Path,
        output_path: Path | None = None,
        resampling_method: Resampling = Resampling.bilinear,
        force: bool = False,
    ) -> Path:
        """Harmonize a single raster to target specifications.

        Args:
            input_path: Path to input GeoTIFF
            output_path: Path for output GeoTIFF (default: auto-generated in interim_dir)
            resampling_method: Rasterio resampling method
            force: If True, re-process even if harmonized file exists

        Returns:
            Path to harmonized raster
        """
        if output_path is None:
            output_path = self.interim_dir / f"{input_path.stem}_harmonized.tif"

        # Check if already harmonized
        if output_path.exists() and not force:
            print(f"⏭️  Skipping {input_path.name} - harmonized file already exists")
            return output_path

        print(f"🔄 Harmonizing {input_path.name}...")

        with rasterio.open(input_path) as src:
            # Calculate transform for target CRS and resolution
            dst_transform, dst_width, dst_height = calculate_default_transform(
                src.crs,
                self.target_crs,
                src.width,
                src.height,
                *src.bounds,
                resolution=(self.target_res, self.target_res),
            )

            # Update metadata
            dst_kwargs = src.meta.copy()
            dst_kwargs.update(
                {
                    "crs": self.target_crs,
                    "transform": dst_transform,
                    "width": dst_width,
                    "height": dst_height,
                    "driver": "GTiff",
                    "compress": "lzw",
                }
            )

            # Create destination array
            dst_data = np.zeros((dst_height, dst_width), dtype=src.dtypes[0])

            # Reproject
            reproject(
                source=rasterio.band(src, 1),
                destination=dst_data,
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=dst_transform,
                dst_crs=self.target_crs,
                resampling=resampling_method,
            )

            # Clip to Morocco bounds
            geometry = [
                box(
                    self.bounds["min_lon"],
                    self.bounds["min_lat"],
                    self.bounds["max_lon"],
                    self.bounds["max_lat"],
                )
            ]

            # Write temporary full reprojected file
            temp_path = output_path.parent / f"temp_{output_path.name}"
            with rasterio.open(temp_path, "w", **dst_kwargs) as dst:
                dst.write(dst_data, 1)

        # Now clip the temporary file to Morocco bounds
        with rasterio.open(temp_path) as src:
            out_image, out_transform = mask(src, geometry, crop=True)
            out_meta = src.meta.copy()
            out_meta.update(
                {
                    "driver": "GTiff",
                    "height": out_image.shape[1],
                    "width": out_image.shape[2],
                    "transform": out_transform,
                    "compress": "lzw",
                }
            )

            with rasterio.open(output_path, "w", **out_meta) as dst:
                dst.write(out_image)

        # Clean up temp file
        temp_path.unlink()

        print(f"✅ Harmonized: {output_path.name}")
        print(f"   Resolution: {self.target_res}°")
        print(f"   Size: {out_meta['width']} x {out_meta['height']} pixels")

        return output_path

    @staticmethod
    def _harmonize_single_raster(
        input_path: Path,
        output_path: Path,
        bounds: dict,
        target_res: float,
        target_crs: str,
        resampling_method: str = "bilinear",
    ) -> tuple[str, Path | None, str | None]:
        """Process a single raster file (for parallel execution).

        Args:
            input_path: Path to input GeoTIFF
            output_path: Path for output GeoTIFF
            bounds: Target bounds dict
            target_res: Target resolution in degrees
            target_crs: Target CRS
            resampling_method: Resampling method name

        Returns:
            Tuple of (filename, output_path or None, error_message or None)
        """
        try:
            resampling_map = {
                "bilinear": Resampling.bilinear,
                "cubic": Resampling.cubic,
                "nearest": Resampling.nearest,
            }
            resampling = resampling_map.get(resampling_method, Resampling.bilinear)

            with rasterio.open(input_path) as src:
                dst_transform, dst_width, dst_height = calculate_default_transform(
                    src.crs,
                    target_crs,
                    src.width,
                    src.height,
                    *src.bounds,
                    resolution=(target_res, target_res),
                )

                dst_kwargs = src.meta.copy()
                dst_kwargs.update(
                    {
                        "crs": target_crs,
                        "transform": dst_transform,
                        "width": dst_width,
                        "height": dst_height,
                        "driver": "GTiff",
                        "compress": "lzw",
                    }
                )

                dst_data = np.zeros((dst_height, dst_width), dtype=src.dtypes[0])

                reproject(
                    source=rasterio.band(src, 1),
                    destination=dst_data,
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=dst_transform,
                    dst_crs=target_crs,
                    resampling=resampling,
                )

                geometry = [
                    box(
                        bounds["min_lon"],
                        bounds["min_lat"],
                        bounds["max_lon"],
                        bounds["max_lat"],
                    )
                ]

                temp_path = output_path.parent / f"temp_{output_path.name}"
                with rasterio.open(temp_path, "w", **dst_kwargs) as dst:
                    dst.write(dst_data, 1)

            with rasterio.open(temp_path) as src:
                out_image, out_transform = mask(src, geometry, crop=True)
                out_meta = src.meta.copy()
                out_meta.update(
                    {
                        "driver": "GTiff",
                        "height": out_image.shape[1],
                        "width": out_image.shape[2],
                        "transform": out_transform,
                        "compress": "lzw",
                    }
                )

                with rasterio.open(output_path, "w", **out_meta) as dst:
                    dst.write(out_image)

            temp_path.unlink()
            return (input_path.name, output_path, None)

        except Exception as e:
            return (input_path.name, None, str(e))

    def harmonize_solar_directory(
        self, solar_raw_dir: Path | None = None, max_workers: int = -1
    ) -> list[Path]:
        """Harmonize all solar raster files in a directory (parallel).

        Args:
            solar_raw_dir: Directory containing raw solar rasters (default: from config)
            max_workers: Number of parallel workers (-1 = all CPUs)

        Returns:
            List of paths to harmonized rasters
        """
        if solar_raw_dir is None:
            solar_raw_dir = Path(self.config["paths"]["solar_raw"])

        tif_files = list(solar_raw_dir.rglob("*.tif"))

        if not tif_files:
            print(f"⚠️  No GeoTIFF files found in {solar_raw_dir}")
            return []

        print(f"\n🌞 Found {len(tif_files)} solar raster files to harmonize")

        args_list = [
            (
                tif_file,
                self.interim_dir / f"{tif_file.stem}_harmonized.tif",
                self.bounds,
                self.target_res,
                self.target_crs,
                "bilinear",
            )
            for tif_file in tif_files
        ]

        harmonized_files = []
        num_workers = multiprocessing.cpu_count() if max_workers == -1 else max_workers
        print(f"🔄 Processing with {num_workers} workers...")

        with ProcessPoolExecutor(max_workers=num_workers) as executor:
            futures = {
                executor.submit(
                    self._harmonize_single_raster,
                    args[0],
                    args[1],
                    args[2],
                    args[3],
                    args[4],
                    args[5],
                ): args[0]
                for args in args_list
            }

            for future in as_completed(futures):
                filename, output_path, error = future.result()
                if error:
                    print(f"❌ Failed to harmonize {filename}: {error}")
                else:
                    print(f"✅ Harmonized: {output_path.name}")
                    harmonized_files.append(output_path)

        return harmonized_files

    def harmonize_wind_directory(
        self, wind_raw_dir: Path | None = None, max_workers: int = -1
    ) -> list[Path]:
        """Harmonize all wind raster files in a directory (parallel).

        Args:
            wind_raw_dir: Directory containing raw wind rasters (default: from config)
            max_workers: Number of parallel workers (-1 = all CPUs)

        Returns:
            List of paths to harmonized rasters
        """
        if wind_raw_dir is None:
            wind_raw_dir = Path(self.config["paths"]["wind_raw"])

        if not wind_raw_dir.exists():
            print(f"⚠️  Wind directory not found: {wind_raw_dir}")
            print("   Please follow the manual download guide: data/raw/wind/README.md")
            return []

        tif_files = list(wind_raw_dir.glob("*.tif"))

        if not tif_files:
            print(f"⚠️  No wind GeoTIFF files found in {wind_raw_dir}")
            print("   Please download wind data manually: data/raw/wind/README.md")
            return []

        print(f"\n🌬️  Found {len(tif_files)} wind raster files to harmonize")

        args_list = [
            (
                tif_file,
                self.interim_dir / f"{tif_file.stem}_harmonized.tif",
                self.bounds,
                self.target_res,
                self.target_crs,
                "bilinear",
            )
            for tif_file in tif_files
        ]

        harmonized_files = []
        num_workers = multiprocessing.cpu_count() if max_workers == -1 else max_workers
        print(f"🔄 Processing with {num_workers} workers...")

        with ProcessPoolExecutor(max_workers=num_workers) as executor:
            futures = {
                executor.submit(
                    self._harmonize_single_raster,
                    args[0],
                    args[1],
                    args[2],
                    args[3],
                    args[4],
                    args[5],
                ): args[0]
                for args in args_list
            }

            for future in as_completed(futures):
                filename, output_path, error = future.result()
                if error:
                    print(f"❌ Failed to harmonize {filename}: {error}")
                else:
                    print(f"✅ Harmonized: {output_path.name}")
                    harmonized_files.append(output_path)

        return harmonized_files


def harmonize_rasters(
    solar_dir: Path | None = None,
    wind_dir: Path | None = None,
    config_path: str = "config.yaml",
) -> list[Path]:
    """Convenience function to harmonize all rasters.

    Args:
        solar_dir: Directory with solar rasters (None = use config)
        wind_dir: Directory with wind rasters (None = use config)
        config_path: Path to config file

    Returns:
        List of all harmonized raster paths
    """
    harmonizer = RasterHarmonizer(config_path)

    all_harmonized = []

    # Harmonize solar
    solar_files = harmonizer.harmonize_solar_directory(solar_dir)
    all_harmonized.extend(solar_files)

    # Harmonize wind
    wind_files = harmonizer.harmonize_wind_directory(wind_dir)
    all_harmonized.extend(wind_files)

    return all_harmonized


def main() -> None:
    """CLI entry point for harmonization."""
    import argparse

    parser = argparse.ArgumentParser(description="Harmonize rasters to common grid")
    parser.add_argument("--solar-dir", type=Path, help="Solar rasters directory")
    parser.add_argument("--wind-dir", type=Path, help="Wind rasters directory")
    parser.add_argument("--config", default="config.yaml", help="Config file path")

    args = parser.parse_args()

    print("🔄 SPOT Raster Harmonization")
    print("=" * 50)

    harmonized = harmonize_rasters(
        solar_dir=args.solar_dir,
        wind_dir=args.wind_dir,
        config_path=args.config,
    )

    print(f"\n✅ Harmonization complete!")
    print(f"   Total files processed: {len(harmonized)}")
    print(f"   Output directory: {Path('data/interim')}")


if __name__ == "__main__":
    main()
