from data.data import gwp_values
from data_types.dto import GasEnum


def get_gwp_value(gas: GasEnum) -> float:
    """
    Get the GWP value for a given gas.

    Parameters
    ----------
    gas : GasEnum
        The gas to get the GWP value for.

    Returns
    -------
    float
        The GWP value for the given gas.
    """
    return gwp_values[gwp_values["gas"] == gas.value].iloc[0]["gwp"]


async def auto_save_to_memory(callback_context):
    print("--------------------------------")
    print("Auto saving to memory")
    print("--------------------------------")
    """Automatically save session to memory after each agent turn."""
    await callback_context._invocation_context.memory_service.add_session_to_memory(
        callback_context._invocation_context.session
    )