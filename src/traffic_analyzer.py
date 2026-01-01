"""
Traffic Analysis Module
Analyzes video frames for traffic density and vehicle detection
"""
from ultralytics import YOLO
import cv2
import numpy as np
from typing import Dict, List, Tuple
from loguru import logger
from config.settings import (
    MODEL_PATH, DETECTION_CONFIDENCE, IOU_THRESHOLD,
    VEHICLE_CLASSES, TRAFFIC_DENSITY_ZONES
)


class TrafficAnalyzer:
    """Analyze traffic from video frames using YOLO"""
    
    def __init__(self):
        """Initialize the traffic analyzer with YOLO model"""
        try:
            self.model = YOLO(MODEL_PATH)
            self.vehicle_classes = VEHICLE_CLASSES
            self.confidence_threshold = DETECTION_CONFIDENCE
            self.iou_threshold = IOU_THRESHOLD
            logger.info(f"Traffic analyzer initialized with model: {MODEL_PATH}")
        except Exception as e:
            logger.error(f"Failed to initialize traffic analyzer: {e}")
            raise
    
    def detect_vehicles(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect vehicles in a single frame
        
        Args:
            frame: Video frame as numpy array
            
        Returns:
            List of detected vehicles with their properties
        """
        try:
            # Run inference
            results = self.model(
                frame,
                conf=self.confidence_threshold,
                iou=self.iou_threshold,
                verbose=False
            )[0]
            
            detections = []
            
            # Process each detection
            for box in results.boxes:
                class_id = int(box.cls[0])
                
                # Only process vehicle classes
                if class_id in self.vehicle_classes:
                    confidence = float(box.conf[0])
                    bbox = box.xyxy[0].cpu().numpy()
                    
                    detection = {
                        'class_id': class_id,
                        'class_name': self.vehicle_classes[class_id],
                        'confidence': confidence,
                        'bbox': bbox.tolist(),
                        'center': self._get_bbox_center(bbox)
                    }
                    detections.append(detection)
            
            return detections
            
        except Exception as e:
            logger.error(f"Error detecting vehicles: {e}")
            return []
    
    def analyze_traffic_density(self, detections: List[Dict]) -> Dict:
        """
        Analyze traffic density based on detections
        
        Args:
            detections: List of vehicle detections
            
        Returns:
            Dictionary with traffic analysis results
        """
        vehicle_counts = {}
        total_vehicles = len(detections)
        
        # Count each vehicle type
        for detection in detections:
            vehicle_type = detection['class_name']
            vehicle_counts[vehicle_type] = vehicle_counts.get(vehicle_type, 0) + 1
        
        # Determine density level
        density_level = self._get_density_level(total_vehicles)
        
        analysis = {
            'total_vehicles': total_vehicles,
            'vehicle_counts': vehicle_counts,
            'density_level': density_level,
            'detections': detections
        }
        
        return analysis
    
    def _get_density_level(self, vehicle_count: int) -> str:
        """Determine traffic density level"""
        for level, (min_val, max_val) in TRAFFIC_DENSITY_ZONES.items():
            if min_val <= vehicle_count <= max_val:
                return level
        return "unknown"
    
    def _get_bbox_center(self, bbox: np.ndarray) -> Tuple[float, float]:
        """Calculate center point of bounding box"""
        x1, y1, x2, y2 = bbox
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        return (float(center_x), float(center_y))
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes and labels on frame
        
        Args:
            frame: Video frame
            detections: List of detections to draw
            
        Returns:
            Frame with drawn detections
        """
        annotated_frame = frame.copy()
        
        for det in detections:
            bbox = det['bbox']
            label = f"{det['class_name']}: {det['confidence']:.2f}"
            
            # Draw bounding box
            x1, y1, x2, y2 = map(int, bbox)
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Draw label
            cv2.putText(
                annotated_frame, label, (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
            )
        
        return annotated_frame
