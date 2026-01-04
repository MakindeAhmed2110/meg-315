# Codebase Explanation: Thermodynamic Process Visualizer

This document explains how the codebase works, component by component.

---

## 📁 Project Structure

```
code/
├── backend/          # FastAPI server (handles calculations)
│   ├── main.py       # API endpoints
│   ├── utils.py      # Thermodynamic calculations
│   ├── database.py   # Database connection setup
│   ├── models.py     # Database table definitions
│   └── crud.py       # Database operations
│
├── frontend/         # Streamlit web interface
│   └── app.py        # User interface and visualization
│
└── data/             # Reference data
    └── steam_table.csv
```

---

## 🔄 How the Application Works (Flow)

1. **User interacts with Streamlit frontend** → selects process type, enters parameters
2. **Frontend sends HTTP request** → to FastAPI backend at `http://127.0.0.1:8000`
3. **Backend calculates thermodynamic properties** → using CoolProp library
4. **Backend returns JSON data** → with temperature, pressure, volume, entropy values
5. **Frontend displays plots** → T-s and P-v diagrams using Plotly
6. **User can download data** → as CSV file

---

## 📝 Component Breakdown

### 1. Frontend (`code/frontend/app.py`)

**Purpose**: User interface for the application

**Key Components**:

#### a) Page Configuration
```python
st.set_page_config(
    page_title="Thermodynamic Process Visualizer",
    layout="wide",
    initial_sidebar_state="expanded"
)
```
- Sets up the Streamlit page with a wide layout
- Sidebar is expanded by default

#### b) Custom CSS Styling
- Applies minimal black and white theme
- Styles buttons, headers, and input labels
- Creates a clean, professional look

#### c) User Inputs (Sidebar)
- **Process Type**: Dropdown to select which thermodynamic process
- **Initial Temperature (T0)**: Starting temperature in Kelvin
- **Initial Specific Volume (V0)**: Starting volume in m³/kg
- **Number of Points**: How many data points to calculate (5-50)

#### d) API Request
```python
api_url = f"http://127.0.0.1:8000/process/{process_type}?T0={T0}&V0={V0}&n_points={n_points}"
response = requests.get(api_url, timeout=5)
```
- Constructs URL with user parameters
- Sends GET request to backend
- Receives JSON response with calculated data

#### e) Visualization
- **T-s Diagram**: Temperature vs Entropy plot
- **P-v Diagram**: Pressure vs Specific Volume plot
- Both use Plotly with black lines on white background
- Minimal design with light gray grid lines

#### f) Data Export
- Converts data to CSV format
- Provides download button for user

---

### 2. Backend API (`code/backend/main.py`)

**Purpose**: RESTful API server that handles calculations

**Key Components**:

#### a) FastAPI Application
```python
app = FastAPI()
```
- Creates the FastAPI application instance

#### b) CORS Middleware
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
```
- **CORS** = Cross-Origin Resource Sharing
- Allows the frontend (running on different port) to make requests
- `allow_origins=["*"]` means any origin can access (for development)

#### c) API Endpoint
```python
@app.get("/process/{process_type}")
def get_process(
    process_type: str,
    T0: float = Query(300.0),
    V0: float = Query(1.0),
    n_points: int = Query(20)
):
    return steam_state_points(T0, V0, process_type, n_points)
