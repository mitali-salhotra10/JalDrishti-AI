"""Agency-stratified groundwater trend recovery and conflict ledger (v3 track).

Recovers all 3,761 eligible GSDA trend wells (2015-2024 May/June, >= 5 years)
while preserving all 4,090 valid GSDA stations and 1,936 CGWB stations in
basin monitoring coverage. Keeps CGWB (Observation_Well, 2015-2023) and GSDA
(Dug Well, Unconfined, 2015-2024) evidence strictly separate—never averaging
conflicting agencies—and assigns explicit four-class conflict labels without
downgrading baseline Phase 7 MAR/SWH screening categories.
"""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr, theilslopes

TARGET_METRIC_CRS = "EPSG:32643"
CGWB_INVALID_QC_FLAGS = frozenset(
    {"Dry_Well", "Destroyed", "Pumping_Affected", "Invalid", "Missing"}
)
CONFLICT_CLASSES = (
    "CONCORDANT_DEPLETING",
    "CONCORDANT_NON_DEPLETING",
    "AGENCY_DEPTH_CONFLICT",
    "SINGLE_WELL_OR_SPARSE",
    "UNMONITORED_OR_NO_TREND",
)


def get_project_root() -> Path:
    """Resolve repository root dynamically from this module path."""
    return Path(__file__).resolve().parent.parent.parent


def compute_theil_sen_with_ci(
    years: np.ndarray,
    levels: np.ndarray,
    min_years: int = 5,
    alpha: float = 0.95,
) -> tuple[float, float, float]:
    """Compute Theil-Sen median slope and 95% confidence interval (m/year).

    Positive slope indicates deepening depth to water level (depletion in m bgl);
    negative slope indicates rising water table (recovery in m bgl).
    """
    x_arr = np.asarray(years, dtype=float)
    y_arr = np.asarray(levels, dtype=float)
    valid = ~(np.isnan(x_arr) | np.isnan(y_arr))
    x_arr = x_arr[valid]
    y_arr = y_arr[valid]

    if len(np.unique(x_arr)) < max(2, min_years):
        return (np.nan, np.nan, np.nan)

    order = np.argsort(x_arr)
    x_arr = x_arr[order]
    y_arr = y_arr[order]

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = theilslopes(y_arr, x_arr, alpha=alpha)

    slope = float(res.slope)
    ci_low = float(res.low_slope)
    ci_high = float(res.high_slope)
    if np.isnan(ci_low) or np.isnan(ci_high):
        ci_low, ci_high = slope, slope
    return (slope, min(ci_low, slope), max(ci_high, slope))


def _mann_kendall_season_stats(y_sorted: np.ndarray) -> tuple[float, float, int]:
    """Compute Mann-Kendall S statistic, tie-adjusted variance, and pair count for one season."""
    n = len(y_sorted)
    if n < 2:
        return (0.0, 0.0, 0)

    s_stat = 0.0
    for i in range(n - 1):
        diffs = y_sorted[i + 1 :] - y_sorted[i]
        s_stat += float(np.sum(np.sign(diffs)))

    _, counts = np.unique(y_sorted, return_counts=True)
    tie_term = float(np.sum(counts * (counts - 1) * (2 * counts + 5)))
    var_s = (n * (n - 1) * (2 * n + 5) - tie_term) / 18.0
    pairs = n * (n - 1) // 2
    return (s_stat, max(var_s, 0.0), pairs)


def compute_seasonal_kendall(
    years: np.ndarray,
    seasons: np.ndarray,
    levels: np.ndarray,
    min_total_obs: int = 8,
    min_years_per_season: int = 3,
) -> tuple[float, float]:
    """Compute Hirsch-Slack (1982) Seasonal Kendall tau and two-sided p-value."""
    df_tmp = pd.DataFrame(
        {"year": years, "season": seasons, "level": levels}
    ).dropna(subset=["year", "season", "level"])
    if len(df_tmp) < min_total_obs:
        return (np.nan, np.nan)

    df_agg = (
        df_tmp.groupby(["season", "year"], as_index=False)["level"]
        .mean()
        .sort_values(["season", "year"])
    )

    total_s = 0.0
    total_var = 0.0
    total_pairs = 0

    for _, grp in df_agg.groupby("season"):
        if len(grp) < min_years_per_season:
            continue
        s_m, var_m, pairs_m = _mann_kendall_season_stats(grp["level"].values.astype(float))
        total_s += s_m
        total_var += var_m
        total_pairs += pairs_m

    if total_pairs == 0 or total_var <= 0.0:
        return (np.nan, np.nan)

    tau = float(total_s / total_pairs)
    if total_s > 0:
        z_stat = (total_s - 1.0) / np.sqrt(total_var)
    elif total_s < 0:
        z_stat = (total_s + 1.0) / np.sqrt(total_var)
    else:
        z_stat = 0.0
    p_val = float(2.0 * (1.0 - norm.cdf(abs(z_stat))))
    return (tau, p_val)


