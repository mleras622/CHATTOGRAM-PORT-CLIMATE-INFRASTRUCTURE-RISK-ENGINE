import requests
import pandas as pd
import json

def extract_chattogram_logistics():
    print("🚀 PM Directive [Day 1]: Mining live industrial assets for Chattogram Port Zone...")
    
    url = "http://overpass-api.de/api/interpreter"
    
    # Precise bounding box coordinates for the Chattogram port/industrial belt
    # Overpass QL syntax: node/way[key=value](south, west, north, east)
    query = """
    [out:json][timeout:60];
    (
      node["building"="warehouse"](22.22, 91.74, 22.35, 91.84);
      way["building"="warehouse"](22.22, 91.74, 22.35, 91.84);
      node["industrial"~"port|logistics|depot"](22.22, 91.74, 22.35, 91.84);
      way["industrial"~"port|logistics|depot"](22.22, 91.74, 22.35, 91.84);
    );
    out center;
    """
    
    try:
        # Create a custom User-Agent to bypass the API's anti-bot firewall
        custom_headers = {
            "User-Agent": "LogisticsClimateEngine_PortfolioProject/1.0",
            "Referer": "https://github.com/yourusername" # You can leave this as a dummy URL for now
        }
        
        # Pass the headers into our POST request
        response = requests.post(url, data={'data': query}, headers=custom_headers)
        
        if response.status_code == 200:
            elements = response.json().get('elements', [])
            print(f"📡 API Connection Successful. Retrieved {len(elements)} raw elements.")
            return elements
        else:
            print(f"❌ API Error: Received status code {response.status_code}")
            print(f"Server Response: {response.text}") # Added this to catch any other error messages
            return []
    except Exception as e:
        print(f"❌ Connection Failed: {str(e)}")
        return []

def process_and_save_raw_data(elements):
    if not elements:
        print("⚠️ No data to process. Pipeline aborted.")
        return
        
    records = []
    for i, elem in enumerate(elements):
        # Extract location coordinates (handling both point nodes and polygon centers)
        lat = elem.get('lat', elem.get('center', {}).get('lat'))
        lon = elem.get('lon', elem.get('center', {}).get('lon'))
        tags = elem.get('tags', {})
        
        if lat and lon:
            records.append({
                "asset_id_raw": elem.get("id"),
                "asset_name": tags.get("name", f"Chattogram Industrial Asset #{i+1}"),
                "facility_type": tags.get("industrial", tags.get("building", "Logistics Warehouse")),
                "latitude": float(lat),
                "longitude": float(lon),
                "osm_tags_dump": json.dumps(tags) # Storing the raw unrefined tags as JSON text
            })
            
    df = pd.DataFrame(records)
    
    # Save the raw, unrefined data locally to simulate an on-disk landing zone
    output_filename = "raw_chattogram_assets.csv"
    df.to_csv(output_filename, index=False)
    
    print(f"💾 Success! Saved {len(df)} unrefined records to '{output_filename}'")
    print("\n--- Raw Data Pipeline Sample Preview ---")
    print(df[['asset_name', 'facility_type', 'latitude', 'longitude']].head(3))

if __name__ == "__main__":
    raw_nodes = extract_chattogram_logistics()
    process_and_save_raw_data(raw_nodes)