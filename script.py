# Create sample utility log files for testing
import json
import datetime
import random
import pandas as pd
import csv

# Generate sample SCADA logs for electricity utility
def generate_scada_logs():
    scada_logs = []
    timestamps = []
    
    for i in range(200):
        timestamp = datetime.datetime.now() - datetime.timedelta(minutes=random.randint(1, 10080))  # Last week
        severity_levels = ['INFO', 'WARNING', 'ERROR', 'CRITICAL', 'DEBUG']
        system_components = ['RTU_001', 'RTU_002', 'RTU_003', 'SUBSTATION_A', 'SUBSTATION_B', 
                           'TRANSFORMER_T1', 'TRANSFORMER_T2', 'BREAKER_CB01', 'BREAKER_CB02']
        
        log_messages = [
            "Voltage level nominal at {} kV",
            "Current reading: {} A detected", 
            "Power flow: {} MW recorded",
            "Temperature warning: {} °C at transformer",
            "Communication timeout with device {}",
            "Protective relay operation detected",
            "Load transfer completed successfully",
            "Equipment maintenance required",
            "System frequency deviation: {} Hz",
            "Grid synchronization established",
            "Alarm condition cleared",
            "Manual operator intervention required",
            "Automatic load shedding activated",
            "Backup power source engaged",
            "Network topology change detected"
        ]
        
        severity = random.choice(severity_levels)
        component = random.choice(system_components)
        message_template = random.choice(log_messages)
        
        if "{}" in message_template:
            if "kV" in message_template:
                value = round(random.uniform(11.0, 500.0), 1)
            elif "A" in message_template:
                value = round(random.uniform(50.0, 2000.0), 1)
            elif "MW" in message_template:
                value = round(random.uniform(10.0, 500.0), 2)
            elif "°C" in message_template:
                value = round(random.uniform(60.0, 120.0), 1)
            elif "Hz" in message_template:
                value = round(random.uniform(59.5, 60.5), 2)
            else:
                value = component
            message = message_template.format(value)
        else:
            message = message_template
            
        log_entry = {
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S.%f'),
            'severity': severity,
            'component': component,
            'message': message,
            'event_id': f'EVT_{i+1:06d}',
            'user': 'SYSTEM' if random.random() > 0.3 else f'OPERATOR_{random.randint(1,5)}'
        }
        
        scada_logs.append(log_entry)
    
    return scada_logs

# Generate power generation logs
def generate_generation_logs():
    gen_logs = []
    
    for i in range(150):
        timestamp = datetime.datetime.now() - datetime.timedelta(minutes=random.randint(1, 10080))
        units = ['UNIT_1', 'UNIT_2', 'UNIT_3', 'WIND_FARM_A', 'SOLAR_FARM_B']
        
        log_messages = [
            "Generator output: {} MW",
            "Turbine efficiency: {}%",
            "Fuel consumption rate: {} gallons/hour", 
            "Steam pressure: {} PSI",
            "Generator tripped offline",
            "Unit startup sequence initiated",
            "Unit shutdown procedure completed",
            "Maintenance window scheduled",
            "Environmental emissions within limits",
            "Cooling system temperature: {} °F"
        ]
        
        unit = random.choice(units)
        message_template = random.choice(log_messages)
        severity = random.choice(['INFO', 'WARNING', 'ERROR'])
        
        if "{}" in message_template:
            if "MW" in message_template:
                value = round(random.uniform(50.0, 800.0), 1)
            elif "%" in message_template:
                value = round(random.uniform(85.0, 98.5), 1)
            elif "gallons" in message_template:
                value = round(random.uniform(100.0, 500.0), 1)
            elif "PSI" in message_template:
                value = round(random.uniform(800.0, 1200.0), 1)
            elif "°F" in message_template:
                value = round(random.uniform(180.0, 250.0), 1)
            message = message_template.format(value)
        else:
            message = message_template
            
        log_entry = {
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S.%f'),
            'severity': severity,
            'unit': unit,
            'message': message,
            'event_id': f'GEN_{i+1:06d}',
            'operator': f'OP_{random.randint(1,10)}'
        }
        
        gen_logs.append(log_entry)
    
    return gen_logs

# Generate distribution network logs
def generate_distribution_logs():
    dist_logs = []
    
    for i in range(180):
        timestamp = datetime.datetime.now() - datetime.timedelta(minutes=random.randint(1, 10080))
        feeders = ['FEEDER_101', 'FEEDER_102', 'FEEDER_103', 'FEEDER_201', 'FEEDER_202']
        
        log_messages = [
            "Outage detected on circuit {}",
            "Power restoration completed for {} customers",
            "Voltage regulator adjustment required",
            "Capacitor bank switched {}",
            "Fault current detected: {} A",
            "Load imbalance warning",
            "Tree contact alarm",
            "Equipment failure reported",
            "Service restoration in progress", 
            "Planned maintenance outage started"
        ]
        
        feeder = random.choice(feeders)
        message_template = random.choice(log_messages)
        severity = random.choice(['INFO', 'WARNING', 'ERROR', 'CRITICAL'])
        
        if "{}" in message_template and "customers" in message_template:
            value = random.randint(50, 5000)
            message = message_template.format(value)
        elif "{}" in message_template and "circuit" in message_template:
            message = message_template.format(feeder)
        elif "{}" in message_template and "switched" in message_template:
            value = random.choice(['ON', 'OFF'])
            message = message_template.format(value)
        elif "{}" in message_template and "A" in message_template:
            value = round(random.uniform(500.0, 3000.0), 1)
            message = message_template.format(value)
        else:
            message = message_template
            
        log_entry = {
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S.%f'),
            'severity': severity,
            'feeder': feeder,
            'message': message,
            'event_id': f'DIST_{i+1:06d}',
            'location': f'SECTOR_{random.randint(1,20)}'
        }
        
        dist_logs.append(log_entry)
    
    return dist_logs

# Create all sample logs
scada_logs = generate_scada_logs()
generation_logs = generate_generation_logs()
distribution_logs = generate_distribution_logs()

print(f"Generated {len(scada_logs)} SCADA logs")
print(f"Generated {len(generation_logs)} Generation logs") 
print(f"Generated {len(distribution_logs)} Distribution logs")

# Save logs to JSON files
with open('sample_scada_logs.json', 'w') as f:
    json.dump(scada_logs, f, indent=2)

with open('sample_generation_logs.json', 'w') as f:
    json.dump(generation_logs, f, indent=2)
    
with open('sample_distribution_logs.json', 'w') as f:
    json.dump(distribution_logs, f, indent=2)

# Also create CSV versions
scada_df = pd.DataFrame(scada_logs)
scada_df.to_csv('sample_scada_logs.csv', index=False)

gen_df = pd.DataFrame(generation_logs)
gen_df.to_csv('sample_generation_logs.csv', index=False)

dist_df = pd.DataFrame(distribution_logs)  
dist_df.to_csv('sample_distribution_logs.csv', index=False)

print("\nSample log files created:")
print("- sample_scada_logs.json/csv")
print("- sample_generation_logs.json/csv") 
print("- sample_distribution_logs.json/csv")