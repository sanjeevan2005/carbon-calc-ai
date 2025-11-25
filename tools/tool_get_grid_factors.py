from data.data import grid_emission_factors
from data_types.dto import CountryEnum, GridEmissionFactorResponse, GridFactor


def get_grid_factors(country: str, year: int) -> GridEmissionFactorResponse:
    """
    Retrieve the grid emission factor for the specified country and year.

    Parameters
    ----------
    country : str
        Country name to look up; must match one of the values defined in CountryEnum.
    year : int
        Year of the emission factor.

    Returns
    -------
    GridEmissionFactorResponse
        Result containing success flag, GridFactor data if found, and a
        status message.        
    """

    try:
        # Basic validation
        try:
            country_enum = CountryEnum(country.lower())
        except ValueError:
            return GridEmissionFactorResponse(
                is_success=False,
                data=None,
                message=f"Invalid country '{country}'. Valid options: {[c.value for c in CountryEnum]}."
            )

        if not isinstance(year, int) or year <= 0:
            return GridEmissionFactorResponse(
                is_success=False,
                data=None,
                message="Year must be a positive integer."
            )

        # Filter the dataframe
        matches = grid_emission_factors[
            (grid_emission_factors["country"].str.lower() == country_enum.value.lower()) &
            (grid_emission_factors["year"] == year)
        ]

        if matches.empty:
            return GridEmissionFactorResponse(
                is_success=False,
                data=None,
                message=f"No grid emission factor found for {country} in {year}."
            )

        ef = matches.iloc[0].to_dict()

        # Convert to typed model
        # Use country_enum (already validated) instead of ef["country"] 
        # since GridFactor.country expects CountryEnum, not a string
        grid_factor = GridFactor(
            country=country_enum,
            year=ef["year"],
            emission_factor=ef["emission_factor"]
        )

        return GridEmissionFactorResponse(
            is_success=True,
            data=grid_factor,
            message="OK"
        )

    except Exception as e:
        return GridEmissionFactorResponse(
            is_success=False,
            data=None,
            message=str(e)
        )