def _season_label_cgwb(month: int) -> str | None:
    if month in (1, 2):
        return "Winter"
    if month in (5, 6):
        return "PreMonsoon"
    if month == 8:
        return "Monsoon"
    if month in (10, 11):
        return "PostMonsoon"
    return None


def _season_label_gsda(month: int) -> str | None:
    if month in (1, 2):
        return "Winter"
    if month in (3, 4):
        return "Summer"
    if month in (5, 6):
        return "PreMonsoon"
    if month in (9, 10):
        return "PostMonsoon"
    return None


def _station_pre_monsoon_series(
    obs_df: pd.DataFrame,
    id_col: str,
    months: tuple[int, ...],
    year_min: int,
    year_max: int,
) -> pd.DataFrame:
    sub = obs_df[
        (obs_df["year"] >= year_min)
        & (obs_df["year"] <= year_max)
        & obs_df["month"].isin(months)
    ]
    return sub.groupby([id_col, "year"], as_index=False)["wl"].mean()


def _station_seasonal_recharge(
    obs_df: pd.DataFrame,
    id_col: str,
    pre_months: tuple[int, ...],
    post_months: tuple[int, ...],
    year_min: int,
    year_max: int,
) -> dict[Any, tuple[float, float, float]]:
    """Return {station_id: (med_recharge_m, mean_pre_mbgl, mean_post_mbgl)}."""
    win = obs_df[(obs_df["year"] >= year_min) & (obs_df["year"] <= year_max)]
    pre = (
        win[win["month"].isin(pre_months)]
        .groupby([id_col, "year"], as_index=False)["wl"]
        .mean()
        .rename(columns={"wl": "pre_wl"})
    )
    post = (
        win[win["month"].isin(post_months)]
        .groupby([id_col, "year"], as_index=False)["wl"]
        .mean()
        .rename(columns={"wl": "post_wl"})
    )
    pre_mean_by_st = pre.groupby(id_col)["pre_wl"].mean().to_dict()
    post_mean_by_st = post.groupby(id_col)["post_wl"].mean().to_dict()
    paired = pre.merge(post, on=[id_col, "year"], how="inner")
    paired["delta_h"] = paired["pre_wl"] - paired["post_wl"]
    rech_by_st = paired.groupby(id_col)["delta_h"].median().to_dict()

    all_ids = set(pre_mean_by_st) | set(post_mean_by_st)
    return {
        sid: (
            float(rech_by_st[sid]) if sid in rech_by_st else np.nan,
            float(pre_mean_by_st[sid]) if sid in pre_mean_by_st else np.nan,
            float(post_mean_by_st[sid]) if sid in post_mean_by_st else np.nan,
        )
        for sid in all_ids
    }


