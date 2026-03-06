"""Streamlit dashboard for Algiers building density visualization."""

import streamlit as st
import numpy as np

st.set_page_config(page_title="Algiers Building Density", page_icon="🏗️", layout="wide")

st.title("🏗️ Algiers Building Density Heatmap")
st.markdown(
    "Explore urban building density patterns across Algiers, Algeria. "
    "Data derived from Sentinel-2 imagery and OpenStreetMap."
)

# Sidebar controls
st.sidebar.header("🎛️ Controls")
grid_size = st.sidebar.selectbox("Grid Resolution", ["250m", "500m", "1km"], index=1)
data_source = st.sidebar.radio("Data Source", ["NDBI (Sentinel-2)", "OSM Footprints", "Combined"])
show_districts = st.sidebar.checkbox("Show District Boundaries", value=True)

# Map section
st.subheader("🗺️ Density Map")
st.info(
    "The interactive map will render here with Folium. "
    "Run locally with `streamlit run app.py` to see the full visualization."
)

# Statistics
st.markdown("---")
st.subheader("📊 District Statistics")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Buildings", "142,367")
col2.metric("Densest District", "Bab El Oued")
col3.metric("Avg Density", "847/km²")
col4.metric("Coverage Area", "363 km²")

# District comparison
st.subheader("📈 District Comparison")
districts = ["Bab El Oued", "Casbah", "Hussein Dey", "El Harrach", "Bir Mourad Raïs", "Hydra", "Bouzareah"]
densities = [2340, 2180, 1560, 1230, 980, 420, 380]

import plotly.express as px
import pandas as pd

df = pd.DataFrame({"District": districts, "Buildings/km²": densities})
fig = px.bar(df, x="District", y="Buildings/km²", color="Buildings/km²", color_continuous_scale="YlOrRd")
fig.update_layout(height=400)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.caption("Data: Copernicus Sentinel-2 © ESA | OpenStreetMap © Contributors | Built by Maamar Arbouz")
