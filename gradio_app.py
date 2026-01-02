

import json
import asyncio
import uuid
import warnings

import gradio as gr
import plotly.graph_objects as go
from agents.root_emission_calculation_agent import root_emission_calculation_agent
from google.adk.sessions import BaseSessionService, InMemorySessionService
from google.adk.memory import InMemoryMemoryService # Import MemoryService
from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from utils.sqlite_memory_service import SqliteMemoryService
from google.adk.memory import BaseMemoryService




from google.adk.runners import Runner
from google.genai import types

from data_types.dto import EmissionOutput
from utils.mongo_utils import fetch_emission_metrics
from services.emission_record_service import save_emission_record

APP_NAME = "Default"

# Global runner instance (will be reset per user/session)
runner = None
session_service = None
memory_service = None
current_user_id = None
current_session_id = None

db_path = "emissions_sessions.db"


async def load_memory_into_session(session, memory_service: BaseMemoryService, user_id: str):
    """
    Load recent memories into the session state so agents can access past conversations.
    
    Parameters
    ----------
    session : Session
        The session to load memory into.
    memory_service : BaseMemoryService
        The memory service to retrieve memories from.
    user_id : str
        User ID to load memories for.
    """
    if memory_service is None:
        return
    
    try:
        # Get recent memories for the user
        if hasattr(memory_service, 'get_recent_memories'):
            recent_memories = await memory_service.get_recent_memories(
                app_name=APP_NAME,
                user_id=user_id,
                limit=30  # Load last 30 conversations
            )
            
            # Add memories to session state (session.state is a dict)
            if hasattr(session, 'state') and session.state is not None:
                if isinstance(session.state, dict):
                    session.state['loaded_memories'] = recent_memories
                    print(f"Loaded {len(recent_memories)} memory entries into session state")
                else:
                    # If state is not a dict, try to update it
                    try:
                        if not hasattr(session.state, 'loaded_memories'):
                            session.state.loaded_memories = []
                        session.state.loaded_memories = recent_memories
                        print(f"Loaded {len(recent_memories)} memory entries into session state")
                    except Exception as state_error:
                        print(f"Warning: Could not update session state: {state_error}")
    except Exception as e:
        print(f"Warning: Failed to load memory into session: {e}")
        import traceback
        traceback.print_exc()


async def setup_session_and_runner(session_service: BaseSessionService, memory_service: BaseMemoryService, user_id: str, session_id: str):    
    try:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id
        )
    except:
        session = await session_service.get_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id
        )
    
    # Load memory into the session
    await load_memory_into_session(session, memory_service, user_id)

    # runner = Runner(
    #     agent=root_emission_calculation_agent, 
    #     app_name=APP_NAME, 
    #     session_service=session_service,
    #     memory_service=memory_service,
    # )
    research_app_compacting = App(
        name=APP_NAME,
        root_agent=root_emission_calculation_agent,        
        events_compaction_config=EventsCompactionConfig(
            compaction_interval=10,  # Trigger compaction every 5 invocations
            overlap_size=10,  # Keep 2 previous turn for context
        ),
    )

    runner = Runner(
        app=research_app_compacting,         
        session_service=session_service,
        memory_service=memory_service,
    )
    return session, runner

async def call_agent_async(query: str, runner: Runner,user_id: str, session_id: str) -> EmissionOutput:
    content = types.Content(role="user", parts=[types.Part(text=query)])
    events = runner.run_async(user_id=user_id, session_id=session_id, new_message=content)

    async for event in events:        
        if event.is_final_response():
            parts = getattr(event.content, "parts", None) or []
            text_chunks = [
                part.text for part in parts if hasattr(part, "text") and part.text
            ]

            if not text_chunks:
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

# async def call_agent_async(query: str, runner: Runner, user_id: str, session_id: str) -> EmissionOutput:
#     content = types.Content(role="user", parts=[types.Part(text=query)])
#     events = runner.run_async(user_id=user_id, session_id=session_id, new_message=content)

#     # Suppress warnings about non-text parts (function calls) in the response
#     # We're intentionally only extracting text parts, which is correct behavior
#     with warnings.catch_warnings():
#         warnings.filterwarnings("ignore", message=".*non-text parts.*")
#         warnings.filterwarnings("ignore", message=".*function_call.*")
#         warnings.filterwarnings("ignore", category=UserWarning, module="google.genai")
        
