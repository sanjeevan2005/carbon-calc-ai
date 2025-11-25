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

## Project Structure

```
.
├── agents/
│   ├── root_emission_calculation_agent.py
│   ├── agent_fuel_based_emission_calculation_agent.py
│   └── agent_electricity_emission_calculation_agent.py
├── tools/
│   ├── tool_get_fuel_factor.py
│   ├── tool_get_grid_factors.py
│   ├── tool_calculate_emissions_by_fuel_consumed.py
│   └── tool_calculate_electricity_emission.py
├── data/
│   └── data.py
├── data_types/
│   └── dto.py
├── gradio_app.py
├── test_emission.py
└── requirements.txt
```

## License

This project is part of the Google AI Capstone Project.
