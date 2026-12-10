"""Unit tests for the emission maths (no LLM, no API key needed).

Run with:  python -m pytest test_fuel_units.py   (or simply: python test_fuel_units.py)

Reference: IPCC 2006 Guidelines, Vol. 2, Ch. 1. Emission factors are in kg per TJ
of net calorific value, and NCVs are tabulated in TJ/Gg (= MJ/kg). Burning one litre
of a liquid fuel releases roughly 2-3 kg of CO2 (diesel/gas oil ~2.7 kg).
"""
import math

from data_types.dto import FuelEnum
from tools.tool_calculate_electricity_emission import calculate_electricity_emission
from tools.tool_calculate_emissions_by_fuel_consumed import calculate_emissions_by_fuel_consumed
from tools.tool_get_fuel_factor import get_fuel_factor
from utils.utils import get_gwp_value
from data_types.dto import GasEnum


def fuel_result(fuel: str, litres: float):
    factor = get_fuel_factor(fuel)
    assert factor.is_success, factor.message
    result = calculate_emissions_by_fuel_consumed(litres, factor.data)
    assert result.is_success, result.message
    return factor.data, result.data


def test_gas_diesel_oil_matches_ipcc_hand_calculation():
    # 1 L x 0.84 kg/L = 0.84 kg; x 43 MJ/kg = 36.12 MJ = 36.12e-6 TJ; x 74,100 kg CO2/TJ = 2.676 kg
    _, data = fuel_result(FuelEnum.gas_diesel_oil.value, 1.0)
    assert math.isclose(data.kg_co2, 0.84 * 43 * 1e-6 * 74100, rel_tol=1e-9)
    assert 2.6 < data.kg_co2 < 2.8


def test_one_litre_of_any_liquid_fuel_is_a_few_kg_of_co2():
    liquids = ["diesel", "gas_diesel_oil", "motor_gasoline", "biodiesel", "biogasoline", "crudoil"]
    for fuel in liquids:
        _, data = fuel_result(fuel, 1.0)
        assert 1.0 < data.kg_co2 < 4.0, f"{fuel}: {data.kg_co2:,.2f} kg CO2 per litre is not physically plausible"


def test_gaseous_fuels_use_density_per_litre():
    # Gases are about 1.15 kg per cubic metre, i.e. 0.00115 kg per litre; the three biogases share factors.
    results = {f: fuel_result(f, 1000.0)[1].kg_co2 for f in ["landfill_gas", "other_biogas", "sludge_gas"]}
    assert len({round(v, 9) for v in results.values()}) == 1, results
    assert 2.0 < results["landfill_gas"] < 4.0   # 1 m3 of biogas-type fuel -> about 3 kg CO2


def test_co2e_combines_gases_with_the_configured_gwps():
    _, data = fuel_result(FuelEnum.gas_diesel_oil.value, 100.0)
    expected = data.kg_co2 + data.kg_ch4 * get_gwp_value(GasEnum.ch4) + data.kg_n2o * get_gwp_value(GasEnum.n2o)
    assert math.isclose(data.kg_co2e, expected, rel_tol=1e-9)
    assert math.isclose(data.t_co2e, data.kg_co2e / 1000, rel_tol=1e-9)


def test_emissions_scale_linearly_with_volume():
    _, one = fuel_result(FuelEnum.motor_gasoline.value, 1.0)
    _, fifty = fuel_result(FuelEnum.motor_gasoline.value, 50.0)
    assert math.isclose(fifty.kg_co2e, 50 * one.kg_co2e, rel_tol=1e-9)


def test_electricity_is_consumption_times_grid_factor():
    result = calculate_electricity_emission(300, 0.408)   # 300 kWh in Japan, 2022 grid factor
    assert result.is_success
    assert math.isclose(result.data.kg_co2e, 122.4, rel_tol=1e-9)


if __name__ == "__main__":
    import sys
    failures = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn(); print(f"PASS {name}")
            except AssertionError as e:
                failures += 1; print(f"FAIL {name}: {e}")
    sys.exit(1 if failures else 0)
