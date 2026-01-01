"""Test Supabase connection"""
from supabase import create_client, Client

SUPABASE_URL = "https://vasjztdhwkydyyoepmja.supabase.co"
SUPABASE_KEY = "sb_publishable_HsuYQn58KjJqHD2lZblOGg_K6SE-4m2"

try:
    print(f"Testing connection to: {SUPABASE_URL}")
    print(f"Using key: {SUPABASE_KEY[:20]}...")
    
    client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("✓ Client created successfully")
    
    # Test query
    print("\nTesting query to 'traffic_data' table...")
    response = client.table('traffic_data').select("*").limit(1).execute()
    print(f"✓ Query successful! Response: {response}")
    
except Exception as e:
    print(f"✗ Connection failed: {type(e).__name__}")
    print(f"  Error: {e}")
    print("\n" + "="*60)
    print("Possible issues:")
    print("1. API key is invalid or expired")
    print("2. Project URL is incorrect")
    print("3. Table 'traffic_data' doesn't exist")
    print("4. Network/firewall blocking connection")
    print("\nTo fix:")
    print("1. Go to: https://supabase.com/dashboard/project/vasjztdhwkydyyoepmja/settings/api")
    print("2. Copy the 'anon' or 'public' key (it's a long JWT token)")
    print("3. Update the .env file with the correct key")
