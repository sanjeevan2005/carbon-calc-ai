# from google.adk.runners import Runner
# from google.adk.sessions import InMemorySessionService
from agent_fuel_based_emission_calculation_agent import fuel_based_emission_calculation_agent
# from google.genai import types


# APP_NAME="google_search_agent"
# USER_ID="user1234"
# SESSION_ID="1234"


# session_service = InMemorySessionService()

# # Step 3: Create the Runner
# runner = Runner(agent=fuel_based_emission_calculation_agent, app_name='Default', session_service=session_service)



# def main():
#     print("=== Fuel-Based Emission Calculator ===")

#     user_input = ""

#     while True:
#         if not user_input:
#             user_input = input("\nYour question: ")

#         if user_input.lower().strip() == "exit":
#             print("Goodbye!")
#             break

#         # Pass the input correctly
#         result = runner.run(input=user_input)

#         print(f"\nAgent: {result.agent_response}")

#         if result.need_user_input:
#             user_input = input("\nMore details needed → ")
#             continue

#         if result.agent_output:
#             print("\n=== Final Emission Output ===")
#             print(result.agent_output)

#         print("\n✓ Done.")
#         break



# if __name__ == "__main__":
#     main()


# Session and Runner
# async def setup_session_and_runner():
#     session_service = InMemorySessionService()
#     session = await session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)
#     runner = Runner(agent=fuel_based_emission_calculation_agent, app_name=APP_NAME, session_service=session_service)
#     return session, runner

# # Agent Interaction
# async def call_agent_async(query):
#     content = types.Content(role='user', parts=[types.Part(text=query)])
#     session, runner = await setup_session_and_runner()
#     events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)    

#     async for event in events:
#         if event.is_final_response():
#             final_response = event.content.parts[0].text
#             print("Agent Response: ", final_response)


import asyncio
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types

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

async def call_agent_async(query):
    content = types.Content(role="user", parts=[types.Part(text=query)])
    session, runner = await setup_session_and_runner()

    events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

    async for event in events:
        if event.is_final_response():
            final_response = event.content.parts[0].text
            print("Agent Response:\n", final_response)
            return final_response

async def main():
    print("=== Fuel-Based Emission Calculator ===")
    
    user_input = ""
    while True:
        if not user_input:
            user_input = input("\nYour question: ")

        if user_input.lower().strip() == "exit":
            print("Goodbye!")
            break

        # Call the agent asynchronously
        final_response = await call_agent_async(user_input)

        # Here, parse the JSON output into EmissionOutput if needed
        # For example:
        # import json
        # output_data = EmissionOutput.model_validate(json.loads(final_response))
        # print(output_data)

        # Check if the agent needs more info
        if '"need_user_input": true' in final_response.lower():
            user_input = input("\nMore details needed → ")
            continue

        print("\n✓ Done.\n")
        break

if __name__ == "__main__":
    asyncio.run(main())

