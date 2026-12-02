import ast
import re

import pandas as pd
import plotly.express as px
import streamlit as st


# DATA CLEANING HELPERS

def _clean_text(value):
    """Clean text values and convert missing values to None."""

    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value or value.lower() in {
        "nan",
        "none",
        "null",
        "na",
        "n/a",
    }:
        return None

    return value


def _to_bool(value):
    """Safely convert common boolean representations."""

    if pd.isna(value):
        return False

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float)):
        return value != 0

    value = str(value).strip().lower()

    return value in {
        "true",
        "yes",
        "1",
        "y",
    }



def _parse_era(value):
    """
    Convert era values into a list.

    Supports:
        ['Maratha', 'Mughal']
        array(['Maratha', 'Mughal'])
        "Maratha, Mughal"
        "Maratha; Mughal"
        "Maratha"
        None
        NaN
    """

    if pd.api.types.is_scalar(value):
        if pd.isna(value):
            return []

    if isinstance(value, (list, tuple, set)) or hasattr(
        value, "tolist"
    ):
        if hasattr(value, "tolist"):
            value = value.tolist()

        result = []

        for item in value:
            result.extend(_parse_era(item))

        return result

    # Convert remaining values to strings.
    value = str(value).strip()

    if not value or value.lower() in {
        "nan",
        "none",
        "null",
        "na",
        "n/a",
    }:
        return []

    if value.startswith("[") and value.endswith("]"):
        try:
            parsed = ast.literal_eval(value)

            if isinstance(parsed, (list, tuple, set)):
                return _parse_era(parsed)

        except (ValueError, SyntaxError):
            pass

    return [
        text
        for item in re.split(r"[,;]", value)
        if (text := _clean_text(item)) is not None
    ]

# DATA PREPARATION

def _prepare_dataframe(filtered_df):
    """Prepare a cleaned dataframe for analytics."""

    df = filtered_df.copy()

    if "name" in df.columns:
        df["name"] = df["name"].apply(_clean_text)

    if "trek_time_hours" in df.columns:

        df["trek_time_hours"] = pd.to_numeric(
            df["trek_time_hours"],
            errors="coerce",
        )

        df.loc[
            df["trek_time_hours"] < 0,
            "trek_time_hours",
        ] = pd.NA

    if "is_maratha_era" in df.columns:

        df["is_maratha_era"] = df[
            "is_maratha_era"
        ].apply(_to_bool)

    categorical_columns = [
        "trek_difficulty",
        "district",
        "built_by",
        "elevation_category",
        "asi_protected",
        "current_condition",
        "water_availability",
    ]

    for column in categorical_columns:

        if column in df.columns:

            df[column] = df[column].apply(
                _clean_text
            )

    return df

# REUSABLE INTERACTIVE CHART

def _create_category_chart(
    data,
    category_col,
    title,
    chart_type="bar",
    limit=None,
    key=None,
):

    if data.empty:
        return None

    if category_col not in data.columns:
        return None

    counts = (
        data[category_col]
        .dropna()
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Count")
    )

    if counts.empty:
        return None

    if limit is not None:
        counts = counts.head(limit)

    counts["SelectedCategory"] = counts["Category"]

    # PIE CHART

    if chart_type == "pie":

        fig = px.pie(
            counts,
            names="Category",
            values="Count",
            custom_data=["SelectedCategory"],
            title=title,
            hole=0.35,
        )

    # BAR CHART

    else:

        fig = px.bar(
            counts,
            x="Category",
            y="Count",
            custom_data=["SelectedCategory"],
            title=title,
            labels={
                "Category": category_col.replace(
                    "_", " "
                ).title(),
                "Count": "Number of Forts",
            },
        )

        fig.update_layout(
            xaxis_title=category_col.replace(
                "_", " "
            ).title(),
            yaxis_title="Number of Forts",
            xaxis_tickangle=-35,
        )

    # CHART LAYOUT

    fig.update_layout(
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20,
        ),
        showlegend=(chart_type == "pie"),
    )

    # STREAMLIT CHART SELECTION

    chart_state = st.plotly_chart(
        fig,
        key=key,
        use_container_width=True,
        on_select="rerun",
        selection_mode="points",
    )

    selected_points = chart_state.selection.points

    if not selected_points:
        return None

    selected_point = selected_points[0]

    # Retrieve category from custom data.
    custom_data = selected_point.get(
        "customdata"
    )

    if custom_data is not None:

        if isinstance(
            custom_data,
            (list, tuple),
        ):
            return custom_data[0]

        return custom_data

    if chart_type == "pie":
        return selected_point.get("label")

    return selected_point.get("x")

# FORT DETAILS POPUP

