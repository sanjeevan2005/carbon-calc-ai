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
    """
    Automatically save session to memory after each agent turn.
    
    Note: This callback may not be called or may not have access to memory_service.
    As a backup, sessions are also saved directly in gradio_app.py after agent responses.
    """
    print("--------------------------------")
    print("Auto saving to memory (callback)")
    print("--------------------------------")
    try:
        # Try different ways to access the context
        if hasattr(callback_context, '_invocation_context'):
            inv_context = callback_context._invocation_context
            if hasattr(inv_context, 'memory_service') and hasattr(inv_context, 'session'):
                await inv_context.memory_service.add_session_to_memory(inv_context.session)
                print("Successfully saved to memory via callback")
                return
        
        # Alternative: check if memory_service and session are direct attributes
        if hasattr(callback_context, 'memory_service') and hasattr(callback_context, 'session'):
            await callback_context.memory_service.add_session_to_memory(callback_context.session)
            print("Successfully saved to memory via callback (direct attributes)")
            return
        
        print("Warning: Could not access memory_service or session from callback context")
        print(f"Callback context attributes: {dir(callback_context)}")
    except Exception as e:
        print(f"Error in auto_save_to_memory callback: {e}")
        import traceback
        traceback.print_exc()