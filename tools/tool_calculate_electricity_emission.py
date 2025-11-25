from data_types.dto import EmissionCalculationResponse, EmissionData


def calculate_electricity_emission(
    electricity_consumption: float,
    grid_electricity_emission_factor: float
) -> EmissionCalculationResponse:
    """
    Calculate CO2-equivalent emissions using: consumption × emission factor.
    
    Parameters:
        electricity_consumption (float): Electricity used (kWh).
        grid_electricity_emission_factor (float): Emission factor (kg CO₂e per kWh).

    Returns:
        EmissionCalculationResponse: with structured kg and tonnes of CO₂, CH₄, N₂O and CO₂e.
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
        # Basic validation
        if electricity_consumption < 0:
            return EmissionCalculationResponse(
                is_success=False,
                data=None,
                message="Electricity consumption cannot be negative."
            )

        if grid_electricity_emission_factor < 0:
            return EmissionCalculationResponse(
                is_success=False,
                data=None,
                message="Grid electricity emission factor cannot be negative."
            )

        kg_co2e = electricity_consumption * grid_electricity_emission_factor
        tco2e = kg_co2e / 1000.0

        return EmissionCalculationResponse(
            is_success=True,
            data=EmissionData(
                kg_co2e=kg_co2e, 
                t_co2e=tco2e,

                t_co2=0,
                t_ch4=0,
                t_n2o=0,      
                      
                kg_co2=0,
                kg_ch4=0,
                kg_n2o=0,            
            ),
            
            message="OK"
        )

    except Exception as e:
        return EmissionCalculationResponse(
            is_success=False,
            data=None,
            message=str(e)
        )
