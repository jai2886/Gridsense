"""Published models used by the physics-consistency checks (all from pvlib).

- Solar position: sun elevation, used by the operating windows.
- Faiman (2008) cell temperature from POA irradiance, air temperature and wind speed.
- CEC single-diode module model (De Soto et al., 2006; Dobos, 2012) for the expected
  DC power of 120 modules and the expected DC voltage of a 20-module string.
- Sandia inverter model (King et al., 2007) for the expected AC power.
"""
import numpy as np
import pandas as pd
import pvlib


def sun_elevation(grid, site):
    """Apparent sun elevation in degrees. Times that do not exist or repeat when
    daylight saving starts or ends are left empty (NaN)."""
    local = grid.tz_localize(site["timezone"], ambiguous="NaT", nonexistent="NaT")
    ok = ~local.isna()
    elev = pd.Series(np.nan, index=grid)
    elev[ok] = pvlib.solarposition.get_solarposition(
        local[ok], site["latitude"], site["longitude"])["apparent_elevation"].values
    return elev


def module_parameters(site):
    return pvlib.pvsystem.retrieve_sam("CECMod")[site["module_key"]]


def inverter_parameters(site):
    return pvlib.pvsystem.retrieve_sam("cecinverter")[site["inverter_key"]]


def cell_temperature(poa, air_temp, wind):
    """Faiman model with pvlib's default coefficients (u0 = 25, u1 = 6.84)."""
    return pvlib.temperature.faiman(poa, air_temp, wind)


def single_diode_mpp(poa, cell_temp, module):
    """Maximum power point of one module at the given conditions."""
    p = pvlib.pvsystem.calcparams_cec(
        poa, cell_temp, module["alpha_sc"], module["a_ref"], module["I_L_ref"],
        module["I_o_ref"], module["R_sh_ref"], module["R_s"], module["Adjust"])
    return pvlib.pvsystem.max_power_point(*p)


def expected_dc(poa, cell_temp, module, site):
    """Expected DC power (kW) for one inverter and expected string voltage (V).

    Evaluated only where POA is above 20 W/m2 and cell temperature is known.
    """
    n_modules = site["modules_per_string"] * site["strings_per_inverter"]
    ok = (poa > 20) & cell_temp.notna()
    mpp = single_diode_mpp(poa[ok], cell_temp[ok], module)
    p_exp = pd.Series(np.nan, index=poa.index)
    v_exp = pd.Series(np.nan, index=poa.index)
    p_exp[ok] = n_modules * np.asarray(mpp["p_mp"]) / 1000.0
    v_exp[ok] = site["modules_per_string"] * np.asarray(mpp["v_mp"])
    return p_exp, v_exp


def expected_ac(dc_voltage, dc_power_kw, inverter):
    """Expected AC power (kW) from measured DC voltage and DC power (Sandia model)."""
    out = {}
    for inv in dc_voltage.columns:
        ac = pvlib.inverter.sandia(dc_voltage[inv].fillna(700).values,
                                   (dc_power_kw[inv].fillna(0) * 1000).values, inverter)
        out[inv] = pd.Series(np.asarray(ac), index=dc_voltage.index) / 1000.0
    return pd.DataFrame(out)
