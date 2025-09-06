#!/usr/bin/env python3
"""
Web-Style GUI for Video Mask Generator
Creates HTML-based interface for video processing
"""

import cv2
import numpy as np
import os
import sys
from pathlib import Path


class WebStyleGUI:
    def __init__(self):
        self.video_path = None
        self.cap = None
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 0
        self.width = 0
        self.height = 0
        self.selection_coords = None
        
    def load_video(self, video_path):
        """Load video file"""
        self.video_path = video_path
        
        # Try to open video
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            print(f"Error: Cannot open video file: {video_path}")
            return False
        
        # Get video properties
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"Video loaded successfully:")
        print(f"  Resolution: {self.width}x{self.height}")
        print(f"  FPS: {self.fps}")
        print(f"  Total frames: {self.total_frames}")
        print(f"  Duration: {self.total_frames/self.fps:.2f} seconds")
        
        return True
    
    def get_frame(self, frame_num=None):
        """Get a specific frame"""
        if not self.cap or not self.cap.isOpened():
            return None
        
        if frame_num is not None:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            self.current_frame = frame_num
        
        ret, frame = self.cap.read()
        if ret:
            self.current_frame = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
            return frame
        return None
    
    def display_frame_ascii(self, frame, max_width=80):
        """Display frame as ASCII art (simple preview)"""
        if frame is None:
            return
        
        # Convert to grayscale and resize
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape
        
        # Calculate scaling
        scale = max_width / width
        new_width = int(width * scale)
        new_height = int(height * scale * 0.5)  # Account for character aspect ratio
        
        resized = cv2.resize(gray, (new_width, new_height))
        
        # ASCII characters from dark to light
        ascii_chars = " .:-=+*#%@"
        
        print(f"\nFrame {self.current_frame}/{self.total_frames} Preview:")
        print("+" + "-" * (new_width + 2) + "+")
        
        for row in resized:
            line = "|"
            for pixel in row:
                # Map pixel value (0-255) to ASCII character
                char_index = int(pixel / 255 * (len(ascii_chars) - 1))
                line += ascii_chars[char_index]
            line += "|"
            print(line)
        
        print("+" + "-" * (new_width + 2) + "+")
    
    def create_mask_video(self, output_path, selection_coords):
        """Create mask video from selection"""
        print(f"\nCreating mask video...")
        print(f"Output: {output_path}")
        print(f"Selection: {selection_coords}")
        
        # Reset to beginning
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        self.current_frame = 0
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, self.fps, (self.width, self.height), False)
        
        if not out.isOpened():
            print(f"Error: Cannot create output video: {output_path}")
            return False
        
        frame_count = 0
        total_frames = self.total_frames
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Create mask
            mask = np.zeros((self.height, self.width), dtype=np.uint8)
            if selection_coords:
                x1, y1, x2, y2 = selection_coords
                # Ensure coordinates are within bounds
                x1 =