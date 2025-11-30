# GHG Emission Calculator

A web-based application for calculating greenhouse gas emissions from fuel consumption or electricity usage, powered by Google ADK agents and Gradio.

---

## Problem Statement

### The Challenge

Organizations and individuals need to calculate their greenhouse gas (GHG) emissions to:
- Comply with environmental regulations
- Track carbon footprint for sustainability reporting
- Make informed decisions about reducing emissions
- Meet corporate social responsibility goals

However, calculating emissions accurately is complex because:

1. **Multiple Emission Sources**: Emissions can come from various sources:
   - Fuel consumption (diesel, petrol, gasoline, LPG, CNG, coal, etc.)
   - Electricity consumption (varies by country and year due to grid mix)

2. **Complex Calculations**: 
   - Different fuels have different emission factors (CO₂, CH₄, N₂O)
   - Electricity grid factors vary by country and year
   - Calculations require Global Warming Potential (GWP) conversions
   - Results need to be presented in multiple units (kg and tonnes)

3. **Data Management**:
   - Need to store historical emission records
   - Aggregate emissions by source for reporting
   - Track emissions over time

4. **User Experience**:
   - Users may not know exact technical details
   - Need natural language interface for queries
   - Should handle incomplete information gracefully

### Requirements

- Support both fuel-based and electricity-based emission calculations
- Use standardized emission factors (IPCC guidelines)
- Provide accurate calculations with proper unit conversions
- Store emission records for historical tracking
- Offer an intuitive, conversational interface
- Handle ambiguous or incomplete user queries

---

## Solution Overview

### What We Built

A **multi-agent AI system** powered by Google's Agent Development Kit (ADK) that:

1. **Intelligently Routes Queries**: A root agent analyzes user queries and routes them to specialized agents
2. **Calculates Emissions Accurately**: Uses standardized emission factors and proper calculation methods
3. **Stores Results**: Automatically saves emission records to MongoDB for tracking and reporting
4. **Provides Visualizations**: Real-time dashboard showing aggregated emissions by source
5. **Offers Natural Language Interface**: Users can ask questions in plain English

> **Note**: This system currently implements two emission sources (fuel-based and electricity-based) for demonstration purposes. The architecture is designed to be extensible, allowing additional emission sources (e.g., waste management, industrial processes, agriculture) to be added in the future by creating new specialized agents and tools following the same pattern.

### Key Features

- ✅ **Dual Calculation Modes**: Fuel-based and electricity-based emissions
- ✅ **Multi-Agent Architecture**: Specialized agents for different calculation types
- ✅ **Intelligent Routing**: Automatic query classification and routing
- ✅ **Data Persistence**: MongoDB storage for historical records
- ✅ **Live Dashboard**: Real-time visualization of emission metrics
- ✅ **Conversational Interface**: Natural language query processing
- ✅ **Error Handling**: Graceful handling of missing or invalid inputs
- ✅ **Memory Management**: Conversation history tracking for context

---

## Architecture

### System Architecture Diagram

