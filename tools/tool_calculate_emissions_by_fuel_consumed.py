from data_types.dto import EmissionCalculationResponse, EmissionData, FuelFactor, GasEnum
from utils.utils import get_gwp_value


def calculate_emissions_by_fuel_consumed(
    fuel_consumption_liters: float,
    fuel_factor: FuelFactor,
) -> EmissionCalculationResponse:
    """
    Calculate CO₂-equivalent emissions for fuel consumption.

    Parameters
    ----------
    fuel_consumption_liters : float
        Amount of fuel consumed, in liters.
    fuel_factor : FuelFactor
        Emission factor record for the selected fuel.

    Returns
    -------
    EmissionCalculationResponse
        Structured response containing kg and tonnes of CO₂, CH₄, N₂O and CO₂e.
        kg_co2: Total emissions in kilograms of CO₂.
        kg_ch4: Total emissions in kilograms of CH₄.
        kg_n2o: Total emissions in kilograms of N₂O.
        kg_co2e: Total emissions in kilograms of CO₂e.
        t_co2: Total emissions in tonnes of CO₂.
        t_ch4: Total emissions in tonnes of CH₄.
        t_n2o: Total emissions in tonnes of N₂O.
        t_co2e: Total emissions in tonnes of CO₂e.
    """

    try:
        gwp_co2 = get_gwp_value(GasEnum.co2);
        gwp_ch4 = get_gwp_value(GasEnum.ch4);
        gwp_n2o = get_gwp_value(GasEnum.n2o);

        
        kg_co2 = fuel_consumption_liters * fuel_factor.co2_emission_factor * fuel_factor.density * fuel_factor.ncv;
        kg_ch4e = fuel_consumption_liters * fuel_factor.ch4_emission_factor * fuel_factor.density * fuel_factor.ncv;
        kg_n2oe = fuel_consumption_liters * fuel_factor.n2o_emission_factor * fuel_factor.density * fuel_factor.ncv;

        kg_CO2e = kg_co2 + (kg_ch4e * gwp_ch4) + (kg_n2oe * gwp_n2o);

        data = EmissionData(
            kg_co2=kg_co2,
            kg_ch4=kg_ch4e,
            kg_n2o=kg_n2oe,
            kg_co2e=kg_CO2e,

            t_co2=kg_co2 / 1000.0,
            t_ch4=kg_ch4e / 1000.0,
            t_n2o=kg_n2oe / 1000.0,
            t_co2e=kg_CO2e / 1000.0,
        )

        return EmissionCalculationResponse(
            is_success=True,
            data=data,
            message="OK"
        )

    except Exception as e:
        return EmissionCalculationResponse(
            is_success=False,
            data=None,
            message=str(e)
        )
