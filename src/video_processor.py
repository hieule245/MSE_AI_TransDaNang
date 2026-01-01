"""
Video Processor Module
Handles video capture and frame processing
"""
import cv2
import numpy as np
from typing import Optional, Tuple
from loguru import logger
from config.settings import VIDEO_SOURCE, FRAME_WIDTH, FRAME_HEIGHT, FRAME_SKIP


class VideoProcessor:
    """Process video streams for traffic analysis"""
    
    def __init__(self, video_source: Optional[str] = None):
        """
        Initialize video processor
        
        Args:
            video_source: Video source (path, URL, or camera index)
        """
        self.video_source = video_source or VIDEO_SOURCE
        self.cap = None
        self.frame_count = 0
        self.frame_skip = FRAME_SKIP
        self.is_running = False
        
        # Try to convert to int if it's a camera index
        try:
            self.video_source = int(self.video_source)
        except ValueError:
            pass
        
        logger.info(f"Video processor initialized with source: {self.video_source}")
    
    def start(self) -> bool:
        """
        Start video capture
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(self.video_source)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open video source: {self.video_source}")
                return False
            
            # Set frame size if using camera
            if isinstance(self.video_source, int):
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
            
            self.is_running = True
            
            # Get actual frame dimensions
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = int(self.cap.get(cv2.CAP_PROP_FPS))
            
            logger.info(f"Video capture started: {width}x{height} @ {fps}fps")
            return True
            
        except Exception as e:
            logger.error(f"Error starting video capture: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a frame from video source
        
        Returns:
            Tuple of (success, frame)
        """
        if not self.cap or not self.is_running:
            return False, None
        
        try:
            ret, frame = self.cap.read()
            
            if ret:
                self.frame_count += 1
            else:
                logger.warning("Failed to read frame or end of video reached")
                
                # If video file ended, try to restart
                if not isinstance(self.video_source, int):
                    logger.info("Attempting to restart video...")
                    self.restart()
            
            return ret, frame
            
        except Exception as e:
            logger.error(f"Error reading frame: {e}")
            return False, None
    
    def should_process_frame(self) -> bool:
        """
        Determine if current frame should be processed based on frame skip
        
        Returns:
            bool: True if frame should be processed
        """
        return self.frame_count % self.frame_skip == 0
    
    def get_frame_info(self) -> dict:
        """Get information about current video capture"""
        if not self.cap:
            return {}
        
        return {
            'frame_count': self.frame_count,
            'fps': int(self.cap.get(cv2.CAP_PROP_FPS)),
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'is_running': self.is_running
        }
    
    def restart(self) -> bool:
        """Restart video capture"""
        logger.info("Restarting video capture...")
        self.stop()
        return self.start()
    
    def stop(self):
        """Stop video capture and release resources"""
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.is_running = False
        logger.info("Video capture stopped")
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.stop()
