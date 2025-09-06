#!/usr/bin/env python3
"""
Test script for Video Mask Generator application
Tests basic functionality without requiring actual video files
"""

import cv2
import numpy as np
import os
import sys
from pathlib import Path

# Import our modules
from video_player import VideoPlayer
from region_selector import RegionSelector
from mask_generator import MaskGenerator
from video_writer import VideoWriter
from utils import create_mask_image, validate_video_file, get_output_filename


def create_test_video(output_path, width=640, height=480, fps=30, duration=3):
    """Create a simple test video with moving shapes"""
    print(f"Creating test video: {output_path}")
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height), True)
    
    if not out.isOpened():
        print("Error: Cannot create test video writer")
        return False
    
    total_frames = int(fps * duration)
    
    for frame_num in range(total_frames):
        # Create frame with moving shapes
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Moving circle
        center_x = int(width * (0.5 + 0.3 * np.sin(frame_num * 0.1)))
        center_y = int(height * (0.5 + 0.2 * np.cos(frame_num * 0.15)))
        radius = 30 + int(20 * np.sin(frame_num * 0.05))
        cv2.circle(frame, (center_x, center_y), radius, (0, 255, 0), -1)
        
        # Moving rectangle
        rect_x = int(width * (0.2 + 0.6 * np.cos(frame_num * 0.08)))
        rect_y = int(height * (0.2 + 0.6 * np.sin(frame_num * 0.12)))
        cv2.rectangle(frame, (rect_x, rect_y), (rect_x + 80, rect_y + 60), (255, 0, 0), -1)
        
        # Add frame number
        cv2.putText(frame, f"Frame {frame_num}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        out.write(frame)
    
    out.release()
    print(f"Test video created: {total_frames} frames, {duration} seconds")
    return True


def test_video_player():
    """Test VideoPlayer module"""
    print("\n=== Testing VideoPlayer ===")
    
    # Create test video
    test_video = "test_input.mp4"
    if not create_test_video(test_video):
        return False
    
    # Test VideoPlayer
    player = VideoPlayer()
    
    if not player.load_video(test_video):
        print("Error: Failed to load test video")
        return False
    
    print(f"Video loaded successfully:")
    print(f"  Resolution: {player.width}x{player.height}")
    print(f"  FPS: {player.fps}")
    print(f"  Total frames: {player.total_frames}")
    print(f"  Duration: {player.total_frames / player.fps:.2f} seconds")
    
    # Test frame reading
    frame = player.get_frame(0)
    if frame is None:
        print("Error: Cannot read first frame")
        return False
    
    print(f"First frame read successfully: {frame.shape}")
    
    # Test frame seeking
    middle_frame = player.get_frame(player.total_frames // 2)
    if middle_frame is None:
        print("Error: Cannot read middle frame")
        return False
    
    print(f"Middle frame read successfully: {middle_frame.shape}")
    
    player.cleanup()
    print("VideoPlayer test completed successfully!")
    return True


def test_region_selector():
    """Test RegionSelector module"""
    print("\n=== Testing RegionSelector ===")
    
    # Create test frame
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(test_frame, (100, 100), (300, 300), (255, 255, 255), -1)
    cv2.circle(test_frame, (500, 200), 50, (255, 255, 255), -1)
    
    # Test RegionSelector
    selector = RegionSelector()
    
    # Simulate mouse events for selection
    selector.start_selection(test_frame)
    
    # Simulate mouse down
    selector._mouse_callback(cv2.EVENT_LBUTTONDOWN, 150, 150, None, None)
    
    # Simulate mouse move
    selector._mouse_callback(cv2.EVENT_MOUSEMOVE, 350, 250, None, None)
    
    # Simulate mouse up
    selector._mouse_callback(cv2.EVENT_LBUTTONUP, 350, 250, None, None)
    
    if not selector.is_selection_complete():
        print("Error: Selection not completed")
        return False
    
    coords = selector.get_selection_coords()
    if not coords:
        print("Error: No selection coordinates")
        return False
    
    print(f"Selection completed: {coords}")
    
    # Test selection info
    info = selector.get_selection_info()
    if info:
        print(f"Selection info: {info}")
    
    selector.cleanup()
    print("RegionSelector test completed successfully!")
    return True


def test_mask_generator():
    """Test MaskGenerator module"""
    print("\n=== Testing MaskGenerator ===")
    
    # Create test frame
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Test MaskGenerator
    generator = MaskGenerator()
    
    # Set selection
    selection_coords = (100, 100, 300, 200)
    generator.set_selection(selection_coords, test_frame.shape)
    
    # Generate mask for frame
    mask = generator.generate_mask_for_frame(test_frame)
    if mask is None:
        print("Error: Failed to generate mask")
        return False
    
    print(f"Mask generated: {mask.shape}, unique values: {np.unique(mask)}")
    
    # Test mask properties
    props = generator.get_mask_properties()
    if props:
        print(f"Mask properties: {props}")
    
    generator.reset()
    print("MaskGenerator test completed successfully!")
    return True


def test_video_writer():
    """Test VideoWriter module"""
    print("\n=== Testing VideoWriter ===")
    
    # Create test video
    test_video = "test_input.mp4"
    if not os.path.exists(test_video):
        if not create_test_video(test_video):
            return False
    
    # Test VideoWriter
    writer = VideoWriter()
    
    # Test creating mask video from selection
    output_path = "test_output_mask.mp4"
    selection_coords = (100, 100, 300, 200)
    
    success = writer.create_mask_video_from_selection(
        test_video, selection_coords, output_path
    )
    
    if not success:
        print("Error: Failed to create mask video")
        return False
    
    if not os.path.exists(output_path):
        print("Error: Output file not created")
        return False
    
    file_size = os.path.getsize(output_path)
    print(f"Mask video created: {output_path} ({file_size} bytes)")
    
    # Verify the output video
    cap = cv2.VideoCapture(output_path)
    if cap.isOpened():
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Output video: {frames} frames, {width}x{height}")
        cap.release()
    
    writer.cleanup()
    print("VideoWriter test completed successfully!")
    return True


def test_utils():
    """Test utility functions"""
    print("\n=== Testing Utils ===")
    
    # Test create_mask_image
    shape = (480, 640, 3)
    coords = (100, 100, 300, 200)
    mask = create_mask_image(shape, coords)
    
    if mask is None:
        print("Error: Failed to create mask image")
        return False
    
    print(f"Mask image created: {mask.shape}")
    print(f"Mask values: min={mask.min()}, max={mask.max()}")
    
    # Test get_output_filename
    input_path = "test_video.mp4"
    output_path = get_output_filename(input_path, "_mask")
    expected = "test_video_mask.mp4"
    
    if output_path != expected:
        print(f"Error: Expected {expected}, got {output_path}")
        return False
    
    print(f"Output filename: {output_path}")
    
    print("Utils test completed successfully!")
    return True


def cleanup_test_files():
    """Clean up test files"""
    test_files = [
        "test_input.mp4",
        "test_output_mask.mp4"
    ]
    
    for file in test_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"Removed: {file}")


def main():
    """Run all tests"""
    print("=== Video Mask Generator - Test Suite ===")
    print("Testing all modules without requiring user interaction...")
    print()
    
    all_passed = True
    
    try:
        # Run tests
        tests = [
            test_utils,
            test_video_player,
            test_region_selector,
            test_mask_generator,
            test_video_writer
        ]
        
        for test in tests:
            try:
                if not test():
                    all_passed = False
                    print(f"FAILED: {test.__name__}")
                else:
                    print(f"PASSED: {test.__name__}")
            except Exception as e:
                all_passed = False
                print(f"ERROR in {test.__name__}: {e}")
        
    except KeyboardInterrupt:
        print("\nTests interrupted by user")
        all_passed = False
    except Exception as e:
        print(f"\nUnexpected error during testing: {e}")
        all_passed = False
    
    finally:
        # Cleanup
        cleanup_test_files()
    
    print("\n" + "="*50)
    if all_passed:
        print("ALL TESTS PASSED! ✓")
        print("The application modules are working correctly.")
        print("You can now run: python main.py [video_file]")
    else:
        print("SOME TESTS FAILED! ✗")
        print("Please check the error messages above.")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())