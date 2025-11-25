from data_types.dto import EmissionCalculationResponse, EmissionData


def calculate_electricity_emission(
    electricity_consumption: float,
    emission_factor: float
) -> EmissionCalculationResponse:
    """
    Calculate CO2-equivalent emissions using: consumption × emission factor.
    
    Parameters:
        electricity_consumption (float): Electricity used (kWh).
        emission_factor (float): Emission factor (kg CO₂e per kWh).

    Returns:
        EmissionCalculationResponse: with structured kg_co2e and tco2e.
    """

    try:
        # Basic validation
        if electricity_consumption < 0:
            return EmissionCalculationResponse(
                is_success=False,
                data=None,
                message="Electricity consumption cannot be negative."
            )

        if emission_factor < 0:
            return EmissionCalculationResponse(
                is_success=False,
                data=None,
                message="Emission factor cannot be negative."
            )

        kg_co2e = electricity_consumption * emission_factor
        tco2e = kg_co2e / 1000.0

        return EmissionCalculationResponse(
            is_success=True,
            data=EmissionData(kg_co2e=kg_co2e, tco2e=tco2e),
            message="OK"
        )

    except Exception as e:
        return EmissionCalculationResponse(
            is_success=False,
            data=None,
            message=str(e)
        )
