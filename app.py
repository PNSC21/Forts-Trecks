import streamlit as st
import pandas as pd

from core.loader import load_dataset
from core.cleaner import clean_dataset
from ui.explorer import fort_explorer_ui
from ui.map_engine import build_map
from ui.analytics import analytics_dashboard

st.set_page_config(layout="wide")
st.subheader("🏰 Fort Exploration & Trekking Guide - Maharashtra")

df = load_dataset()
df = clean_dataset(df)

df["is_maratha_era"] = df["era"].str.contains(
    r"Maratha Empire", case=False, na=False
)

if "active_tab" not in st.session_state:
    st.session_state.active_tab = 0

if "selected_fort_for_map" not in st.session_state:
    st.session_state.selected_fort_for_map = None

if "district_filter" not in st.session_state:
    st.session_state.district_filter = []

if "difficulty_filter" not in st.session_state:
    st.session_state.difficulty_filter = []

if "type_filter" not in st.session_state:
    st.session_state.type_filter = []

if "maratha_only" not in st.session_state:
    st.session_state.maratha_only = False

# Sidebar Filters (GLOBAL)
st.sidebar.header("🔎 Global Filters")

st.session_state.district_filter = st.sidebar.multiselect(
    "Select District",
    options=sorted(df["district"].dropna().unique()),
    default=st.session_state.district_filter
)

st.session_state.difficulty_filter = st.sidebar.multiselect(
    "Trek Difficulty",
    options=sorted(df["trek_difficulty"].dropna().unique()),
    default=st.session_state.difficulty_filter
)

st.session_state.type_filter = st.sidebar.multiselect(
    "Fort Type",
    options=sorted(df["type"].dropna().unique()),
    default=st.session_state.type_filter
)

st.session_state.maratha_only = st.sidebar.checkbox(
    "Maratha Era Only",
    value=st.session_state.maratha_only
)

# Apply Filters
filtered_df = df.copy()

if st.session_state.district_filter:
    filtered_df = filtered_df[
        filtered_df["district"].isin(st.session_state.district_filter)
    ]

if st.session_state.difficulty_filter:
    filtered_df = filtered_df[
        filtered_df["trek_difficulty"].isin(st.session_state.difficulty_filter)
    ]

if st.session_state.type_filter:
    filtered_df = filtered_df[
        filtered_df["type"].isin(st.session_state.type_filter)
    ]

if st.session_state.maratha_only:
    filtered_df = filtered_df[
        filtered_df["is_maratha_era"] == True
    ]


# TABS
tab_labels = [
    "🏰 Fort Exploration",
    "🗺️ Fort Map",
    "📊 Analytics"
]

selected_tab = st.radio(
    "",
    tab_labels,
    horizontal=True,
    index=st.session_state.active_tab
)

if selected_tab == tab_labels[0]:
    st.session_state.active_tab = 0
    fort_explorer_ui(filtered_df)

elif selected_tab == tab_labels[1]:
    st.session_state.active_tab = 1
    col_map, col_legend = st.columns([4,1])
    with col_map:
        build_map(filtered_df, st.session_state.selected_fort_for_map)

    with col_legend:
        st.markdown("### Map Legend")

        st.markdown("""
        <div style="
            background-color:black;
            padding:15px;
            border-radius:10px;
            border:1px solid #ddd;
        ">
            <p>🟢 <b>Easy Trek</b></p>
            <p>🔵 <b>Moderate Trek</b></p>
            <p>🔴 <b>Hard Trek</b></p>
        </div>
        """, unsafe_allow_html=True)

elif selected_tab == tab_labels[2]:
    st.session_state.active_tab = 2
    analytics_dashboard(filtered_df)