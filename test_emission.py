

import json
from agent_electricity_emission_calculation_agent import electricity_emission_calculation_agent
from agent_fuel_based_emission_calculation_agent import fuel_based_emission_calculation_agent

import asyncio
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types

from dto import EmissionOutput

APP_NAME = "Default"
USER_ID = "user_1"
SESSION_ID = "session_1"

async def setup_session_and_runner():
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )
    runner = Runner(agent=fuel_based_emission_calculation_agent, app_name=APP_NAME, session_service=session_service)
    return session, runner

async def setup_session_and_runner_electricity():
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )
    runner = Runner(agent=electricity_emission_calculation_agent, app_name=APP_NAME, session_service=session_service)
    return session, runner

async def call_agent_async(query: str, source: str) -> EmissionOutput:
    content = types.Content(role="user", parts=[types.Part(text=query)])

    if source == "fuel":
        session, runner = await setup_session_and_runner()
    elif source == "electricity":
        session, runner = await setup_session_and_runner_electricity()
    
    if not runner:
        raise ValueError(f"Invalid source: {source}")

    events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

    async for event in events:
        if event.is_final_response():
            parts = getattr(event.content, "parts", None) or []
            text_chunks = [
                part.text for part in parts if hasattr(part, "text") and part.text
            ]

            if not text_chunks:
                print("Agent Response contained non-text parts only.")
                return ""

            final_response = "\n".join(text_chunks).strip()
            print("Agent Response:\n", final_response)
            return EmissionOutput.model_validate(json.loads(final_response))

async def main_fuel_emission():
    print("=== Fuel-Based Emission Calculator ===")
    
    user_input = ""
    while True:
        if not user_input:
            user_input = input("\nYour question: ")

        if user_input.lower().strip() == "exit":
            print("Goodbye!")
            break

        # Call the agent asynchronously
        final_response = await call_agent_async(user_input, "fuel")

        # Check if the agent needs more info
        if final_response.need_user_input:
            print(f"\nMore details needed → {final_response.query}:{final_response.message}")
            user_input = input("\nYour response: ")
            continue
        elif final_response.final_emission:
            print(f"\nFinal emission: {final_response.final_emission}")
            break
        else:
            print(f"\nError: {final_response.message}")
            break


async def main_electricity_emission():
    print("=== Electricity-Based Emission Calculator ===")
    
    user_input = ""
    while True:
        if not user_input:
            user_input = input("\nYour question: ")

        if user_input.lower().strip() == "exit":
            print("Goodbye!")
            break

        # Call the agent asynchronously
        final_response = await call_agent_async(user_input, "electricity")

        # Check if the agent needs more info
        if final_response.need_user_input:
            print(f"\nMore details needed → {final_response.query}:{final_response.message}")
            user_input = input("\nYour response: ")
            continue
        elif final_response.final_emission:
            print(f"\nFinal emission: {final_response.final_emission}")
            break
        else:
            print(f"\nError: {final_response.message}")
            break

        print("\n✓ Done.\n")
        break

if __name__ == "__main__":
    # asyncio.run(main_fuel_emission())
    asyncio.run(main_electricity_emission())

