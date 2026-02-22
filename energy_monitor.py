import pathway as pw
import os

def run_energy_monitor():
    # 1. Define the schema for our incoming IoT data
    class EnergySchema(pw.Schema):
        timestamp: str
        sensor_id: str
        building: str
        floor: int
        device_type: str
        consumption_kw: float

    # 2. Read from the CSV file in streaming mode
    # Pathway will watch this file for new appends
    input_table = pw.io.csv.read(
        "energy_data.csv",
        schema=EnergySchema,
        mode="streaming",
        autocommit_duration_ms=100  # Process data every 100ms
    )

    # 3. Real-time Aggregations
    
    # A. Aggregation by Building
    building_stats = input_table.groupby(pw.this.building).reduce(
        building=pw.this.building,
        avg_usage=pw.reducers.avg(pw.this.consumption_kw),
        max_usage=pw.reducers.max(pw.this.consumption_kw),
        sensor_count=pw.reducers.count()
    )

    # B. Aggregation by Device Type
    type_stats = input_table.groupby(pw.this.device_type).reduce(
        device_type=pw.this.device_type,
        total_consumption=pw.reducers.sum(pw.this.consumption_kw),
        avg_consumption=pw.reducers.avg(pw.this.consumption_kw)
    )

    # 4. Anomaly Detection Logic
    # We define an anomaly as any reading > 100kW (specific to our simulator's scale)
    # or significantly above average for that building (simplified for this demo)
    anomalies = input_table.filter(pw.this.consumption_kw > 100)
    
    alerts = anomalies.select(
        pw.this.timestamp,
        pw.this.sensor_id,
        pw.this.building,
        pw.this.consumption_kw,
        alert_msg=pw.apply(lambda x: f"⚠️ CRITICAL SPIKE: {x} kW detected!", pw.this.consumption_kw)
    )

    # 5. Output results to files (CSV) for real-time monitoring
    # In a production app, you might send this to Kafka, a database, or a dashboard.
    pw.io.csv.write(building_stats, "output_building_stats.csv")
    pw.io.csv.write(type_stats, "output_type_stats.csv")
    pw.io.csv.write(alerts, "output_alerts.csv")

    print("--- REAL-TIME ENERGY MONITORING STARTED ---")
    print("Monitoring files: output_building_stats.csv, output_type_stats.csv, output_alerts.csv")

    # Start the Pathway engine
    pw.run()

if __name__ == "__main__":
    # Ensure the data file exists before starting to avoid immediate errors
    if not os.path.exists("energy_data.csv"):
        with open("energy_data.csv", "w") as f:
            f.write("timestamp,sensor_id,building,floor,device_type,consumption_kw\n")
            
    run_energy_monitor()
