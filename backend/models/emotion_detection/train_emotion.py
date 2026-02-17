import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout

img_size = 48

train = ImageDataGenerator(rescale=1./255)
test = ImageDataGenerator(rescale=1./255)

train_data = train.flow_from_directory(
    "data/emotion/train",
    target_size=(img_size, img_size),
    color_mode="grayscale",
    class_mode="categorical"
)

test_data = test.flow_from_directory(
    "data/emotion/test",
    target_size=(img_size, img_size),
    color_mode="grayscale",
    class_mode="categorical"
)

model = Sequential([
    tf.keras.Input(shape=(48,48,1)),
    Conv2D(32,(3,3),activation='relu'),
    MaxPooling2D(2,2),
    Conv2D(64,(3,3),activation='relu'),
    MaxPooling2D(2,2),
    Flatten(),
    Dense(128,activation='relu'),
    Dropout(0.3),
    Dense(7,activation='softmax')
])

model.compile(optimizer='adam',loss='categorical_crossentropy',metrics=['accuracy'])
model.fit(train_data, epochs=10, validation_data=test_data)
model.save("models/emotion_detection/emotion_model.h5")
