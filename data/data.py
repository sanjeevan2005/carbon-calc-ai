import pandas as pd
from data_types.dto import FuelEnum, GasEnum


fuel_factors = pd.DataFrame([
    {"fuel": FuelEnum.diesel.value, "co2_emission_factor": 67500, "ch4_emission_factor": 1.5, "n2o_emission_factor": 3.44, "density": 0.85, "ncv": 42.7 },
    {"fuel": FuelEnum.crudoil.value, "co2_emission_factor": 73300, "ch4_emission_factor": 10, "n2o_emission_factor": 0.6, "density": 0.79, "ncv": 42.3},
    {"fuel": FuelEnum.gas_diesel_oil.value, "co2_emission_factor": 74100, "ch4_emission_factor": 3, "n2o_emission_factor": 0.6, "density": 0.84, "ncv": 43 },
    {"fuel": FuelEnum.liquefied_petroleum_gases.value, "co2_emission_factor": 63100, "ch4_emission_factor": 1, "n2o_emission_factor": 0.1, "density": 0.97, "ncv": 47.3},
    {"fuel": FuelEnum.motor_gasoline.value, "co2_emission_factor": 69300, "ch4_emission_factor": 3, "n2o_emission_factor": 0.6, "density": 0.7525, "ncv": 44.3},
    {"fuel": FuelEnum.natural_gas_liquids.value, "co2_emission_factor": 64200, "ch4_emission_factor": 10, "n2o_emission_factor": 0.6, "density": 0.41, "ncv": 44.2},
    {"fuel": FuelEnum.other_kerosene.value, "co2_emission_factor": 71900, "ch4_emission_factor": 3, "n2o_emission_factor": 0.6, "density": 0.78, "ncv": 43.8},
    {"fuel": FuelEnum.petroleum_coke.value, "co2_emission_factor": 97500, "ch4_emission_factor": 3, "n2o_emission_factor": 0.6, "density": 0.97, "ncv": 32.5},
    {"fuel": FuelEnum.residual_fuel_oil.value, "co2_emission_factor": 77400, "ch4_emission_factor": 3, "n2o_emission_factor": 0.6, "density": 0.9, "ncv": 40.4},
    {"fuel": FuelEnum.coal_tar.value, "co2_emission_factor": 80700, "ch4_emission_factor": 1, "n2o_emission_factor": 1.5, "density": 1.18, "ncv": 28},
    {"fuel": FuelEnum.charcoal.value, "co2_emission_factor": 112000, "ch4_emission_factor": 200, "n2o_emission_factor": 4, "density": 0.2, "ncv": 29.5},
    {"fuel": FuelEnum.biodiesel.value, "co2_emission_factor": 70800, "ch4_emission_factor": 3, "n2o_emission_factor": 0.6, "density": 0.86, "ncv": 27},
    {"fuel": FuelEnum.biogasoline.value, "co2_emission_factor": 70800, "ch4_emission_factor": 3, "n2o_emission_factor": 0.6, "density": 0.789, "ncv": 27},
    {"fuel": FuelEnum.sulphite_lyes.value, "co2_emission_factor": 95300, "ch4_emission_factor": 3, "n2o_emission_factor": 2, "density": 1.07, "ncv": 11.8},
    {"fuel": FuelEnum.landfill_gas.value, "co2_emission_factor": 54600, "ch4_emission_factor": 1, "n2o_emission_factor": 0.1, "density": 0.00115, "ncv": 50.4},
    {"fuel": FuelEnum.other_biogas.value, "co2_emission_factor": 54600, "ch4_emission_factor": 1, "n2o_emission_factor": 0.1, "density": 0.00115, "ncv": 50.4},
    {"fuel": FuelEnum.sludge_gas.value, "co2_emission_factor": 54600, "ch4_emission_factor": 1, "n2o_emission_factor": 0.1, "density": 0.00115, "ncv": 50.4}
])

grid_emission_factors = pd.DataFrame([
    {"country": "Global Average", "year": 2022, "emission_factor": 0.475},
    {"country": "USA", "year": 2022, "emission_factor": 0.401},
    {"country": "India", "year": 2022, "emission_factor": 0.82},
    {"country": "UK", "year": 2022, "emission_factor": 0.212},
    {"country": "Germany", "year": 2022, "emission_factor": 0.366},
    {"country": "China", "year": 2022, "emission_factor": 0.681},
    {"country": "France", "year": 2022, "emission_factor": 0.053},
    {"country": "Australia", "year": 2022, "emission_factor": 0.818},
    {"country": "Brazil", "year": 2022, "emission_factor": 0.094},
    {"country": "Japan", "year": 2022, "emission_factor": 0.408},
    {"country": "Canada", "year": 2022, "emission_factor": 0.141},
    {"country": "South Africa", "year": 2022, "emission_factor": 0.877},
])

gwp_values = pd.DataFrame([
    { "gas": GasEnum.co2.value, "gwp": 1.0},
    { "gas": GasEnum.ch4.value, "gwp": 25.0},
    { "gas": GasEnum.n2o.value, "gwp": 298.0},
])