@st.dialog(
    "🏰 Fort Details",
    width="large",
)
def _fort_dialog():
    """Display forts belonging to the selected category."""

    popup_data = st.session_state.get(
        "popup_data"
    )

    if not popup_data:
        return

    st.subheader(
        popup_data["title"]
    )

    forts = popup_data["forts"]

    st.metric(
        "Total Forts",
        len(forts),
    )

    st.divider()

    if not forts:

        st.info(
            "No forts found."
        )

    else:

        fort_df = pd.DataFrame(
            {
                "Fort Name": sorted(forts)
            }
        )

        st.dataframe(
            fort_df,
            use_container_width=True,
            hide_index=True,
        )

    if st.button(
        "Close",
        use_container_width=True,
    ):

        st.session_state.popup_data = None

        st.rerun()

# MAIN ANALYTICS DASHBOARD

def analytics_dashboard(filtered_df):
    """
    Display the Fort Analytics Dashboard.

    Parameters
    ----------
    filtered_df : pandas.DataFrame
        Filtered fort dataset.
    """

    if "popup_data" not in st.session_state:

        st.session_state.popup_data = None

    if (
        filtered_df is None
        or filtered_df.empty
    ):

        st.warning(
            "No data available for analytics."
        )

        return

    st.header(
        "📊 Fort Analytics Dashboard"
    )

    df = _prepare_dataframe(
        filtered_df
    )

    total_forts = (
        df["name"].nunique()
        if "name" in df.columns
        else len(df)
    )

    if (
        "is_maratha_era" in df.columns
        and "name" in df.columns
    ):

        maratha_count = df.loc[
            df["is_maratha_era"],
            "name",
        ].nunique()

    elif "is_maratha_era" in df.columns:

        maratha_count = int(
            df["is_maratha_era"].sum()
        )

    else:

        maratha_count = 0

    avg_trek_time = (
        df["trek_time_hours"].mean()
        if "trek_time_hours" in df.columns
        else None
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Forts",
        f"{total_forts:,}",
    )

    col2.metric(
        "Maratha Era Forts",
        f"{maratha_count:,}",
    )

    col3.metric(
        "Avg Trek Time",
        (
            f"{avg_trek_time:.2f} hrs"
            if pd.notna(avg_trek_time)
            else "N/A"
        ),
    )

    st.divider()

    chart_configs = [
        {
            "column": "trek_difficulty",
            "title": "Trek Difficulty Distribution",
            "type": "bar",
            "limit": None,
        },
        {
            "column": "district",
            "title": "Top 15 Districts by Fort Count",
            "type": "bar",
            "limit": 15,
        },
        {
            "column": "built_by",
            "title": "Top 10 Builders",
            "type": "bar",
            "limit": 10,
        },
        {
            "column": "elevation_category",
            "title": "Elevation Category Distribution",
            "type": "pie",
            "limit": None,
        },
        {
            "column": "asi_protected",
            "title": "ASI Protection Status",
            "type": "pie",
            "limit": None,
        },
        {
            "column": "current_condition",
            "title": "Current Condition Distribution",
            "type": "pie",
            "limit": None,
        },
        {
            "column": "water_availability",
            "title": "Water Availability",
            "type": "bar",
            "limit": None,
        },
    ]

    # INTERACTIVE CATEGORY CHARTS

    for config in chart_configs:

        column = config["column"]

        if column not in df.columns:
            continue

        selected_category = _create_category_chart(
            data=df,
            category_col=column,
            title=config["title"],
            chart_type=config["type"],
            limit=config["limit"],
            key=f"analytics_{column}",
        )

        # HANDLE CATEGORY SELECTION

        if selected_category is not None:

            selected_df = df[
                df[column] == selected_category
            ]

            if "name" in selected_df.columns:

                forts = (
                    selected_df["name"]
                    .dropna()
                    .unique()
                    .tolist()
                )

            else:

                forts = []

            st.session_state.popup_data = {
                "title": str(
                    selected_category
                ),
                "forts": forts,
            }

    # ERA DISTRIBUTION

    era_column = (
        "era_list"
        if "era_list" in df.columns
        else (
            "era"
            if "era" in df.columns
            else None
        )
    )

    if era_column is not None:

        era_df = df.copy()

        # Convert era values into lists.
        era_df["era_category"] = era_df[
            era_column
        ].apply(_parse_era)

        # One row per fort-era combination.
        era_df = era_df.explode(
            "era_category"
        )

        era_df["era_category"] = era_df[
            "era_category"
        ].apply(_clean_text)

        era_df = era_df.dropna(
            subset=["era_category"]
        )

        selected_era = _create_category_chart(
            data=era_df,
            category_col="era_category",
            title="Fort Distribution by Era",
            chart_type="bar",
            key="analytics_era",
        )

        # HANDLE ERA SELECTION

        if selected_era is not None:

            selected_df = era_df[
                era_df["era_category"]
                == selected_era
            ]

            if "name" in selected_df.columns:

                forts = (
                    selected_df["name"]
                    .dropna()
                    .unique()
                    .tolist()
                )

            else:

                forts = []

            st.session_state.popup_data = {
                "title": str(
                    selected_era
                ),
                "forts": forts,
            }

    # DISPLAY FORT DETAILS

    if (
        st.session_state.popup_data
        is not None
    ):

        _fort_dialog()
