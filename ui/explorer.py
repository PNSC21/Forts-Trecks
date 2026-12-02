import streamlit as st

def format_value(value):
    if value is None:
        return "Not Available"

    if str(value).lower() == "nan":
        return "Not Available"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if str(value).upper() == "TRUE":
        return "Yes"

    if str(value).upper() == "FALSE":
        return "No"

    return value

def fort_explorer_ui(filtered_df):

    st.subheader(f"📊 Found {len(filtered_df)} Forts")

    if filtered_df.empty:
        st.warning("No forts match selected filters.")
        return

    # Initialize session state for expanded row
    if "expanded_fort" not in st.session_state:
        st.session_state.expanded_fort = None

    # Table header
    header_cols = st.columns([3,2,2,2,2,2])
    header_cols[0].markdown("**Fort Name**")
    header_cols[1].markdown("**District**")
    header_cols[2].markdown("**Type**")
    header_cols[3].markdown("**Elevation (m)**")
    header_cols[4].markdown("**Difficulty**")
    header_cols[5].markdown("**Action**")

    st.markdown("---")

    # Display rows
    for _, row in filtered_df.iterrows():

        cols = st.columns([3,2,2,2,2,2])

        cols[0].write(row["name"])
        cols[1].write(row["district"])
        cols[2].write(row["type"])
        cols[3].write(row["elevation_m"])
        cols[4].write(row["trek_difficulty"])

        if cols[5].button("View Details", key=f"details_{row['fort_id']}"):
            if st.session_state.expanded_fort == row["fort_id"]:
                st.session_state.expanded_fort = None
            else:
                st.session_state.expanded_fort = row["fort_id"]

        if cols[5].button("View on Map", key=f"map_{row['fort_id']}"):
            st.session_state.selected_fort_for_map = row.to_dict()
            st.session_state.active_tab = 1
            st.rerun()

        # If this row is expanded → show details below it
        if st.session_state.expanded_fort == row["fort_id"]:

            st.markdown("---")            

            st.markdown(f"**Era:** {format_value(row['era'])}")
            st.markdown(f"**Built By:** {format_value(row['built_by'])}")
            st.markdown(f"**Year of Construction:** {format_value(row['year_of_construction'])}")
            st.markdown(f"**Trek Time (hrs):** {format_value(row['trek_time_hours'])}")
            st.markdown(f"**Best Season:** {format_value(row['best_season'])}")
            st.markdown(f"**Water Availability:** {format_value(row['water_availability'])}")
            st.markdown(f"**Accommodation:** {format_value(row['accommodation'])}")
            st.markdown(f"**ASI Protected:** {format_value(row['asi_protected'])}")
            st.markdown(f"**Key Events:** {format_value(row['key_events'])}")
            st.markdown(f"**Additional Information:** {format_value(row['notes'])}")

            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("---")