# GHG Emission Calculator

A web-based application for calculating greenhouse gas emissions from fuel consumption or electricity usage, powered by Google ADK agents and Gradio.

## Features

- **Fuel-based emissions**: Calculate emissions from diesel, petrol, gasoline, LPG, CNG, coal, biodiesel, and ethanol
- **Electricity-based emissions**: Calculate emissions from electricity consumption using grid emission factors
- **Intelligent routing**: Automatically routes queries to the appropriate specialized agent
- **Interactive web interface**: User-friendly Gradio chat interface

## Installation

### Prerequisites

- Python 3.13 or higher
- Google API key (set as environment variable `GOOGLE_API_KEY`)

### Install Dependencies

```bash
pip install -r requirements.txt
```

## How to Run

### 1. Set up your Google API key

```bash
export GOOGLE_API_KEY="your-api-key-here"
```

### 2. Run the Gradio app

```bash
python gradio_app.py
```

### 3. Open your browser

The app will launch at `http://localhost:7860`

You'll see a web interface with a chat interface where you can ask questions about emissions calculations.

## Usage Examples

- "I use 50 liters of diesel per day. Calculate annual emissions."
- "My monthly electricity consumption is 300 kWh in Japan for 2022"
- "Calculate emissions for 100 liters of petrol"
- "I run a small delivery fleet of 12 diesel vans. Each travels average 50km per day. Estimate annual emissions."

## Architecture

### System Overview

The application follows a multi-agent architecture using Google ADK:

```
User Query
    ↓
Root Agent (Router)
    ↓
┌─────────────┬─────────────┬──────────────┐
│             │             │              │
Fuel Agent   Electricity   Record Saving  Memory
             Agent         Agent          Tool
    ↓             ↓              ↓
Tools          Tools         Tools
```

### Agent Layer

#### 1. Root Emission Calculation Agent
- **File**: `agents/root_emission_calculation_agent.py`
- **Purpose**: Intelligent router that analyzes queries and delegates to specialized agents
- **Capabilities**:
  - Routes to fuel or electricity agents based on query content
  - Has access to `load_memory` tool for searching past conversations
  - Handles user information queries (name, past calculations)
- **Tools Used**: `load_memory` (from google.adk.tools)

#### 2. Fuel-based Emission Calculation Agent
- **File**: `agents/agent_fuel_based_emission_calculation_agent.py`
- **Purpose**: Specialized agent for fuel consumption calculations
- **Capabilities**:
  - Extracts fuel type and consumption amount
  - Retrieves fuel emission factors
  - Calculates emissions using tools
- **Tools Used**: 
  - `get_fuel_factor` (from `tools/tool_get_fuel_factor.py`)
  - `calculate_emissions_by_fuel_consumed` (from `tools/tool_calculate_emissions_by_fuel_consumed.py`)

#### 3. Electricity Emission Calculation Agent
- **File**: `agents/agent_electricity_emission_calculation_agent.py`
- **Purpose**: Specialized agent for electricity calculations
- **Capabilities**:
  - Extracts country, year, and consumption
  - Retrieves grid emission factors
  - Calculates electricity-based emissions
- **Tools Used**:
  - `get_grid_factors` (from `tools/tool_get_grid_factors.py`)
  - `calculate_electricity_emission` (from `tools/tool_calculate_electricity_emission.py`)

#### 4. Emission Record Saving Agent
- **File**: `agents/emission_record_saving_agent.py`
- **Purpose**: Handles saving emission records to database
- **Capabilities**:
  - Uses `load_memory` tool to access conversation history
  - Identifies emission source from conversation context (e.g., "mobile_combustion_road_diesel", "electricity_grid")
  - Uses `emission_record_save` tool to persist records
  - Returns structured response with success status and record ID
- **Tools Used**:
  - `load_memory` (from google.adk.tools)
  - `emission_record_save` (from `tools/tool_save_emission_record.py`)

### Tool Layer

All tools are implemented as functions that can be called by agents:

#### Emission Calculation Tools

