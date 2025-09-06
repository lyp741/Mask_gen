# Video Mask Generation Application - Implementation Guide

## Phase 1: Foundation Setup

### 1.1 Project Structure Creation
```
video_mask_gen/
├── main.py
├── video_player.py
├── region_selector.py
├── mask_generator.py
├── video_writer.py
├── utils.py
├── requirements.txt
└── README.md
```

### 1.2 Dependencies Installation
```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install required packages
pip install opencv-python numpy
```

## Phase 2: Core Module Implementation

### 2.1 VideoPlayer Module Implementation

**File: `video_player.py`**
```python
import cv2
import numpy as np

class VideoPlayer:
    def __init__(self):
        self.cap = None
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 0
        self.width = 0
        self.height = 0
        self.is_playing = False
        self.window_name = "Video Player"
        
    def load_video(self, video_path):
        """Load video file and extract properties"""
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")
            
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
    def play(self):
        """Start video playback with controls"""
        cv2.namedWindow(self.window_name)
        
        while True:
            if self.is_playing:
                ret, frame = self.cap.read()
                if not ret:
                    break
                    
                self.current_frame += 1
                self.display_frame(frame)
                
            key = cv2.waitKey(30) & 0xFF
            if key == ord(' '):  # Space to pause/play
                self.is_playing = not self.is_playing
            elif key == 27:  # ESC to exit
                break
                
        cv2.destroyAllWindows()
        
    def get_current_frame(self):
        """Return current frame as numpy array"""
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, self.current_frame)
        ret, frame = self.cap.read()
        return frame if ret else None
```

### 2.2 RegionSelector Module Implementation

**File: `region_selector.py`**
```python
import cv2

class RegionSelector:
    def __init__(self):
        self.selection_coords = None
        self.drawing = False
        self.start_point = None
        self.end_point = None
        self.selection_complete = False
        
    def start_selection(self, frame):
        """Initialize selection on given frame"""
        self.frame = frame.copy()
        cv2.namedWindow("Select Region")
        cv2.setMouseCallback("Select Region", self.mouse_callback)
        
        while True:
            display_frame = self.frame.copy()
            if self.start_point and self.end_point:
                cv2.rectangle(display_frame, self.start_point, self.end_point, (0, 255, 0), 2)
                
            cv2.imshow("Select Region", display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 13 and self.selection_complete:  # Enter key
                break
            elif key == 27:  # ESC key
                self.selection_coords = None
                break
                
        cv2.destroyWindow("Select Region")
        return self.selection_coords
        
    def mouse_callback(self, event, x, y, flags, param):
        """Handle mouse events for region selection"""
        if event == cv2.EVENT_LBUTTONDOWN:
            self.drawing = True
            self.start_point = (x, y)
            self.end_point = (x, y)
            
        elif event == cv2.EVENT_MOUSEMOVE:
            if self.drawing:
                self.end_point = (x, y)
                
        elif event == cv2.EVENT_LBUTTONUP:
            self.drawing = False
            self.end_point = (x, y)
            self.selection_complete = True
            self.selection_coords = (
                min(self.start_point[0], self.end_point[0]),
                min(self.start_point[1], self.end_point[1]),
                max(self.start_point[0], self.end_point[0]),
                max(self.start_point[1], self.end_point[1