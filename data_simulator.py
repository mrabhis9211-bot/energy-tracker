import csv
import time
import random
from datetime import datetime
import os

# Configuration
FILE_PATH = "energy_data.csv"
SENSORS = [
    {"id": "S1", "building": "Building_A", "floor": 1, "type": "HVAC"},
    {"id": "S2", "building": "Building_A", "floor": 1, "type": "Lighting"},
    {"id": "S3", "building": "Building_A", "floor": 2, "type": "HVAC"},
    {"id": "S4", "building": "Building_B", "floor": 1, "type": "Industrial"},
    {"id": "S5", "building": "Building_B", "floor": 1, "type": "Lighting"},
    {"id": "S6", "building": "Building_C", "floor": 5, "type": "Server_Room"},
]

def generate_data():
    # Initialize file with header if it doesn't exist
    file_exists = os.path.exists(FILE_PATH)
    
    print(f"Starting data simulation... writing to {FILE_PATH}")
    print("Press Ctrl+C to stop.")
    
    try:
        while True:
            # Open in append mode
            with open(FILE_PATH, 'a', newline='') as f:
                writer = csv.writer(f)
                
                # If file was just created, write header
                if os.path.getsize(FILE_PATH) == 0:
                    writer.writerow(["timestamp", "sensor_id", "building", "floor", "device_type", "consumption_kw"])
                
                # Pick a random sensor
                sensor = random.choice(SENSORS)
                
                # Base consumption logic
                if sensor["type"] == "HVAC":
                    base = 15.0
                elif sensor["type"] == "Industrial":
                    base = 60.0
                elif sensor["type"] == "Server_Room":
                    base = 40.0
                else:
                    base = 5.0
                
                # Normal variation
                consumption = base + random.uniform(-2, 5)
                
                # 3% chance of a massive spike (anomaly)
                is_anomaly = False
                if random.random() < 0.03:
                    consumption *= random.uniform(4, 8)
                    is_anomaly = True
                    print(f"🚨 ANOMALY: {sensor['id']} spiked to {consumption:.2f} kW")

                writer.writerow([
                    datetime.now().isoformat(),
                    sensor["id"],
                    sensor["building"],
                    sensor["floor"],
                    sensor["type"],
                    round(consumption, 2)
                ])
                f.flush()
            
            # Wait a bit before next reading
            time.sleep(random.uniform(0.1, 0.5))
            
    except KeyboardInterrupt:
        print("\nSimulation stopped.")

if __name__ == "__main__":
    generate_data()
