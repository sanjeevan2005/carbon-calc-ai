import pandas as pd
from data_types.dto import FuelEnum, GasEnum


fuel_factors = pd.DataFrame([
    {"fuel": FuelEnum.diesel.value, "co2_emission_factor": 67500, "ch4_emission_factor": 1.5, "n2o_emission_factor": 3.44, "density": 0.85, "ncv": 42700 }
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