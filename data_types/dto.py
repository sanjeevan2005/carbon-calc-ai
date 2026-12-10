from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

class GasEnum(str, Enum):
    co2 = "co2"
    ch4 = "ch4"
    n2o = "n2o"

class FuelEnum(str, Enum):
    diesel = "diesel"
    petrol = "petrol"
    lpg = "lpg"
    cng = "cng"
    coal = "coal"
    biodiesel = "biodiesel"
    ethanol = "ethanol"
    crudoil = "crudoil"
    gas_diesel_oil = "gas_diesel_oil"
    liquefied_petroleum_gases = "liquefied_petroleum_gases"
    motor_gasoline = "motor_gasoline"
    natural_gas_liquids = "natural_gas_liquids"
    other_kerosene = "other_kerosene"
    petroleum_coke = "petroleum_coke"
    residual_fuel_oil = "residual_fuel_oil"
    coal_tar = "coal_tar"
    charcoal = "charcoal"
    biogasoline = "biogasoline"
    sulphite_lyes = "sulphite_lyes"
    landfill_gas = "landfill_gas"
    other_biogas = "other_biogas"
    sludge_gas = "sludge_gas"

class CountryEnum(str, Enum):
    global_average = "global_average"
    usa = "usa"
    india = "india"
    uk = "uk"
    germany = "germany"
    china = "china"
    france = "france"
    australia = "australia"
    brazil = "brazil"
    japan = "japan"
    canada = "canada"
    south_africa = "south_africa"
    
class FuelFactor(BaseModel):
    fuel: FuelEnum = Field(
        description="Fuel type (validated using FuelEnum)"
    )
    co2_emission_factor: float = Field(
        description="CO₂ emission factor (kg/TJ, net calorific basis, IPCC 2006)"
    )
    ch4_emission_factor: float = Field(
        description="CH₄ emission factor (kg/TJ, net calorific basis, IPCC 2006)"
    )
    n2o_emission_factor: float = Field(
        description="N₂O emission factor (kg/TJ, net calorific basis, IPCC 2006)"
    )
    density: float = Field(
        description="Density of the fuel (kg/L)"
    )
    ncv: float = Field(
        description="Net Calorific Value of the fuel (MJ/kg, i.e. TJ/Gg as tabulated by IPCC)"
    )

    
class FuelFactorResponse(BaseModel):
    is_success: bool = Field(..., description="Whether a fuel factor was found.")
    data: Optional[FuelFactor] = Field(
        default=None,
        description="Fuel factor record if found."
    )
    message: str = Field(
        default="",
        description="Status or error message."
    )

class EmissionData(BaseModel):
    kg_co2: float = Field(..., description="Total emissions in kilograms of CO₂.")
    kg_ch4: float = Field(..., description="Total emissions in kilograms of CH₄.")
    kg_n2o: float = Field(..., description="Total emissions in kilograms of N₂O.")
    kg_co2e: float = Field(..., description="Total emissions in kilograms of CO₂ equivalent.")
   
    t_co2: float = Field(..., description="Total emissions in tonnes of CO₂e.")
    t_ch4: float = Field(..., description="Total emissions in tonnes of CH₄.")
    t_n2o: float = Field(..., description="Total emissions in tonnes of N₂O.")
    t_co2e: float = Field(..., description="Total emissions in tonnes of CO₂ equivalent.")
    
class EmissionCalculationResponse(BaseModel):
    is_success: bool = Field(..., description="Whether emission calculation succeeded.")
    data: Optional[EmissionData] = Field(
        default=None,
        description="Contains kg_co2e and tco2e when calculation succeeds."
    )
    message: str = Field(
        default="",
        description="Success or error message."
    )
    

class EmissionOutput(BaseModel):
    final_emission: Optional[EmissionData] = Field(
        default=None,
        description="Final calculated emission data. This is json object of EmissionData and includes kg_co2e, t_co2e, kg_co2, kg_ch4, kg_n2o, t_co2, t_ch4, t_n2o."
    )
    need_user_input: bool = Field(
        default=False,
        description="Whether additional input is required from the user."
    )
    query: Optional[str] = Field(
        default=None,
        description="Interpreted or processed query."
    )
    message: Optional[str] = Field(
        default=None,
        description="A human-readable message describing the result or next steps."
    )


class GridFactor(BaseModel):
    country: CountryEnum = Field(..., description="Country name.")
    year: int = Field(..., description="Year of the emission factor.")
    emission_factor: float = Field(
        ..., 
        description="Grid emission factor in kg CO₂e per kWh."
    )

class GridEmissionFactorResponse(BaseModel):
    is_success: bool
    data: Optional[GridFactor] = None
    message: str = ""

class EmissionRecord(BaseModel):    
    emission_output: EmissionOutput = Field(..., description="Emission output that was calculated.")    
    emission_source: str = Field(..., description="Source of the emission data.")

   