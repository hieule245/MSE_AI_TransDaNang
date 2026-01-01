"""
Database handler for Supabase integration
"""
from supabase import create_client, Client
from loguru import logger
from datetime import datetime
from typing import Dict, List, Optional
from config.settings import SUPABASE_URL, SUPABASE_KEY, SUPABASE_TABLE, TIMEZONE
import pytz


class SupabaseHandler:
    """Handle all Supabase database operations"""
    
    def __init__(self):
        """Initialize Supabase client"""
        try:
            self.client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
            self.table_name = SUPABASE_TABLE
            self.timezone = pytz.timezone(TIMEZONE)
            logger.info("Supabase client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {e}")
            raise
    
    def save_traffic_data(self, data: Dict) -> bool:
        """
        Save traffic analysis data to Supabase
        
        Args:
            data: Dictionary containing traffic analysis data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Add timestamp
            data['timestamp'] = datetime.now(self.timezone).isoformat()
            
            # Insert data
            response = self.client.table(self.table_name).insert(data).execute()
            
            if response.data:
                logger.info(f"Data saved successfully at {data['timestamp']}")
                return True
            else:
                logger.error("Failed to save data - no response data")
                return False
                
        except Exception as e:
            logger.error(f"Error saving data to Supabase: {e}")
            return False
    
    def save_batch_data(self, data_list: List[Dict]) -> bool:
        """
        Save multiple traffic records at once
        
        Args:
            data_list: List of dictionaries containing traffic data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Add timestamps
            for data in data_list:
                data['timestamp'] = datetime.now(self.timezone).isoformat()
            
            # Insert batch
            response = self.client.table(self.table_name).insert(data_list).execute()
            
            if response.data:
                logger.info(f"Batch of {len(data_list)} records saved successfully")
                return True
            else:
                logger.error("Failed to save batch data")
                return False
                
        except Exception as e:
            logger.error(f"Error saving batch data to Supabase: {e}")
            return False
    
    def get_latest_data(self, limit: int = 10) -> Optional[List[Dict]]:
        """
        Retrieve latest traffic data
        
        Args:
            limit: Number of records to retrieve
            
        Returns:
            List of dictionaries or None if error
        """
        try:
            response = self.client.table(self.table_name)\
                .select("*")\
                .order("timestamp", desc=True)\
                .limit(limit)\
                .execute()
            
            return response.data if response.data else []
            
        except Exception as e:
            logger.error(f"Error retrieving data from Supabase: {e}")
            return None
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            # Try to read from table
            response = self.client.table(self.table_name).select("*").limit(1).execute()
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
