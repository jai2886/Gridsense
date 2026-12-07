# GridSense: preliminary detection code (INFO 4190)

This is the code used for the 2020 calibration in the GridSense Final Project Report.
It runs the five physics-consistency checks on PVDAQ System 2107, learns their
baselines from healthy data, applies the operating windows and thresholds, and runs
the three-readings alert rule. It will grow into the Physics Checks and Alert Engine
modules in INFO 4290.

Owner: Muhammad Uzain (Detection and Modelling Lead)

## Files

| File | What it does |
|---|---|
| `settings.json` | Every threshold, operating window and alert-rule setting. Change these, not the code. |
| `gridsense/ingest.py` | Loads one year of System 2107 data onto a five-minute grid and handles the data issues (zeros for missing data, inv_05 without DC voltage, inv_15's misspelled column, hourly weather in imperial units). |
| `gridsense/models.py` | The published models, all from pvlib: sun position, Faiman cell temperature, CEC single-diode module model, Sandia inverter model. |
| `gridsense/checks.py` | The five residuals, the healthy-data filter, the baselines and the operating windows. |
| `gridsense/alert_engine.py` | The three-readings rule and the site-wide grouping (four or more inverters within 15 minutes). |
| `run_calibration.py` | Runs everything for one year and writes `results_YEAR.json` and `baselines_YEAR.json`. |
| `example_output/` | The results and baselines from our 2020 run, for comparison. |
| `requirements.txt` | The library versions the code was tested with (Python 3.13). |

## Getting the data

The dataset files are large, so they are not stored in the repository.

1. Open the 2023 DOE Solar Data Prize folder of the OEDI data lake:
   https://data.openei.org/s3_viewer?bucket=oedi-data-lake&prefix=pvdaq%2F2023-solar-data-prize%2F
2. Open the folder for system 2107 and download these three files into one folder:
   `2107_electrical_data.csv` (about 440 MB), `2107_irradiance_data.csv` and
   `2107_environment_data.csv`.

## Running it

```
python -m pip install -r requirements.txt
python run_calibration.py --data path/to/data/folder --year 2020
```

## What you should get for 2020

These are the numbers in the report (Tables 7, 8 and 15):

- 1,033 alerts in about 1,059 healthy inverter-weeks: 751 site-wide and 282 on one to
  three inverters (0.27 per inverter-week)
- By check (all / on one to three inverters): array output 295 / 14, DC voltage 138 / 35,
  inverter efficiency 209 / 208, AC consistency 20 / 4, neighbour agreement 371 / 21
- 17,694 single failed readings
- Alerts in 36 of the 40 real output-loss periods, including all 30 that lasted three
  days or more
- String layout check: measured DC voltage 0.977 to 0.999 of 20 x Vmp, measured DC
  current 5.54 to 5.70 x Imp

The whole run takes about half a minute on a cloud machine with two processor cores.

## Rules

- Never use the 2021 data to choose or tune settings. 2021 is the test year for the
  final evaluation in INFO 4290.
- Change settings in `settings.json`, and note every change and its reason.

## Not included yet (built in INFO 4290)

The Classifier, the database, the REST API, Test Mode, and replaying the data record by
record. This code reads a whole year at once.
