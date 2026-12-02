import pandas as pd
from config import DATA_PATH

def load_dataset():
    try:
        df = pd.read_csv(DATA_PATH)
        print("Dataset loaded successfully.")
        return df
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None