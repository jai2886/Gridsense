"""Alert Engine: the three-readings rule and the site-wide grouping.

- An alert opens on the third failed reading in a row from the same check on the
  same inverter.
- It closes after three passing readings in a row.
- A reading that is missing or outside the check's operating window resets the count
  of failed readings. An alert that is already open stays open through skipped readings.
- Alerts that open on four or more inverters within 15 minutes of each other
  (three readings either side) are flagged as site-wide.
"""
import numpy as np


def three_readings(fail, window, to_open=3, to_close=3):
    """Return a list of (row index, column index) where alerts open."""
    F = fail.fillna(False).to_numpy(dtype=bool)
    G = window.fillna(False).to_numpy(dtype=bool)
    events = []
    for j in range(F.shape[1]):
        f, g = F[:, j], G[:, j]
        run = passes = 0
        is_open = False
        for t in range(len(f)):
            if not g[t]:
                run = 0
                continue
            if f[t]:
                run += 1
                passes = 0
                if run >= to_open and not is_open:
                    is_open = True
                    events.append((t, j))
            else:
                run = 0
                if is_open:
                    passes += 1
                    if passes >= to_close:
                        is_open = False
                        passes = 0
    return events


def site_wide_flags(events, min_inverters=4, window_readings=3):
    """events: list of (row index, column index, check). True where the alert opened
    within +/- window_readings of alerts on at least min_inverters different inverters."""
    if not events:
        return np.zeros(0, bool)
    ts = np.array([e[0] for e in events])
    js = np.array([e[1] for e in events])
    order = np.argsort(ts, kind="stable")
    ts_o, js_o = ts[order], js[order]
    flags = np.zeros(len(events), bool)
    for k in range(len(ts_o)):
        lo = np.searchsorted(ts_o, ts_o[k] - window_readings)
        hi = np.searchsorted(ts_o, ts_o[k] + window_readings, side="right")
        flags[order[k]] = len(set(js_o[lo:hi])) >= min_inverters
    return flags
