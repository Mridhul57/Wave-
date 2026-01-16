from flask import Flask, render_template, request, jsonify, redirect
import joblib
import numpy as np
from PIL import Image
import os
import database

app = Flask(__name__)

# Initialize DB
if not os.path.exists(database.DB_NAME):
    database.init_db()

# Load Models
MODEL_PATH_SENSOR = 'c:/Antigravitty/Minor Project Vibrasense/models/sensor_model.pkl'
MODEL_PATH_VISUAL = 'c:/Antigravitty/Minor Project Vibrasense/models/visual_model.pkl'

sensor_model = None
visual_model = None

try:
    sensor_model = joblib.load(MODEL_PATH_SENSOR)
    print("Sensor Model Loaded.")
except:
    print("WARNING: Sensor Model not found.")

try:
    visual_model = joblib.load(MODEL_PATH_VISUAL)
    print("Visual Model Loaded.")
except:
    print("WARNING: Visual Model not found.")

@app.route('/')
def index():
    return redirect('/dashboard')

@app.route('/dashboard')
def dashboard():
    stats = database.get_stats()
    return render_template('dashboard.html', stats=stats)

@app.route('/sensors')
def sensors_page():
    return render_template('sensors.html')

@app.route('/visual')
def visual_page():
    return render_template('visual.html')

@app.route('/history')
def history_page():
    logs = database.get_logs()
    return render_template('history.html', logs=logs)

@app.route('/analytics')
def analytics_page():
    return render_template('analytics.html')

@app.route('/api/stats')
def api_stats():
    return jsonify(database.get_stats())

@app.route('/api/sensor_history')
def api_sensor_history():
    return jsonify(database.get_sensor_history())

@app.route('/predict_sensors', methods=['POST'])
def predict_sensors():
    if not sensor_model:
        return jsonify({'error': 'Model not loaded'}), 500
    
    try:
        data = request.json
        vib = float(data['vibration'])
        temp = float(data['temperature'])
        
        reason = []
        if vib > 4.5: reason.append("High Vibration")
        if temp > 75: reason.append("High Temperature")
        reason_str = ", ".join(reason) if reason else "Normal"
        
        prediction = sensor_model.predict([[vib, temp]])[0]
        result = "FAULTY" if prediction == 1 else "HEALTHY"
        
        # Log to DB with numeric values
        database.add_log('SENSOR', result, f"Vib: {vib}, Temp: {temp} ({reason_str})", vib=vib, temp=temp)
        
        return jsonify({
            'status': result,
            'confidence': 'High',
            'reason': reason_str
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/predict_visual', methods=['POST'])
def predict_visual():
    if not visual_model:
        return jsonify({'error': 'Model not loaded'}), 500
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
        
    try:
        img = Image.open(file).convert('RGB')
        img = img.resize((128, 128))
        img_array = np.array(img)
        
        features = []
        for i in range(3): 
            features.append(np.mean(img_array[:,:,i]))
            features.append(np.std(img_array[:,:,i]))
            
        prediction = visual_model.predict([features])[0]
        probs = visual_model.predict_proba([features])[0]
        confidence = max(probs) * 100
        
        result = "RUSTY" if prediction == 1 else "CLEAN"
        
        # Log to DB
        database.add_log('VISUAL', result, f"Confidence: {confidence:.1f}%")
        
        return jsonify({
            'status': result,
            'confidence': f"{confidence:.1f}%"
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
