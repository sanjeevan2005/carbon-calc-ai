from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class FuelEnum(str, Enum):
    diesel = "diesel"
    petrol = "petrol"
    lpg = "lpg"
    cng = "cng"
    coal = "coal"
    biodiesel = "biodiesel"
    ethanol = "ethanol"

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
        description="CO₂ emission factor (kg/unit)"
    )
    ch4_emission_factor: float = Field(
        description="CH₄ emission factor (kg/unit)"
    )
    n2o_emission_factor: float = Field(
        description="N₂O emission factor (kg/unit)"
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
    kg_co2e: float = Field(..., description="Total emissions in kilograms of CO₂e.")
    tco2e: float = Field(..., description="Total emissions in tonnes of CO₂e.")
    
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
    final_emission: Optional[float] = Field(
        default=None,
        description="Final calculated emission value."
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
