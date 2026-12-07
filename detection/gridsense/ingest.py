"""Ingest: load one calendar year of PVDAQ System 2107 data onto a five-minute grid.

This is the preliminary loader used for calibration. The full Ingest and Validate
module (FR-01) will add replay, range checks and duplicate checks in INFO 4290.

Data notes for System 2107:
- Inverter readings are five-minute averages in Pacific local time with daylight saving.
- Missing inverter data is stored as zeros, not blanks.
- inv_05 has no DC voltage column.
- inv_15's AC power column is misspelled ("iinv"), so columns are matched with "i+nv".
- Ambient temperature (deg F) and wind speed (mph) are hourly values stored every 15 minutes.
"""
import os
import re

import numpy as np
import pandas as pd

CHANNELS = ("ac_power", "dc_voltage", "dc_current", "ac_voltage", "ac_current")
POA_COLUMN = "poa_irradiance_o_149574"
TEMP_COLUMN = "ambient_temperature_o_149575"
WIND_COLUMN = "wind_speed_o_149576"


def _electrical_path(data_dir):
    path = os.path.join(data_dir, "2107_electrical_data.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{path} not found. Unzip 2107_electrical_data.zip into the data folder first.")
    return path


def load_year(data_dir, year):
    """Return the readings for one year on a regular five-minute grid.

    Electrical values are DataFrames with one column per inverter (inv_01 ... inv_24):
    AC power in kW, DC and AC voltage in V, DC and AC current in A.
    Weather values are Series: POA irradiance in W/m2, air temperature in deg C,
    wind speed in m/s (hourly values interpolated to five minutes).
    """
    year = str(year)
    path = _electrical_path(data_dir)
    columns = pd.read_csv(path, nrows=0).columns.tolist()
    dtypes = {c: "float32" for c in columns if c != "measured_on"}
    el = (pd.read_csv(path, dtype=dtypes, parse_dates=["measured_on"])
          .set_index("measured_on").sort_index().loc[year])
    grid = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:55", freq="5min")
    el = el.reindex(grid)
    inverters = sorted({re.match(r"(inv_\d\d)", c).group(1) for c in el.columns})

    def channel(name):
        out = {}
        for inv in inverters:
            match = [c for c in el.columns if re.match(rf"{inv}_{name}_i+nv_\d+$", c)]
            out[inv] = el[match[0]].astype(float) if match else pd.Series(np.nan, index=grid)
        return pd.DataFrame(out)

    data = {"grid": grid, "inverters": inverters}
    data["AC"], data["VD"], data["ID"], data["VA"], data["IA"] = (channel(k) for k in CHANNELS)

    irr = pd.read_csv(os.path.join(data_dir, "2107_irradiance_data.csv"), parse_dates=["measured_on"])
    data["POA"] = irr.set_index("measured_on")[POA_COLUMN].reindex(grid).astype(float)

    env = pd.read_csv(os.path.join(data_dir, "2107_environment_data.csv"), parse_dates=["measured_on"])
    env = env.set_index("measured_on")
    hourly = env[env.index.minute == 0]

    def to_grid(series):
        return series.reindex(series.index.union(grid)).interpolate("time", limit=24).reindex(grid)

    data["TA"] = to_grid((hourly[TEMP_COLUMN] - 32) * 5 / 9)     # deg F -> deg C
    data["WS"] = to_grid(hourly[WIND_COLUMN] * 0.44704)          # mph -> m/s
    return data