```

**What this does**:
- Defines a GET endpoint at `/process/{process_type}`
- `{process_type}` is a path parameter (e.g., "constant_volume")
- `T0`, `V0`, `n_points` are query parameters with default values
- Calls `steam_state_points()` function from `utils.py`
- Returns the calculated points as JSON

**Example URL**: 
```
http://127.0.0.1:8000/process/constant_volume?T0=300&V0=1.0&n_points=20
```

---

### 3. Thermodynamic Calculations (`code/backend/utils.py`)

**Purpose**: Core logic for calculating thermodynamic properties

**Key Function**: `steam_state_points(T0, V0, process_type, n_points)`

#### How it works:

1. **Temperature Clamping**
```python
T0 = max(273.15, min(T0, 1073.15))
```
- Ensures temperature is between 273.15K (0°C) and 1073.15K (800°C)
- Prevents invalid calculations

2. **Process-Specific Calculations**

The function generates `n_points` data points by varying temperature and volume based on the process type:

**a) Constant Volume (Isochoric)**
```python
T = T0 + i * 2  # Temperature increases, volume stays constant
V = V0           # Volume doesn't change
```
- Volume remains constant
- Temperature increases linearly

**b) Constant Pressure (Isobaric)**
```python
T = T0 + i * 2
V = V0 * (T/T0)  # Volume changes with temperature (ideal gas law)
```
- Pressure stays constant
- Volume increases proportionally with temperature

**c) Isothermal**
```python
T = T0           # Temperature constant
V = V0 * (1 + 0.02*i)  # Volume increases
```
- Temperature stays constant
- Volume increases linearly

**d) Adiabatic**
```python
gamma = 1.4  # Heat capacity ratio
V = V0 * (1 + 0.02*i)
T = T0 * (V0/V)**(gamma-1)  # T-V relationship for adiabatic process
```
- No heat transfer
- Uses relationship: T ∝ V^(γ-1)
- γ (gamma) = 1.4 for air/ideal gas

**e) Polytropic**
```python
n = 1.3  # Polytropic index
V = V0 * (1 + 0.02*i)
T = T0 * (V0/V)**(n-1)  # General polytropic relationship
```
- General process: P·V^n = constant
- Similar to adiabatic but with different exponent

3. **CoolProp Property Lookup**
```python
P = PropsSI("P", "T", T, "D", 1/V, "Water")  # Get pressure
s = PropsSI("S", "T", T, "D", 1/V, "Water")  # Get entropy
```

**What PropsSI does**:
- CoolProp function to get thermodynamic properties
- `PropsSI("P", "T", T, "D", 1/V, "Water")` means:
  - Get **P**ressure
  - Given **T**emperature = T
  - And **D**ensity = 1/V (density is inverse of specific volume)
  - For **Water** (steam)
- Returns pressure in Pascals (Pa)
- Returns entropy in J/kg·K

4. **Data Formatting**
```python
points.append({
    "T": T,              # Temperature (K)
    "P": P/1e5,          # Pressure (converted from Pa to bar)
    "v": V,              # Specific volume (m³/kg)
    "s": s/1000          # Entropy (converted from J/kg·K to kJ/kg·K)
})
```
- Converts units for easier reading
- Returns list of dictionaries (one per point)

5. **Error Handling**
- If CoolProp fails (invalid state), returns `None` for P and s
- Prevents application crash

---

### 4. Database Setup (`code/backend/database.py`)

**Purpose**: Configure database connection

**Current State**: Configured for SQL Server (but not actively used in main flow)

**Key Components**:
- **SQLAlchemy Engine**: Creates connection to database
- **SessionLocal**: Factory for database sessions
- **Base**: Base class for database models

**Note**: The database is set up but the main API endpoint doesn't currently save data to it. The `crud.py` file has a function to save data, but it's not called in `main.py`.

---

### 5. Database Models (`code/backend/models.py`)

**Purpose**: Define database table structure

```python
class ProcessPoint(Base):
    __tablename__ = "ProcessPoints"
    
    id = Column(Integer, primary_key=True, index=True)
    process_type = Column(String)
    V = Column(Float)
    P = Column(Float)
    T = Column(Float)
    s = Column(Float)
```

**What this defines**:
- A table called "ProcessPoints"
- Columns: id (primary key), process_type, V, P, T, s
- Each row would store one calculated point

---

### 6. Database Operations (`code/backend/crud.py`)

**Purpose**: Functions to interact with database

```python
def save_points_to_db(process_type, points):
    session = SessionLocal()
    for p in points:
        db_point = ProcessPoint(process_type=process_type, V=p["V"], P=p["P"], T=p["T"], s=p["s"])
        session.add(db_point)
    session.commit()
    session.close()
