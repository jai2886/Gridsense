"""Run the five GridSense checks on one calibration year of PVDAQ System 2107.

Usage:
    python run_calibration.py --data PATH_TO_DATA_FOLDER --year 2020

The data folder must contain:
    2107_electrical_data.csv   (unzipped from 2107_electrical_data.zip)
    2107_irradiance_data.csv
    2107_environment_data.csv

The script learns the baselines from healthy data of that year, applies the
thresholds and operating windows in settings.json, runs the three-readings rule and
writes a summary (results_YEAR.json) and the baselines (baselines_YEAR.json).

Never run it on the 2021 test year to choose settings: 2021 is kept for the final
evaluation in INFO 4290.
"""
import argparse
import json
import time

import numpy as np
import pandas as pd

from gridsense import alert_engine, checks, ingest, models

CHECK_NAMES = {1: "array_output", 2: "dc_voltage", 3: "inverter_efficiency",
               4: "ac_consistency", 5: "neighbour_agreement"}


def percentiles(values, window):
    v = values.where(window).abs().stack().dropna().values
    return [round(float(np.percentile(v, q)), 4) for q in (50, 95, 99, 99.5)]


def run_alerts(fails, mask, eng):
    events = []
    for c, (fail, window) in fails.items():
        for t, j in alert_engine.three_readings(fail, window & mask, eng["readings_to_open"],
                                                eng["readings_to_close"]):
            events.append((t, j, c))
    return events


def string_layout_check(d, g):
    """Confirm the six-strings-of-20 layout from the measurements (clear, steady 2020 readings)."""
    POA, TC, ELEV, H, AC, VD, ID = d["POA"], d["TC"], d["ELEV"], d["healthy"], d["AC"], d["VD"], d["ID"]
    sel = (POA > 600) & (POA < 1000) & g["steady"] & TC.notna() & (ELEV >= 20)
    mpp = models.single_diode_mpp(POA[sel], TC[sel], d["module"])
    idx = POA[sel].index
    imp = pd.Series(np.asarray(mpp["i_mp"]), index=idx)
    vmp = pd.Series(np.asarray(mpp["v_mp"]), index=idx)
    ok = H.loc[idx] & (AC.loc[idx] > 5) & (AC.loc[idx] < 29.5) & VD.loc[idx].notna()
    vr = VD.loc[idx].div(20 * vmp, axis=0).where(ok).median()
    ir = ID.loc[idx].div(imp, axis=0).where(ok).median()
    return {"voltage_ratio_measured_over_20xVmp": [round(float(vr.min()), 3), round(float(vr.max()), 3),
                                                   round(float(vr.median()), 3)],
            "current_ratio_measured_over_Imp": [round(float(ir.min()), 2), round(float(ir.max()), 2),
                                                round(float(ir.median()), 2)],
            "readings_per_inverter_median": int(ok.sum().median())}


