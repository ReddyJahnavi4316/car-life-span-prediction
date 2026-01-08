import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

data = pd.read_csv("data/car_data.csv")

X = data[['mileage']]
y = data['age']

model = LinearRegression()
model.fit(X, y)

MAX_LIFE_YEARS = 15

def predict_remaining_years(mileage):
    perdicted_age = model.predict([[mileage]])[0]
    remaining = MAX_LIFE_YEARS - perdicted_age
    return round(max(remaining, 0), 2)