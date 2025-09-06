import cv2
import numpy as np
from utils import get_video_properties, draw_frame_info, format_time


class VideoPlayer:
    def __init__(self):
        self.cap = None
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 0
        self.width = 0
        self.height = 0
        self.is_playing = False
        self.video_path = None
        self.properties = {}
        
    def load_video(self, video_path):
        """Load video file and extract properties"""
        try:
            self.video_path = video_path
            self.cap = cv2.VideoCapture(video_path)
            
            if not self.cap.isOpened():
                raise ValueError(f"Cannot open video file: {video_path}")
            
            # Get video properties
            self.properties = get_video_properties(video_path)
            self.fps = self.properties['fps']
            self.width = self.properties['width']
            self.height = self.properties['height']
            self.total_frames = self.properties['total_frames']
            self.current_frame = 0
            
            print(f"Video loaded successfully:")
            print(f"  Resolution: {self.width}x{self.height}")
            print(f"  FPS: {self.fps}")
            print(f"  Total frames: {self.total_frames}")
            print(f"  Duration: {format_time(self.properties['duration'])}")
            
            return True
            
        except Exception as e:
            print(f"Error loading video: {e}")
            return False
    
    def get_frame(self, frame_num=None):
        """Get a specific frame from the video"""
        if not self.cap or not self.cap.isOpened():
            return None
        
        try:
            if frame_num is not None:
                # Set to specific frame
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                self.current_frame = frame_num
            
            ret, frame = self.cap.read()
            if ret:
                self.current_frame = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
                return frame
            else:
                return None
                
        except Exception as e:
            print(f"Error getting frame: {e}")
            return None
    
    def get_current_frame(self):
        """Get the current frame"""
        return self.get_frame(self.current_frame)
    
    def next_frame(self):
        """Move to next frame"""
        if self.current_frame < self.total_frames - 1:
            return self.get_frame(self.current_frame)
        return None
    
    def previous_frame(self):
        """Move to previous frame"""
        if self.current_frame > 0:
            return self.get_frame(self.current_frame - 2)  # -2 because get_frame increments
        return None
    
    def seek_to_frame(self, frame_num):
        """Seek to specific frame number"""
        if 0 <= frame_num < self.total_frames:
            return self.get_frame(frame_num)
        return None
    
    def seek_to_time(self, time_seconds):
        """Seek to specific time in seconds"""
        frame_num = int(time_seconds * self.fps)
        return self.seek_to_frame(frame_num)
    
    def play_pause(self):
        """Toggle play/pause state"""
        self.is_playing = not self.is_playing
        return self.is_playing
    
    def display_frame(self, frame, window_name="Video Player", show_info=True):
        """Display frame with optional information overlay"""
        if frame is None:
            return False
        
        display_frame = frame.copy()
        
        if show_info:
            display_frame = draw_frame_info(
                display_frame, 
                self.current_frame, 
                self.total_frames, 
                self.fps
            )
        
        cv2.imshow(window_name, display_frame)
        return True
    
    def get_frame_at_time(self, time_seconds):
        """Get frame at specific time without changing current position"""
        if not self.cap or not self.cap.isOpened():
            return None
        
        original_pos = self.current_frame
        frame_num = int(time_seconds * self.fps)
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        ret, frame = self.cap.read()
        
        # Restore original position
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, original_pos)
        
        return frame if ret else None
    
    def get_video_duration(self):
        """Get video duration in seconds"""
        return self.properties.get('duration', 0)
    
    def get_current_time(self):
        """Get current playback time in seconds"""
        return self.current_frame / self.fps if self.fps > 0 else 0
    
    def is_valid_frame(self, frame_num):
        """Check if frame number is valid"""
        return 0 <= frame_num < self.total_frames
    
    def release(self):
        """Release video capture resources"""
        if self.cap:
            self.cap.release()
            self.cap = None
    
    def cleanup(self):
        """Clean up resources (alias for release)"""
        self.release()
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.release()