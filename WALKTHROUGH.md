# GHG Emission Calculator - Codebase Walkthrough

A complete breakdown of the multi-agent AI system for calculating greenhouse gas emissions.

---

## Architecture Overview

```mermaid
flowchart TD
    User[👤 User] --> Gradio[gradio_app.py]
    Gradio --> Root[Root Agent]
    Root --> Fuel[Fuel Agent]
    Root --> Elec[Electricity Agent]
    Root --> Memory[load_memory]
    
    Fuel --> GetFuel[get_fuel_factor]
    Fuel --> CalcFuel[calculate_emissions_by_fuel_consumed]
    
    Elec --> GetGrid[get_grid_factors]
    Elec --> CalcElec[calculate_electricity_emission]
    
    Gradio --> RecordSvc[Emission Record Service]
    RecordSvc --> SaveAgent[Record Saving Agent]
    SaveAgent --> SaveTool[emission_record_save]
    SaveTool --> MongoDB[(MongoDB)]
    
    Gradio --> Chart[Plotly Chart]
    Chart --> MongoDB
```

---

## File-by-File Breakdown

### Entry Point

#### `gradio_app.py` (576 lines)
Main application entry point with Gradio web interface.

| Function | Purpose |
|----------|---------|
| `create_gradio_interface()` | Builds the UI with login, chat, and dashboard |
| `process_query()` | Main handler: calls agent, saves to memory & MongoDB |
| `call_agent_async()` | Runs the root agent and parses `EmissionOutput` response |
| `format_response()` | Formats emission data for display |
| `build_emission_chart()` | Fetches MongoDB data and renders Plotly grouped bar chart |
| `setup_session_and_runner()` | Creates ADK Runner with session/memory services |

**Key Features:**
- Login to track user sessions
- SQLite for session/memory persistence
- Auto-refresh dashboard every 10 seconds
- Event compaction (every 10 invocations, keeps 10 overlap)

---

### Agents

#### `agents/root_emission_calculation_agent.py`
The **orchestrator** that routes queries to specialized agents.

```python
tools=[
    AgentTool(agent=fuel_based_emission_calculation_agent),
    AgentTool(agent=electricity_emission_calculation_agent),
    load_memory  # For accessing past conversations
]
```

**Routing Logic:**
- Fuel keywords (diesel, petrol, liters) → Fuel Agent
- Electricity keywords (kWh, grid, power) → Electricity Agent
- Memory queries (past calculations, "what's my name") → `load_memory` tool

---

#### `agents/agent_fuel_based_emission_calculation_agent.py`
Calculates emissions from **fuel consumption**.

**Workflow:**
1. Extract fuel type + liters from query
2. Call `get_fuel_factor()` → retrieves CO₂, CH₄, N₂O factors
3. Call `calculate_emissions_by_fuel_consumed()` → computes emissions
4. Return `EmissionOutput` with all values

---

#### `agents/agent_electricity_emission_calculation_agent.py`
Calculates emissions from **electricity usage**.

**Workflow:**
1. Extract country, year, kWh from query
2. Call `get_grid_factors()` → retrieves country-specific grid factor
3. Call `calculate_electricity_emission()` → computes kg CO₂e
4. Return `EmissionOutput`

---

#### `agents/emission_record_saving_agent.py`
Saves emission records to MongoDB with proper source identification.

**Workflow:**
1. Use `load_memory` to access conversation context
2. Identify emission source (e.g., `mobile_combustion_road_diesel`)
3. Call `emission_record_save()` to persist to MongoDB

---

### Tools

| Tool | File | Purpose |
|------|------|---------|
| `get_fuel_factor` | `tools/tool_get_fuel_factor.py` | Look up emission factors for a fuel type |
| `calculate_emissions_by_fuel_consumed` | `tools/tool_calculate_emissions_by_fuel_consumed.py` | Calculate CO₂e using fuel factor + GWP values |
| `get_grid_factors` | `tools/tool_get_grid_factors.py` | Look up grid emission factors by country/year |
| `calculate_electricity_emission` | `tools/tool_calculate_electricity_emission.py` | Calculate CO₂e from kWh × grid factor |
| `emission_record_save` | `tools/tool_save_emission_record.py` | Persist EmissionRecord to MongoDB |

---

### Data Layer

#### `data/data.py`
Static emission factor data stored as Pandas DataFrames:

1. **`fuel_factors`** - 17 fuel types with CO₂, CH₄, N₂O factors, density, NCV
2. **`grid_emission_factors`** - 12 countries × year 2022
3. **`gwp_values`** - Global Warming Potentials (CO₂=1, CH₄=25, N₂O=298)

#### `data_types/dto.py`
Pydantic models for type safety:

| Model | Purpose |
|-------|---------|
| `FuelEnum` | Valid fuel types (diesel, petrol, lpg, etc.) |
| `CountryEnum` | Valid countries (usa, india, uk, etc.) |
| `FuelFactor` | Fuel emission factor data |
| `EmissionData` | Calculated emissions (kg + tonnes for CO₂, CH₄, N₂O, CO₂e) |
| `EmissionOutput` | Final agent response schema |
| `EmissionRecord` | MongoDB document structure |

---

### Utilities

#### `utils/mongo_utils.py`
MongoDB operations:
- `save_emission_record_in_database()` - Insert emission record
- `fetch_emission_metrics()` - Aggregation pipeline for dashboard chart

#### `utils/sqlite_memory_service.py`
Custom memory service using SQLite for conversation persistence.

#### `utils/utils.py`
- `get_gwp_value()` - Get Global Warming Potential for a gas
- `auto_save_to_memory()` - Callback to save sessions after agent turns

---

### Services

#### `services/emission_record_service.py`
Orchestrates the record-saving flow:
1. Creates a Runner for the saving agent
2. Passes emission output + query context
3. Invokes agent to identify source and save

---

## Data Flow

```
User: "I use 50 liters of diesel per day"
         ↓
    gradio_app.py → process_query()
         ↓
    Root Agent (routes to fuel agent)
         ↓
    Fuel Agent:
      1. get_fuel_factor("diesel") → FuelFactor
      2. calculate_emissions_by_fuel_consumed(50, factor) → EmissionData
         ↓
    EmissionOutput returned
         ↓
    emission_record_service.save_emission_record()
         ↓
    Record Saving Agent:
      1. load_memory() → conversation context
      2. emission_record_save() → MongoDB insert
         ↓
    Dashboard refreshes with new data
```

---

## Key Technologies

| Component | Technology |
|-----------|------------|
| AI Framework | Google ADK (Agent Development Kit) |
| LLM | Gemini 2.5 Flash |
| Web UI | Gradio |
| Database | MongoDB |
| Session Storage | SQLite |
| Visualization | Plotly |
| Data Validation | Pydantic |
| Data Processing | Pandas |

---

## How to Run

```bash
# Set API key
export GOOGLE_API_KEY="your-key"

# Install dependencies
pip install -r requirements.txt

# Start MongoDB (Docker)
docker run -d -p 27017:27017 --name mongodb -e MONGO_INITDB_ROOT_USERNAME=root -e MONGO_INITDB_ROOT_PASSWORD=example mongo:latest

# Run app
python gradio_app.py
```

Access at: http://localhost:7860
