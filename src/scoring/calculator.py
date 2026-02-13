import numpy as np
import pandas as pd


def min_max_normalize(series: pd.Series) -> pd.Series:
    min_val = series.min()
    max_val = series.max()
    if max_val - min_val == 0:
        return pd.Series(0.5, index=series.index)
    return (series - min_val) / (max_val - min_val)


def calculate_scores(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    scoring = config["scoring"]

    solar_weight = scoring["solar_weight"]
    wind_weight = scoring["wind_weight"]
    weight_ghi = scoring["weight_ghi"]
    weight_dni = scoring["weight_dni"]
    weight_pvout = scoring["weight_pvout"]
    weight_ws = scoring["weight_wind_speed"]
    weight_pd = scoring["weight_power_density"]
    weight_cf = scoring["weight_capacity_factor"]
    max_penalty = scoring["grid_distance_max_penalty"]

    df = df.copy()

    df["dist_to_grid"] = df["dist_to_grid"].fillna(0)

    scoring_cols = [
        "GHI",
        "DNI",
        "PVOUT",
        "wind_speed_100m",
        "power_density_100m",
        "capacity_factor_100m",
    ]
    valid_mask = (df["urban_flag"] == 0) & df[scoring_cols].notna().all(axis=1)
    excluded_count = (~valid_mask).sum()
    df = df[valid_mask].copy()

    if len(df) == 0:
        raise ValueError("No valid locations after urban exclusion!")

    ghi_norm = min_max_normalize(df["GHI"])
    dni_norm = min_max_normalize(df["DNI"])
    pvout_norm = min_max_normalize(df["PVOUT"])

    df["solar_score"] = weight_ghi * ghi_norm + weight_dni * dni_norm + weight_pvout * pvout_norm

    ws_norm = min_max_normalize(df["wind_speed_100m"])
    pd_norm = min_max_normalize(df["power_density_100m"])
    cf_norm = min_max_normalize(df["capacity_factor_100m"])

    df["wind_score"] = weight_ws * ws_norm + weight_pd * pd_norm + weight_cf * cf_norm

    dist_norm = min_max_normalize(df["dist_to_grid"])
    df["grid_penalty_factor"] = 1.0 - (max_penalty * dist_norm)

    df["final_score"] = (solar_weight * df["solar_score"] + wind_weight * df["wind_score"]) * df[
        "grid_penalty_factor"
    ]

    df = df.sort_values("final_score", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1

    print(f"Excluded {excluded_count} locations (urban or missing data)")
    print(f"Scored {len(df)} locations")
    print(f"Final score range: {df['final_score'].min():.4f} - {df['final_score'].max():.4f}")

    return df
