
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Connect to FoodWise database
connection = sqlite3.connect("foodwise.db")

# Read food records
data = pd.read_sql_query("""
SELECT f.name AS food_name,
       SUM(r.prepared_qty) AS prepared,
       SUM(r.sold_qty) AS sold,
       SUM(r.leftover_qty) AS leftover
FROM daily_records r
JOIN food_items f ON f.id = r.food_id
GROUP BY f.name
""", connection)

connection.close()

if data.empty:
    print("No food records available. Add records on the website first.")
else:
    data.set_index("food_name")[["prepared", "sold", "leftover"]].plot(
        kind="bar", figsize=(10, 6)
    )

    plt.title("FoodWise AI - Food Analysis")
    plt.xlabel("Food Items")
    plt.ylabel("Quantity")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