#         async for event in events:
#             if event.is_final_response():
#                 parts = getattr(event.content, "parts", None) or []
#                 # Extract text from parts, handling both text and function_call parts
#                 text_chunks = []
#                 for part in parts:
#                     if hasattr(part, "text") and part.text:
#                         # Ensure text is not None before appending
#                         text = part.text
#                         if text is not None:
#                             text_chunks.append(str(text))
#                     # If there's a function_call, we can log it but continue with text parts
#                     elif hasattr(part, "function_call"):
#                         # Function calls are handled by the agent framework, we just need text response
#                         pass

#                 if not text_chunks:
#                     # Try to get response from state if available
#                     if hasattr(event, 'actions') and hasattr(event.actions, 'state_delta'):
#                         state = event.actions.state_delta
#                         if 'initial_ghg_emission_response' in state:
#                             return EmissionOutput.model_validate(state['initial_ghg_emission_response'])
#                     return EmissionOutput(
#                         final_emission=None,
#                         need_user_input=True,
#                         query=query or "",
#                         message="No response received from agent."
#                     )

#                 final_response = "\n".join(text_chunks).strip() if text_chunks else ""
                
#                 # Try to parse as JSON first
#                 try:
#                     return EmissionOutput.model_validate(json.loads(final_response))
#                 except (json.JSONDecodeError, ValueError):
#                     # If not JSON, try to get from state
#                     if hasattr(event, 'actions') and hasattr(event.actions, 'state_delta'):
#                         state = event.actions.state_delta
#                         if 'initial_ghg_emission_response' in state:
#                             return EmissionOutput.model_validate(state['initial_ghg_emission_response'])
#                     # Return the text response as message
#                     return EmissionOutput(
#                         final_emission=None,
#                         need_user_input=False,
#                         query=query or "",
#                         message=final_response if final_response else "No response received."
#                     )

def format_response(output: EmissionOutput) -> str:
    """Format the EmissionOutput for display in Gradio"""
    if output.need_user_input:
        result = "⚠️ **More Information Needed**\n\n"
        if output.query:
            result += f"**Query:** {output.query}\n\n"
        if output.message:
            result += f"{output.message}\n"
        return result
    elif output.final_emission is not None:
        result = "✅ **Emission Calculation Complete**\n\n"
        result += f"**CO₂ Emissions:** {output.final_emission.kg_co2:.2f} kg CO₂\n"
        result += f"**CH₄ Emissions:** {output.final_emission.kg_ch4:.2f} kg CH₄\n"
        result += f"**N₂O Emissions:** {output.final_emission.kg_n2o:.2f} kg N₂O\n"
        result += f"**Total Emissions:** {output.final_emission.kg_co2e:.2f} kg CO₂e\n\n"
        result += f"**CO₂ Emissions:** {output.final_emission.t_co2:.2f} tonnes CO₂\n"
        result += f"**CH₄ Emissions:** {output.final_emission.t_ch4:.2f} tonnes CH₄\n"
        result += f"**N₂O Emissions:** {output.final_emission.t_n2o:.2f} tonnes N₂O\n"
        result += f"**Total Emissions:** {output.final_emission.t_co2e:.2f} tonnes CO₂e\n\n"
        if output.message:
            result += f"**Details:**\n{output.message}\n"
        return result
    else:
        result = "Information: \n\n"
        message = output.message if output.message is not None else ""
        if message:
            result += f"{message}\n"
        else:
            result += "An error occurred while processing your request.\n"
        return result


def build_emission_chart():
    """
    Generate a grouped bar chart showing tonne-level emissions per source.
    """
    try:
        metrics = fetch_emission_metrics()
    except Exception as exc:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Unable to load data: {exc}",
            showarrow=False,
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
        )
        fig.update_layout(
            title="Emission Sources (error)",
            yaxis_title="Tonnes",
        )
        return fig

    if not metrics:
        fig = go.Figure()
        fig.add_annotation(
            text="No emission records available yet.",
            showarrow=False,
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
        )
        fig.update_layout(
            title="Emission Sources",
            yaxis_title="Tonnes",
        )
        return fig

    categories = [record["emission_source"] for record in metrics]
    t_co2 = [float(record.get("t_co2", 0) or 0) for record in metrics]
    t_ch4 = [float(record.get("t_ch4", 0) or 0) for record in metrics]
    t_n2o = [float(record.get("t_n2o", 0) or 0) for record in metrics]
    t_co2e = [float(record.get("t_co2e", 0) or 0) for record in metrics]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="t_CO₂", x=categories, y=t_co2, marker_color="#2E86AB"))
    fig.add_trace(go.Bar(name="t_CH₄", x=categories, y=t_ch4, marker_color="#9C27B0"))
    fig.add_trace(go.Bar(name="t_N₂O", x=categories, y=t_n2o, marker_color="#FF7043"))
    fig.add_trace(go.Bar(name="t_CO₂e", x=categories, y=t_co2e, marker_color="#26A69A"))

    fig.update_layout(
        barmode="group",
        title="Emission Tonnes by Source",
        xaxis_title="Emission Source",
        yaxis_title="Tonnes",
        legend_title="Metric",
        template="plotly_white",
        height=450,
    )
    return fig

