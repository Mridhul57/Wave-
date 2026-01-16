import pandas as pd
import numpy as np
import os

def generate_sensor_data(n_samples=1000):
    """
    Generates synthetic data for Lathe Machine Condition Monitoring.
    
    Features:
    - Vibration (mm/s): Normal range 0-4, Faulty > 5
    - Temperature (C): Normal range 20-70, Faulty > 80
    
    Labels:
    - 0: Healthy
    - 1: Faulty
    """
    np.random.seed(42)
    
    # Generate Healthy Data (Class 0)
    n_healthy = int(n_samples * 0.6)
    vib_healthy = np.random.normal(loc=2.0, scale=1.0, size=n_healthy)
    temp_healthy = np.random.normal(loc=50.0, scale=10.0, size=n_healthy)
    
    # Clip to realistic positive values
    vib_healthy = np.clip(vib_healthy, 0, 4.5)
    temp_healthy = np.clip(temp_healthy, 20, 75)
    
    labels_healthy = np.zeros(n_healthy)
    
    # Generate Faulty Data (Class 1)
    # Faults can be due to high vib, high temp, or both
    n_faulty = n_samples - n_healthy
    
    # Mix of fault types
    vib_faulty = []
    temp_faulty = []
    
    for _ in range(n_faulty):
        fault_type = np.random.choice(['vib', 'temp', 'both'])
        
        if fault_type == 'vib':
            v = np.random.normal(loc=7.0, scale=1.5)
            t = np.random.normal(loc=50.0, scale=10.0)
        elif fault_type == 'temp':
            v = np.random.normal(loc=2.0, scale=1.0)
            t = np.random.normal(loc=95.0, scale=10.0)
        else: # both
            v = np.random.normal(loc=7.0, scale=1.5)
            t = np.random.normal(loc=95.0, scale=10.0)
            
        # Clip to ensure they remain in realistic (but faulty) ranges logic
        # But allow some noise to overlap slightly to make ML necessary
        vib_faulty.append(max(0, v))
        temp_faulty.append(max(20, t))
        
    vib_faulty = np.array(vib_faulty)
    temp_faulty = np.array(temp_faulty)
    labels_faulty = np.ones(n_faulty)
    
    # Combine
    vibration = np.concatenate([vib_healthy, vib_faulty])
    temperature = np.concatenate([temp_healthy, temp_faulty])
    labels = np.concatenate([labels_healthy, labels_faulty])
    
    # Shuffle
    indices = np.arange(n_samples)
    np.random.shuffle(indices)
    
    df = pd.DataFrame({
        'vibration': vibration[indices],
        'temperature': temperature[indices],
        'label': labels[indices]
    })
    
    output_dir = 'c:/Antigravitty/Minor Project Vibrasense/generated_dataset'
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'sensor_data.csv')
    
    df.to_csv(output_path, index=False)
    print(f"Generated {n_samples} samples and saved to {output_path}")
    print(df.head())

if __name__ == "__main__":
    generate_sensor_data()