1. **`tool_get_fuel_factor.py`** - `get_fuel_factor(fuel: str)`
   - **Purpose**: Retrieves emission factors (CO₂, CH₄, N₂O) for fuel types
   - **Returns**: `FuelFactorResponse` with fuel-specific data
   - **Used By**: Fuel-based Emission Calculation Agent

2. **`tool_get_grid_factors.py`** - `get_grid_factors(country: str, year: int)`
   - **Purpose**: Retrieves grid emission factors by country and year
   - **Returns**: `GridEmissionFactorResponse` with country-specific data
   - **Used By**: Electricity Emission Calculation Agent

3. **`tool_calculate_emissions_by_fuel_consumed.py`** - `calculate_emissions_by_fuel_consumed(fuel_consumption_liters: float, fuel_factor: FuelFactor)`
   - **Purpose**: Calculates emissions from fuel consumption using fuel factors
   - **Returns**: `EmissionCalculationResponse` with all emission metrics
   - **Used By**: Fuel-based Emission Calculation Agent

4. **`tool_calculate_electricity_emission.py`** - `calculate_electricity_emission(electricity_consumption: float, grid_electricity_emission_factor: float)`
   - **Purpose**: Calculates emissions from electricity consumption using grid factors
   - **Returns**: `EmissionCalculationResponse` with all emission metrics
   - **Used By**: Electricity Emission Calculation Agent

#### Data Storage Tools

5. **`tool_save_emission_record.py`** - `emission_record_save(emission_response: dict, emission_source: str)`
   - **Purpose**: Saves emission records to MongoDB
   - **Functionality**: Creates `EmissionRecord` from `EmissionOutput` and source identifier
   - **Returns**: Success message with MongoDB document ID
   - **Used By**: Emission Record Saving Agent

#### Memory Tools

6. **`load_memory`** (from `google.adk.tools`)
   - **Purpose**: Searches past conversations stored in memory
   - **Functionality**: Takes query string and returns matching memory entries
   - **Used By**: Root Emission Calculation Agent, Emission Record Saving Agent

### Tool-to-Agent Mapping

| Tool | Used By | Purpose |
|------|---------|---------|
| `load_memory` | Root Agent, Record Saving Agent | Search past conversations |
| `get_fuel_factor` | Fuel Agent | Get fuel emission factors |
| `calculate_emissions_by_fuel_consumed` | Fuel Agent | Calculate fuel emissions |
| `get_grid_factors` | Electricity Agent | Get grid emission factors |
| `calculate_electricity_emission` | Electricity Agent | Calculate electricity emissions |
| `emission_record_save` | Record Saving Agent | Save records to MongoDB |

### Data Flow

1. **User Query Flow**:
   ```
   User Input → Gradio App → Root Agent → Specialized Agent → Tools → Response
   ```

2. **Emission Record Saving Flow**:
   ```
   Calculation → Emission Output → Record Service → Record Saving Agent
   → load_memory (context) → emission_record_save → MongoDB
   ```

3. **Memory Flow**:
   ```
   Conversation → Session Save → Memory Service → SQLite DB
   Query → Memory Search → Past Conversations → Agent Context
   ```

## Project Structure

```
.
├── agents/
│   ├── root_emission_calculation_agent.py
│   ├── agent_fuel_based_emission_calculation_agent.py
│   ├── agent_electricity_emission_calculation_agent.py
│   └── emission_record_saving_agent.py
├── tools/
│   ├── tool_get_fuel_factor.py
│   ├── tool_get_grid_factors.py
│   ├── tool_calculate_emissions_by_fuel_consumed.py
│   ├── tool_calculate_electricity_emission.py
│   └── tool_save_emission_record.py
├── data/
│   ├── data.py
│   └── script.py
├── data_types/
│   └── dto.py
├── services/
│   └── emission_record_service.py
├── utils/
│   ├── mongo_utils.py
│   ├── sqlite_memory_service.py
│   └── utils.py
├── config/
│   └── retry_config.py
├── gradio_app.py
├── test_emission.py
├── requirements.txt
└── emissions_sessions.db (auto-created)
```

## License

This project is part of the Google AI Capstone Project.
