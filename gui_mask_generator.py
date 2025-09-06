#!/usr/bin/env python3
"""
GUI Video Mask Generator with Backend Fallback
Handles missing GUI backends gracefully
"""

import cv2
import numpy as np
import argparse
import sys
import os
from pathlib import Path


class GUIMaskGenerator:
    def __init__(self):
        self.video_path = None
        self.cap = None
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 0
        self.width = 0
        self.height = 0
        self.selection_coords = None
        self.window_created = False
        
    def check_gui_backend(self):
        """Check if GUI backend is available"""
        try:
            # Try to create a test window
            test_window = "Backend Test"
            cv2.namedWindow(test_window, cv2.WINDOW_NORMAL)
            cv2.destroyWindow(test_window)
            return True
        except Exception as e:
            print(f"GUI Backend Error: {e}")
            return False
    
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
    
    def create_simple_gui(self):
        """Create a simple GUI that works without advanced backend"""
        print("\n=== Simple GUI Mode ===")
        print("Since advanced GUI backend is not available, using simple mode.")
        print("You can still process videos with predefined regions.")
        print()
        
        # Show available options
        print("Options:")
        print("1. Process with center region (default)")
        print("2. Process with custom coordinates")
        print("3. Use command-line version instead")
        print("4. Exit")
        
        while True:
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == '1':
                # Use center region
                center_x, center_y = self.width // 2, self.height // 2
                region_width, region_height = self.width // 3, self.height // 3
                x1 = center_x - region_width // 2
                y1 = center_y - region_height // 2
                x2 = center_x + region_width // 2
                y2 = center_y + region_height // 2
                self.selection_coords = (x1, y1, x2, y2)
                print(f"Using center region: {self.selection_coords}")
                return True
                
            elif choice == '2':
                # Custom coordinates
                try:
                    print("Enter selection coordinates (x1 y1 x2 y2):")
                    x1 = int(input("  x1 (left): "))
                    y1 = int(input("  y1 (top): "))
                    x2 = int(input("  x2 (right): "))
                    y2 = int(input("  y2 (bottom): "))
                    
                    # Validate coordinates
                    x1 = max(0, min(x1, self.width))
                    y1 = max(0, min(y1, self.height))
                    x2 = max(0, min(x2, self.width))
                    y2 = max(0, min(y2, self.height))
                    
                    if x1 < x2 and y1 < y2:
                        self.selection_coords = (x1, y1, x2, y2)
                        print(f"Using custom region: {self.selection_coords}")
                        return True
                    else:
                        print("Invalid coordinates. x2 must be > x1 and y2 must be > y1")
                        
                except ValueError:
                    print("Invalid input. Please enter integer numbers.")
                    continue