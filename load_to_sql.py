import pandas as pd
import psycopg2
import random

# DB Connection Config - UPDATE YOUR PASSWORD HERE
DB_PARAMS = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "1234",  # 🔑 Replace this with your actual master password
    "host": "localhost",
    "port": "5432"
}

def load_and_simulate_climate_risk():
    print("🔌 Connecting to PostgreSQL Database...")
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cur = conn.cursor()
    except Exception as e:
        print(f"❌ Connection Error: Could not connect to the database. Details: {e}")
        return
    
    # This safely clears any old rows so you can run the script multiple times without duplicates
    print("🧹 Cleaning old table records to ensure a fresh upload...")
    cur.execute("TRUNCATE fact_infrastructure_risk, dim_chattogram_assets RESTART IDENTITY CASCADE;")
    
    # 1. Read your augmented CSV data
    try:
        df = pd.read_csv('refined_chattogram_assets.csv')
    except FileNotFoundError:
        print("❌ Error: 'refined_chattogram_assets.csv' not found in this directory!")
        return
    
    print(f"📥 Found {len(df)} assets. Loading dimensions into dim_chattogram_assets and calculating climate facts...")
    
    for idx, row in df.iterrows():
        cur.execute("""
            INSERT INTO dim_chattogram_assets (asset_name, facility_type, square_footage, estimated_value_usd, latitude, longitude)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING asset_id;
        """, (row['asset_name'], row['facility_type'], int(row['square_footage']), float(row['estimated_value_usd']), float(row['latitude']), float(row['longitude'])))
        
        asset_id = cur.fetchone()[0]
        
        # 2. SIMULATE CLIMATE RISK FACT METRICS PER ASSET across 3 distinct climate scenarios
        for scenario in ['Baseline', '2030 Inundation High-Risk', '2050 Extreme Surge']:
            
            if scenario == 'Baseline':
                zone = random.choice(['Safe', 'Moderate'])
                resilience = random.uniform(75, 98)
                loss_factor = random.uniform(0.0, 0.10)
            elif scenario == '2030 Inundation High-Risk':
                zone = random.choice(['Moderate', 'High'])
                resilience = random.uniform(50, 80)
                loss_factor = random.uniform(0.15, 0.40)
            else: # 2050 Extreme
                zone = random.choice(['High', 'Critical'])
                resilience = random.uniform(20, 55)
                loss_factor = random.uniform(0.45, 0.85)
                
            distance_to_coast = round(random.uniform(150, 5000), 2)
            val_at_risk = round(float(row['estimated_value_usd']) * loss_factor, 2)
            
            cur.execute("""
                INSERT INTO fact_infrastructure_risk (asset_id, flood_susceptibility_zone, distance_to_coastline_meters, monsoon_scenario, asset_resilience_score, capital_at_risk_usd)
                VALUES (%s, %s, %s, %s, %s, %s);
            """, (asset_id, zone, distance_to_coast, scenario, round(resilience, 2), val_at_risk))
            
    conn.commit()
    cur.close()
    conn.close()
    print("🎉 Data integration pipeline complete! Tables are completely populated.")

if __name__ == "__main__":
    load_and_simulate_climate_risk()