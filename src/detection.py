"""
Real-time Detection Engine for Logistics Optimization
====================================================

This module provides real-time detection capabilities using trained YOLOv8 models for:
- Overloaded trucks
- Damaged packages
- Seatbelt violations

Features:
- Video file processing
- Real-time camera feed processing
- Detection logging (CSV/JSON)
- Configurable confidence thresholds
- Multi-model support
"""

import cv2
import numpy as np
import json
import csv
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
import logging

try:
    from ultralytics import YOLO
    ULTRALYTICS_AVAILABLE = True
except ImportError:
    ULTRALYTICS_AVAILABLE = False
    print("Warning: ultralytics not installed. Install with: pip install ultralytics")

class LogisticsDetector:
    """
    Real-time detection system for logistics optimization.
    
    Supports multiple YOLOv8 models for different detection tasks:
    - Truck overload detection
    - Package damage detection  
    - Seatbelt violation detection
    """
    
    def __init__(
        self,
        models_config: Dict[str, str],
        confidence_threshold: float = 0.25,
        iou_threshold: float = 0.45,
        log_detections: bool = True,
        log_directory: str = "./logs"
    ):
        """
        Initialize the detection system.
        
        Args:
            models_config: Dictionary mapping detection type to model path
                          e.g., {"trucks": "path/to/truck_model.pt", ...}
            confidence_threshold: Minimum confidence for detections
            iou_threshold: IoU threshold for Non-Maximum Suppression
            log_detections: Whether to log detections to files
            log_directory: Directory to save detection logs
        """
        self.models_config = models_config
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        self.log_detections = log_detections
        self.log_directory = Path(log_directory)
        
        # Create log directory
        if self.log_detections:
            self.log_directory.mkdir(parents=True, exist_ok=True)
            
        # Initialize models
        self.models = {}
        self.class_names = {}
        self._load_models()
        
        # Detection counters
        self.detection_counts = {
            'trucks': {'normal': 0, 'overloaded': 0},
            'packages': {'intact': 0, 'damaged': 0},
            'seatbelt': {'wearing': 0, 'not_wearing': 0}
        }
        
        # Setup logging
        self._setup_logging()
        
        # Detection logs
        self.detection_log = []
        
    def _setup_logging(self):
        """Setup logging configuration."""
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler(self.log_directory / 'detector.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def _load_models(self):
        """Load YOLOv8 models from configuration."""
        if not ULTRALYTICS_AVAILABLE:
            raise ImportError("ultralytics package required. Install with: pip install ultralytics")
            
        self.logger.info("Loading detection models...")
        
        for detection_type, model_path in self.models_config.items():
            try:
                if os.path.exists(model_path):
                    model = YOLO(model_path)
                    self.models[detection_type] = model
                    
                    # Extract class names
                    self.class_names[detection_type] = model.names
                    
                    self.logger.info(f"✅ Loaded {detection_type} model: {model_path}")
                    self.logger.info(f"   Classes: {list(self.class_names[detection_type].values())}")
                    
                else:
                    self.logger.warning(f"❌ Model not found: {model_path}")
                    
            except Exception as e:
                self.logger.error(f"Failed to load {detection_type} model: {str(e)}")
                
        if not self.models:
            raise ValueError("No models loaded successfully!")
            
        self.logger.info(f"🚀 Detection system ready with {len(self.models)} models")
        
    def detect_frame(
        self, 
        frame: np.ndarray, 
        detection_types: Optional[List[str]] = None
    ) -> Dict[str, List[Dict]]:
        """
        Run detection on a single frame.
        
        Args:
            frame: Input image frame (BGR format)
            detection_types: List of detection types to run. If None, runs all available.
            
        Returns:
            Dictionary with detection results for each type
        """
        if detection_types is None:
            detection_types = list(self.models.keys())
            
        results = {}
        
        for detection_type in detection_types:
            if detection_type not in self.models:
                self.logger.warning(f"Model not available: {detection_type}")
                continue
                
            try:
                model = self.models[detection_type]
                
                # Run inference
                model_results = model(
                    frame,
                    conf=self.confidence_threshold,
                    iou=self.iou_threshold,
                    verbose=False
                )
                
                # Parse results
                detections = []
                for result in model_results:
                    if result.boxes is not None:
                        boxes = result.boxes
                        
                        for i in range(len(boxes)):
                            # Get bounding box coordinates
                            box = boxes.xyxy[i].cpu().numpy()
                            x1, y1, x2, y2 = map(int, box)
                            
                            # Get confidence and class
                            confidence = float(boxes.conf[i].cpu().numpy())
                            class_id = int(boxes.cls[i].cpu().numpy())
                            class_name = self.class_names[detection_type][class_id]
                            
                            detection = {
                                'bbox': [x1, y1, x2, y2],
                                'confidence': confidence,
                                'class_id': class_id,
                                'class_name': class_name,
                                'detection_type': detection_type
                            }
                            
                            detections.append(detection)
                            
                            # Update counters
                            self._update_counters(detection_type, class_name)
                            
                results[detection_type] = detections
                
            except Exception as e:
                self.logger.error(f"Detection failed for {detection_type}: {str(e)}")
                results[detection_type] = []
                
        return results
        
    def _update_counters(self, detection_type: str, class_name: str):
        """Update detection counters."""
        if detection_type == 'trucks':
            if 'overload' in class_name.lower():
                self.detection_counts['trucks']['overloaded'] += 1
            else:
                self.detection_counts['trucks']['normal'] += 1
                
        elif detection_type == 'packages':
            if 'damage' in class_name.lower() or 'crushed' in class_name.lower() or 'wet' in class_name.lower():
                self.detection_counts['packages']['damaged'] += 1
            else:
                self.detection_counts['packages']['intact'] += 1
                
        elif detection_type == 'seatbelt':
            if 'no' in class_name.lower() or 'not' in class_name.lower():
                self.detection_counts['seatbelt']['not_wearing'] += 1
            else:
                self.detection_counts['seatbelt']['wearing'] += 1
                
    def draw_detections(
        self, 
        frame: np.ndarray, 
        detections: Dict[str, List[Dict]],
        show_confidence: bool = True
    ) -> np.ndarray:
        """
        Draw detection boxes and labels on frame.
        
        Args:
            frame: Input image frame
            detections: Detection results from detect_frame()
            show_confidence: Whether to show confidence scores
            
        Returns:
            Annotated frame
        """
        annotated_frame = frame.copy()
        
        # Color scheme for different detection types
        colors = {
            'trucks': (0, 255, 0),      # Green
            'packages': (255, 0, 0),    # Blue
            'seatbelt': (0, 0, 255)     # Red
        }
        
        for detection_type, detections_list in detections.items():
            color = colors.get(detection_type, (128, 128, 128))
            
            for detection in detections_list:
                x1, y1, x2, y2 = detection['bbox']
                confidence = detection['confidence']
                class_name = detection['class_name']
                
                # Draw bounding box
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                
                # Prepare label
                label = class_name
                if show_confidence:
                    label += f" {confidence:.2f}"
                    
                # Draw label background
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
                cv2.rectangle(
                    annotated_frame,
                    (x1, y1 - label_size[1] - 10),
                    (x1 + label_size[0], y1),
                    color,
                    -1
                )
                
                # Draw label text
                cv2.putText(
                    annotated_frame,
                    label,
                    (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2
                )
                
        return annotated_frame
        
    def log_detection(
        self, 
        detections: Dict[str, List[Dict]], 
        timestamp: Optional[datetime] = None,
        frame_id: Optional[int] = None,
        source: str = "unknown"
    ):
        """
        Log detection results.
        
        Args:
            detections: Detection results
            timestamp: Detection timestamp
            frame_id: Frame identifier
            source: Source identifier (video file, camera, etc.)
        """
        if not self.log_detections:
            return
            
        if timestamp is None:
            timestamp = datetime.now()
            
        # Create log entry
        log_entry = {
            'timestamp': timestamp.isoformat(),
            'frame_id': frame_id,
            'source': source,
            'detections': detections,
            'summary': {
                'total_detections': sum(len(d) for d in detections.values()),
                'by_type': {k: len(v) for k, v in detections.items()}
            }
        }
        
        self.detection_log.append(log_entry)
        
    def process_video(
        self,
        video_path: str,
        output_path: Optional[str] = None,
        save_annotated: bool = True,
        detection_types: Optional[List[str]] = None,
        max_frames: Optional[int] = None
    ) -> Dict:
        """
        Process a video file and detect objects.
        
        Args:
            video_path: Path to input video
            output_path: Path to save annotated video (optional)
            save_annotated: Whether to save annotated video
            detection_types: Types of detection to run
            max_frames: Maximum number of frames to process
            
        Returns:
            Processing summary
        """
        self.logger.info(f"🎥 Processing video: {video_path}")
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
            
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        self.logger.info(f"📊 Video info: {width}x{height} @ {fps}fps, {total_frames} frames")
        
        # Setup video writer if saving
        writer = None
        if save_annotated and output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
        # Processing statistics
        start_time = time.time()
        processed_frames = 0
        total_detections = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                    
                # Check frame limit
                if max_frames and processed_frames >= max_frames:
                    break
                    
                # Run detection
                detections = self.detect_frame(frame, detection_types)
                
                # Count detections
                frame_detections = sum(len(d) for d in detections.values())
                total_detections += frame_detections
                
                # Log detections
                self.log_detection(
                    detections, 
                    frame_id=processed_frames,
                    source=os.path.basename(video_path)
                )
                
                # Draw annotations
                if save_annotated:
                    annotated_frame = self.draw_detections(frame, detections)
                    
                    if writer:
                        writer.write(annotated_frame)
                        
                processed_frames += 1
                
                # Progress update
                if processed_frames % 100 == 0:
                    progress = (processed_frames / total_frames) * 100
                    self.logger.info(f"📈 Progress: {processed_frames}/{total_frames} ({progress:.1f}%)")
                    
        finally:
            cap.release()
            if writer:
                writer.release()
                
        # Processing summary
        end_time = time.time()
        processing_time = end_time - start_time
        
        summary = {
            'video_path': video_path,
            'output_path': output_path,
            'processed_frames': processed_frames,
            'total_detections': total_detections,
            'processing_time': processing_time,
            'fps_processed': processed_frames / processing_time if processing_time > 0 else 0,
            'detection_counts': dict(self.detection_counts)
        }
        
        self.logger.info(f"✅ Video processing complete!")
        self.logger.info(f"📊 Processed {processed_frames} frames in {processing_time:.1f}s")
        self.logger.info(f"🎯 Total detections: {total_detections}")
        
        return summary
        
    def process_camera(
        self,
        camera_id: int = 0,
        display_window: bool = True,
        detection_types: Optional[List[str]] = None,
        max_duration: Optional[int] = None
    ):
        """
        Process real-time camera feed.
        
        Args:
            camera_id: Camera device ID
            display_window: Whether to show live feed window
            detection_types: Types of detection to run
            max_duration: Maximum processing duration in seconds
            
        Returns:
            Processing summary
        """
        self.logger.info(f"📷 Starting camera processing (ID: {camera_id})")
        
        # Open camera
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open camera: {camera_id}")
            
        start_time = time.time()
        frame_count = 0
        total_detections = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    self.logger.error("Failed to read from camera")
                    break
                    
                # Check duration limit
                if max_duration and (time.time() - start_time) > max_duration:
                    break
                    
                # Run detection
                detections = self.detect_frame(frame, detection_types)
                
                # Count detections
                frame_detections = sum(len(d) for d in detections.values())
                total_detections += frame_detections
                
                # Log detections
                self.log_detection(
                    detections,
                    frame_id=frame_count,
                    source=f"camera_{camera_id}"
                )
                
                # Draw annotations and display
                if display_window:
                    annotated_frame = self.draw_detections(frame, detections)
                    
                    # Add info overlay
                    info_text = f"Frame: {frame_count} | Detections: {frame_detections}"
                    cv2.putText(
                        annotated_frame,
                        info_text,
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (255, 255, 255),
                        2
                    )
                    
                    cv2.imshow('Logistics Detection', annotated_frame)
                    
                    # Break on 'q' key
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                        
                frame_count += 1
                
        finally:
            cap.release()
            if display_window:
                cv2.destroyAllWindows()
                
        # Processing summary
        end_time = time.time()
        processing_time = end_time - start_time
        
        summary = {
            'camera_id': camera_id,
            'processed_frames': frame_count,
            'total_detections': total_detections,
            'processing_time': processing_time,
            'average_fps': frame_count / processing_time if processing_time > 0 else 0,
            'detection_counts': dict(self.detection_counts)
        }
        
        self.logger.info(f"📷 Camera processing complete!")
        self.logger.info(f"📊 Processed {frame_count} frames in {processing_time:.1f}s")
        self.logger.info(f"🎯 Total detections: {total_detections}")
        
        return summary
        
    def save_logs(self, format: str = 'json'):
        """
        Save detection logs to file.
        
        Args:
            format: Output format ('json' or 'csv')
        """
        if not self.detection_log:
            self.logger.warning("No detection logs to save")
            return
            
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format.lower() == 'json':
            filename = f"detection_log_{timestamp}.json"
            filepath = self.log_directory / filename
            
            with open(filepath, 'w') as f:
                json.dump(self.detection_log, f, indent=2)
                
        elif format.lower() == 'csv':
            filename = f"detection_log_{timestamp}.csv"
            filepath = self.log_directory / filename
            
            # Flatten detection logs for CSV
            csv_data = []
            for entry in self.detection_log:
                base_row = {
                    'timestamp': entry['timestamp'],
                    'frame_id': entry['frame_id'],
                    'source': entry['source'],
                    'total_detections': entry['summary']['total_detections']
                }
                
                # Add detections for each type
                for detection_type, detections_list in entry['detections'].items():
                    for detection in detections_list:
                        row = base_row.copy()
                        row.update({
                            'detection_type': detection_type,
                            'class_name': detection['class_name'],
                            'confidence': detection['confidence'],
                            'bbox_x1': detection['bbox'][0],
                            'bbox_y1': detection['bbox'][1],
                            'bbox_x2': detection['bbox'][2],
                            'bbox_y2': detection['bbox'][3],
                        })
                        csv_data.append(row)
                        
            # Write CSV
            if csv_data:
                with open(filepath, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=csv_data[0].keys())
                    writer.writeheader()
                    writer.writerows(csv_data)
                    
        self.logger.info(f"💾 Saved detection logs: {filepath}")
        
    def get_detection_summary(self) -> Dict:
        """Get summary of all detections."""
        return {
            'total_logs': len(self.detection_log),
            'detection_counts': dict(self.detection_counts),
            'loaded_models': list(self.models.keys()),
            'class_names': dict(self.class_names)
        }


# Example usage and testing functions
def create_sample_config():
    """Create a sample configuration for testing."""
    return {
        'trucks': 'models/trucks_best.pt',
        'packages': 'models/packages_best.pt', 
        'seatbelt': 'models/seatbelt_best.pt'
    }


def main():
    """Example usage of the LogisticsDetector."""
    print("🚀 Logistics Detection System")
    print("=" * 50)
    
    # Sample configuration
    models_config = create_sample_config()
    
    try:
        # Initialize detector
        detector = LogisticsDetector(
            models_config=models_config,
            confidence_threshold=0.25,
            log_detections=True,
            log_directory="./detection_logs"
        )
        
        print("✅ Detection system initialized")
        print(f"📊 Loaded models: {list(detector.models.keys())}")
        
        # Example: Process a video file
        # detector.process_video(
        #     "sample_video.mp4",
        #     "output_annotated.mp4",
        #     max_frames=1000
        # )
        
        # Example: Process camera feed
        # detector.process_camera(
        #     camera_id=0,
        #     max_duration=60  # 60 seconds
        # )
        
        # Save logs
        detector.save_logs('json')
        detector.save_logs('csv')
        
        # Print summary
        summary = detector.get_detection_summary()
        print(f"\\n📋 Detection Summary:")
        print(f"   Models loaded: {len(summary['loaded_models'])}")
        print(f"   Total logs: {summary['total_logs']}")
        print(f"   Detection counts: {summary['detection_counts']}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        

if __name__ == "__main__":
    main()
