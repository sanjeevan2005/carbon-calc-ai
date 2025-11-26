"""
Emission Record Service

This service orchestrates the process of identifying emission sources and saving
emission records to the database using the emission record saving agent.
"""
import json
from google.adk.sessions import BaseSessionService
from google.adk.runners import Runner
from google.genai import types

from data_types.dto import EmissionOutput
from agents.emission_record_saving_agent import emission_record_saving_agent, EmissionRecordSavingResponse


async def save_emission_record(
    emission_output: EmissionOutput,
    query: str,
    session_service: BaseSessionService,
    memory_service,
    app_name: str = "Default",
    user_id: str = "user_1",
    session_id: str = "session_1"
) -> bool:
    """
    Identify emission source, create EmissionRecord, and save to database using a unified agent.
    
    This service method orchestrates the complete flow:
    1. Identifies the emission source from conversation history
    2. Creates an EmissionRecord with the emission output and identified source
    3. Saves the record to the database
    
    Parameters:
        emission_output: The EmissionOutput to save
        query: The user's query (used to identify emission source from context)
        session_service: The session service to use
        memory_service: The memory service to use
        app_name: Application name for the runner
        user_id: User ID for the runner
        session_id: Session ID for the runner
    
    Returns:
        bool: True if saved successfully, False otherwise
    """
    try:
        # Convert EmissionOutput to a JSON-serializable format for the agent
        emission_output_dict = emission_output.model_dump()
        
        saving_runner = Runner(
            agent=emission_record_saving_agent,
            app_name=app_name,
            session_service=session_service,
            memory_service=memory_service,
        )
        
        # Create a prompt that includes the emission output and asks to identify source and save
        prompt = f"""
        Identify the emission source from the conversation history and save this emission record to the database.
        
        User Query: {query}
        
        Emission Output (as JSON):
        {json.dumps(emission_output_dict, indent=2)}
        
        Steps:
        1. Use the load_memory tool to access conversation history
        2. Identify the emission source from the query and conversation context
        3. Use the emission_record_save tool with:
           - emission_response: the EmissionOutput JSON above
           - emission_source: the identified emission source
        
        Return the response in EmissionRecordSavingResponse format.
        """
        
        content = types.Content(role="user", parts=[types.Part(text=prompt)])
        events = saving_runner.run_async(user_id=user_id, session_id=session_id, new_message=content)
        
        async for event in events:
            if event.is_final_response():
                parts = getattr(event.content, "parts", None) or []
                text_chunks = [
                    part.text for part in parts if hasattr(part, "text") and part.text
                ]
                
                if text_chunks:
                    final_response = "\n".join(text_chunks).strip()
                    try:
                        # Try to parse as JSON response
                        response = EmissionRecordSavingResponse.model_validate(json.loads(final_response))
                        if response.success:
                            print(f"Emission record saved successfully. Source: {response.emission_source}, Record ID: {response.record_id}")
                            return True
                        else:
                            print(f"Failed to save emission record: {response.message}")
                            return False
                    except (json.JSONDecodeError, ValueError):
                        # Try to get from state
                        if hasattr(event, 'actions') and hasattr(event.actions, 'state_delta'):
                            state = event.actions.state_delta
                            # Check for any state keys that might contain the response
                            for key, value in state.items():
                                if isinstance(value, dict) and 'success' in value:
                                    if value.get('success'):
                                        print(f"Emission record saved. Source: {value.get('emission_source', 'unknown')}, Record ID: {value.get('record_id', 'N/A')}")
                                        return True
                                    else:
                                        print(f"Failed to save emission record: {value.get('message', 'Unknown error')}")
                                        return False
                        # Check if response indicates success
                        if "saved successfully" in final_response.lower() or "record id" in final_response.lower():
                            print(f"Emission record save response: {final_response}")
                            return True
                        print(f"Emission record save response: {final_response}")
                        return False
        
        return False
    except Exception as e:
        print(f"Error saving emission record: {e}")
        import traceback
        traceback.print_exc()
        return False

