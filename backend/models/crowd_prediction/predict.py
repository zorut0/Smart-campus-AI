import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler
import os

MODEL_PATH = r"C:\Users\mahummadq\Desktop\smart-campus-ai\backend\models\crowd_prediction\lstm_model.h5"
DATA_PATH  = r"C:\Users\mahummadq\Desktop\smart-campus-ai\backend\data\crowd\people_count.csv"

if not os.path.exists(MODEL_PATH):
    print("ERROR: Model not found")
    exit()

if not os.path.exists(DATA_PATH):
    print("ERROR: CSV not found")
    exit()

print("Model and data found")

data = pd.read_csv(DATA_PATH)
counts = data["count"].values.reshape(-1, 1)

scaler = MinMaxScaler()
counts = scaler.fit_transform(counts)

if len(counts) < 10:
    print("ERROR: Not enough data")
    exit()

last_10 = counts[-10:].reshape(1, 10, 1)

# 🔑 KEY FIX HERE
model = load_model(MODEL_PATH, compile=False)

future = model.predict(last_10, verbose=0)
future = scaler.inverse_transform(future)

print("Predicted students in next time step:", int(future[0][0]))