async def ensure_memory_service_initialized(user_id: str):
    """
    Ensure memory service is initialized for the user so agents can access it.
    The memory service is already passed to the Runner, and agents can use
    the load_memory tool to search past conversations.
    
    Parameters
    ----------
    user_id : str
        User ID to initialize memory service for.
    """
    global memory_service
    
    if memory_service is None:
        memory_service = SqliteMemoryService(db_path=db_path)
        print(f"Memory service initialized for user: {user_id}")

async def process_query(query: str, history: list, user_id: str, session_id: str) -> tuple:
    """Process user query and return response"""
    global runner, session_service, memory_service, current_user_id, current_session_id
    
    if not query or not query.strip():
        return history, ""
    
    # Reset runner if user_id or session_id changed (new session)
    if (runner is None or 
        current_user_id != user_id or 
        current_session_id != session_id):
        # session_service = InMemorySessionService()
        session_service = SqliteSessionService(db_path=db_path)
        # Use SQLite memory service instead of in-memory
        memory_service = SqliteMemoryService(db_path=db_path)
        _, runner = await setup_session_and_runner(session_service, memory_service, user_id, session_id)
        current_user_id = user_id
        current_session_id = session_id
    
    try:
        # Call the agent
        response = await call_agent_async(query, runner, user_id, session_id)
    
        # Save session to memory after agent response
        if memory_service is not None:
            try:
                session = await session_service.get_session(
                    app_name=APP_NAME, user_id=user_id, session_id=session_id
                )
                await memory_service.add_session_to_memory(session)
            except Exception as mem_error:
                # Log but don't fail if memory save fails
                print(f"Warning: Failed to save to memory: {mem_error}")
        
        if response.final_emission is not None:
            try:
                save_success = await save_emission_record(
                    response, 
                    query, 
                    session_service,
                    memory_service,
                    APP_NAME,
                    user_id,
                    session_id
                )
                if save_success:
                    print("Emission record saved successfully to database.")
                else:
                    print("Warning: Failed to save emission record to database.")
            except Exception as e:
                print(f"Error during emission record saving: {e}")
        
        # Format the response
        formatted_response = format_response(response)
        
        # Add user message and bot response to history in Gradio's expected format
        # Format: list of dicts with 'role' and 'content' keys
        history.append({"role": "user", "content": query})
        history.append({"role": "assistant", "content": formatted_response})
        
        return history, ""
    except Exception as e:
        error_msg = f"❌ **Error**\n\nAn error occurred: {str(e)}"
        history.append({"role": "user", "content": query})
        history.append({"role": "assistant", "content": error_msg})
        return history, ""

# Gradio supports async functions directly, so we can use process_query directly

