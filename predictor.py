from pathlib import Path
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline

DATA_PATH = Path(__file__).parent / "dataset" / "raw" / "sample_food_demand.csv"
MODEL = None

def load_training_data():
    return pd.read_csv(DATA_PATH)

def train_model():
    data = load_training_data()
    features = ["food_name", "weekday", "previous_sales", "average_sales_7d"]
    X = data[features]
    y = data["actual_sales"]
    prep = ColumnTransformer([
        ("food", OneHotEncoder(handle_unknown="ignore"), ["food_name"])
    ], remainder="passthrough")
    model = Pipeline([
        ("prep", prep),
        ("rf", RandomForestRegressor(n_estimators=120, random_state=42))
    ])
    model.fit(X, y)
    return model

def predict_demand(food_name, weekday, previous_sales, average_sales):
    global MODEL
    if MODEL is None:
        MODEL = train_model()
    row = pd.DataFrame([{
        "food_name": food_name,
        "weekday": weekday,
        "previous_sales": previous_sales,
        "average_sales_7d": average_sales
    }])
    demand = max(0, int(round(float(MODEL.predict(row)[0]))))
    recommended = int(round(demand * 1.05))
    return {"food": food_name, "demand": demand, "recommended": recommended,
            "potential_surplus": max(0, recommended - demand)}