```

**What this does**:
- Takes a list of points and saves them to database
- Creates a database session
- Adds each point as a new row
- Commits changes and closes session

**Note**: This function exists but is not currently called in the main application flow.

---

## 🔬 Thermodynamic Concepts Explained

### What are Non-Flow Processes?

Non-flow processes are thermodynamic processes where:
- The working fluid (steam/water) doesn't flow in/out of the system
- Properties change within a closed system
- Common in piston-cylinder devices

### The Five Processes:

1. **Constant Volume (Isochoric)**: Volume fixed, pressure changes with temperature
2. **Constant Pressure (Isobaric)**: Pressure fixed, volume changes with temperature
3. **Isothermal**: Temperature fixed, pressure and volume change
4. **Adiabatic**: No heat transfer, all properties change
5. **Polytropic**: General process with P·V^n = constant

### Why T-s and P-v Diagrams?

- **T-s Diagram**: Shows entropy changes (heat transfer effects)
- **P-v Diagram**: Shows work done (area under curve = work)

---

## 🚀 Running the Application

### Step 1: Start Backend
```bash
cd code
uvicorn backend.main:app --reload
```
- Backend runs on `http://127.0.0.1:8000`
- `--reload` enables auto-reload on code changes

### Step 2: Start Frontend
```bash
streamlit run frontend/app.py
```
- Frontend runs on `http://localhost:8501` (default Streamlit port)
- Opens in browser automatically

### Step 3: Use the Application
1. Select process type from sidebar
2. Enter initial conditions
3. Click "Calculate"
4. View diagrams
5. Download CSV if needed

---

## 🔍 Key Technologies

- **FastAPI**: Modern Python web framework for APIs
- **Streamlit**: Python framework for building web apps quickly
- **CoolProp**: Library for accurate thermodynamic properties
- **Plotly**: Interactive plotting library
- **SQLAlchemy**: Database ORM (Object-Relational Mapping)
- **Pandas**: Data manipulation and CSV export

---

## 💡 Understanding the Code Flow

```
User Input (Streamlit)
    ↓
HTTP GET Request
    ↓
FastAPI Endpoint (/process/{type})
    ↓
steam_state_points() function
    ↓
CoolProp calculations (for each point)
    ↓
JSON Response (list of points)
    ↓
Streamlit receives data
    ↓
Plotly creates plots
    ↓
User sees T-s and P-v diagrams
```

---

## 🎓 Assignment Learning Points

This assignment demonstrates:

1. **API Development**: Creating RESTful endpoints with FastAPI
2. **Frontend-Backend Separation**: Streamlit frontend, FastAPI backend
3. **Database Integration**: SQLAlchemy models and CRUD operations
4. **Scientific Computing**: Using CoolProp for thermodynamic calculations
5. **Data Visualization**: Creating interactive plots with Plotly
6. **Web Development**: Building a complete web application

---

## ⚠️ Important Notes

1. **Database Not Active**: The database setup exists but isn't used in the main flow. To use it, you'd need to call `save_points_to_db()` in `main.py`.

2. **CoolProp Limitations**: Some temperature/volume combinations may be invalid (e.g., outside steam tables), which is why there's error handling.

3. **Process Simplifications**: The process calculations use simplified relationships. Real processes might be more complex.

4. **Port Numbers**: 
   - Backend: 8000 (FastAPI default)
   - Frontend: 8501 (Streamlit default)
   - Make sure backend is running before using frontend!

---

## 📚 Further Reading

- FastAPI Documentation: https://fastapi.tiangolo.com/
- Streamlit Documentation: https://docs.streamlit.io/
- CoolProp Documentation: http://www.coolprop.org/
- Thermodynamics: Any engineering thermodynamics textbook

---

This codebase is a great example of combining web development, scientific computing, and data visualization in a single application!

