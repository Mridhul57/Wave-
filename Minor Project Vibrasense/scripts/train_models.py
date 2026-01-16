import os
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from PIL import Image

def train_sensor_model():
    print("Training Sensor Model...")
    data_path = 'c:/Antigravitty/Minor Project Vibrasense/generated_dataset/sensor_data.csv'
    if not os.path.exists(data_path):
        print("Sensor data not found! Please run generate_data.py first.")
        return

    df = pd.read_csv(data_path)
    X = df[['vibration', 'temperature']]
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"Sensor Model Accuracy: {acc * 100:.2f}%")

    os.makedirs('c:/Antigravitty/Minor Project Vibrasense/models', exist_ok=True)
    joblib.dump(model, 'c:/Antigravitty/Minor Project Vibrasense/models/sensor_model.pkl')
    print("Saved sensor_model.pkl")

def train_visual_model():
    print("\nTraining Visual Model...")
    base_dir = 'c:/Antigravitty/Minor Project Vibrasense/generated_dataset'
    categories = {'clean': 0, 'rusty': 1}
    
    data = []
    labels = []

    # Check if we have images
    if not os.path.exists(os.path.join(base_dir, 'clean')) or not os.path.exists(os.path.join(base_dir, 'rusty')):
        print("Image directories not found!")
        return

    for category, label in categories.items():
        path = os.path.join(base_dir, category)
        for file in os.listdir(path):
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                try:
                    img_path = os.path.join(path, file)
                    img = Image.open(img_path).convert('RGB')
                    img = img.resize((128, 128))
                    
                    # Simple Feature Extraction: Mean Color + Standard Deviation
                    # This works surprisingly well for Rust vs Clean (Orange vs Grey)
                    img_array = np.array(img)
                    
                    # Statistical features per channel
                    features = []
                    for i in range(3): # R, G, B
                        features.append(np.mean(img_array[:,:,i]))
                        features.append(np.std(img_array[:,:,i]))
                    
                    data.append(features)
                    labels.append(label)
                except Exception as e:
                    print(f"Error processing {file}: {e}")

    if len(data) < 2:
        print("Not enough image data to train! Needs at least 2 images.")
        return

    X = np.array(data)
    y = np.array(labels)

    # Train SVM
    model = SVC(probability=True, kernel='linear')
    model.fit(X, y)
    
    # Evaluate on trailing data (if enough exists)
    acc = model.score(X, y)
    print(f"Visual Model Training Accuracy: {acc * 100:.2f}% (Note: Tested on training set due to small data)")

    joblib.dump(model, 'c:/Antigravitty/Minor Project Vibrasense/models/visual_model.pkl')
    print("Saved visual_model.pkl")

if __name__ == "__main__":
    train_sensor_model()
    train_visual_model()