def real_fault_periods(d, fails, eng):
    """Do the checks raise alerts during the real output-loss periods found in the data?"""
    grid, fd = d["grid"], d["fault_day"]
    days = pd.Index(sorted(set(grid.date)))
    fd = fd.reindex(days).fillna(False).astype(bool)
    everything = pd.DataFrame(True, index=grid, columns=d["AC"].columns)
    alert_days = {}
    for t, j, c in run_alerts(fails, everything, eng):
        alert_days.setdefault(j, []).append(grid[t].date())
    periods = []
    for j, inv in enumerate(d["AC"].columns):
        s, k = fd[inv].values, 0
        while k < len(s):
            if s[k]:
                e = k
                while e + 1 < len(s) and s[e + 1]:
                    e += 1
                periods.append((j, days[k], days[e], e - k + 1))
                k = e + 1
            else:
                k += 1
    hit = [any(a <= day <= b for day in alert_days.get(j, [])) for (j, a, b, n) in periods]
    long_hit = [h for h, p in zip(hit, periods) if p[3] >= 3]
    return {"periods": len(periods), "periods_with_alert": int(sum(hit)),
            "periods_3_days_or_more": len(long_hit), "of_those_with_alert": int(sum(long_hit)),
            "inverters_with_periods": len({p[0] for p in periods})}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="folder with the System 2107 CSV files")
    ap.add_argument("--year", default="2020")
    ap.add_argument("--settings", default="settings.json")
    args = ap.parse_args()
    cfg = json.load(open(args.settings))
    site, t, w, eng = cfg["site"], cfg["thresholds"], cfg["operating_windows"], cfg["alert_engine"]

    start = time.time()
    d = ingest.load_year(args.data, args.year)
    loaded = time.time()
    d = checks.model_inputs(d, site)
    d = checks.healthy_data(d, w, cfg["healthy_data_filter"])
    b = checks.fit_baselines(d, w)
    r = checks.residuals(d, b, w, t)
    g = checks.operating_windows(d, w)
    fails = checks.failed_readings(r, g, t)
    H = d["healthy"]
    events = run_alerts(fails, H, eng)
    flags = alert_engine.site_wide_flags(events, cfg["site_wide"]["min_inverters"],
                                         cfg["site_wide"]["window_readings"])
    finished = time.time()

    AC, ELEV = d["AC"], d["ELEV"]
    daylight = ((AC > 0.1) & (ELEV >= 15).values[:, None] & H).values.sum()
    weeks = (len(d["inverters"]) * len(np.unique(d["grid"].date)) - int(d["bad_day"].values.sum())) / 7
    local = int((~flags).sum())
    out = {
        "year": args.year,
        "healthy_data": {"dropout_inverter_days": int(d["drop_day"].values.sum()),
                         "output_loss_inverter_days": int(d["fault_day"].values.sum()),
                         "excluded_inverter_days": int(d["bad_day"].values.sum()),
                         "healthy_inverter_weeks": round(weeks, 1)},
        "baselines": {"k1_median_min_max": [round(float(x), 3) for x in (b["k1"].median(), b["k1"].min(), b["k1"].max())],
                      "k2_median": round(float(b["k2"].median()), 3),
                      "efficiency_offset_points_median_min_max": [round(float(x), 2) for x in (b["b3"].median(), b["b3"].min(), b["b3"].max())],
                      "ac_constant_median_min_max": [round(float(x), 3) for x in (b["k4"].median(), b["k4"].min(), b["k4"].max())],
                      "neighbour_factor_min_max": [round(float(b["s5"].min()), 3), round(float(b["s5"].max()), 3)],
                      "month_hour_factor_check1_min_max": [round(float(b["tod1"].min()), 3), round(float(b["tod1"].max()), 3)],
                      "month_hour_factor_check2_min_max": [round(float(b["tod2"].min()), 3), round(float(b["tod2"].max()), 3)]},
        "thresholds": t,
        "healthy_residual_percentiles_p50_p95_p99_p99.5": {
            CHECK_NAMES[c]: percentiles(r[c], fails[c][1] & H) for c in (1, 2, 4, 5)},
        "single_failed_readings": int(sum((fails[c][0] & fails[c][1] & H).values.sum() for c in fails)),
        "alerts": {"total": len(events), "site_wide": int(flags.sum()), "one_to_three_inverters": local,
                   "total_per_inverter_week": round(len(events) / weeks, 3),
                   "one_to_three_per_inverter_week": round(local / weeks, 3),
                   "by_check_total": {CHECK_NAMES[c]: int(sum(1 for e in events if e[2] == c)) for c in CHECK_NAMES},
                   "by_check_one_to_three": {CHECK_NAMES[c]: int(sum(1 for e, f in zip(events, flags) if e[2] == c and not f))
                                             for c in CHECK_NAMES}},
        "coverage_share_of_daylight_production_readings": {
            "array_output_and_dc_voltage": round(float((g["g12"] & H).values.sum() / daylight), 3),
            "inverter_efficiency": round(float((g["g3"] & H).values.sum() / daylight), 3),
            "ac_consistency": round(float((g["g4"] & H).values.sum() / daylight), 3),
            "neighbour_agreement": round(float((g["g5"] & H).values.sum() / daylight), 3)},
        "ac_above_dc_share_of_healthy_readings": round(float((r["ac_above_dc"] & H).values.sum()
                                                             / (r["hard_window"] & H).values.sum()), 4),
        "real_output_loss_periods": real_fault_periods(d, fails, eng),
        "string_layout_check": string_layout_check(d, g),
        "run_time_seconds": {"load_files": round(loaded - start, 1),
                             "checks_and_alerts_all_24_inverters": round(finished - loaded, 1)},
    }
    out["healthy_residual_percentiles_p50_p95_p99_p99.5"]["inverter_efficiency_points"] = percentiles(r[3], g["g3"] & H)
    json.dump(out, open(f"results_{args.year}.json", "w"), indent=1)
    json.dump({k: (v.to_dict() if hasattr(v, "to_dict") else v) for k, v in b.items() if k not in ("tod1", "tod2")}
              | {"tod1": {f"{m}-{h}": float(x) for (m, h), x in b["tod1"].items()},
                 "tod2": {f"{m}-{h}": float(x) for (m, h), x in b["tod2"].items()}},
              open(f"baselines_{args.year}.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
