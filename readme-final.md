# GHG Emission Calculator - Comprehensive Documentation

## Table of Contents
1. [Problem Statement](#problem-statement)
2. [Solution Overview](#solution-overview)
3. [Architecture](#architecture)
4. [Setup Instructions](#setup-instructions)
5. [Usage Guide](#usage-guide)
6. [Project Structure](#project-structure)
7. [Technical Details](#technical-details)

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

> **Note on Diagrams**: The diagrams in this section use [Mermaid](https://mermaid.js.org/), a widely-supported diagramming language. Mermaid diagrams render automatically on GitHub, GitLab, and many markdown viewers. If you're viewing this in a plain text editor, you can use online tools like [Mermaid Live Editor](https://mermaid.live/) to view the diagrams.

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

### Verification

1. **Check API Key**: The app should start without authentication errors
2. **Check MongoDB**: If MongoDB is not available, the app will still run but won't save records
3. **Test Query**: Try a simple query like "Calculate emissions for 50 liters of diesel"

### Troubleshooting

**Issue: "GOOGLE_API_KEY not found"**
- Solution: Ensure the environment variable is set correctly
- Verify with: `echo $GOOGLE_API_KEY` (Linux/Mac) or `echo %GOOGLE_API_KEY%` (Windows)

**Issue: MongoDB connection error**
- Solution: Check if MongoDB is running
- Verify connection string: `mongodb://root:example@localhost:27017`
- The app will continue to work without MongoDB, but records won't be saved

**Issue: Port 7860 already in use**
- Solution: Change the port in `gradio_app.py`:
  ```python
  demo.launch(server_port=7861)  # Use different port
  ```

**Issue: Import errors**
- Solution: Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`

---

## Usage Guide

### Basic Usage

1. **Open the Web Interface**: Navigate to `http://localhost:7860`

2. **Enter Your Query**: Type your question in natural language

3. **View Results**: The system will:
   - Calculate emissions
   - Display results in both kg and tonnes
   - Show breakdown by gas type (CO₂, CH₄, N₂O)
   - Save the record to database (if MongoDB is available)

4. **View Dashboard**: Scroll down to see aggregated emissions by source

### Query Examples

#### Fuel-Based Emissions

**Simple queries:**
- "Calculate emissions for 50 liters of diesel"
- "I use 100 liters of petrol per month. What are my annual emissions?"
- "How much CO₂ is produced by burning 200 liters of LPG?"

**Complex queries:**
- "I run a delivery fleet of 12 diesel vans. Each travels 50km per day. Estimate annual emissions."
- "My generator uses 30 liters of diesel per day. Calculate monthly emissions."

#### Electricity-Based Emissions

**Simple queries:**
- "My monthly electricity consumption is 300 kWh in Japan for 2022"
- "Calculate emissions for 500 kWh in USA for 2022"
- "I used 120 kWh last month in India. What are the emissions?"

**Complex queries:**
- "Estimate annual emissions for 120 kWh monthly electricity consumption in USA for 2022"
- "My office in Germany consumed 1000 kWh in 2022. Calculate the carbon footprint."

### Supported Fuel Types

The system supports the following fuel types (from `FuelEnum`):
- `diesel` - Diesel fuel
- `petrol` - Petrol/Gasoline
- `lpg` - Liquefied Petroleum Gas
- `cng` - Compressed Natural Gas
- `coal` - Coal
- `biodiesel` - Biodiesel
- `ethanol` - Ethanol
- `crudoil` - Crude Oil
- `gas_diesel_oil` - Gas/Diesel Oil
- `liquefied_petroleum_gases` - LPG (alternative)
- `motor_gasoline` - Motor Gasoline
- `natural_gas_liquids` - Natural Gas Liquids
- `other_kerosene` - Other Kerosene
- `petroleum_coke` - Petroleum Coke
- `residual_fuel_oil` - Residual Fuel Oil
- `coal_tar` - Coal Tar
- `charcoal` - Charcoal
- `biogasoline` - Biogasoline
- `sulphite_lyes` - Sulphite Lyes
- `landfill_gas` - Landfill Gas
- `other_biogas` - Other Biogas
- `sludge_gas` - Sludge Gas

### Supported Countries (Electricity)

The system supports grid emission factors for:
- Global Average
- USA
- India
- UK
- Germany
- China
- France
- Australia
- Brazil
- Japan
- Canada
- South Africa

**Note**: Currently, only 2022 data is available. The system can be extended with additional years.

### Understanding Results

The system returns emissions in multiple formats:

**Kilogram Units:**
- `kg_co2` - Carbon dioxide emissions in kilograms
- `kg_ch4` - Methane emissions in kilograms
- `kg_n2o` - Nitrous oxide emissions in kilograms
- `kg_co2e` - Total CO₂ equivalent in kilograms

**Tonne Units:**
- `t_co2` - Carbon dioxide emissions in tonnes
- `t_ch4` - Methane emissions in tonnes
- `t_n2o` - Nitrous oxide emissions in tonnes
- `t_co2e` - Total CO₂ equivalent in tonnes

**CO₂ Equivalent (CO₂e)** is calculated using Global Warming Potential (GWP) values:
- CO₂: GWP = 1
- CH₄: GWP = 25
- N₂O: GWP = 298

### Dashboard Features

The live dashboard shows:
- **Aggregated emissions by source**: Grouped bar chart
- **Multiple metrics**: CO₂, CH₄, N₂O, and CO₂e
- **Auto-refresh**: Updates every 10 seconds
- **Real-time data**: Reflects latest saved records

---

## Project Structure

```
carbon-calc-ai/
├── agents/                          # Agent definitions
│   ├── root_emission_calculation_agent.py      # Main routing agent
│   ├── agent_fuel_based_emission_calculation_agent.py  # Fuel specialist
│   ├── agent_electricity_emission_calculation_agent.py  # Electricity specialist
│   └── emission_record_saving_agent.py         # Data persistence agent
│
├── tools/                           # Tool implementations
│   ├── tool_get_fuel_factor.py      # Retrieve fuel emission factors
│   ├── tool_get_grid_factors.py     # Retrieve grid emission factors
│   ├── tool_calculate_emissions_by_fuel_consumed.py  # Fuel calculation
│   ├── tool_calculate_electricity_emission.py  # Electricity calculation
│   └── tool_save_emission_record.py  # Save to MongoDB
│
├── data/                            # Data storage
│   ├── data.py                      # Fuel factors, grid factors, GWP values
│   └── script.py                    # Data processing scripts
│
├── data_types/                      # Type definitions
│   └── dto.py                       # Pydantic models (DTOs)
│
├── services/                        # Business logic
│   ├── __init__.py
│   └── emission_record_service.py  # Record saving orchestration
│
├── utils/                           # Utility functions
│   ├── mongo_utils.py               # MongoDB operations
│   └── utils.py                     # Helper functions (GWP, memory)
│
├── config/                          # Configuration
│   └── retry_config.py              # Retry policies for API calls
│
├── gradio_app.py                    # Main application entry point
├── test_emission.py                 # Test scripts
├── requirements.txt                 # Python dependencies
├── readme.md                        # Basic README
└── readme-final.md                  # This comprehensive documentation
```

### Key Files Explained

**`gradio_app.py`**
- Main application entry point
- Sets up Gradio web interface
- Orchestrates agent calls
- Handles user interactions
- Manages dashboard updates

**`agents/root_emission_calculation_agent.py`**
- Root agent that routes queries
- Uses AgentTool to delegate to specialized agents
- Formats responses for users

**`data/data.py`**
- Contains static data:
  - Fuel emission factors (CO₂, CH₄, N₂O, density, NCV)
  - Grid emission factors (by country and year)
  - GWP values (Global Warming Potential)

**`data_types/dto.py`**
- Pydantic models for type safety:
  - `EmissionOutput` - Main response structure
  - `EmissionData` - Calculated emission values
  - `FuelFactor` - Fuel emission factors
  - `GridFactor` - Grid emission factors
  - `EmissionRecord` - Database record structure

**`utils/mongo_utils.py`**
- MongoDB connection management
- CRUD operations for emission records
- Aggregation queries for dashboard

---

## Technical Details

### Calculation Methods

#### Fuel-Based Emissions

For fuel consumption, emissions are calculated as:

```
kg_CO₂ = consumption_liters × CO₂_factor × density × NCV
kg_CH₄ = consumption_liters × CH₄_factor × density × NCV
kg_N₂O = consumption_liters × N₂O_factor × density × NCV

kg_CO₂e = kg_CO₂ + (kg_CH₄ × GWP_CH₄) + (kg_N₂O × GWP_N₂O)
```

Where:
- `consumption_liters`: Fuel consumed in liters
- `CO₂_factor`, `CH₄_factor`, `N₂O_factor`: Emission factors (kg/TJ)
- `density`: Fuel density (kg/L)
- `NCV`: Net Calorific Value (kJ/kg)
- `GWP_CH₄`: 25, `GWP_N₂O`: 298

#### Electricity-Based Emissions

For electricity consumption:

```
kg_CO₂e = consumption_kWh × grid_emission_factor
```

Where:
- `consumption_kWh`: Electricity consumed in kilowatt-hours
- `grid_emission_factor`: Country and year-specific factor (kg CO₂e/kWh)

**Note**: Electricity calculations only provide CO₂e (not individual gas breakdowns) as grid factors are typically provided as CO₂ equivalent.

### Data Sources

**Fuel Emission Factors:**
- Based on IPCC guidelines
- Factors include CO₂, CH₄, N₂O emission factors
- Includes density and Net Calorific Value (NCV)

**Grid Emission Factors:**
- Country-specific factors for 2022
- Based on national grid mix data
- Expressed as kg CO₂e per kWh

**GWP Values:**
- CO₂: 1 (baseline)
- CH₄: 25 (AR5)
- N₂O: 298 (AR5)

### Agent Communication

Agents communicate through:
1. **Structured Outputs**: Pydantic models ensure type safety
2. **State Management**: Google ADK manages agent state
3. **Memory Service**: Conversation history is stored and accessible
4. **Tool Invocation**: Agents call tools which return structured responses

### Error Handling

The system handles errors gracefully:

1. **Invalid Inputs**: Agents request clarification
2. **Missing Data**: Clear error messages
3. **API Failures**: Retry logic via `retry_config`
4. **Database Errors**: App continues even if MongoDB is unavailable

### Performance Considerations

- **Caching**: Fuel and grid factors are loaded once at startup
- **Async Operations**: Non-blocking agent calls
- **Connection Pooling**: MongoDB connection reuse
- **Efficient Queries**: Aggregation pipelines for dashboard

### Security Considerations

- **API Keys**: Stored as environment variables (never in code)
- **Input Validation**: Pydantic models validate all inputs
- **SQL Injection**: Not applicable (using MongoDB)
- **Data Privacy**: Session-based memory (can be configured for persistence)

### Extensibility

The system is designed for easy extension:

1. **Add New Fuel Types**: Update `FuelEnum` and `data.py`
2. **Add New Countries**: Update `CountryEnum` and grid factors
3. **Add New Agents**: Create agent file and register in root agent
4. **Add New Tools**: Create tool function and add to agent
5. **Custom Calculations**: Modify calculation tools

---

## Conclusion

This GHG Emission Calculator demonstrates a production-ready multi-agent AI system that:

- ✅ Solves a real-world problem (emission calculation)
- ✅ Uses modern AI frameworks (Google ADK)
- ✅ Provides excellent user experience (natural language interface)
- ✅ Handles complex data (multiple emission sources)
- ✅ Persists data for tracking (MongoDB)
- ✅ Visualizes results (live dashboard)

The architecture is scalable, maintainable, and extensible, making it suitable for both individual use and enterprise deployment.

---

## License

This project is part of the Google AI Capstone Project.

---

## Acknowledgments

- Google ADK team for the Agent Development Kit
- IPCC for emission factor guidelines
- Open source community for excellent tools and libraries