```mermaid
graph TB
    subgraph UI["User Interface - Gradio Web Application"]
        Chat["Chat Interface"]
        Dashboard["Live Dashboard"]
        Examples["Example Queries"]
    end
    
    subgraph ADK["Google ADK Runner"]
        Session["Session Service"]
        Memory["Memory Service"]
        Orchestrator["Agent Orchestration"]
    end
    
    subgraph Root["Root Emission Calculation Agent"]
        Analyze["Analyzes user query"]
        Route["Routes to specialized agent"]
        LoadMem["Uses load_memory tool"]
    end
    
    subgraph FuelAgent["Fuel-Based Emission Calculation Agent"]
        FuelExtract["Extracts fuel type and consumption"]
        FuelGet["Gets fuel factors"]
        FuelCalc["Calculates emissions"]
    end
    
    subgraph ElecAgent["Electricity Emission Calculation Agent"]
        ElecExtract["Extracts country year kWh"]
        ElecGet["Gets grid factors"]
        ElecCalc["Calculates emissions"]
    end
    
    subgraph Tools["Tools Layer"]
        GetFuel["get_fuel_factor"]
        GetGrid["get_grid_factors"]
        CalcEmissions["calculate_emissions"]
    end
    
    subgraph Data["Data Layer"]
        FuelData["Fuel Factors - Pandas DF"]
        GridData["Grid Factors - Pandas DF"]
        GWPData["GWP Values - Pandas DF"]
    end
    
    subgraph SaveAgent["Emission Record Saving Agent"]
        Identify["Identifies emission source"]
        Create["Creates EmissionRecord"]
        Save["Saves to MongoDB"]
    end
    
    subgraph DB["MongoDB Database]"
        Collection["Collection: emission_records]"
        Store["Stores EmissionRecord documents]"
        Aggregate["Aggregates by emission_source]"
        Power["Powers live dashboard]"
    end
    
    Chat --> Session
    Session --> Analyze
    Analyze --> FuelExtract
    Analyze --> ElecExtract
    FuelExtract --> GetFuel
    ElecExtract --> GetGrid
    GetFuel --> FuelData
    GetGrid --> GridData
    FuelData --> FuelCalc
    GridData --> ElecCalc
    FuelCalc --> Identify
    ElecCalc --> Identify
    Identify --> Collection
    Collection --> Dashboard
    
    classDef uiStyle fill:#e1f5ff,stroke:#2E86AB,stroke-width:2px,color:#000
    classDef adkStyle fill:#fff4e1,stroke:#FF6B35,stroke-width:2px,color:#000
    classDef rootStyle fill:#ffe1f5,stroke:#9C27B0,stroke-width:2px,color:#000
    classDef agentStyle fill:#e1ffe1,stroke:#4CAF50,stroke-width:2px,color:#000
    classDef toolsStyle fill:#f5e1ff,stroke:#9C27B0,stroke-width:2px,color:#000
    classDef dataStyle fill:#ffe1e1,stroke:#F44336,stroke-width:2px,color:#000
    classDef saveStyle fill:#e1ffff,stroke:#00BCD4,stroke-width:2px,color:#000
    classDef dbStyle fill:#e1e1ff,stroke:#3F51B5,stroke-width:2px,color:#000
    
    class UI uiStyle
    class ADK adkStyle
    class Root rootStyle
    class FuelAgent,ElecAgent agentStyle
    class Tools toolsStyle
    class Data dataStyle
    class SaveAgent saveStyle
    class DB dbStyle
```

### Agent Architecture

The system uses a **hierarchical multi-agent architecture**:

#### 1. Root Agent (`root_emission_calculation_agent`)
- **Role**: Query router and orchestrator
- **Responsibilities**:
  - Analyze user queries to determine calculation type
  - Route to appropriate specialized agent
  - Access conversation history via memory
  - Format and present results to users
- **Tools**: 
  - `AgentTool` (fuel agent)
  - `AgentTool` (electricity agent)
  - `load_memory`

#### 2. Fuel-Based Agent (`fuel_based_emission_calculation_agent`)
- **Role**: Specialized fuel emission calculator
- **Responsibilities**:
  - Extract fuel type and consumption from queries
  - Retrieve fuel emission factors
  - Calculate CO₂, CH₄, N₂O emissions
  - Convert to CO₂ equivalent using GWP
- **Tools**:
  - `get_fuel_factor`
  - `calculate_emissions_by_fuel_consumed`

#### 3. Electricity Agent (`electricity_emission_calculation_agent`)
- **Role**: Specialized electricity emission calculator
- **Responsibilities**:
  - Extract country, year, and kWh from queries
  - Retrieve grid emission factors
  - Calculate CO₂ equivalent emissions
- **Tools**:
  - `get_grid_factors`
  - `calculate_electricity_emission`

#### 4. Record Saving Agent (`emission_record_saving_agent`)
- **Role**: Data persistence orchestrator
- **Responsibilities**:
  - Identify emission source from conversation context
  - Create structured EmissionRecord
  - Save to MongoDB
