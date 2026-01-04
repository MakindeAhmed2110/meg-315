
# Thermodynamic Process Visualizer

A minimal black and white web application for visualizing non-flow thermodynamic processes using FastAPI and Streamlit.

---

## Project Description

This application generates Temperature–Entropy (T–s) and Pressure–Volume (P–v) diagrams for non-flow thermodynamic processes using CoolProp for accurate steam property calculations.

Supported processes:

1. Constant Volume (Isochoric)
2. Constant Pressure (Isobaric)
3. Isothermal
4. Adiabatic (Isentropic)
5. Polytropic

The frontend features a minimal black and white design for clarity and focus. The backend provides a RESTful API for thermodynamic calculations.

---

## Project Structure

```
nonflow_webapp/
│
├── backend/
│   ├── main.py            # FastAPI backend API
│   ├── utils.py           # Thermodynamic calculations using CoolProp
│   ├── database.py        # SQLAlchemy DB engine & session
│   ├── models.py          # Database tables (ProcessPoints)
│   └── crud.py            # Save/fetch computed points
│
├── frontend/
│   └── app.py             # Streamlit frontend with minimal black/white design
│
├── data/
│   └── steam_table.csv    # Reference steam table data
│
├── requirements.txt       # Python dependencies
└── README.md
```

---

## Features

### Frontend

* Minimal black and white interface
* Clean typography and layout
* Process type selection
* Input parameters: initial temperature, specific volume, number of points
* Real-time T–s and P–v diagrams with black lines on white background
* CSV export functionality

### Backend

* RESTful API endpoint: `/process/{process_type}`
* Returns JSON data with computed process curve
* Uses CoolProp for accurate thermodynamic properties

### Database

* SQLAlchemy with SQLite
* Stores computed process data
* Enables data persistence and analysis

### Thermodynamics

* Accurate steam/water properties via CoolProp
* Handles saturated, superheated, and compressed liquid regions
* Supports all five non-flow process types

---

## Installation

1. Clone the repository:

```bash
git clone <your-repo-url>
cd nonflow_webapp
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the FastAPI backend:

```bash
uvicorn backend.main:app --reload
```

4. Start the Streamlit frontend:

```bash
streamlit run frontend/app.py
```

---

## Usage

1. Select a process type from the sidebar
2. Enter initial conditions (temperature, specific volume)
3. Adjust the number of computation points
4. Click "Calculate" to generate diagrams
5. View T–s and P–v diagrams side by side
6. Download results as CSV if needed

---

## Technical Details

The application computes thermodynamic properties along the process path:

* Temperature (T)
* Pressure (P)
* Specific Volume (v)
* Entropy (s)

Backend returns 5–50 computed points depending on user selection. Frontend renders these as minimal black line plots on white backgrounds.

---

## Dependencies

* Python 3.10+
* Streamlit
* FastAPI
* CoolProp
* SQLAlchemy
* Uvicorn
* Pandas
* Plotly

---

## Design Philosophy

The frontend follows a minimal black and white design philosophy:

* High contrast for readability
* Clean typography
* Focused user experience
* No color distractions
* Simple, functional interface

---

## Acknowledgment

This project implements Assignment 3: Data Visualization of Non-Flow Processes, covering constant volume, constant pressure, polytropic, adiabatic, and isothermal processes. Built using FastAPI for the backend and Streamlit for the frontend, following API development and database fundamentals.

