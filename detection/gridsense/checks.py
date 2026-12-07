"""The five physics-consistency checks, their baselines and their operating windows.

Each check turns one physical relationship into a residual, where zero means a
perfect match:

1. Array output        measured DC power / expected DC power - 1
2. DC voltage          measured DC voltage / expected string voltage - 1
3. Inverter efficiency measured efficiency - expected efficiency (percentage points),
                       plus a hard limit: AC power more than 1% above DC power fails
4. AC consistency      AC power / (k x AC voltage x AC current) - 1
5. Neighbour agreement normalised AC power / median of the other 23 inverters - 1

Baselines correct the known bias between each model and this plant. They are learned
from healthy data of the calibration year (2020) only and then applied unchanged.
"""
import numpy as np
import pandas as pd

from . import models


def _per_inverter(series, columns):
    """Repeat one site-wide boolean Series for every inverter column."""
    return pd.DataFrame({c: series for c in columns})


def steady_sky(poa, w):
    """True when the POA readings of the past hour vary by less than 10%
    (coefficient of variation below 0.10, with at least 10 of the 12 readings)."""
    roll = poa.rolling(w["steady_sky_readings"], min_periods=w["steady_sky_min_readings"])
    return (roll.std() / roll.mean()) < w["steady_sky_cv_max"]


def step_stable(poa):
    """Simpler steadiness test (POA within 10% of the previous reading).
    Used only when fitting baselines, as in the original 2020 calibration run."""
    return ((poa - poa.shift(1)).abs() / poa < 0.10) & poa.shift(1).notna()


def model_inputs(d, site):
    """Add sun elevation, cell temperature and the model expectations to d."""
    module = models.module_parameters(site)
    inverter = models.inverter_parameters(site)
    d["ELEV"] = models.sun_elevation(d["grid"], site)
    d["TC"] = models.cell_temperature(d["POA"], d["TA"], d["WS"])
    d["PEXP"], d["VEXP"] = models.expected_dc(d["POA"], d["TC"], module, site)
    d["PDC"] = d["VD"] * d["ID"] / 1000.0                        # measured DC power, kW
    d["PACM"] = models.expected_ac(d["VD"], d["PDC"], inverter)  # expected AC power, kW
    d["module"], d["inverter"] = module, inverter
    return d


def healthy_data(d, w, f):
    """Mark the inverter-days that are not healthy and must not be used for calibration.

    - Drop-out days: the inverter reported zero for at least 15 minutes while the
      fleet median was above 5 kW (outages or communication drop-outs).
    - Real output-loss days: the inverter's daily median output stayed more than 8%
      away from its neighbours (for example a failed string).
    """
    grid, AC, POA, ELEV = d["grid"], d["AC"], d["POA"], d["ELEV"]
    cols = AC.columns
    limit = w["output_limit_kw"]
    drop = (AC.fillna(0) < 0.1) & (AC.median(axis=1) > 5).values[:, None]
    drop_day = (drop.groupby(grid.date).sum() * 5) >= f["dropout_minutes_per_day"]
    ACc = AC.where(~drop)
    fleet = ACc.median(axis=1)
    base5 = (fleet >= 5) & (fleet < limit) & (ELEV >= 15)
    share = ACc.div(fleet, axis=0)
    stable = step_stable(POA)
    first_factor = share.where(_per_inverter(base5 & stable & (POA >= 600), cols)).median()
    ratio = ACc.div(first_factor, axis=1).div(fleet, axis=0)
    daily_ratio = ratio.where(_per_inverter(base5, cols)).groupby(grid.date).median()
    band = f["neighbour_ratio_band"]
    fault_day = (daily_ratio < 1 - band) | (daily_ratio > 1 + band)
    bad_day = drop_day | fault_day.reindex(drop_day.index).fillna(False).astype(bool)
    healthy = ~bad_day.reindex(grid.date).set_index(grid)
    d.update({"drop": drop, "drop_day": drop_day, "fault_day": fault_day, "bad_day": bad_day,
              "healthy": healthy, "ACc": ACc, "fleet": fleet, "share": share,
              "base5": base5, "stable": stable})
    return d


