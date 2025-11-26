

from config.retry_config import retry_config
from data_types.dto import EmissionOutput

from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools.agent_tool import AgentTool

record_emission_agent = LlmAgent(
    name="root_emission_calculation_agent",
    model=Gemini(model="gemini-2.5-flash", retry_options=retry_config),
    instruction="""

""",
    tools=[],
)



def save_emission_output_to_log(emission_output: EmissionOutput):
  print("Emission Output::::::::::::::")
  print(emission_output)
  print("Emission Output::::::::::::::")