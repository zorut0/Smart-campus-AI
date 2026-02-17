import tensorflow as tf
from tensorflow.keras import layers

def build_model():
    model = tf.keras.Sequential([
        layers.Dense(24, activation="relu", input_shape=(4,)),
        layers.Dense(24, activation="relu"),
        layers.Dense(4, activation="linear")
    ])
    model.compile(
        optimizer="adam",
        loss="mse"
    )
    return model
