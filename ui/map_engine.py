import streamlit as st
import folium
from streamlit_folium import st_folium


def get_marker_color(difficulty):
    if difficulty == "Easy":
        return "green"
    elif difficulty == "Moderate":
        return "blue"
    elif difficulty == "Hard":
        return "red"


def build_map(filtered_df, selected_fort=None):

    if filtered_df.empty:
        st.warning("No forts to display on map.")
        return

    if selected_fort:
        map_center = [
            selected_fort["latitude"],
            selected_fort["longitude"]
        ]
        zoom_level = 13
    else:
        map_center = [19.7515, 75.7139]
        zoom_level = 7

    m = folium.Map(location=map_center, zoom_start=zoom_level)

    for _, row in filtered_df.iterrows():

        if not row["latitude"] or not row["longitude"]:
            continue

        is_selected = (
            selected_fort is not None and
            row["fort_id"] == selected_fort["fort_id"]
        )

        popup_content = f"""
        <b>{row['name']}</b><br>
        District: {row['district']}<br>
        Type: {row['type']}<br>
        Trek Difficulty: {row['trek_difficulty']}
        """

        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=14 if is_selected else 6,
            popup=folium.Popup(popup_content, max_width=300),
            color="darkblue" if is_selected else get_marker_color(row["trek_difficulty"]),
            fill=True,
            fill_color="cyan" if is_selected else get_marker_color(row["trek_difficulty"]),
            fill_opacity=1 if is_selected else 0.7,
            weight=3 if is_selected else 1
        ).add_to(m)

    st_folium(
        m,
        width=1000,
        height=600,
        key=f"folium_map_{selected_fort['fort_id'] if selected_fort else 'all'}"
    )