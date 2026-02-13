#!/usr/bin/env python
"""
Phase 5: Visualizations

Generate static plots to visualize scoring results.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

sns.set_style("whitegrid")
sns.set_palette("viridis")


def plot_score_distributions(df: pd.DataFrame, output_dir: Path):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    axes[0].hist(df["solar_score"], bins=50, edgecolor="black", alpha=0.7)
    axes[0].set_xlabel("Solar Score")
    axes[0].set_ylabel("Frequency")
    axes[0].set_title("Distribution of Solar Scores")
    axes[0].axvline(
        df["solar_score"].mean(),
        color="red",
        linestyle="--",
        label=f"Mean: {df['solar_score'].mean():.2f}",
    )
    axes[0].legend()

    axes[1].hist(df["wind_score"], bins=50, edgecolor="black", alpha=0.7, color="orange")
    axes[1].set_xlabel("Wind Score")
    axes[1].set_ylabel("Frequency")
    axes[1].set_title("Distribution of Wind Scores")
    axes[1].axvline(
        df["wind_score"].mean(),
        color="red",
        linestyle="--",
        label=f"Mean: {df['wind_score'].mean():.2f}",
    )
    axes[1].legend()

    axes[2].hist(df["final_score"], bins=50, edgecolor="black", alpha=0.7, color="green")
    axes[2].set_xlabel("Final Score")
    axes[2].set_ylabel("Frequency")
    axes[2].set_title("Distribution of Final Scores")
    axes[2].axvline(
        df["final_score"].mean(),
        color="red",
        linestyle="--",
        label=f"Mean: {df['final_score'].mean():.2f}",
    )
    axes[2].legend()

    plt.tight_layout()
    plt.savefig(output_dir / "score_distributions.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: score_distributions.png")


def plot_solar_vs_wind(df: pd.DataFrame, output_dir: Path):
    plt.figure(figsize=(10, 8))

    scatter = plt.scatter(
        df["solar_score"],
        df["wind_score"],
        c=df["final_score"],
        cmap="viridis",
        alpha=0.6,
        s=20,
        edgecolor="none",
    )

    plt.colorbar(scatter, label="Final Score")
    plt.xlabel("Solar Score")
    plt.ylabel("Wind Score")
    plt.title("Solar vs Wind Suitability (colored by Final Score)")

    # Highlight top 10 sites
    top10 = df.head(10)
    plt.scatter(
        top10["solar_score"],
        top10["wind_score"],
        c="red",
        s=100,
        marker="*",
        label="Top 10 Sites",
        zorder=5,
    )
    plt.legend()

    plt.tight_layout()
    plt.savefig(output_dir / "solar_vs_wind.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: solar_vs_wind.png")


def plot_score_by_latitude(df: pd.DataFrame, output_dir: Path):
    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.scatter(df["lat"], df["solar_score"], alpha=0.3, s=10)
    plt.xlabel("Latitude")
    plt.ylabel("Solar Score")
    plt.title("Solar Score by Latitude")

    plt.subplot(1, 2, 2)
    plt.scatter(df["lat"], df["wind_score"], alpha=0.3, s=10, color="orange")
    plt.xlabel("Latitude")
    plt.ylabel("Wind Score")
    plt.title("Wind Score by Latitude")

    plt.tight_layout()
    plt.savefig(output_dir / "score_by_latitude.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: score_by_latitude.png")


def plot_top_sites_map(df: pd.DataFrame, output_dir: Path):
    plt.figure(figsize=(10, 8))

    top100 = df.head(100)

    plt.scatter(df["lon"], df["lat"], c="lightgray", s=5, alpha=0.3, label="All Sites")
    scatter = plt.scatter(
        top100["lon"],
        top100["lat"],
        c=top100["rank"],
        cmap="Reds",
        s=50,
        marker="^",
        edgecolor="black",
        linewidth=0.5,
    )
    plt.colorbar(scatter, label="Rank")

    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("Top 100 Sites in Morocco")

    # Add Morocco bounds for reference
    plt.xlim(-13.5, -0.5)
    plt.ylim(27.5, 36.5)

    plt.tight_layout()
    plt.savefig(output_dir / "top_sites_map.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: top_sites_map.png")


def plot_score_correlations(df: pd.DataFrame, output_dir: Path):
    score_cols = ["solar_score", "wind_score", "final_score", "GHI", "wind_speed_100m"]
    corr = df[score_cols].corr()

    plt.figure(figsize=(8, 6))
    sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, fmt=".2f")
    plt.title("Correlation between Scores and Raw Features")
    plt.tight_layout()
    plt.savefig(output_dir / "score_correlations.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: score_correlations.png")


def main():
    data_path = Path("data/processed/scored_features.parquet")
    output_dir = Path("data/processed/figures")
    output_dir.mkdir(exist_ok=True)

    print(f"Loading data from {data_path}...")
    df = pd.read_parquet(data_path, engine="fastparquet")
    print(f"Loaded {len(df)} scored locations")

    print("\nGenerating visualizations...")
    plot_score_distributions(df, output_dir)
    plot_solar_vs_wind(df, output_dir)
    plot_score_by_latitude(df, output_dir)
    plot_top_sites_map(df, output_dir)
    plot_score_correlations(df, output_dir)

    print(f"\nAll plots saved to {output_dir}/")

    print("\n=== Summary Statistics ===")
    print(f"Total scored sites: {len(df)}")
    print(f"Final score - Mean: {df['final_score'].mean():.3f}, Std: {df['final_score'].std():.3f}")
    print(f"Solar score - Mean: {df['solar_score'].mean():.3f}, Std: {df['solar_score'].std():.3f}")
    print(f"Wind score - Mean: {df['wind_score'].mean():.3f}, Std: {df['wind_score'].std():.3f}")


if __name__ == "__main__":
    main()