def _build_cgwb_station_ledger(
    cgwb_csv: Path, basins_utm: gpd.GeoDataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Process all 1,936 CGWB stations (2015-2023) without pooling with GSDA."""
    raw = pd.read_csv(cgwb_csv)
    raw["dt"] = pd.to_datetime(raw["observation_date"], errors="coerce")
    raw["wl"] = pd.to_numeric(raw["water_level_mbgl"], errors="coerce")
    raw["station_id"] = raw["station_id"].astype(str).str.strip()

    stations_meta = (
        raw.groupby("station_id", as_index=False)[
            ["latitude", "longitude", "well_type", "aquifer_type"]
        ]
        .first()
    )
    gdf_st = gpd.GeoDataFrame(
        stations_meta,
        geometry=gpd.points_from_xy(stations_meta["longitude"], stations_meta["latitude"]),
        crs="EPSG:4326",
    ).to_crs(TARGET_METRIC_CRS)
    joined = gpd.sjoin(
        gdf_st, basins_utm[["HYBAS_ID", "geometry"]], how="inner", predicate="within"
    )
    hybas_map = joined.set_index("station_id")["HYBAS_ID"].to_dict()

    qc_clean = raw[
        ~raw["measurement_qc_flag"].astype(str).str.strip().isin(CGWB_INVALID_QC_FLAGS)
        & raw["dt"].notna()
        & raw["wl"].notna()
    ].copy()
    dedup = (
        qc_clean.groupby(["station_id", "dt"], as_index=False)["wl"]
        .mean()
    )
    dedup["year"] = dedup["dt"].dt.year
    dedup["month"] = dedup["dt"].dt.month
    dedup["season"] = dedup["month"].map(_season_label_cgwb)
    dedup["HYBAS_ID"] = dedup["station_id"].map(hybas_map)

    pre_mj = _station_pre_monsoon_series(dedup, "station_id", (5, 6), 2015, 2023)
    pre_may = _station_pre_monsoon_series(dedup, "station_id", (5,), 2015, 2023)
    rech_map = _station_seasonal_recharge(dedup, "station_id", (5, 6), (10, 11), 2015, 2023)

    pre_mj_grp = {k: g for k, g in pre_mj.groupby("station_id")}
    pre_may_grp = {k: g for k, g in pre_may.groupby("station_id")}
    sk_grp = {k: g for k, g in dedup[dedup["season"].notna()].groupby("station_id")}

    ledger_rows: list[dict[str, Any]] = []
    for st in stations_meta.itertuples(index=False):
        sid = st.station_id
        hid = hybas_map.get(sid, np.nan)
        in_basin = pd.notna(hid)

        mj_df = pre_mj_grp.get(sid)
        n_mj = int(mj_df["year"].nunique()) if mj_df is not None else 0
        may_df = pre_may_grp.get(sid)
        n_may = int(may_df["year"].nunique()) if may_df is not None else 0

        if in_basin and n_mj >= 5:
            slope, ci_lo, ci_hi = compute_theil_sen_with_ci(
                mj_df["year"].values, mj_df["wl"].values, min_years=5
            )
            eligible = True
            stage = "TREND_ELIGIBLE"
            reason = "Eligible CGWB station (>=5 May/Jun years in 2015-2023)"
        else:
            slope, ci_lo, ci_hi = (np.nan, np.nan, np.nan)
            eligible = False
            if not in_basin:
                stage = "EXCLUDED_OUTSIDE_BASINS"
                reason = "Station outside 518 Maharashtra Level 8 catchments"
            elif n_mj == 0:
                stage = "EXCLUDED_SHORT_RECORD"
                reason = "0 May/Jun observation years in 2015-2023"
            else:
                stage = "EXCLUDED_SHORT_RECORD"
                reason = f"Only {n_mj} May/Jun year(s) in 2015-2023 (<5 required)"

        slope_may = (
            compute_theil_sen_with_ci(may_df["year"].values, may_df["wl"].values, min_years=5)[0]
            if (in_basin and n_may >= 5)
            else np.nan
        )

        sk_df = sk_grp.get(sid)
        if in_basin and sk_df is not None:
            sk_tau, sk_p = compute_seasonal_kendall(
                sk_df["year"].values, sk_df["season"].values, sk_df["wl"].values
            )
        else:
            sk_tau, sk_p = (np.nan, np.nan)

        rech, pre_m, post_m = rech_map.get(sid, (np.nan, np.nan, np.nan))
        ledger_rows.append(
            {
                "agency": "CGWB",
                "station_id": sid,
                "HYBAS_ID": int(hid) if in_basin else np.nan,
                "latitude": float(st.latitude),
                "longitude": float(st.longitude),
                "well_type": str(st.well_type),
                "aquifer_tapped": str(st.aquifer_type),
                "well_depth_m": np.nan,
                "in_basin_coverage": bool(in_basin),
                "trend_eligible": bool(eligible),
                "filter_stage": stage,
                "exclusion_reason": reason,
                "n_pre_years_may_jun": n_mj,
                "n_pre_years_may_only": n_may,
                "theil_sen_slope_m_yr": slope,
                "sen_ci_low_m_yr": ci_lo,
                "sen_ci_high_m_yr": ci_hi,
                "slope_2015_2023_may_jun_m_yr": slope,
                "slope_may_only_m_yr": slope_may,
                "slope_2015_2023_may_only_m_yr": slope_may,
                "seasonal_kendall_tau": sk_tau,
                "seasonal_kendall_p": sk_p,
                "mean_pre_wl_mbgl": pre_m,
                "mean_post_wl_mbgl": post_m,
                "seasonal_recharge_m": rech,
            }
        )

    return pd.DataFrame(ledger_rows), dedup[dedup["HYBAS_ID"].notna()].copy()


def _build_gsda_station_ledger(
    gsda_csv: Path, basins_utm: gpd.GeoDataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Process all 4,571 GSDA wells with exact 4,571->4,158->4,090->3,761 waterfall."""
    raw = pd.read_csv(gsda_csv, encoding="latin-1", low_memory=False)
    raw.columns = raw.columns.str.strip()
    raw["dt"] = pd.to_datetime(raw["Date of Monitoring"], format="%d-%m-%Y", errors="coerce")
    raw["wl"] = pd.to_numeric(raw["Water Level, m bgl"], errors="coerce")
    raw["depth_m"] = pd.to_numeric(raw["Well Depth, m"], errors="coerce")
    raw["Well ID"] = raw["Well ID"].astype(str).str.strip()

    meta = (
        raw.groupby("Well ID", as_index=False)[
            [
                "Latitude",
                "Longitude",
                "Well Type (Dug Well, Piezometer)",
                "Aquifer Tapped (Unconfined, Semi-Confined, Confined)",
                "depth_m",
            ]
        ]
        .first()
    )

    in_win = raw[(raw["dt"] >= "2015-01-01") & (raw["dt"] <= "2024-12-31")].copy()
    ids_win = set(in_win["Well ID"].unique())

    valid_obs = in_win[in_win["wl"].notna() & (in_win["wl"] >= 0)].copy()
    ids_valid_wl = set(valid_obs["Well ID"].unique())

    # Spatial join strictly matching Phase 7 in-basin well cohort (4,090 stations)
    st_valid = (
        valid_obs.groupby("Well ID", as_index=False)[["Latitude", "Longitude"]].first()
    )
    gdf_st = gpd.GeoDataFrame(
        st_valid,
        geometry=gpd.points_from_xy(st_valid["Longitude"], st_valid["Latitude"]),
        crs="EPSG:4326",
    ).to_crs(TARGET_METRIC_CRS)
    joined = gpd.sjoin(
        gdf_st, basins_utm[["HYBAS_ID", "geometry"]], how="inner", predicate="within"
    )
    hybas_map = joined.set_index("Well ID")["HYBAS_ID"].to_dict()

    # Deduplicate (Well ID, dt) by averaging duplicate readings on the same monitoring date
    dedup = valid_obs.groupby(["Well ID", "dt"], as_index=False)["wl"].mean()
    dedup["year"] = dedup["dt"].dt.year
    dedup["month"] = dedup["dt"].dt.month
    dedup["season"] = dedup["month"].map(_season_label_gsda)
    dedup["HYBAS_ID"] = dedup["Well ID"].map(hybas_map)

    pre_24_mj = _station_pre_monsoon_series(dedup, "Well ID", (5, 6), 2015, 2024)
    pre_23_mj = _station_pre_monsoon_series(dedup, "Well ID", (5, 6), 2015, 2023)
    pre_24_may = _station_pre_monsoon_series(dedup, "Well ID", (5,), 2015, 2024)
    pre_23_may = _station_pre_monsoon_series(dedup, "Well ID", (5,), 2015, 2023)
    rech_map = _station_seasonal_recharge(dedup, "Well ID", (5, 6), (9, 10), 2015, 2024)

    g_24_mj = {k: g for k, g in pre_24_mj.groupby("Well ID")}
    g_23_mj = {k: g for k, g in pre_23_mj.groupby("Well ID")}
    g_24_may = {k: g for k, g in pre_24_may.groupby("Well ID")}
    g_23_may = {k: g for k, g in pre_23_may.groupby("Well ID")}
    sk_grp = {k: g for k, g in dedup[dedup["season"].notna()].groupby("Well ID")}

    ledger_rows: list[dict[str, Any]] = []
    for row in meta.itertuples(index=False):
        wid = row[0]
        lat, lon = float(row.Latitude), float(row.Longitude)
        wtype = str(row[3])
        aquifer = str(row[4])
        depth_m = float(row.depth_m) if pd.notna(row.depth_m) else np.nan
        hid = hybas_map.get(wid, np.nan)
        in_basin = pd.notna(hid)

        mj24_df = g_24_mj.get(wid)
        n_mj24 = int(mj24_df["year"].nunique()) if mj24_df is not None else 0
        may24_df = g_24_may.get(wid)
        n_may24 = int(may24_df["year"].nunique()) if may24_df is not None else 0

        if wid not in ids_win:
            stage = "EXCLUDED_TEMPORAL_WINDOW"
            reason = "No observations inside 2015-2024 window"
            eligible = False
        elif wid not in ids_valid_wl:
            stage = "EXCLUDED_INVALID_WATER_LEVEL"
            reason = "All 2015-2024 observations NaN or negative (<0 m bgl)"
            eligible = False
        elif not in_basin:
            stage = "EXCLUDED_OUTSIDE_BASINS"
            reason = "Station outside 518 Maharashtra Level 8 catchments"
            eligible = False
        elif n_mj24 == 0:
            stage = "EXCLUDED_SHORT_RECORD_0YR"
            reason = "0 May/Jun observation years in 2015-2024 (kept in coverage)"
            eligible = False
        elif n_mj24 < 5:
            stage = f"EXCLUDED_SHORT_RECORD_{n_mj24}YR"
            reason = f"Only {n_mj24} May/Jun year(s) in 2015-2024 (<5 required; kept in coverage)"
            eligible = False
        else:
            stage = "TREND_ELIGIBLE"
            reason = "Eligible GSDA station (>=5 May/Jun years in 2015-2024)"
            eligible = True

        if eligible and mj24_df is not None:
            slope, ci_lo, ci_hi = compute_theil_sen_with_ci(
                mj24_df["year"].values, mj24_df["wl"].values, min_years=5
            )
        else:
            slope, ci_lo, ci_hi = (np.nan, np.nan, np.nan)

        mj23_df = g_23_mj.get(wid)
        slope_23_mj = (
            compute_theil_sen_with_ci(mj23_df["year"].values, mj23_df["wl"].values, min_years=5)[0]
            if (in_basin and mj23_df is not None and mj23_df["year"].nunique() >= 5)
            else np.nan
        )
        slope_24_may = (
            compute_theil_sen_with_ci(may24_df["year"].values, may24_df["wl"].values, min_years=5)[0]
            if (in_basin and may24_df is not None and n_may24 >= 5)
            else np.nan
        )
        may23_df = g_23_may.get(wid)
        slope_23_may = (
            compute_theil_sen_with_ci(may23_df["year"].values, may23_df["wl"].values, min_years=5)[0]
            if (in_basin and may23_df is not None and may23_df["year"].nunique() >= 5)
            else np.nan
        )

        sk_df = sk_grp.get(wid)
        if in_basin and sk_df is not None:
            sk_tau, sk_p = compute_seasonal_kendall(
                sk_df["year"].values, sk_df["season"].values, sk_df["wl"].values
            )
        else:
            sk_tau, sk_p = (np.nan, np.nan)

        rech, pre_m, post_m = rech_map.get(wid, (np.nan, np.nan, np.nan))
        ledger_rows.append(
            {
                "agency": "GSDA",
                "station_id": wid,
                "HYBAS_ID": int(hid) if in_basin else np.nan,
                "latitude": lat,
                "longitude": lon,
                "well_type": wtype,
                "aquifer_tapped": aquifer,
                "well_depth_m": depth_m,
                "in_basin_coverage": bool(in_basin),
                "trend_eligible": bool(eligible),
                "filter_stage": stage,
                "exclusion_reason": reason,
                "n_pre_years_may_jun": n_mj24,
                "n_pre_years_may_only": n_may24,
                "theil_sen_slope_m_yr": slope,
                "sen_ci_low_m_yr": ci_lo,
                "sen_ci_high_m_yr": ci_hi,
                "slope_2015_2023_may_jun_m_yr": slope_23_mj,
                "slope_may_only_m_yr": slope_24_may,
                "slope_2015_2023_may_only_m_yr": slope_23_may,
                "seasonal_kendall_tau": sk_tau,
                "seasonal_kendall_p": sk_p,
                "mean_pre_wl_mbgl": pre_m,
                "mean_post_wl_mbgl": post_m,
                "seasonal_recharge_m": rech,
            }
        )

    return pd.DataFrame(ledger_rows), dedup[dedup["HYBAS_ID"].notna()].copy()


def _aggregate_agency_basin_stats(
    station_df: pd.DataFrame,
    obs_df: pd.DataFrame,
    prefix: str,
    pre_months: tuple[int, ...],
    year_min: int,
    year_max: int,
) -> dict[int, dict[str, Any]]:
    """Aggregate one agency's stations and catchment annual series without cross-agency pooling."""
    in_basin = station_df[station_df["in_basin_coverage"]].copy()
    by_hid_st = {int(h): grp for h, grp in in_basin.groupby("HYBAS_ID")}

    pre_obs = obs_df[
        (obs_df["year"] >= year_min)
        & (obs_df["year"] <= year_max)
        & obs_df["month"].isin(pre_months)
    ]
    basin_pre_series = (
        pre_obs.groupby(["HYBAS_ID", "year"], as_index=False)["wl"].median()
    )
    by_hid_pre = {int(h): grp for h, grp in basin_pre_series.groupby("HYBAS_ID")}

    sk_obs = obs_df[
        (obs_df["year"] >= year_min)
        & (obs_df["year"] <= year_max)
        & obs_df["season"].notna()
    ]
    basin_sk_series = (
        sk_obs.groupby(["HYBAS_ID", "season", "year"], as_index=False)["wl"].median()
    )
    by_hid_sk = {int(h): grp for h, grp in basin_sk_series.groupby("HYBAS_ID")}

    out: dict[int, dict[str, Any]] = {}
    for hid, st_grp in by_hid_st.items():
        elig = st_grp[st_grp["trend_eligible"]]
        slopes = elig["theil_sen_slope_m_yr"].dropna()
        n_cov = len(st_grp)
        n_trend = len(slopes)
        n_short = n_cov - n_trend

        if n_trend > 0:
            q75, q25 = np.percentile(slopes, [75, 25])
            med_slope = float(slopes.median())
            std_slope = float(slopes.std(ddof=1)) if n_trend >= 2 else np.nan
            iqr_slope = float(q75 - q25)
            well_ci_lo = float(elig["sen_ci_low_m_yr"].median())
            well_ci_hi = float(elig["sen_ci_high_m_yr"].median())
        else:
            med_slope = std_slope = iqr_slope = well_ci_lo = well_ci_hi = np.nan

        b_pre = by_hid_pre.get(hid)
        if b_pre is not None and b_pre["year"].nunique() >= 5 and n_trend > 0:
            b_slope, b_ci_lo, b_ci_hi = compute_theil_sen_with_ci(
                b_pre["year"].values, b_pre["wl"].values, min_years=5
            )
        else:
            b_slope, b_ci_lo, b_ci_hi = (np.nan, np.nan, np.nan)

        b_sk = by_hid_sk.get(hid)
        if b_sk is not None and n_trend > 0:
            sk_tau, sk_p = compute_seasonal_kendall(
                b_sk["year"].values, b_sk["season"].values, b_sk["wl"].values
            )
        else:
            sk_tau, sk_p = (np.nan, np.nan)

        rech_vals = st_grp["seasonal_recharge_m"].dropna()
        pre_vals = st_grp["mean_pre_wl_mbgl"].dropna()
        post_vals = st_grp["mean_post_wl_mbgl"].dropna()
        depth_vals = st_grp["well_depth_m"].dropna()
        s23_mj = elig["slope_2015_2023_may_jun_m_yr"].dropna()
        s_may = elig["slope_may_only_m_yr"].dropna()
        s23_may = elig["slope_2015_2023_may_only_m_yr"].dropna()

        out[hid] = {
            f"{prefix}_monitoring_well_count": int(n_cov),
            f"{prefix}_trend_well_count": int(n_trend),
            f"{prefix}_short_record_well_count": int(n_short),
            f"{prefix}_trend_median_m_yr": med_slope,
            f"{prefix}_trend_std_m_yr": std_slope,
            f"{prefix}_trend_iqr_m_yr": iqr_slope,
            f"{prefix}_well_ci_low_median_m_yr": well_ci_lo,
            f"{prefix}_well_ci_high_median_m_yr": well_ci_hi,
            f"{prefix}_basin_series_slope_m_yr": b_slope,
            f"{prefix}_sen_ci_low_m_yr": b_ci_lo,
            f"{prefix}_sen_ci_high_m_yr": b_ci_hi,
            f"{prefix}_seasonal_kendall_tau": sk_tau,
            f"{prefix}_seasonal_kendall_p": sk_p,
            f"{prefix}_trend_2015_2023_mayjun_m_yr": float(s23_mj.median()) if len(s23_mj) else np.nan,
            f"{prefix}_trend_may_only_m_yr": float(s_may.median()) if len(s_may) else np.nan,
            f"{prefix}_trend_2015_2023_mayonly_m_yr": float(s23_may.median()) if len(s23_may) else np.nan,
            f"{prefix}_well_depth_median_m": float(depth_vals.median()) if len(depth_vals) else np.nan,
            f"{prefix}_pre_wl_median_mbgl": float(pre_vals.median()) if len(pre_vals) else np.nan,
            f"{prefix}_post_wl_median_mbgl": float(post_vals.median()) if len(post_vals) else np.nan,
            f"{prefix}_seasonal_recharge_median_m": float(rech_vals.median()) if len(rech_vals) else np.nan,
        }
    return out


def classify_agency_conflict(
    cgwb_trend_n: int,
    cgwb_slope: float,
    gsda_trend_n: int,
    gsda_slope: float,
    total_cov_n: int,
) -> tuple[str, str, str]:
    """Classify dual-agency agreement without averaging conflicting agency trends.

    Returns ``(conflict_class, agency_regime_detail, conflict_explanation)``.
    """
    if cgwb_trend_n == 0 and gsda_trend_n == 0:
        detail = "SHORT_RECORD_WELLS_ONLY" if total_cov_n > 0 else "NO_MONITORING_WELL"
        note = (
            "Monitoring well(s) present (<5 yr series) but insufficient years for decadal trend."
            if total_cov_n > 0
            else "No CGWB or GSDA monitoring station inside catchment."
        )
        return ("UNMONITORED_OR_NO_TREND", detail, note)

    if cgwb_trend_n < 2 or gsda_trend_n < 2:
        if cgwb_trend_n > 0 and gsda_trend_n > 0:
            detail = "SINGLE_WELL_DUAL_AGENCY"
        elif gsda_trend_n >= 2:
            detail = "GSDA_ONLY_DEPLETING" if gsda_slope > 0 else "GSDA_ONLY_NON_DEPLETING"
        elif gsda_trend_n == 1:
            detail = "GSDA_SINGLE_WELL_ONLY"
        elif cgwb_trend_n >= 2:
            detail = "CGWB_ONLY_DEPLETING" if cgwb_slope > 0 else "CGWB_ONLY_NON_DEPLETING"
        else:
            detail = "CGWB_SINGLE_WELL_ONLY"
        note = (
            f"Single-agency or single-well trend coverage (CGWB n={cgwb_trend_n}, "
            f"GSDA n={gsda_trend_n}); multi-well dual-agency concordance unavailable."
        )
        return ("SINGLE_WELL_OR_SPARSE", detail, note)

    if cgwb_slope > 0 and gsda_slope > 0:
        return (
            "CONCORDANT_DEPLETING",
            "DUAL_AGENCY_DEPLETING",
            f"Both CGWB (+{cgwb_slope:.3f} m/yr, n={cgwb_trend_n}) and GSDA "
            f"(+{gsda_slope:.3f} m/yr, n={gsda_trend_n}) indicate active depletion.",
        )

    if cgwb_slope <= 0 and gsda_slope <= 0:
        return (
            "CONCORDANT_NON_DEPLETING",
            "DUAL_AGENCY_NON_DEPLETING",
            f"Both CGWB ({cgwb_slope:+.3f} m/yr, n={cgwb_trend_n}) and GSDA "
            f"({gsda_slope:+.3f} m/yr, n={gsda_trend_n}) indicate stable or recovering depths.",
        )

    return (
        "AGENCY_DEPTH_CONFLICT",
        "DEEP_VS_SHALLOW_OPPOSING_SIGNS",
        f"Opposing agency trends: CGWB {cgwb_slope:+.3f} m/yr (n={cgwb_trend_n}) vs "
        f"GSDA shallow dugwells {gsda_slope:+.3f} m/yr (n={gsda_trend_n}); "
        "reflects piezometric vs unconfined aquifer decoupling; trends NOT averaged.",
    )


def summarize_gsda_waterfall(station_ledger: pd.DataFrame) -> dict[str, int]:
    """Summarize exact GSDA well counts across each filtering step."""
    gsda = station_ledger[station_ledger["agency"] == "GSDA"]
    stages = gsda["filter_stage"].value_counts().to_dict()
    excluded_temporal = int(stages.get("EXCLUDED_TEMPORAL_WINDOW", 0))
    excluded_invalid_wl = int(stages.get("EXCLUDED_INVALID_WATER_LEVEL", 0))
    excluded_outside = int(stages.get("EXCLUDED_OUTSIDE_BASINS", 0))
    short_0 = int(stages.get("EXCLUDED_SHORT_RECORD_0YR", 0))
    short_1 = int(stages.get("EXCLUDED_SHORT_RECORD_1YR", 0))
    short_2 = int(stages.get("EXCLUDED_SHORT_RECORD_2YR", 0))
    short_3 = int(stages.get("EXCLUDED_SHORT_RECORD_3YR", 0))
    short_4 = int(stages.get("EXCLUDED_SHORT_RECORD_4YR", 0))
    eligible = int(stages.get("TREND_ELIGIBLE", 0))

    raw_total = len(gsda)
    in_window = raw_total - excluded_temporal
    valid_wl = in_window - excluded_invalid_wl
    in_basin = valid_wl - excluded_outside
    short_total = short_0 + short_1 + short_2 + short_3 + short_4

    return {
        "raw_total": raw_total,
        "excluded_temporal_window": excluded_temporal,
        "in_2015_2024_window": in_window,
        "excluded_invalid_water_level": excluded_invalid_wl,
        "valid_water_level": valid_wl,
        "excluded_outside_basins": excluded_outside,
        "in_basin_coverage": in_basin,
        "excluded_short_0yr": short_0,
        "excluded_short_1yr": short_1,
        "excluded_short_2yr": short_2,
        "excluded_short_3yr": short_3,
        "excluded_short_4yr": short_4,
        "excluded_short_total": short_total,
        "trend_eligible": eligible,
    }


def compute_concordance_sensitivity(basin_df: pd.DataFrame) -> list[dict[str, Any]]:
    """Compute Spearman rho concordance across matched windows and month definitions."""
    pairs = [
        (
            "Baseline: CGWB (2015-23 May/Jun) vs GSDA (2015-24 May/Jun)",
            "cgwb_trend_median_m_yr",
            "gsda_trend_median_m_yr",
        ),
        (
            "Matched Window: CGWB (2015-23 May/Jun) vs GSDA (2015-23 May/Jun)",
            "cgwb_trend_median_m_yr",
            "gsda_trend_2015_2023_mayjun_m_yr",
        ),
        (
            "May-Only Matched: CGWB (2015-23 May) vs GSDA (2015-23 May)",
            "cgwb_trend_may_only_m_yr",
            "gsda_trend_2015_2023_mayonly_m_yr",
        ),
        (
            "May-Only Full GSDA: CGWB (2015-23 May) vs GSDA (2015-24 May)",
            "cgwb_trend_may_only_m_yr",
            "gsda_trend_may_only_m_yr",
        ),
    ]
    rows: list[dict[str, Any]] = []
    for label, col_a, col_b in pairs:
        sub = basin_df[[col_a, col_b]].dropna()
        rho, pval = spearmanr(sub[col_a], sub[col_b])
        rows.append(
            {
                "comparison": label,
                "n_basins": int(len(sub)),
                "spearman_rho": float(rho),
                "p_value": float(pval),
            }
        )
    return rows


def build_agency_stratified_gw_v3(
    project_root: Path | None = None,
    write_outputs: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Build v3 agency-stratified basin groundwater ledger and station exclusion ledger."""
    if project_root is None:
        project_root = get_project_root()

    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
    v3_dir = processed_dir / "v3"

    basins_utm = gpd.read_file(processed_dir / "jaldrishti_scored_watersheds.shp").to_crs(
        TARGET_METRIC_CRS
    )
    phase7_df = pd.read_csv(processed_dir / "jaldrishti_phase7_evidence_assessment.csv")

    cgwb_st, cgwb_obs = _build_cgwb_station_ledger(
        raw_dir / "cgwb_maharashtra_observation_wells.csv", basins_utm
    )
    gsda_st, gsda_obs = _build_gsda_station_ledger(
        raw_dir / "ground_water_level_manual_quarterly_maharashtra_1970_2025.csv",
        basins_utm,
    )

    station_ledger = pd.concat([gsda_st, cgwb_st], ignore_index=True)

    cgwb_basin_map = _aggregate_agency_basin_stats(
        cgwb_st, cgwb_obs, "cgwb", (5, 6), 2015, 2023
    )
    gsda_basin_map = _aggregate_agency_basin_stats(
        gsda_st, gsda_obs, "gsda", (5, 6), 2015, 2024
    )

    basin_rows: list[dict[str, Any]] = []
    for p7 in phase7_df.sort_values("HYBAS_ID").itertuples(index=False):
        hid = int(p7.HYBAS_ID)
        c_stats = cgwb_basin_map.get(hid, {})
        g_stats = gsda_basin_map.get(hid, {})

        cgwb_cov = int(c_stats.get("cgwb_monitoring_well_count", 0))
        cgwb_tr = int(c_stats.get("cgwb_trend_well_count", 0))
        gsda_cov = int(g_stats.get("gsda_monitoring_well_count", 0))
        gsda_tr = int(g_stats.get("gsda_trend_well_count", 0))
        total_cov = cgwb_cov + gsda_cov
        total_tr = cgwb_tr + gsda_tr

        c_slope = c_stats.get("cgwb_trend_median_m_yr", np.nan)
        g_slope = g_stats.get("gsda_trend_median_m_yr", np.nan)

        c_class, regime, explanation = classify_agency_conflict(
            cgwb_tr, c_slope, gsda_tr, g_slope, total_cov
        )

        mar_cat_p7 = str(p7.provisional_action_category_MAR)
        swh_cat_p7 = str(p7.provisional_action_category_SWH)
        is_mar_cat_a = mar_cat_p7.startswith("Category A")
        mar_conflict_flag = bool(is_mar_cat_a and c_class == "AGENCY_DEPTH_CONFLICT")

        row_dict: dict[str, Any] = {
            "HYBAS_ID": hid,
            "consensus_priority_tier_revised": str(p7.consensus_priority_tier_revised),
            "provisional_action_category_MAR": mar_cat_p7,
            "provisional_action_category_SWH": swh_cat_p7,
            "total_monitoring_well_count_v3": total_cov,
            "total_trend_well_count_v3": total_tr,
            "has_valid_premonsoon_trend_v3": bool(total_tr > 0),
        }

        for stats_dict, prefix in ((cgwb_basin_map, "cgwb"), (gsda_basin_map, "gsda")):
            d = stats_dict.get(hid, {})
            for col_suffix, default_val in (
                ("monitoring_well_count", 0),
                ("trend_well_count", 0),
                ("short_record_well_count", 0),
                ("trend_median_m_yr", np.nan),
                ("trend_std_m_yr", np.nan),
                ("trend_iqr_m_yr", np.nan),
                ("well_ci_low_median_m_yr", np.nan),
                ("well_ci_high_median_m_yr", np.nan),
                ("basin_series_slope_m_yr", np.nan),
                ("sen_ci_low_m_yr", np.nan),
                ("sen_ci_high_m_yr", np.nan),
                ("seasonal_kendall_tau", np.nan),
                ("seasonal_kendall_p", np.nan),
                ("trend_2015_2023_mayjun_m_yr", np.nan),
                ("trend_may_only_m_yr", np.nan),
                ("trend_2015_2023_mayonly_m_yr", np.nan),
                ("well_depth_median_m", np.nan),
                ("pre_wl_median_mbgl", np.nan),
                ("post_wl_median_mbgl", np.nan),
                ("seasonal_recharge_median_m", np.nan),
            ):
                key = f"{prefix}_{col_suffix}"
                row_dict[key] = d.get(key, default_val)

        row_dict.update(
            {
                "conflict_class": c_class,
                "agency_regime_detail": regime,
                "conflict_explanation": explanation,
                "mar_conflict_flag": mar_conflict_flag,
                "phase7_mar_preserved_unmodified": True,
                "trend_aggregation_policy": "AGENCY_STRATIFIED_NO_BLIND_AVERAGING",
            }
        )
        basin_rows.append(row_dict)

    basin_df = pd.DataFrame(basin_rows)
    diagnostics = {
        "waterfall": summarize_gsda_waterfall(station_ledger),
        "concordance": compute_concordance_sensitivity(basin_df),
        "conflict_counts": basin_df["conflict_class"].value_counts().to_dict(),
        "basins_with_any_trend": int(basin_df["has_valid_premonsoon_trend_v3"].sum()),
        "basins_with_cgwb_trend": int((basin_df["cgwb_trend_well_count"] > 0).sum()),
        "basins_with_gsda_trend": int((basin_df["gsda_trend_well_count"] > 0).sum()),
    }

    if write_outputs:
        v3_dir.mkdir(parents=True, exist_ok=True)
        basin_df.to_csv(v3_dir / "jaldrishti_gw_agency_stratified_v3.csv", index=False)
        station_ledger.to_csv(v3_dir / "gw_station_exclusion_ledger_v3.csv", index=False)

    return basin_df, station_ledger, diagnostics
