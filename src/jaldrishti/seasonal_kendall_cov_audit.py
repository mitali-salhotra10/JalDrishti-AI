"""Experimental Hirsch & Slack (1984) covariance-adjusted Seasonal Kendall validation.

Standalone verification module for Stage 2 audit. Does NOT modify or replace
``jaldrishti.gw_validation_v3.compute_seasonal_kendall()`` or any existing
Stage 2 outputs (``jaldrishti_gw_agency_stratified_v3.csv`` and
``gw_station_exclusion_ledger_v3.csv``).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.stats import norm

from jaldrishti.gw_validation_v3 import (
    CGWB_INVALID_QC_FLAGS,
    TARGET_METRIC_CRS,
    _mann_kendall_season_stats,
    _season_label_cgwb,
    _season_label_gsda,
    get_project_root,
)


def _two_sided_z_p_value(s_total: float, var_val: float) -> float:
    """Compute continuity-corrected normal two-sided p-value from Kendall S and variance."""
    if not np.isfinite(var_val) or var_val <= 0.0:
        return np.nan
    if s_total > 0.0:
        z_stat = (s_total - 1.0) / np.sqrt(var_val)
    elif s_total < 0.0:
        z_stat = (s_total + 1.0) / np.sqrt(var_val)
    else:
        z_stat = 0.0
    return float(2.0 * (1.0 - norm.cdf(abs(z_stat))))


def compute_seasonal_kendall_hirsch_slack_1984(
    years: np.ndarray,
    seasons: np.ndarray,
    levels: np.ndarray,
    min_total_obs: int = 8,
    min_years_per_season: int = 3,
) -> dict[str, float | int]:
    """Compute both unadjusted (1982) and covariance-adjusted (1984) Seasonal Kendall stats.

    Implements Hirsch & Slack (1984, *Water Resources Research*, 20(6), 727-732)
    inter-season covariance estimator with Dietz-Killeen mid-rank assignment for
    missing year-season cells:
        Cov(S_g, S_h) = [K_gh + 4 * sum_i R_{ig} * R_{ih} - N * (n_g + 1) * (n_h + 1)] / 3
    """
    df_tmp = pd.DataFrame(
        {"year": years, "season": seasons, "level": levels}
    ).dropna(subset=["year", "season", "level"])
    nan_out: dict[str, float | int] = {
        "tau": np.nan,
        "s_total": np.nan,
        "p_unadjusted": np.nan,
        "p_cov_adjusted": np.nan,
        "var_unadjusted": np.nan,
        "var_cov_adjusted": np.nan,
        "two_cov_sum": np.nan,
        "variance_inflation_factor": np.nan,
        "n_seasons": 0,
        "n_obs": int(len(df_tmp)),
    }
    if len(df_tmp) < min_total_obs:
        return nan_out

    df_agg = df_tmp.groupby(["season", "year"], as_index=False)["level"].mean()
    piv = df_agg.pivot(index="year", columns="season", values="level").sort_index()
    valid_cols = sorted(
        [c for c in piv.columns if piv[c].notna().sum() >= min_years_per_season]
    )
    if not valid_cols:
        return nan_out

    piv = piv[valid_cols]
    x_mat = piv.values.astype(float)
    n_years_span, n_seasons = x_mat.shape

    total_s = 0.0
    var_unadj = 0.0
    total_pairs = 0
    rank_mat = np.zeros((n_years_span, n_seasons), dtype=float)
    n_per_season = np.zeros(n_seasons, dtype=int)

    for g in range(n_seasons):
        col = x_mat[:, g]
        mask = ~np.isnan(col)
        obs = col[mask]
        ng = len(obs)
        n_per_season[g] = ng

        s_g, v_g, pairs_g = _mann_kendall_season_stats(obs)
        total_s += s_g
        var_unadj += v_g
        total_pairs += pairs_g

        obs_ranks = pd.Series(obs).rank(method="average").values.astype(float)
        r_col = np.full(n_years_span, (ng + 1.0) / 2.0, dtype=float)
        r_col[mask] = obs_ranks
        rank_mat[:, g] = r_col

    if total_pairs == 0 or var_unadj <= 0.0:
        return nan_out

    cov_sum = 0.0
    for g in range(n_seasons):
        xg = x_mat[:, g]
        for h in range(g + 1, n_seasons):
            xh = x_mat[:, h]
            k_gh = 0.0
            for i in range(n_years_span - 1):
                if np.isnan(xg[i]) or np.isnan(xh[i]):
                    continue
                for j in range(i + 1, n_years_span):
                    if np.isnan(xg[j]) or np.isnan(xh[j]):
                        continue
                    k_gh += float(np.sign(xg[j] - xg[i]) * np.sign(xh[j] - xh[i]))
            cov_gh = (
                k_gh
                + 4.0 * float(np.sum(rank_mat[:, g] * rank_mat[:, h]))
                - n_years_span * (n_per_season[g] + 1.0) * (n_per_season[h] + 1.0)
            ) / 3.0
            cov_sum += cov_gh

    var_adj = var_unadj + 2.0 * cov_sum
    tau = float(total_s / total_pairs)
    p_unadj = _two_sided_z_p_value(total_s, var_unadj)
    p_adj = _two_sided_z_p_value(total_s, var_adj)

    return {
        "tau": tau,
        "s_total": float(total_s),
        "p_unadjusted": p_unadj,
        "p_cov_adjusted": p_adj,
        "var_unadjusted": float(var_unadj),
        "var_cov_adjusted": float(var_adj),
        "two_cov_sum": float(2.0 * cov_sum),
        "variance_inflation_factor": float(var_adj / var_unadj) if var_unadj > 0 else np.nan,
        "n_seasons": int(n_seasons),
        "n_obs": int(df_agg[df_agg["season"].isin(valid_cols)].shape[0]),
    }


def run_synthetic_sk_validation(
    seed: int = 42,
    n_mc: int = 400,
) -> list[dict[str, Any]]:
    """Validate unadjusted (1982) vs Hirsch-Slack (1984) on synthetic benchmarks."""
    rng = np.random.default_rng(seed)
    years = np.repeat(np.arange(2015, 2025), 4)
    seasons = np.tile(["Winter", "Summer", "PreMonsoon", "PostMonsoon"], 10)
    scenarios = [
        ("Independent Null (AR1 rho=0.0, slope=0.0)", 0.0, 0.0),
        ("Strongly Dependent Null (AR1 rho=0.75, slope=0.0)", 0.75, 0.0),
        ("Dependent Positive Trend (AR1 rho=0.70, slope=+0.4/yr)", 0.70, 0.40),
    ]

    summary: list[dict[str, Any]] = []
    for label, rho, annual_slope in scenarios:
        rej_unadj = 0
        rej_adj = 0
        vifs: list[float] = []
        taus: list[float] = []
        for _ in range(n_mc):
            eps = rng.normal(size=len(years))
            series = np.zeros(len(years), dtype=float)
            scale = np.sqrt(max(1.0 - rho * rho, 1e-9))
            series[0] = eps[0]
            for idx in range(1, len(years)):
                series[idx] = rho * series[idx - 1] + scale * eps[idx]
            series = series + annual_slope * (years - 2015.0)
            res = compute_seasonal_kendall_hirsch_slack_1984(years, seasons, series)
            if np.isfinite(res["p_unadjusted"]) and res["p_unadjusted"] < 0.05:
                rej_unadj += 1
            if np.isfinite(res["p_cov_adjusted"]) and res["p_cov_adjusted"] < 0.05:
                rej_adj += 1
            if np.isfinite(res["variance_inflation_factor"]):
                vifs.append(float(res["variance_inflation_factor"]))
            if np.isfinite(res["tau"]):
                taus.append(float(res["tau"]))

        summary.append(
            {
                "scenario": label,
                "n_simulations": n_mc,
                "unadjusted_rejection_rate": rej_unadj / n_mc,
                "cov_adjusted_rejection_rate": rej_adj / n_mc,
                "median_vif": float(np.median(vifs)),
                "median_tau": float(np.median(taus)),
            }
        )
    return summary


def run_experimental_sk_covariance_sensitivity(
    project_root: Path | None = None,
    write_csv: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run read-only sensitivity audit across CGWB (355) and GSDA (449) catchments."""
    if project_root is None:
        project_root = get_project_root()

    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
    v3_dir = processed_dir / "v3"

    basins = gpd.read_file(processed_dir / "jaldrishti_scored_watersheds.shp").to_crs(
        TARGET_METRIC_CRS
    )
    stage2_df = pd.read_csv(v3_dir / "jaldrishti_gw_agency_stratified_v3.csv")

    # Load CGWB cleaned deduplicated observations
    cgwb_raw = pd.read_csv(raw_dir / "cgwb_maharashtra_observation_wells.csv")
    cgwb_raw["dt"] = pd.to_datetime(cgwb_raw["observation_date"], errors="coerce")
    cgwb_raw["wl"] = pd.to_numeric(cgwb_raw["water_level_mbgl"], errors="coerce")
    cgwb_raw["station_id"] = cgwb_raw["station_id"].astype(str).str.strip()
    st_c = cgwb_raw.groupby("station_id", as_index=False)[["latitude", "longitude"]].first()
    c_map = (
        gpd.sjoin(
            gpd.GeoDataFrame(
                st_c,
                geometry=gpd.points_from_xy(st_c["longitude"], st_c["latitude"]),
                crs="EPSG:4326",
            ).to_crs(TARGET_METRIC_CRS),
            basins[["HYBAS_ID", "geometry"]],
            how="inner",
            predicate="within",
        )
        .set_index("station_id")["HYBAS_ID"]
        .to_dict()
    )
    c_clean = cgwb_raw[
        ~cgwb_raw["measurement_qc_flag"].astype(str).str.strip().isin(CGWB_INVALID_QC_FLAGS)
        & cgwb_raw["dt"].notna()
        & cgwb_raw["wl"].notna()
    ]
    c_dedup = c_clean.groupby(["station_id", "dt"], as_index=False)["wl"].mean()
    c_dedup["year"] = c_dedup["dt"].dt.year
    c_dedup["season"] = c_dedup["dt"].dt.month.map(_season_label_cgwb)
    c_dedup["HYBAS_ID"] = c_dedup["station_id"].map(c_map)

    # Load GSDA valid deduplicated observations
    gsda_raw = pd.read_csv(
        raw_dir / "ground_water_level_manual_quarterly_maharashtra_1970_2025.csv",
        encoding="latin-1",
        low_memory=False,
    )
    gsda_raw.columns = gsda_raw.columns.str.strip()
    gsda_raw["dt"] = pd.to_datetime(
        gsda_raw["Date of Monitoring"], format="%d-%m-%Y", errors="coerce"
    )
    gsda_raw["wl"] = pd.to_numeric(gsda_raw["Water Level, m bgl"], errors="coerce")
    gsda_raw["Well ID"] = gsda_raw["Well ID"].astype(str).str.strip()
    g_valid = gsda_raw[
        (gsda_raw["dt"] >= "2015-01-01")
        & (gsda_raw["dt"] <= "2024-12-31")
        & gsda_raw["wl"].notna()
        & (gsda_raw["wl"] >= 0)
    ]
    st_g = g_valid.groupby("Well ID", as_index=False)[["Latitude", "Longitude"]].first()
    g_map = (
        gpd.sjoin(
            gpd.GeoDataFrame(
                st_g,
                geometry=gpd.points_from_xy(st_g["Longitude"], st_g["Latitude"]),
                crs="EPSG:4326",
            ).to_crs(TARGET_METRIC_CRS),
            basins[["HYBAS_ID", "geometry"]],
            how="inner",
            predicate="within",
        )
        .set_index("Well ID")["HYBAS_ID"]
        .to_dict()
    )
    g_dedup = g_valid.groupby(["Well ID", "dt"], as_index=False)["wl"].mean()
    g_dedup["year"] = g_dedup["dt"].dt.year
    g_dedup["season"] = g_dedup["dt"].dt.month.map(_season_label_gsda)
    g_dedup["HYBAS_ID"] = g_dedup["Well ID"].map(g_map)

    stage2_idx = stage2_df.set_index("HYBAS_ID")
    rows: list[dict[str, Any]] = []

    for agency, prefix, obs_df, ymax in (
        ("CGWB", "cgwb", c_dedup, 2023),
        ("GSDA", "gsda", g_dedup, 2024),
    ):
        valid_hids = set(stage2_df[stage2_df[f"{prefix}_trend_well_count"] > 0]["HYBAS_ID"])
        sub = obs_df[
            obs_df["HYBAS_ID"].isin(valid_hids)
            & (obs_df["year"] >= 2015)
            & (obs_df["year"] <= ymax)
            & obs_df["season"].notna()
        ]
        basin_series = sub.groupby(["HYBAS_ID", "season", "year"], as_index=False)["wl"].median()

        for hid, grp in basin_series.groupby("HYBAS_ID"):
            hid_int = int(hid)
            stats = compute_seasonal_kendall_hirsch_slack_1984(
                grp["year"].values, grp["season"].values, grp["wl"].values
            )
            p_stage2 = float(stage2_idx.loc[hid_int, f"{prefix}_seasonal_kendall_p"])
            tau_stage2 = float(stage2_idx.loc[hid_int, f"{prefix}_seasonal_kendall_tau"])

            p0 = float(stats["p_unadjusted"])
            p1 = float(stats["p_cov_adjusted"])
            sig0 = bool(np.isfinite(p0) and p0 < 0.05)
            sig1 = bool(np.isfinite(p1) and p1 < 0.05)
            if sig0 and not sig1:
                shift = "LOST_SIGNIFICANCE"
            elif not sig0 and sig1:
                shift = "GAINED_SIGNIFICANCE"
            elif sig0 and sig1:
                shift = "RETAINED_SIGNIFICANT"
            else:
                shift = "RETAINED_NON_SIGNIFICANT"

            rows.append(
                {
                    "HYBAS_ID": hid_int,
                    "agency": agency,
                    "provisional_action_category_MAR": str(
                        stage2_idx.loc[hid_int, "provisional_action_category_MAR"]
                    ),
                    "conflict_class": str(stage2_idx.loc[hid_int, "conflict_class"]),
                    "stage2_tau": tau_stage2,
                    "stage2_p_unadjusted": p_stage2,
                    "recomputed_tau": float(stats["tau"]),
                    "recomputed_p_unadjusted": p0,
                    "p_cov_adjusted_hs1984": p1,
                    "s_total": float(stats["s_total"]),
                    "var_unadjusted_1982": float(stats["var_unadjusted"]),
                    "var_cov_adjusted_hs1984": float(stats["var_cov_adjusted"]),
                    "two_cov_sum": float(stats["two_cov_sum"]),
                    "variance_inflation_factor": float(stats["variance_inflation_factor"]),
                    "sig_unadjusted_005": sig0,
                    "sig_cov_adjusted_005": sig1,
                    "sig_status_change": shift,
                }
            )

    out_df = pd.DataFrame(rows).sort_values(["agency", "HYBAS_ID"]).reset_index(drop=True)
    summary: dict[str, Any] = {}
    for agency in ("CGWB", "GSDA"):
        sub_a = out_df[out_df["agency"] == agency]
        summary[agency] = {
            "n_valid": int(len(sub_a)),
            "max_p_unadj_diff_vs_stage2": float(
                np.abs(sub_a["recomputed_p_unadjusted"] - sub_a["stage2_p_unadjusted"]).max()
            ),
            "median_vif": float(sub_a["variance_inflation_factor"].median()),
            "iqr_vif": float(
                np.percentile(sub_a["variance_inflation_factor"], 75)
                - np.percentile(sub_a["variance_inflation_factor"], 25)
            ),
            "sig_unadjusted": int(sub_a["sig_unadjusted_005"].sum()),
            "sig_cov_adjusted": int(sub_a["sig_cov_adjusted_005"].sum()),
            "lost_significance": int((sub_a["sig_status_change"] == "LOST_SIGNIFICANCE").sum()),
            "gained_significance": int((sub_a["sig_status_change"] == "GAINED_SIGNIFICANCE").sum()),
            "non_positive_adj_var_count": int((sub_a["var_cov_adjusted_hs1984"] <= 0).sum()),
        }

    if write_csv:
        v3_dir.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(v3_dir / "experimental_sk_covariance_sensitivity_v3.csv", index=False)

    return out_df, summary


if __name__ == "__main__":
    syn = run_synthetic_sk_validation(seed=42, n_mc=400)
    print("Synthetic benchmarks:", syn)
    df_sens, summ = run_experimental_sk_covariance_sensitivity(write_csv=True)
    print("Sensitivity summary:", summ)
    print("Saved experimental_sk_covariance_sensitivity_v3.csv:", df_sens.shape)