- **Tools**:
  - `load_memory`
  - `emission_record_save`

### Data Flow

```mermaid
flowchart TD
    Start([User Query]) --> Root[Root Agent<br/>analyzes & routes]
    
    Root -->|Fuel Query| FuelAgent[Fuel Agent]
    Root -->|Electricity Query| ElecAgent[Electricity Agent]
    
    FuelAgent --> FuelTools[Tools:<br/>get_fuel_factor<br/>calculate_emissions]
    ElecAgent --> ElecTools[Tools:<br/>get_grid_factors<br/>calculate_electricity_emission]
    
    FuelTools --> FuelData[Fuel Factors]
    ElecTools --> GridData[Grid Factors]
    
    FuelData --> FuelCalc[Calculation]
    GridData --> ElecCalc[Calculation]
    
    FuelCalc --> Output[EmissionOutput]
    ElecCalc --> Output
    
    Output --> SaveAgent[Record Saving Agent]
    SaveAgent --> MongoDB[(MongoDB)]
    MongoDB --> Dashboard[Live Dashboard]
    
    style Start fill:#e1f5ff
    style Root fill:#ffe1f5
    style FuelAgent fill:#e1ffe1
    style ElecAgent fill:#e1ffe1
    style Output fill:#fff4e1
    style MongoDB fill:#e1e1ff
    style Dashboard fill:#e1f5ff
```


### Technology Stack

- **AI Framework**: Google ADK (Agent Development Kit)
- **LLM**: Google Gemini 2.5 Flash
- **Web Framework**: Gradio
- **Database**: MongoDB (via PyMongo)
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **Data Validation**: Pydantic
- **Language**: Python 3.13+

---

## Setup Instructions

### Prerequisites

1. **Python 3.13 or higher**
   ```bash
   python --version  # Should show 3.13+
   ```

2. **Google API Key**
   - Obtain a Google API key with access to Gemini models
   - Set it as an environment variable

3. **MongoDB** (Optional but recommended)
   - MongoDB instance (local or remote)
   - Default connection: `mongodb://root:example@localhost:27017`
   - Can be configured via environment variables

### Installation Steps

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd carbon-calc-ai
```

#### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

The `requirements.txt` includes:
- `google-adk` - Agent Development Kit
- `google-genai` - Gemini API client
- `gradio` - Web interface
- `pymongo` - MongoDB driver
- `pandas` - Data processing
- `numpy` - Numerical operations
- `pydantic` - Data validation
- `plotly` - Visualization

#### 4. Set Environment Variables

**Required:**
```bash
export GOOGLE_API_KEY="your-google-api-key-here"
```

**Optional (MongoDB configuration):**
```bash
export MONGODB_URI="mongodb://root:example@localhost:27017"
export MONGODB_DB="emissions"
export MONGODB_COLLECTION="emission_records"
```

**For Windows (PowerShell):**
```powershell
$env:GOOGLE_API_KEY="your-google-api-key-here"
```

**For Windows (Command Prompt):**
```cmd
set GOOGLE_API_KEY=your-google-api-key-here
```

#### 5. Start MongoDB (If using local instance)

**Using Docker:**
```bash
docker run -d -p 27017:27017 --name mongodb \
  -e MONGO_INITDB_ROOT_USERNAME=root \
  -e MONGO_INITDB_ROOT_PASSWORD=example \
  mongo:latest
```

**Or install MongoDB locally** and ensure it's running on port 27017.

#### 6. Run the Application

```bash
python gradio_app.py
```

The application will start and display:
```
Running on local URL:  http://127.0.0.0:7860
```

#### 7. Access the Web Interface

Open your browser and navigate to:
```
http://localhost:7860
```

## Usage Examples

- "I use 50 liters of diesel per day. Calculate annual emissions."
- "My monthly electricity consumption is 300 kWh in Japan for 2022"
- "Calculate emissions for 100 liters of petrol"
- "I run a small delivery fleet of 12 diesel vans. Each travels average 50km per day. Estimate annual emissions."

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
