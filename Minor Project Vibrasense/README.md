# Vibrasense - Condition Monitoring System

A Machine Learning based condition monitoring system for Lathe Machines.
Tracks Vibration, Temperature, and Visual defects (Rust).

## Setup Instructions

### 1. Install Dependencies
Make sure you have Python installed.
```bash
pip install -r requirements.txt
```

### 2. Generate Data & Train Models
Since this is a fresh project, you need to generate the synthetic dataset and train the models first.
```bash
# Generate synthetic sensor data (CSV)
python scripts/generate_data.py

# Train the ML models (Sensors & Visual)
python scripts/train_models.py
```

### 3. Run the Web Application
```bash
python app.py
```
Open your browser at `http://localhost:5000`.

## Features
- **Sensor Dashboard**: Input Vibration and Temperature values. System predicts "Healthy" or "Faulty".
- **Visual Inspection**: Upload an image of a machine part. System detects Rust vs Clean surface.
- **REST API**: Backend endpoints `/predict_sensors` and `/predict_visual`.
- **Synthetic Data**: Includes scripts to generate training data for demonstration.
