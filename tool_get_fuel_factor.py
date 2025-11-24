from dto import FuelEnum, FuelFactor, FuelFactorResponse
from data import fuel_factors


def get_fuel_factor(fuel: FuelEnum) -> FuelFactorResponse:
    """
    Retrieve emission factors (CO₂, CH₄, N₂O) for a given fuel type.

    Searches the `fuel_factors` dataset for an exact match based on the
    provided FuelEnum value. Returns a structured FuelFactorResponse
    indicating success or failure.

    Parameters
    ----------
    fuel : FuelEnum
        Fuel type to look up, constrained to the values defined in FuelEnum.

    Returns
    -------
    FuelFactorResponse
        Result containing success flag, FuelFactor data if found, and a
        status message.
        
    """

    # match using the enum value
    matches = fuel_factors[fuel_factors["fuel"] == fuel.value]

    if len(matches) == 0:
        return FuelFactorResponse(
            is_success=False,
            data=None,
            message=f"No fuel factor found for '{fuel.value}'."
        )

    fuel_dict = matches.iloc[0].to_dict()

    return FuelFactorResponse(
        is_success=True,
        data=FuelFactor(
            fuel=fuel,
            co2_emission_factor=fuel_dict["co2_emission_factor"],
            ch4_emission_factor=fuel_dict["ch4_emission_factor"],
            n2o_emission_factor=fuel_dict["n2o_emission_factor"],
        ),
        message="OK"
    )


