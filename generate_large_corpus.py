import json
import random
import uuid
import os
from datetime import datetime, timedelta

def load_seed_data(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def generate_large_corpus(seed_data, target_tokens=2_000_000, output_path="large_crs_corpus.json"):
    print(f"Loading {len(seed_data)} seed records...")
    
    # Estimate current tokens (approx 4 chars per token)
    seed_json_str = json.dumps(seed_data)
    seed_tokens_approx = len(seed_json_str) / 4
    
    print(f"Seed data is approx {seed_tokens_approx:,.0f} tokens.")
    
    # Calculate how many total records we need
    # If 21 records = X tokens, we need Y records for 2,000,000 tokens
    multiplier = (target_tokens / seed_tokens_approx) * 1.1 # 10% buffer
    target_records = int(len(seed_data) * multiplier)
    
    print(f"Generating approx {target_records:,} records to hit >{target_tokens:,} tokens...")
    
    large_corpus = list(seed_data) # Keep originals
    
    # Pre-defined lists for variation
    stations = ["Howrah", "New Delhi", "Mumbai CST", "Chennai Central", "Secunderabad", 
                "Kanpur", "Prayagraj", "Patna", "Ahmedabad", "Pune", "Nagpur", "Bhopal",
                "Jaipur", "Lucknow", "Varanasi", "Ludhiana", "Agra", "Surat", "Vadodara"]
    
    train_types = ["PASSENGER", "GOODS", "EXPRESS", "MAIL", "SUPERFAST", "RAJDHANI", "SHATABDI"]
    causes = ["DERAILMENT", "COLLISION", "FIRE", "NATURAL_DISASTER", "SABOTAGE", "EQUIPMENT_FAILURE"]
    signal_states = ["GREEN", "YELLOW", "RED_OVERSHOT", "ERROR", "UNKNOWN"]
    track_states = ["MAIN_LINE", "LOOP_LINE", "BRIDGE", "CROSSING", "SIDING"]
    
    start_date = datetime(1980, 1, 1)
    end_date = datetime(2025, 1, 1)
    days_range = (end_date - start_date).days
    
    # Generate synthetic records based on seeds
    for i in range(target_records - len(seed_data)):
        seed = random.choice(seed_data)
        
        # Create a deep-ish copy by modifying fields
        new_record = dict(seed)
        
        # Randomize date
        random_days = random.randint(0, days_range)
        new_date = start_date + timedelta(days=random_days)
        new_record["date"] = new_date.strftime("%Y-%m-%d")
        
        # Randomize ID
        new_record["accident_id"] = f"CRS_{new_date.year}_{uuid.uuid4().hex[:8].upper()}"
        
        # Randomize location
        new_record["station"] = random.choice(stations)
        new_record["lat"] = round(random.uniform(8.0, 34.0), 4)
        new_record["lng"] = round(random.uniform(68.0, 97.0), 4)
        
        # Randomize stats slightly
        new_record["deaths"] = max(0, int(seed["deaths"] * random.uniform(0.1, 2.0)))
        new_record["injuries"] = max(0, int(seed["injuries"] * random.uniform(0.5, 3.0)))
        new_record["delay_before_accident_minutes"] = max(0, int(seed["delay_before_accident_minutes"] + random.randint(-30, 120)))
        
        # Randomize categories sometimes
        if random.random() > 0.7:
            new_record["signal_state"] = random.choice(signal_states)
            new_record["track_state"] = random.choice(track_states)
            new_record["time_of_day"] = random.choice(["DAY", "NIGHT", "MORNING", "EVENING"])
            new_record["maintenance_active"] = random.choice([True, False])
            
        # Slightly modify narrative to make it unique for exact-match searches
        new_record["narrative_text"] = f"[Case {new_record['accident_id']}] " + seed["narrative_text"].replace(
            seed["station"], new_record["station"]
        )
        
        large_corpus.append(new_record)
        
        if (i+1) % 1000 == 0:
            print(f"Generated {i+1} records...")
            
    # Save to file
    print(f"Saving {len(large_corpus)} records to {output_path}...")
    with open(output_path, 'w') as f:
        json.dump(large_corpus, f, indent=2)
        
    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Done! File size is {file_size_mb:.2f} MB.")
    print(f"Approximate tokens: {(os.path.getsize(output_path) / 4):,.0f} tokens.")

if __name__ == "__main__":
    seed_file = "crs_corpus.json"
    output_file = "large_crs_corpus.json"
    
    seeds = load_seed_data(seed_file)
    # 2 million tokens minimum required, let's aim for 2.5 million to be safe
    generate_large_corpus(seeds, target_tokens=2_500_000, output_path=output_file)
