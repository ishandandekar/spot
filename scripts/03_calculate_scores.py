#!/usr/bin/env python
"""
Phase 4: Scoring & Ranking

Calculate suitability scores for each grid cell based on solar and wind resources,
then rank locations by final score.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml
import pandas as pd

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from scoring import calculate_scores


def main():
    config_path = Path("config.yaml")
    features_path = Path("data/processed/features.parquet")
    output_path = Path("data/processed/scored_features.parquet")

    print("Loading config...")
    with open(config_path) as f:
        config = yaml.safe_load(f)

    print(f"Loading features from {features_path}...")
    df = pd.read_parquet(features_path, engine="fastparquet")
    print(f"Loaded {len(df)} locations")

    print("Calculating scores...")
    scored_df = calculate_scores(df, config)

    print(f"Saving scored features to {output_path}...")
    scored_df.to_parquet(output_path, engine="fastparquet", compression="zstd")

    print("\n=== Top 10 Sites ===")
    print(
        scored_df[["rank", "lat", "lon", "solar_score", "wind_score", "final_score"]]
        .head(10)
        .to_string()
    )

    print(f"\nDone! Scored data saved to {output_path}")


if __name__ == "__main__":
    main()
