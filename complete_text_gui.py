#!/usr/bin/env python3
"""
Complete Text-Based GUI for Video Mask Generator
Interactive console interface with visual feedback
"""

import cv2
import numpy as np
import os
import sys
from pathlib import Path


class CompleteTextGUI:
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
    
    def display_frame_info(self, frame):
        """Display frame information"""
        if frame is None:
            return
        
        print(f"\n{'='*50}")
        print(f"FRAME {self.current_frame}/{self.total_frames}")
        print(f"{'='*50}")
        
        # Convert to grayscale for analysis
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Basic statistics
        mean_brightness = np.mean(gray)
        std_brightness = np.std(gray)
        min_brightness = np.min(gray)
        max_brightness = np.max(gray)
        
        print(f"Frame Statistics:")
        print(f"  Mean brightness: {mean_brightness:.1f}/255")
        print(f"  Std deviation: {std_brightness:.1f}")
        print(f"  Min/Max: {min_brightness}-{max_brightness}")
        print(f"  Dimensions: {frame.shape}")
        
        # Show brightness distribution
        self._show_brightness_distribution(gray)
    
    def _show_brightness_distribution(self, gray_frame):
        """Show brightness distribution as text histogram"""
        # Create brightness histogram
        hist, bins = np.histogram(gray_frame, bins=10, range=(0, 256))
        total_pixels = gray_frame.size
        
        print(f"\nBrightness Distribution:")
        for i, count in enumerate(hist):
            start_val = bins[i]
            end_val = bins[i+1]
            percentage = (count / total_pixels) * 100
            bar_length = int(percentage / 2)  # Scale for display
            bar = '█' * bar_length
            print(f"  {start_val:3d}-{end_val:3d}: {bar} {percentage:5.1f}%")
    
    def interactive_selection(self):
        """Interactive region selection"""
        print(f"\n{'='*50}")
        print("REGION SELECTION")
        print(f"{'='*50}")
        print("Video frame size: {}x{}".format(self.width, self.height))
        print("\nEnter selection coordinates (x1 y1 x2 y2):")
        print("  (0,0) is top-left corner")
        print("  x increases right, y increases down")
        
        while True:
            try:
                print("\nEnter coordinates:")
                x1 = int(input("  Left x1: "))
                y1 = int(input("  Top y1: "))
                x2 = int(input("  Right x2: "))
                y2 = int(input("  Bottom y2: "))
                
                # Validate coordinates
                if x1 >= x2 or y1 >= y2:
                    print("