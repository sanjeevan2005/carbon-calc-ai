from config.retry_config import retry_config
from pydantic import BaseModel, Field

from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools import load_memory

from tools.tool_save_emission_record import emission_record_save


class EmissionRecordSavingResponse(BaseModel):
    success: bool = Field(..., description="Whether the emission record was successfully saved.")
    emission_source: str = Field(..., description="The identified emission source.")
    record_id: str = Field(default="", description="The MongoDB document ID of the saved record.")
    message: str = Field(default="", description="Status message.")


emission_record_saving_agent = LlmAgent(
    name="emission_record_saving_agent",
    model=Gemini(model="gemini-2.5-flash", retry_options=retry_config),
    instruction="""
    You are an emission record saving assistant. Your job is to identify the emission source from conversation history, 
    create an EmissionRecord, and save it to the database.
    
    **Your Responsibilities:**
    
    1. **Identify the emission source**
       - Use the `load_memory` tool to access past conversation history in the session
       - Review the user query and conversation context
       - Identify what type of emission source is being discussed
       - The emission source should be a concise, descriptive identifier
       - Examples (using IPCC-aligned categories):
         - "mobile_combustion_road_diesel" for diesel-powered road vehicles 
         - "mobile_combustion_road_gasoline" for gasoline-powered road vehicles 
         - "electricity_grid" for electricity consumption from grid 
         - "stationary_combustion_lpg" for LPG used in stationary sources like heatin
         - "stationary_combustion_coal" for coal used in power plants or industrial boilers
         - "stationary_combustion_natural_gas" for natural gas used in boilers or heatin
         - "mobile_combustion_aviation" for aviation fuel consumption 
         - "mobile_combustion_marine" for marine/shipping fuel consumption 
       - If the source cannot be determined, use "unknown_source"
    
    2. **Save the emission record**
       - You will be given an `emission_output` (as JSON) containing the calculated emission data
       - Use the `emission_record_save` tool with:
         - emission_response: the EmissionOutput JSON (as dict)
         - emission_source: the identified emission source (as string)
       - The tool will create an EmissionRecord and save it to MongoDB
       - The tool returns a success message with the MongoDB document ID
    
    3. **Return confirmation**
       - Parse the tool's response to extract the record ID
       - Return a structured response with:
         - success: True if saved successfully, False otherwise
         - emission_source: The identified emission source
         - record_id: The MongoDB document ID (extracted from tool response)
         - message: Status message
    
    **Workflow:**
    1. First, use `load_memory` to access conversation history
    2. Analyze the context to identify the emission source
    3. Call `emission_record_save` with the emission_output (as dict) and identified emission_source
    4. Return the response in EmissionRecordSavingResponse format
    
    **Important:**
    - Always use `load_memory` first to access conversation history
    - The emission_output should be passed to `emission_record_save` as a dictionary/JSON object
    - Extract the record ID from the tool's response message (format: "Emission record saved successfully. Record ID: <id>")
    - If there's an error, return success=False with an appropriate error message
    """,
    tools=[load_memory, emission_record_save],
    output_schema=EmissionRecordSavingResponse,
)

