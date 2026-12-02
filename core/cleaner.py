import pandas as pd
import numpy as np
import re


def clean_dataset(df):
    df = df.copy()

    # 1. Remove duplicates (stronger logic)
    df = df.drop_duplicates(subset=["name", "latitude", "longitude"])

    # 2. Strip whitespace
    str_cols = df.select_dtypes(include=["object"]).columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()

    df.replace(["", "nan", "NaN", None], np.nan, inplace=True)

    df['trek_difficulty'] = df['trek_difficulty'].replace({
        'guarding the Mandad river': 'Easy'
    })

    # 3. ASI Protected → Boolean
    df["asi_protected"] = (
        df["asi_protected"]
        .astype(str)
        .str.upper()
        .map({"TRUE": True, "FALSE": False})
    )

    # 4. Trek Difficulty Standardization
    df["trek_difficulty"] = df["trek_difficulty"].str.title()

    # 5. Trek Time Numeric Extraction
    def extract_numeric(val):
        if pd.isna(val):
            return np.nan
        match = re.search(r"\d+(\.\d+)?", str(val))
        return float(match.group()) if match else np.nan

    df["trek_time_hours"] = df["trek_time_hours"].apply(extract_numeric)

    # 6. Elevation Cleaning
    df["elevation_m"] = pd.to_numeric(df["elevation_m"], errors="coerce")

    def elevation_category(x):
        if pd.isna(x):
            return "Unknown"
        elif x >= 1000:
            return "High"
        elif x >= 500:
            return "Medium"
        else:
            return "Low"

    df["elevation_category"] = df["elevation_m"].apply(elevation_category)

    # 7. Current Condition Normalization
    condition_map = {
        "In Ruins": "Ruins",
        "Partially Ruined": "Partially Ruined",
        "Well-Preserved": "Well Preserved",
        "Pinnacle": "Pinnacle",
        "Caves": "Other"
    }

    df["current_condition"] = df["current_condition"].map(condition_map).fillna("Other")

    # 8. Era Cleaning
    df["era"] = df["era"].fillna("Unknown")

    df["era"] = df["era"].str.replace(r"\s*;\s*", ";", regex=True)

    df["era_list"] = df["era"].str.split(";")

    df["era_list"] = df["era_list"].apply(
        lambda x: [i.strip() for i in x] if isinstance(x, list) else ["Unknown"]
    )

    df["primary_era"] = df["era_list"].apply(lambda x: x[0])

    df["is_maratha_era"] = df["era"].str.contains("Maratha", case=False, na=False)

    # 9. Water Availability Standardization
    def clean_water(val):
        if pd.isna(val):
            return "Not Available"

        val = val.lower()

        if "year" in val:
            return "Year-round"
        elif "season" in val:
            return "Seasonal"
        elif "bottle" in val:
            return "Commercial"
        elif "available" in val:
            return "Available"
        else:
            return "Not Available"

    df["water_availability"] = df["water_availability"].apply(clean_water)

    # 10. Accommodation Standardization
    def clean_accommodation(val):
        if pd.isna(val):
            return "None"

        val = val.lower()

        if "cave" in val:
            return "Caves"
        elif "temple" in val:
            return "Temple"
        elif "ashram" in val:
            return "Ashram"
        elif "hotel" in val:
            return "Hotels Nearby"
        elif "lighthouse" in val:
            return "Lighthouse"
        else:
            return "None"

    df["accommodation"] = df["accommodation"].apply(clean_accommodation)

    # 11. Best Season Cleaning
    df["best_season"] = df["best_season"].fillna("Unknown")
    df["season_list"] = df["best_season"].str.split(";")
    df["primary_season"] = df["season_list"].apply(lambda x: x[0].strip())

    # 12. Century Extraction from Year
    def extract_century(val):
        if pd.isna(val):
            return "Unknown"

        match = re.search(r'(\d+)(st|nd|rd|th)\s+Century', val)
        if match:
            return match.group(1) + "th Century"

        if "bce" in val.lower():
            return "BCE Era"

        return "Unknown"

    df["century"] = df["year_of_construction"].apply(extract_century)

    # 13. Final Fill
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    df[text_columns] = df[text_columns].fillna("Not Available")

    numeric_columns = df.select_dtypes(
        include=["number"]
    ).columns

    df[numeric_columns] = df[numeric_columns].fillna(0)

    return df