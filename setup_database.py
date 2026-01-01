"""Setup Supabase database automatically"""
from supabase import create_client, Client

SUPABASE_URL = "https://vasjztdhwkydyyoepmja.supabase.co"
SUPABASE_KEY = "sb_publishable_HsuYQn58KjJqHD2lZblOGg_K6SE-4m2"

# SQL để tạo bảng
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS traffic_data (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    interval_seconds INTEGER,
    frames_analyzed INTEGER,
    total_vehicles_detected INTEGER,
    average_vehicles DECIMAL(10,2),
    vehicle_counts JSONB,
    density_level TEXT CHECK (density_level IN ('low', 'medium', 'high', 'very_high')),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_traffic_data_timestamp ON traffic_data(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_traffic_data_density ON traffic_data(density_level);
CREATE INDEX IF NOT EXISTS idx_traffic_data_created ON traffic_data(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_traffic_vehicle_counts ON traffic_data USING GIN (vehicle_counts);
"""

try:
    print("Connecting to Supabase...")
    client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("✓ Connected")
    
    print("\nNote: Table creation requires direct database access.")
    print("Please run the SQL script manually in Supabase SQL Editor:")
    print("\n1. Go to: https://supabase.com/dashboard/project/vasjztdhwkydyyoepmja/editor")
    print("2. Copy and paste the SQL from 'supabase_setup.sql'")
    print("3. Click 'Run' to execute")
    
    # Test insert a dummy record (will fail if table doesn't exist)
    print("\nTesting if table exists by inserting dummy data...")
    from datetime import datetime
    test_data = {
        "timestamp": datetime.now().isoformat(),
        "interval_seconds": 5,
        "frames_analyzed": 10,
        "total_vehicles_detected": 5,
        "average_vehicles": 0.5,
        "vehicle_counts": {"car": 3, "motorbike": 2},
        "density_level": "low"
    }
    
    response = client.table('traffic_data').insert(test_data).execute()
    print("✓ Table exists and insert successful!")
    print(f"  Inserted record: {response.data}")
    
    # Delete test record
    if response.data:
        record_id = response.data[0]['id']
        client.table('traffic_data').delete().eq('id', record_id).execute()
        print(f"✓ Cleaned up test record (id: {record_id})")
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    if "Could not find the table" in str(e):
        print("\n" + "="*60)
        print("ACTION REQUIRED: Create the table manually")
        print("="*60)
        print("\n1. Go to Supabase SQL Editor:")
        print("   https://supabase.com/dashboard/project/vasjztdhwkydyyoepmja/editor")
        print("\n2. Run this SQL:")
        print(CREATE_TABLE_SQL)
