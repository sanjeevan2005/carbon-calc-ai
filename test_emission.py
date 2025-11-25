

import json
from agents.root_emission_calculation_agent import root_emission_calculation_agent

import asyncio
from google.adk.sessions import BaseSessionService, InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.genai import types

from data_types.dto import EmissionOutput

APP_NAME = "Default"
USER_ID = "user_1"
SESSION_ID = "session_1"



async def setup_session_and_runner(session_service: BaseSessionService):    
    try:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
        )
    except:
        session = await session_service.get_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
        )

    runner = Runner(
        agent=root_emission_calculation_agent, 
        app_name=APP_NAME, 
        session_service=session_service,
        # memory_service=memory_service,
    )
    return session, runner

async def call_agent_async(query: str, runner: Runner) -> EmissionOutput:
    content = types.Content(role="user", parts=[types.Part(text=query)])
    events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

    async for event in events:
        if event.is_final_response():
            parts = getattr(event.content, "parts", None) or []
            text_chunks = [
                part.text for part in parts if hasattr(part, "text") and part.text
            ]

            if not text_chunks:
                print("Agent Response contained non-text parts only.")
                # Try to get response from state if available
                if hasattr(event, 'actions') and hasattr(event.actions, 'state_delta'):
                    state = event.actions.state_delta
                    if 'initial_ghg_emission_response' in state:
                        return EmissionOutput.model_validate(state['initial_ghg_emission_response'])
                return EmissionOutput(
                    final_emission=None,
                    need_user_input=True,
                    query=query,
                    message="No response received from agent."
                )

            final_response = "\n".join(text_chunks).strip()
            print("Agent Response:\n", final_response)
            
            # Try to parse as JSON first
            try:
                return EmissionOutput.model_validate(json.loads(final_response))
            except (json.JSONDecodeError, ValueError):
                # If not JSON, try to get from state
                if hasattr(event, 'actions') and hasattr(event.actions, 'state_delta'):
                    state = event.actions.state_delta
                    if 'initial_ghg_emission_response' in state:
                        return EmissionOutput.model_validate(state['initial_ghg_emission_response'])
                # Return the text response as message
                return EmissionOutput(
                    final_emission=None,
                    need_user_input=False,
                    query=query,
                    message=final_response
                )

async def main():
    print("=== GHG Emission Calculator ===")
    print("I can help you calculate emissions from fuel consumption or electricity usage.")
    print("Just describe what you need, and I'll route it to the right calculator.\n")
    
    session_service = InMemorySessionService()
    session, runner = await setup_session_and_runner(session_service)

    user_input = ""
    while True:
        if not user_input:
            user_input = input("Your question: ")

        if user_input.lower().strip() == "exit":
            print("Goodbye!")
            break

        # Call the root agent asynchronously
        final_response = await call_agent_async(user_input, runner)

        # Check if the agent needs more info
        if final_response.need_user_input:
            print(f"\n⚠️  More details needed:")
            if final_response.query:
                print(f"   Query: {final_response.query}")
            if final_response.message:
                print(f"   {final_response.message}")
            user_input = input("\nYour response: ")
            continue
        elif final_response.final_emission is not None:
            print(f"\n✅ Final emission: {final_response.final_emission} kg CO₂e")
            if final_response.message:
                print(f"   {final_response.message}")
            print("\n✓ Done.\n")
            break
        else:
            if final_response.message:
                print(f"\n❌ Error: {final_response.message}")
            else:
                print("\n❌ An error occurred.")
            print("\n✓ Done.\n")
            break

if __name__ == "__main__":
    asyncio.run(main())


