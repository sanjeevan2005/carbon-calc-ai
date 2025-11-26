import random
import sys
import uuid
from pathlib import Path
from typing import Optional


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from data_types.dto import EmissionData, EmissionOutput, EmissionRecord
from utils.mongo_utils import save_emission_record_in_database


def generate_random_emission_record(emission_source: Optional[str] = None) -> str:
    """
    Create a pseudo-random `EmissionRecord` and persist it to MongoDB.

    Parameters
    ----------
    emission_source : Optional[str]
        Override for the emission source label. Defaults to a random choice.

    Returns
    -------
    str
        MongoDB document ID created by `save_emission_record`.
    """
    source = emission_source or random.choice(
        [
            "diesel_fleet",
            "electricity_consumption",
            "manufacturing_process",
            "air_travel",
            "heating_fuel",
        ]
    )

    # Random tonnes for each gas; ensure positive values
    t_co2 = round(random.uniform(1, 50), 3)
    t_ch4 = round(random.uniform(0.1, 5), 3)
    t_n2o = round(random.uniform(0.05, 2), 3)
    t_co2e = round(t_co2 + (t_ch4 * 28) + (t_n2o * 265), 3)  # Approximate GWP

    emission_data = EmissionData(
        kg_co2=t_co2 * 1000,
        kg_ch4=t_ch4 * 1000,
        kg_n2o=t_n2o * 1000,
        kg_co2e=t_co2e * 1000,
        t_co2=t_co2,
        t_ch4=t_ch4,
        t_n2o=t_n2o,
        t_co2e=t_co2e,
    )

    emission_output = EmissionOutput(
        final_emission=emission_data,
        need_user_input=False,
        query=f"auto-generated-{uuid.uuid4()}",
        message="Synthetic record for dashboard testing.",
    )

    record = EmissionRecord(
        emission_output=emission_output,
        emission_source=source,
    )

    return save_emission_record_in_database(record)


if __name__ == "__main__":
    inserted_id = generate_random_emission_record()
    print(f"Inserted synthetic emission record with _id={inserted_id}")

