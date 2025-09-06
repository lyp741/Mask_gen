#!/usr/bin/env python3
"""
Text-Based GUI for Video Mask Generator
Provides visual interface using console output and image files
"""

import cv2
import numpy as np
import os
import sys
from pathlib import Path


class TextGUIMaskGenerator:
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
    
    def display_frame_summary(self, frame):
        """Display frame information and visual representation"""
        if frame is None:
            return
        
        print(f"\n{'='*60}")
        print(f"FRAME {self.current_frame}/{self.total_frames}")
        print(f"{'='*60}")
        
        # Convert to grayscale for analysis
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Basic statistics
        mean_brightness = np.mean(gray)
        std_brightness = np.std(gray)
        
        print(f"Frame Statistics:")
        print(f"  Mean brightness: {mean_brightness:.1f}/255")
        print(f"  Std deviation: {std_brightness:.1f}")
        print(f"  Dimensions: {frame.shape}")
        
        # Create visual representation
        self._display_frame_visual(gray)
        
        # Save preview image
        self._save_frame_preview(frame)
    
    def _display_frame_visual(self, gray_frame):
        """Display frame as text-based visualization"""
        height, width = gray_frame.shape
        
        # Create a simple text representation
        print(f"\nFrame Visualization (simplified):")
        print(f"  {'┌' + '─' * 38 + '┐'}")
        
        # Sample a grid of points
        grid_size = 10
        step_y = height // grid_size
        step_x = width // grid_size
        
        for y in range(0, height, step_y):
            line = "  │"
            for x in range(0, width, step_x):
                # Sample pixel value
                pixel_val = gray_frame[min(y, height-1), min(x, width-1)]
                
                # Map to character
                if pixel_val < 64:
                    char = "█"  # Very dark
                elif pixel_val < 128:
                    char = "▓"  # Dark
                elif pixel_val < 192:
                    char = "▒"  # Light
                else:
                    char = "░"  # Very light
                
                line += char
            line += "│"
            print(line)
        
        print(f"  {'└' + '─' * 38 + '┘'}")
        print("  Legend: █=Dark ▓=Medium-Dark ▒=Medium-Light ░=Light")
    
    def _save_frame_preview(self, frame):
        """Save frame preview as image file"""
        preview_path = f"frame_preview_{self.current_frame}.jpg"
        
        # Resize for preview
        preview_height = 