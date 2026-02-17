import pandas as pd
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from sklearn.preprocessing import MinMaxScaler

data = pd.read_csv("data/crowd/people_count.csv")
counts = data["count"].values.reshape(-1,1)

scaler = MinMaxScaler()
counts = scaler.fit_transform(counts)

X, y = [], []
for i in range(len(counts)-10):
    X.append(counts[i:i+10])
    y.append(counts[i+10])

X, y = np.array(X), np.array(y)

model = Sequential([
    LSTM(50, return_sequences=True, input_shape=(10,1)),
    LSTM(50),
    Dense(1)
])

model.compile(optimizer='adam', loss='mse')
model.fit(X, y, epochs=20)

model.save("models/crowd_prediction/lstm_model.h5")
