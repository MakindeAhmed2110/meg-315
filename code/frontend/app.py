import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Minimal black and white theme
st.set_page_config(
    page_title="Thermodynamic Process Visualizer",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for minimal black and white design
st.markdown("""
    <style>
    .main {
        background-color: #ffffff;
    }
    .stButton>button {
        background-color: #000000;
        color: #ffffff;
        border: 1px solid #000000;
        border-radius: 0px;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #333333;
        border: 1px solid #333333;
    }
    h1 {
        color: #000000;
        font-weight: 300;
        letter-spacing: -1px;
    }
    h2, h3 {
        color: #000000;
        font-weight: 300;
    }
    .stSelectbox label, .stNumberInput label, .stSlider label {
        color: #000000;
        font-weight: 400;
    }
    </style>
""", unsafe_allow_html=True)

# Minimal header
st.markdown("# Thermodynamic Process Visualizer")
st.markdown("---")

# Sidebar - minimal design
st.sidebar.markdown("### Parameters")

process_type = st.sidebar.selectbox(
    "Process Type",
    ["constant_volume", "constant_pressure", "isothermal", "adiabatic", "polytropic"],
    format_func=lambda x: x.replace("_", " ").title()
)

T0 = st.sidebar.number_input("Initial Temperature (K)", value=300.0, step=10.0)
V0 = st.sidebar.number_input("Initial Specific Volume (m³/kg)", value=1.0, step=0.1)
n_points = st.sidebar.slider("Number of Points", 5, 50, 20)

# Process descriptions - minimal text
process_descriptions = {
    "constant_volume": "Isochoric: Volume constant",
    "constant_pressure": "Isobaric: Pressure constant",
    "isothermal": "Isothermal: Temperature constant",
    "adiabatic": "Adiabatic: No heat transfer",
    "polytropic": "Polytropic: P V^n = constant"
}

st.markdown(f"**{process_descriptions[process_type]}**")
st.markdown("---")

# Calculate button
if st.button("Calculate"):
    api_url = f"http://127.0.0.1:8000/process/{process_type}?T0={T0}&V0={V0}&n_points={n_points}"
    
    with st.spinner("Computing..."):
        try:
            response = requests.get(api_url, timeout=5)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Error: {e}")
            data = []

    if data:
        df = pd.DataFrame(data)
        col1, col2 = st.columns(2)

        # Minimal black and white T-s diagram
        with col1:
            fig1 = go.Figure()
            fig1.add_trace(go.Scatter(
                x=df["s"],
                y=df["T"],
                mode='lines+markers',
                line=dict(color='#000000', width=2),
                marker=dict(color='#000000', size=4),
                name='Process'
            ))
            fig1.update_layout(
                title="T-s Diagram",
                xaxis_title="Entropy (kJ/kg·K)",
                yaxis_title="Temperature (K)",
                plot_bgcolor='#ffffff',
                paper_bgcolor='#ffffff',
                font=dict(color='#000000', size=11),
                xaxis=dict(showgrid=True, gridcolor='#e0e0e0', linecolor='#000000'),
                yaxis=dict(showgrid=True, gridcolor='#e0e0e0', linecolor='#000000'),
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig1, use_container_width=True)

        # Minimal black and white P-v diagram
        with col2:
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=df["v"],
                y=df["P"],
                mode='lines+markers',
                line=dict(color='#000000', width=2),
                marker=dict(color='#000000', size=4),
                name='Process'
            ))
            fig2.update_layout(
                title="P-v Diagram",
                xaxis_title="Specific Volume (m³/kg)",
                yaxis_title="Pressure (kPa)",
                plot_bgcolor='#ffffff',
                paper_bgcolor='#ffffff',
                font=dict(color='#000000', size=11),
                xaxis=dict(showgrid=True, gridcolor='#e0e0e0', linecolor='#000000'),
                yaxis=dict(showgrid=True, gridcolor='#e0e0e0', linecolor='#000000'),
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Minimal download button
        st.markdown("---")
        csv = df.to_csv(index=False)
        st.download_button(
            "Download CSV",
            csv,
            "process_points.csv",
            key="download-csv"
        )
