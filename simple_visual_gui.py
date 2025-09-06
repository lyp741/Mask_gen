#!/usr/bin/env python3
"""
Simple Visual GUI for Video Mask Generator
Provides visual feedback through console and saved images
"""

import cv2
import numpy as np
import os
import sys


def create_visual_mask_generator():
    """Create a visual mask generator with simple interface"""
    
    print("=== Visual Video Mask Generator ===")
    print("This version creates visual previews and mask videos")
    print()
    
    # Get video path
    video_path = input("Enter video file path: ").strip().strip('"')
    
    if not os.path.exists(video_path):
        print(f"Error: File not found: {video_path}")
        return False
    
    # Load video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Cannot open video: {video_path}")
        return False
    
    # Get video properties
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"\nVideo loaded:")
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps}")
    print(f"  Total frames: {total_frames}")
    print(f"  Duration: {total_frames/fps:.2f} seconds")
    
    # Show frame preview
    print(f"\nShowing frame previews...")
    
    # Get middle frame for preview
    middle_frame = total_frames // 2
    cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
    ret, preview_frame = cap.read()
    
    if ret:
        print(f"Preview frame {middle_frame}:")
        display_frame_info(preview_frame, width, height)
        
        # Save preview image
        preview_path = "frame_preview.jpg"
        cv2.imwrite(preview_path, preview_frame)
        print(f"Preview image saved: {preview_path}")
        
        # Interactive selection
        print(f"\nFrame size: {width}x{height}")
        print("Enter selection coordinates (x1 y1 x2 y2):")
        
        while True:
            try:
                x1 = int(input("  Left x1: "))
                y1 = int(input("  Top y1: "))
                x2 = int(input("  Right x2: "))
                y2 = int(input("  Bottom y2: "))
                
                # Validate coordinates
                x1 = max(0, min(x1, width))
                y1 = max(0, min(y1, height))
                x2 = max(0, min(x2, width))
                y2 = max(0, min(y2, height))
                
                if x1 < x2 and y1 < y2:
                    selection_coords = (x1, y1, x2, y2)
                    break
                else:
                    print("Error: x2 must be > x1 and y2 must be > y1")
                    
            except ValueError:
                print("Error: Please enter valid numbers")
        
        print(f"Selected region: {selection_coords}")
        
        # Create selection preview
        selection_preview = preview_frame.copy()
        cv2.rectangle(selection_preview, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # Save selection preview
        selection_path = "selection_preview.jpg"
        cv2.imwrite(selection_path, selection_preview)
        print(f"Selection preview saved: {selection_path}")
        
        # Create mask preview
        mask_preview = np.zeros((height, width), dtype=np.uint8)
        mask_preview[y1:y2, x1:x2] = 255
        
        mask_path = "mask_preview.jpg"
        cv2.imwrite(mask_path, mask_preview)
        print(f"Mask preview saved: {mask_path}")
        
        # Process entire video
        print(f"\nProcessing entire video...")
        
        # Reset to beginning
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        # Setup output
        base_name = os.path.splitext(video_path)[0]
        output_path = f"{base_name}_mask.mp4"
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height), False)
        
        if not out.isOpened():
            print(f"Error: Cannot create output video")
            cap.release()
            return False
        
        # Process frames
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Create mask
            mask = np.zeros((height, width), dtype=np.uint8)
            mask[y1:y2, x1:x2] = 255
            
            # Write mask frame
            out.write(mask)
            
            frame_count += 1
            
            # Show progress
            if frame_count % 10 == 0 or frame_count == total_frames:
                percentage = (frame_count / total_frames) * 100
                bar_length = 40
                filled_length = int(bar_length * frame_count // total_frames)
                bar = '█' * filled_length + '-' * (bar_length - filled_length)
                print(f'\rProgress: |{bar}| {percentage:.1f}% ({frame_count}/{total_frames})', end='', flush=True)
        
        print()  # New line after progress
        
        # Release resources
        cap.release()
        out.release()
        
        # Calculate statistics
        selection_area = (x2 - x1) * (y2 - y1)
        total_pixels = width * height
        selection_percentage = (selection_area / total_pixels) * 100
        
        print(f"\n✅ Mask video generated successfully!")
        print(f"  Output file: {output_path}")
        print(f"  Frames processed: {frame_count}")
        print(f"  Selection area: {selection_area} pixels ({selection_percentage:.2f}% of frame)")
        
        return True
    
    else:
        print("Error: Could not read preview frame")
        cap.release()
        return False


def display_frame_info(frame, width, height):
    """Display frame information"""
    print(f"  Frame shape: {frame.shape}")
    print(f"  Color channels: {frame.shape[2] if len(frame.shape) > 2 else 1}")
    
    # Convert to grayscale for analysis
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Basic statistics
    mean_brightness = np.mean(gray)
    std_brightness = np.std(gray)
    min_brightness = np.min(gray)
    max_brightness = np.max(gray)
    
    print(f"  Brightness stats: mean={mean_brightness:.1f}, std={std_brightness:.1f}")
    print(f"  Brightness range: {min_brightness}-{max_brightness}")


def main():
    """Main function"""
    try:
        success = create_visual_mask_generator()
        if success:
            print("\n🎉 Video mask generation completed!")
            print("\nFiles created:")
            print("  - frame_preview.jpg (original frame)")
            print("  - selection_preview.jpg (frame with selection)")
            print("  - mask_preview.jpg (binary mask)")
            print("  - [video_name]_mask.mp4 (final mask video)")
        else:
            print("\n❌ Video mask generation failed.")
            return 1
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        return 1
    except Exception as e:
        print(f"\nError: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())