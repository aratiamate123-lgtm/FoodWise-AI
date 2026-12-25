from flask import Flask, render_template, request, redirect, url_for, flash,session
from database import init_db, get_db
from predictor import predict_demand, load_training_data
from datetime import datetime, timedelta
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score
from werkzeug.security import generate_password_hash
import csv
from functools import wraps
import io
import os


from flask import Response
from werkzeug.security import check_password_hash
def calculate_model_metrics():
    data = pd.read_csv("dataset/raw/sample_food_demand.csv")

    X = data[[
        "food_name",
        "weekday",
        "previous_sales",
        "average_sales_7d"
    ]]

    y = data["actual_sales"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    processor = ColumnTransformer([
        ("food", OneHotEncoder(handle_unknown="ignore"), ["food_name"])
    ], remainder="passthrough")

    model = Pipeline([
        ("processor", processor),
        ("regressor", RandomForestRegressor(
            n_estimators=120,
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = mean_squared_error(y_test, predictions) ** 0.5
    r2 = r2_score(y_test, predictions)

    return {
        "mae": round(float(mae), 2),
        "rmse": round(float(rmse), 2),
        "r2": round(float(r2), 2)
    }

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-development-key")
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function
 # Change this in production for security
app.secret_key = os.environ.get("SECRET_KEY", "local-development-key")
@app.before_request
def setup():
    init_db()


@app.route("/")
@login_required
def dashboard():
    db = get_db()
    user_id = session["user_id"]

    total_records = db.execute(
        "SELECT COUNT(*) FROM daily_records WHERE user_id = ?",
        (user_id,)
    ).fetchone()[0]

    totals = db.execute("""
        SELECT COALESCE(SUM(prepared_qty), 0),
               COALESCE(SUM(sold_qty), 0),
               COALESCE(SUM(leftover_qty), 0)
        FROM daily_records
        WHERE user_id = ?
    """, (user_id,)).fetchone()

    prepared_total = totals[0]
    leftover_total = totals[2]

    leftover_percentage = (
        round((leftover_total / prepared_total) * 100, 2)
        if prepared_total > 0 else 0
    )

    donations = db.execute(
        "SELECT COUNT(*) FROM donations WHERE user_id = ?",
        (user_id,)
    ).fetchone()[0]

    recent = db.execute("""
        SELECT r.record_date, f.name,
               r.prepared_qty, r.sold_qty, r.leftover_qty
        FROM daily_records r
        JOIN food_items f ON f.id = r.food_id
        WHERE r.user_id = ?
        ORDER BY r.record_date DESC, r.id DESC
        LIMIT 8
    """, (user_id,)).fetchall()

    db.close()

    return render_template(
        "dashboard.html",
        total_records=total_records,
        prepared=totals[0],
        sold=totals[1],
        leftover=totals[2],
        leftover_percentage=leftover_percentage,
        donations=donations,
        recent=recent
    )


@app.route("/records", methods=["GET", "POST"])
@login_required
def records():
    db = get_db()
    user_id = session["user_id"]

    if request.method == "POST":
        name = request.form["food_name"].strip()
        date = request.form["record_date"]
        prepared = int(request.form["prepared_qty"])
        sold = int(request.form["sold_qty"])

        if not name or prepared < 0 or sold < 0 or sold > prepared:
            flash("Enter a food name and valid quantities.", "error")
            db.close()
            return redirect(url_for("records"))

        leftover = prepared - sold

        db.execute(
            "INSERT OR IGNORE INTO food_items(name) VALUES (?)",
            (name,)
        )

        food_id = db.execute(
            "SELECT id FROM food_items WHERE name=?",
            (name,)
        ).fetchone()["id"]

        db.execute("""
            INSERT INTO daily_records
            (food_id, record_date, prepared_qty, sold_qty, leftover_qty, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (food_id, date, prepared, sold, leftover, user_id))

        db.commit()
        db.close()

        flash("Daily food record saved.", "success")
        return redirect(url_for("records"))

    rows = db.execute("""
    SELECT * FROM donations
    ORDER BY id DESC
""").fetchall()

    db.close()

    return render_template(
        "records.html",
        rows=rows,
        today=datetime.now().strftime("%Y-%m-%d")
    )



@app.route("/predict", methods=["GET", "POST"])
@login_required
def predict():
    result = None
    error = None

    if request.method == "POST":
        try:
            food = request.form["food_name"].strip()
            weekday = int(request.form["weekday"])
            previous = float(request.form["previous_sales"])
            avg7 = float(request.form["average_sales"])

            result = predict_demand(food, weekday, previous, avg7)

            db = get_db()
            db.execute("""
                INSERT INTO prediction_history
                (food_name, weekday, previous_sales, average_sales,
                 predicted_demand, recommended_portions,
                 potential_surplus, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                food,
                weekday,
                previous,
                avg7,
                result["demand"],
                result["recommended"],
                result["potential_surplus"],
                session["user_id"]
            ))

            db.commit()
            db.close()

        except Exception as exc:
            error = str(exc)

    return render_template(
        "predict.html",
        result=result,
        error=error
    )



@app.route("/prediction-history")
@login_required
def prediction_history():
    db = get_db()

    predictions = db.execute("""
        SELECT * FROM prediction_history
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    db.close()

    return render_template(
        "prediction_history.html",
        predictions=predictions
    )



@app.route("/export-predictions")
@login_required
def export_predictions():
    db = get_db()

    predictions = db.execute("""
        SELECT food_name, weekday, previous_sales,
               average_sales, predicted_demand,
               recommended_portions, potential_surplus,
               created_at
        FROM prediction_history
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    db.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Food Name", "Weekday", "Previous Sales",
        "Average Sales", "Predicted Demand",
        "Recommended Portions", "Potential Surplus",
        "Created At"
    ])

    for p in predictions:
        writer.writerow([
            p["food_name"], p["weekday"],
            p["previous_sales"], p["average_sales"],
            p["predicted_demand"], p["recommended_portions"],
            p["potential_surplus"], p["created_at"]
        ])

    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=foodwise_predictions.csv"
        }
    )


@app.route("/analytics")
@login_required
def analytics():
    db = get_db()
    user_id = session["user_id"]

    total_predictions = db.execute(
        "SELECT COUNT(*) FROM prediction_history WHERE user_id = ?",
        (user_id,)
    ).fetchone()[0]

    average_demand = db.execute(
        "SELECT AVG(predicted_demand) FROM prediction_history WHERE user_id = ?",
        (user_id,)
    ).fetchone()[0] or 0

    most_predicted_food = db.execute("""
        SELECT food_name, COUNT(*) AS total
        FROM prediction_history
        WHERE user_id = ?
        GROUP BY food_name
        ORDER BY total DESC
        LIMIT 1
    """, (user_id,)).fetchone()

    demand_chart = db.execute("""
        SELECT food_name, AVG(predicted_demand) AS avg_demand
        FROM prediction_history
        WHERE user_id = ?
        GROUP BY food_name
        ORDER BY avg_demand DESC
    """, (user_id,)).fetchall()

    chart_labels = [row["food_name"] for row in demand_chart]
    chart_values = [round(row["avg_demand"], 2) for row in demand_chart]

    model_metrics = calculate_model_metrics()
    db.close()

    return render_template(
        "analytics.html",
        model_metrics=model_metrics,
        total_predictions=total_predictions,
        average_demand=round(average_demand, 2),
        most_predicted_food=most_predicted_food,
        chart_labels=chart_labels,
        chart_values=chart_values
    )



@app.route("/donations", methods=["GET", "POST"])
@login_required
def donations():
    db = get_db()
    user_id = session["user_id"]

    if request.method == "POST":
        food = request.form["food_name"].strip()
        quantity = int(request.form["quantity"])
        deadline = request.form["deadline"]
        donor = request.form["donor_name"].strip()

        if not food or not donor or quantity <= 0:
            flash("Please enter valid donation details.", "error")
        else:
            db.execute("""
                INSERT INTO donations
                (food_name, quantity, deadline, donor_name, status, user_id)
                VALUES (?, ?, ?, ?, 'Available', ?)
            """, (food, quantity, deadline, donor, user_id))

            db.commit()
            flash("Surplus listing created.", "success")

        db.close()
        return redirect(url_for("donations"))

    rows = db.execute("""
        SELECT * FROM donations
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,)).fetchall()

    db.close()

    return render_template("donations.html", rows=rows)



@app.route("/donations/<int:donation_id>/claim", methods=["POST"])
@login_required
def claim(donation_id):
    db = get_db()
    ngo = request.form["ngo_name"].strip()
    user_id = session["user_id"]

    if ngo:
        db.execute("""
            UPDATE donations
SET status = ?, ngo_name = ?
WHERE id = ? AND status = 'Available'
        """, ("Requested by " + ngo, ngo, donation_id))

        db.commit()
        flash("Request submitted. Contact the donor to confirm collection.", "success")

    db.close()
    return redirect(url_for("donations"))


@app.route("/about")
def about():
    return render_template("about.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"].strip()

        password_hash = generate_password_hash(password)

        db = get_db()

        try:
            db.execute("""
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            """, (username, email, password_hash))

            db.commit()
            flash("Registration successful! You can now log in.")

            return redirect(url_for("login"))

        except Exception:
            flash("Username or email already exists.")

        finally:
            db.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"].strip()

        db = get_db()

        user = db.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        db.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            flash("Login successful!")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.")
    return redirect(url_for("login"))




if __name__ == "__main__":
    init_db()
    app.run(debug=True)



