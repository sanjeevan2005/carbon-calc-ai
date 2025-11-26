from typing import Any
from data_types.dto import EmissionOutput, EmissionRecord
from utils.mongo_utils import save_emission_record_in_database


def emission_record_save(emission_response: dict, emission_source: str) -> str:
    """
    Generate the EmissionRecord and save the emission record to the database.

    Parameters:
        emission_response: dict - Dictionary representation of EmissionOutput. Must contain:
            - final_emission: dict or None (with kg_co2, kg_ch4, kg_n2o, kg_co2e, t_co2, t_ch4, t_n2o, t_co2e)
            - need_user_input: bool
            - query: str or None
            - message: str or None
        emission_source: str - The source identifier for the emission (e.g., "diesel_vehicle", "electricity_consumption")

    Returns:
        str: Success message with the MongoDB document ID of the saved emission record.
    
    Example:
        emission_record_save({
            "final_emission": {"kg_co2": 100.0, "kg_ch4": 0.5, ...},
            "need_user_input": False,
            "query": "Calculate emissions for 50L diesel",
            "message": "Emissions calculated"
        }, "diesel_vehicle")
        # Returns: "Emission record saved successfully. Record ID: 507f1f77bcf86cd799439011"
    """
    try:
        emission_output = EmissionOutput.model_validate(emission_response)
        
        emission_record = EmissionRecord(
            emission_output=emission_output,
            emission_source=emission_source
        )
        print("Emission record::::::::::::::")
        print(emission_record)
        print("Emission record::::::::::::::")
        record_id = save_emission_record_in_database(emission_record)
        return f"Emission record saved successfully. Record ID: {record_id}"
    except Exception as e:
        return f"Error saving emission record: {str(e)}"