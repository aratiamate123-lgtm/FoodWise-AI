
import pandas as pd
from pathlib import Path

file_path = Path(__file__).parent / "dataset" / "raw" / "sample_food_demand.csv"

print("Checking file:", file_path)
print("File exists:", file_path.exists())

data = pd.read_csv(file_path)

print("\nFirst 5 records:")
print(data.head())

print("\nDataset information:")
data.info()

print("\nDataset summary:")
print(data.describe())
