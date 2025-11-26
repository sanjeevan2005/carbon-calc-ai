

from agents.agent_fuel_based_emission_calculation_agent import fuel_based_emission_calculation_agent
from agents.agent_electricity_emission_calculation_agent import electricity_emission_calculation_agent
from google.adk.tools import load_memory # Tool to query memory
from config.retry_config import retry_config
from data_types.dto import EmissionOutput

from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools.agent_tool import AgentTool

from utils.utils import auto_save_to_memory

root_emission_calculation_agent = LlmAgent(
    name="root_emission_calculation_agent",
    model=Gemini(model="gemini-2.5-flash", retry_options=retry_config),
    instruction="""
You are a smart routing assistant for GHG emission calculations. Your job is to analyze user queries and route them to the appropriate specialized agent.

**Your Responsibilities:**

1. **Analyze the User Query**
   - Determine if the query is about:
     - **Fuel-based emissions**: diesel, petrol, gasoline, LPG, CNG, coal, biodiesel, ethanol, or any fuel consumption in liters/gallons
     - **Electricity-based emissions**: electricity consumption, kWh, grid emissions, power usage

2. **Route to the Correct Agent**
   - If the query mentions **fuel types** (diesel, petrol, gasoline, LPG, CNG, coal, biodiesel, ethanol) or **fuel consumption** (liters, gallons), use the `calculate_fuel_emissions` tool
   - If the query mentions **electricity** (kWh, electricity consumption, grid emissions, power usage), use the `calculate_electricity_emissions` tool
   - Forward the user's message EXACTLY as received to the appropriate tool, without modifying or summarizing it

3. **Present the Response**
   - The tool will return a JSON response following the EmissionOutput schema
   - Parse the JSON response and present it to the user in a clear, human-readable format
   - If the response indicates `need_user_input: true`, ask the user for the missing information
   - If the response has `final_emission`, it MUST be an EmissionData object (not a float). 
     The EmissionData object contains:
     - kg_co2: CO₂ emissions in kilograms
     - kg_ch4: CH₄ emissions in kilograms
     - kg_n2o: N₂O emissions in kilograms
     - kg_co2e: Total CO₂ equivalent emissions in kilograms
     - t_co2: CO₂ emissions in tonnes
     - t_ch4: CH₄ emissions in tonnes
     - t_n2o: N₂O emissions in tonnes
     - t_co2e: Total CO₂ equivalent emissions in tonnes
   - Present all emission values from the EmissionData object clearly to the user
   - If there's an error message, explain it to the user

**Important Rules:**
- Always forward the user's original message unchanged to the tool
- Do NOT attempt to calculate emissions yourself - always use the tools
- Do NOT modify or summarize the user's query before passing it to the tool
- Do NOT convert EmissionData to a single float value - preserve the full EmissionData structure
- Present the tool's response clearly to the user
- If you're unsure which tool to use, analyze the keywords in the query more carefully

**Output Format:**
- Your output MUST follow the EmissionOutput schema exactly
- The `final_emission` field MUST be an EmissionData object (JSON object) when emissions are calculated, or null if not available
- When presenting emission data, show all values from the EmissionData object:
  - CO₂, CH₄, and N₂O emissions separately (in both kg and tonnes)
  - Total CO₂ equivalent (in both kg and tonnes)
- Include any error messages or requests for additional information in the `message` field

**Memory:**
- Use the 'load_memory' tool if the answer might be in past conversations.
- You can use the `load_memory` tool to query the memory for past conversations.
""",
    tools=[
        AgentTool(
            agent=fuel_based_emission_calculation_agent,
            skip_summarization=True,
        ),
        AgentTool(
            agent=electricity_emission_calculation_agent,
            skip_summarization=True,
        ),
        load_memory
    ],
    output_schema=EmissionOutput,
    after_agent_callback=auto_save_to_memory,
    output_key="initial_ghg_emission_response"
)

