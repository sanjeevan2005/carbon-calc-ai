from data_types.dto import EmissionCalculationResponse, EmissionData, FuelFactor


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
        Structured response containing total kg and tonnes CO₂e.
    """

    try:
        kg_co2e = fuel_consumption_liters * fuel_factor.co2_emission_factor

        data = EmissionData(
            kg_co2e=kg_co2e,
            tco2e=kg_co2e / 1000.0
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
