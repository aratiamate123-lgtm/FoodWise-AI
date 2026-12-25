# FoodWise AI – Intelligent Food Waste Prediction and Smart Redistribution Platform

## Project Overview

FoodWise AI is a web-based application designed to help food businesses manage food demand, reduce potential food waste, and support food redistribution.

The application uses Machine Learning to predict food demand based on historical sales information. It provides recommended food preparation quantities and estimates potential surplus.

It also allows users to record daily food activities, monitor analytics, and share surplus food donations with other registered users.

## Objectives

- Predict food demand using Machine Learning.
- Reduce over-preparation and potential food waste.
- Recommend suitable food preparation quantities.
- Track prepared, sold, and leftover food.
- Provide analytics through an interactive dashboard.
- Support food redistribution through donation listings.
- Provide user registration and login functionality.

## Technologies Used

**Frontend**
- HTML
- CSS
- JavaScript
- Bootstrap (if used in the project)

**Backend**
- Python
- Flask

**Machine Learning**
- Pandas
- NumPy
- Scikit-learn
- Random Forest Regressor

**Database**
- SQLite

**Visualization**
- Matplotlib
- Chart.js (if used in the project)

**Development Tools**
- Visual Studio Code
- Git and GitHub

## Main Features

### 1. User Authentication
- User registration and login.
- Password hashing.
- Separate user dashboards and private food records.

### 2. Food Records Management
- Add daily food records.
- Store prepared quantities and sold quantities.
- Calculate leftover food automatically.
- View previous records.

### 3. AI-Based Food Demand Prediction
- Predict food demand using a Random Forest model.
- Use food name, weekday, previous sales, and average sales as input features.
- Display predicted demand.

### 4. Smart Portion Recommendation
- Recommend preparation quantities using a 5% buffer above predicted demand.
- Estimate potential surplus.

### 5. Analytics Dashboard
- Display prediction statistics.
- Show average predicted demand.
- Identify frequently predicted food items.
- Visualize food demand using charts.
- Display model evaluation metrics.

### 6. Prediction History and CSV Export
- Save previous predictions.
- View prediction history.
- Export prediction records as a CSV file.

### 7. Food Donation and Redistribution
- Create surplus food donation listings.
- Allow other registered users to view available donations.
- Allow users to submit donation requests.

## Project Structure

```text
FoodWise-AI/
│
├── app.py
├── database.py
├── predictor.py
├── requirements.txt
├── README.md
├── .gitignore
├── foodwise.db
│
├── dataset/
│   └── raw/
│       └── sample_food_demand.csv
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── records.html
│   ├── predict.html
│   ├── donations.html
│   ├── about.html
│   ├── prediction_history.html
│   ├── register.html
│   └── login.html
│
├── static/
│   └── style.css
│
└── experiments/
```

## Installation and Execution

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the project folder

```bash
cd FoodWise-AI
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

### Step 4: Activate the virtual environment

Windows:

```powershell
.\venv\Scripts\activate
```

### Step 5: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 6: Run the application

```bash
python app.py
```

### Step 7: Open in a browser

```text
http://127.0.0.1:5000
```

## Machine Learning Workflow

1. Load the food demand dataset.
2. Preprocess the input features.
3. Encode categorical food names.
4. Split the dataset into training and testing data.
5. Train the Random Forest Regressor.
6. Predict food demand.
7. Calculate evaluation metrics.
8. Generate recommended portions and potential surplus estimates.

## Future Enhancements

- Integrate real-time restaurant sales data.
- Improve predictions using larger real-world datasets.
- Add location-based food donation matching.
- Introduce NGO verification.
- Add email or SMS notifications.
- Deploy the application to a cloud platform.
- Improve the donation request and tracking workflow.

## Important Notes and Limitations

- The included sample dataset contains demonstration data and is not a verified real-world restaurant dataset.
- Model performance depends on the quality and quantity of training data.
- The 5% preparation buffer is a planning rule, not a learned prediction.
- Potential surplus is an estimate, not a measurement of actual food waste.
- Donation listings are a demonstration workflow and do not guarantee collection.
- Food safety and expiry verification require separate checks.

## Author

Developed as a Software Development and Artificial Intelligence / Machine Learning project.

**Project Name:** FoodWise AI

**Domain:** Artificial Intelligence, Machine Learning, Web Development, Food Waste Management