def create_gradio_interface():
    """Create and launch the Gradio interface"""
    
    with gr.Blocks(title="GHG Emission Calculator") as demo:
        # State to store user_id and session_id
        state = gr.State(value={"user_id": None, "session_id": None, "logged_in": False})
        
        # Login interface (shown first)
        with gr.Column(visible=True) as login_interface:
            gr.Markdown(
                """
                # 🌍 GHG Emission Calculator
                
                Welcome! Please enter your name to start calculating greenhouse gas emissions.
                """
            )
            name_input = gr.Textbox(
                label="Your Name",
                placeholder="Enter your name here...",
                container=True
            )
            login_btn = gr.Button("Start Chat", variant="primary")
            login_error = gr.Markdown(visible=False)
        
        # Main chat interface (shown after login)
        with gr.Column(visible=False) as chat_interface:
            gr.Markdown(
                """
                # 🌍 GHG Emission Calculator
                
                Calculate greenhouse gas emissions from **fuel consumption** or **electricity usage**.
                
                **Examples:**
                - "I use 50 liters of diesel per day"
                - "My monthly electricity consumption is 300 kWh in Japan for 2022"
                - "Calculate emissions for 100 liters of petrol"
                
                Just describe your fuel or electricity usage, and I'll calculate the emissions for you!
                """
            )

            # Two-column layout: Chat on left, Chart on right
            with gr.Row():
                with gr.Column(scale=1):
                    chatbot = gr.Chatbot(
                        label="Conversation",
                        height=500,
                        type="messages"
                    )
                    
                    with gr.Row():
                        msg = gr.Textbox(
                            label="Your Question",
                            placeholder="Enter your query here...",
                            scale=4,
                            container=False
                        )
                        submit_btn = gr.Button("Submit", variant="primary", scale=1)
                        clear_btn = gr.Button("Clear", scale=1)
                    
                    gr.Examples(
                        examples=[
                            "I use 50 liters of diesel per day. Calculate annual emissions.",
                            "My monthly electricity consumption is 300 kWh in Japan for 2022",
                            "Calculate emissions for 100 liters of petrol",
                            "I run a small delivery fleet of 12 diesel vans. Each travels average 50km per day. Estimate annual emissions.",
                            "Estimate annual emissions for 120 kWh monthly electricity consumption in USA for 2022"
                        ],
                        inputs=msg
                    )
                
                with gr.Column(scale=1):
                    gr.Markdown("## 📊 Live Emission Dashboard")
                    live_chart = gr.Plot(
                        label="Emission Source Comparison (tonnes)",
                    )
                    gr.Markdown("Chart refreshes automatically when new records are stored.")
            
            refresh_timer = gr.Timer(10, active=True)
            refresh_timer.tick(build_emission_chart, None, live_chart)
            demo.load(build_emission_chart, None, live_chart)
        
        async def handle_login(name, current_state):
            """Handle user login and generate new session"""
            if not name or not name.strip():
                return (
                    gr.update(visible=True),  # login_interface
                    gr.update(visible=False),  # chat_interface
                    gr.update(visible=True, value="⚠️ Please enter your name."),  # login_error
                    current_state  # state
                )
            
            # Generate new session ID
            user_id = name.strip()
            session_id = f"session_{uuid.uuid4().hex[:8]}"
            # session_id = user_id
            
            new_state = {
                "user_id": user_id,
                "session_id": session_id,
                "logged_in": True
            }
            
            # Initialize memory service so agents can access past conversations
            await ensure_memory_service_initialized(user_id)
            
            return (
                gr.update(visible=False),  # login_interface
                gr.update(visible=True),  # chat_interface
                gr.update(visible=False),  # login_error
                new_state  # state
            )
        
        async def generate_new_session(current_state):
            """Generate a new session ID when page loads/reloads and initialize memory"""
            if current_state and current_state.get("logged_in"):
                # Generate new session ID but keep user_id
                user_id = current_state["user_id"]
                new_state = {
                    "user_id": user_id,
                    "session_id": f"session_{uuid.uuid4().hex[:8]}",
                    "logged_in": True
                }
                # Initialize memory service so agents can access past conversations
                await ensure_memory_service_initialized(user_id)
                return new_state
            return current_state
        
        async def respond(message, history, current_state):
            """Handle user message and get bot response"""
            if not message or not message.strip():
                return history, ""
            
            if not current_state or not current_state.get("logged_in"):
                return history, ""
            
            user_id = current_state["user_id"]
            session_id = current_state["session_id"]
            
            # Get bot response (process_query will add both user message and response)
            updated_history, _ = await process_query(message, history, user_id, session_id)
            return updated_history, ""
        
        # Login button handler
        login_btn.click(
            handle_login,
            inputs=[name_input, state],
            outputs=[login_interface, chat_interface, login_error, state]
        )
        
        # Enter key on name input
        name_input.submit(
            handle_login,
            inputs=[name_input, state],
            outputs=[login_interface, chat_interface, login_error, state]
        )
        
        # Chat handlers
        msg.submit(respond, [msg, chatbot, state], [chatbot, msg])
        submit_btn.click(respond, [msg, chatbot, state], [chatbot, msg])
        clear_btn.click(lambda: ([], ""), None, [chatbot, msg], queue=False)
        
        # Generate new session on page load and initialize memory
        demo.load(generate_new_session, inputs=[state], outputs=[state])
    
    return demo

if __name__ == "__main__":
    demo = create_gradio_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )

