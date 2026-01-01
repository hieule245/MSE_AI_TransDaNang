"""
MSE AI Traffic Analysis - Main Application
Real-time traffic monitoring and analysis system for Da Nang
"""
import sys
import time
from datetime import datetime
from loguru import logger
import signal
import cv2

# Import project modules
from video_processor import VideoProcessor
from traffic_analyzer import TrafficAnalyzer
from database_handler import SupabaseHandler
from config.settings import (
    SAVE_INTERVAL, LOG_FILE, LOG_LEVEL, LOG_ROTATION, 
    LOG_RETENTION, APP_NAME, APP_VERSION, OUTPUT_DIR
)


class TrafficMonitoringApp:
    """Main application for real-time traffic monitoring"""
    
    def __init__(self):
        """Initialize the application"""
        self.setup_logging()
        
        logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
        
        # Initialize components
        self.video_processor = VideoProcessor()
        self.traffic_analyzer = TrafficAnalyzer()
        self.db_handler = SupabaseHandler()
        
        # State variables
        self.is_running = False
        self.last_save_time = time.time()
        self.accumulated_data = []
        self.frame_count = 0
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        logger.info("Application initialized successfully")
    
    def setup_logging(self):
        """Configure logging"""
        logger.remove()  # Remove default handler
        
        # Console handler
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
            level=LOG_LEVEL,
            colorize=True
        )
        
        # File handler
        logger.add(
            LOG_FILE,
            rotation=LOG_ROTATION,
            retention=LOG_RETENTION,
            level=LOG_LEVEL,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
        )
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.stop()
        sys.exit(0)
    
    def start(self):
        """Start the traffic monitoring application"""
        logger.info("Starting traffic monitoring system...")
        
        # Test database connection
        if not self.db_handler.test_connection():
            logger.error("Database connection failed. Please check your configuration.")
            return False
        
        # Start video capture
        if not self.video_processor.start():
            logger.error("Failed to start video processor")
            return False
        
        self.is_running = True
        logger.info("Traffic monitoring system started successfully")
        
        return True
    
    def process_frame(self, frame):
        """
        Process a single frame
        
        Args:
            frame: Video frame to process
        """
        try:
            # Detect vehicles
            detections = self.traffic_analyzer.detect_vehicles(frame)
            
            # Analyze traffic density
            analysis = self.traffic_analyzer.analyze_traffic_density(detections)
            
            # Store analysis for later saving
            self.accumulated_data.append({
                'frame_number': self.frame_count,
                'timestamp': datetime.now().isoformat(),
                'total_vehicles': analysis['total_vehicles'],
                'vehicle_counts': analysis['vehicle_counts'],
                'density_level': analysis['density_level']
            })
            
            # Draw detections on frame (optional - for display)
            annotated_frame = self.traffic_analyzer.draw_detections(frame, detections)
            
            # Log current status
            if self.frame_count % 100 == 0:
                logger.info(
                    f"Frame {self.frame_count}: {analysis['total_vehicles']} vehicles detected "
                    f"(Density: {analysis['density_level']})"
                )
            
            # Optional: Save annotated frame periodically
            if self.frame_count % 300 == 0:  # Save every 300 frames
                output_path = OUTPUT_DIR / f"frame_{self.frame_count}.jpg"
                cv2.imwrite(str(output_path), annotated_frame)
            
            return True
            
        except Exception as e:
            logger.error(f"Error processing frame: {e}")
            return False
    
    def should_save_data(self) -> bool:
        """Check if it's time to save accumulated data"""
        current_time = time.time()
        elapsed = current_time - self.last_save_time
        return elapsed >= SAVE_INTERVAL
    
    def save_accumulated_data(self):
        """Save accumulated traffic data to database"""
        if not self.accumulated_data:
            logger.warning("No data to save")
            return
        
        try:
            # Calculate summary statistics
            total_vehicles_sum = sum(d['total_vehicles'] for d in self.accumulated_data)
            avg_vehicles = total_vehicles_sum / len(self.accumulated_data)
            
            # Aggregate vehicle counts
            all_vehicle_counts = {}
            for data in self.accumulated_data:
                for vehicle_type, count in data['vehicle_counts'].items():
                    all_vehicle_counts[vehicle_type] = all_vehicle_counts.get(vehicle_type, 0) + count
            
            # Determine most common density level
            density_levels = [d['density_level'] for d in self.accumulated_data]
            most_common_density = max(set(density_levels), key=density_levels.count)
            
            # Prepare data for database
            summary_data = {
                'timestamp': datetime.now().isoformat(),
                'interval_seconds': SAVE_INTERVAL,
                'frames_analyzed': len(self.accumulated_data),
                'total_vehicles_detected': total_vehicles_sum,
                'average_vehicles': round(avg_vehicles, 2),
                'vehicle_counts': all_vehicle_counts,
                'density_level': most_common_density
            }
            
            # Save to database
            success = self.db_handler.save_traffic_data(summary_data)
            
            if success:
                logger.info(
                    f"Saved data: {len(self.accumulated_data)} frames, "
                    f"Avg vehicles: {avg_vehicles:.1f}, Density: {most_common_density}"
                )
                
                # Clear accumulated data
                self.accumulated_data = []
                self.last_save_time = time.time()
            else:
                logger.error("Failed to save data to database")
                
        except Exception as e:
            logger.error(f"Error saving accumulated data: {e}")
    
    def run(self):
        """Main application loop"""
        if not self.start():
            logger.error("Failed to start application")
            return
        
        logger.info("Entering main processing loop...")
        
        try:
            while self.is_running:
                # Read frame from video
                ret, frame = self.video_processor.read_frame()
                
                if not ret or frame is None:
                    logger.warning("Failed to read frame, waiting...")
                    time.sleep(1)
                    continue
                
                # Process frame if needed (based on frame skip)
                if self.video_processor.should_process_frame():
                    self.frame_count += 1
                    self.process_frame(frame)
                
                # Save data periodically
                if self.should_save_data():
                    self.save_accumulated_data()
                
                # Small delay to prevent CPU overload
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the application and cleanup"""
        logger.info("Stopping traffic monitoring system...")
        
        self.is_running = False
        
        # Save any remaining data
        if self.accumulated_data:
            logger.info("Saving remaining accumulated data...")
            self.save_accumulated_data()
        
        # Stop video processor
        self.video_processor.stop()
        
        logger.info("Application stopped successfully")


def main():
    """Application entry point"""
    try:
        app = TrafficMonitoringApp()
        app.run()
    except Exception as e:
        logger.critical(f"Critical error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
