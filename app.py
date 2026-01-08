from flask import Flask, render_template, request
from model import predict_remaining_years
from database import get_db_connection
import matplotlib.pyplot as plt
import pandas as pd
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    mileage = int(request.form['mileage'])

    remaining_years = predict_remaining_years(mileage)

    if remaining_years > 7:
        status = "Good"
    elif remaining_years > 3:
        status = "Moderate"
    else:
        status = "Critical"

    db = None
    cursor = None

    # Save to DB
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO predictions (mileage, remaining_years) VALUES (%s, %s)",
            (mileage, remaining_years)
        )
        db.commit()
    except Exception as e:
        print("database error:", e)
    finally:
        if cursor:
            cursor.close()
        if db:
            db.close()

    # Graph generation
    data_path = os.path.join(BASE_DIR, "data", "car_data.csv")
    graph_path = os.path.join(BASE_DIR, "static", "regression_plot.png")
    data = pd.read_csv(data_path)

    plt.scatter(data['mileage'], data['age'], label="Training Data")

    predicted_age = 15 - remaining_years
    plt.scatter(mileage, predicted_age, color='red', label="User Input")
    
    plt.xlabel("Mileage (km)")
    plt.ylabel("Car Age (years)")
    plt.title("Mileage vs Age (Linear Regression)")
    plt.legend()
    
    plt.savefig(graph_path)
    plt.close()

    return render_template(
        'result.html',
        mileage=mileage,
        years=remaining_years,
        status=status
    )

if __name__ == '__main__':
    app.run(debug=True)