def fit_baselines(d, w):
    """Learn each check's baseline from healthy calibration-year data."""
    grid, POA, ELEV, TC, AC, VD = d["grid"], d["POA"], d["ELEV"], d["TC"], d["AC"], d["VD"]
    H, stable, cols = d["healthy"], d["stable"], AC.columns
    limit = w["output_limit_kw"]
    fit_window = _per_inverter((POA >= 200) & (ELEV >= 15) & stable & TC.notna(), cols) \
        & (AC > 0.1) & (AC < limit) & VD.notna() & H
    r1 = d["PDC"].div(d["PEXP"], axis=0)
    r2 = VD.div(d["VEXP"], axis=0)
    eff_window = (d["PDC"] >= w["efficiency_dc_min_kw"]) & (d["PDC"] <= w["efficiency_dc_max_kw"]) \
        & VD.notna() & AC.notna()
    d3 = 100 * (AC - d["PACM"]) / d["PDC"]
    r4 = AC * 1000 / (d["VA"] * d["IA"])
    ac_window = (AC >= w["ac_consistency_ac_min_kw"]) & d["VA"].notna() & d["IA"].notna()
    k1, k2 = r1.where(fit_window).median(), r2.where(fit_window).median()
    t1 = (r1 / k1).where(fit_window).median(axis=1)
    t2 = (r2 / k2).where(fit_window).median(axis=1)
    return {
        "k1": k1,                                                     # DC power factor per inverter
        "k2": k2,                                                     # DC voltage factor per inverter
        "b3": d3.where(eff_window & H).median(),                      # efficiency offset, points
        "k4": r4.where(ac_window & H).median(),                       # AC constant (about 2.99)
        "tod1": t1.groupby([grid.month, grid.hour]).median(),         # month x hour correction, check 1
        "tod2": t2.groupby([grid.month, grid.hour]).median(),         # month x hour correction, check 2
        "s5": d["share"].where(_per_inverter(d["base5"] & stable & (POA >= 600), cols) & H).median(),
    }


def residuals(d, b, w, t):
    """Residuals of the five checks after the baseline corrections."""
    grid, AC, VD = d["grid"], d["AC"], d["VD"]
    hour_key = pd.MultiIndex.from_arrays([grid.month, grid.hour])
    c1 = pd.Series(b["tod1"].reindex(hour_key).values, index=grid)
    c2 = pd.Series(b["tod2"].reindex(hour_key).values, index=grid)
    n5 = d["ACc"].div(b["s5"], axis=1)
    others = pd.DataFrame({i: n5.drop(columns=i).median(axis=1) for i in n5.columns})
    hard_window = (d["PDC"] >= w["efficiency_dc_min_kw"]) & VD.notna() & AC.notna()
    return {
        1: (d["PDC"].div(d["PEXP"], axis=0) / b["k1"]).div(c1, axis=0) - 1,
        2: (VD.div(d["VEXP"], axis=0) / b["k2"]).div(c2, axis=0) - 1,
        3: 100 * (AC - d["PACM"]) / d["PDC"] - b["b3"],
        4: AC * 1000 / (d["VA"] * d["IA"]) / b["k4"] - 1,
        5: n5 / others - 1,
        "ac_above_dc": (AC > d["PDC"] * (1 + t["ac_above_dc_margin"])) & hard_window,
        "hard_window": hard_window,
    }


def operating_windows(d, w):
    """When each check is allowed to run. Readings outside the window are skipped."""
    POA, ELEV, TC, AC, VD, cols = d["POA"], d["ELEV"], d["TC"], d["AC"], d["VD"], d["AC"].columns
    steady = steady_sky(POA, w)
    sky = (POA >= w["poa_min_wm2"]) & (ELEV >= w["sun_min_deg_array_and_voltage"]) & steady & TC.notna()
    g12 = _per_inverter(sky, cols) & (AC > 0.1) & (AC < w["output_limit_kw"]) & VD.notna()
    g3 = (d["PDC"] >= w["efficiency_dc_min_kw"]) & (d["PDC"] <= w["efficiency_dc_max_kw"]) \
        & VD.notna() & AC.notna()
    g4 = (AC >= w["ac_consistency_ac_min_kw"]) & d["VA"].notna() & d["IA"].notna()
    g5 = _per_inverter((d["fleet"] >= w["neighbour_fleet_min_kw"]) & (ELEV >= w["sun_min_deg_neighbour"])
                       & steady, cols) & d["ACc"].notna()   # also runs at the output limit
    return {"g12": g12, "g3": g3, "g4": g4, "g5": g5, "steady": steady}


def failed_readings(r, g, t):
    """For each check: (fail, window) DataFrames that the Alert Engine consumes."""
    hard = r["ac_above_dc"]
    return {
        1: (r[1].abs() > t["array_output"], g["g12"]),
        2: (r[2].abs() > t["dc_voltage"], g["g12"]),
        3: (((r[3].abs() > t["inverter_efficiency_points"]) & g["g3"]) | hard, g["g3"] | hard),
        4: (r[4].abs() > t["ac_consistency"], g["g4"]),
        5: (r[5].abs() > t["neighbour_agreement"], g["g5"]),
    }
