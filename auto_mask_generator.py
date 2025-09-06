#!/usr/bin/env python3
"""
Automatic Video Mask Generator
Creates mask videos without GUI interface using predefined regions
"""

import cv2
import numpy as np
import argparse
import sys
import os
from pathlib import Path


def create_mask_video(input_path, output_path, selection_coords, show_progress=True):
    """Create a mask video from input video and selection coordinates"""
    
    print("=== Automatic Video Mask Generator ===")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")
    print(f"Selection: {selection_coords}")
    
    # Open input video
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"Error: Cannot open input video: {input_path}")
        return False
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"Video properties:")
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps}")
    print(f"  Total frames: {total_frames}")
    print(f"  Duration: {total_frames/fps:.2f} seconds")
    
    # Setup video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height), False)  # False for grayscale
    
    if not out.isOpened():
        print(f"Error: Cannot create output video: {output_path}")
        cap.release()
        return False
    
    print("\nGenerating mask video...")
    
    frame_count = 0
    progress_interval = max(1, total_frames // 20)  # Update progress ~20 times
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Create mask for current frame
        mask = np.zeros((height, width), dtype=np.uint8)
        if selection_coords:
            x1, y1, x2, y2 = selection_coords
            # Ensure coordinates are within bounds
            x1 = max(0, min(x1, width))
            y1 = max(0, min(y1, height))
            x2 = max(0, min(x2, width))
            y2 = max(0, min(y2, height))
            
            if x1 < x2 and y1 < y2:
                mask[y1:y2, x1:x2] = 255  # White for selected region
        
        # Write mask frame
        out.write(mask)
        
        frame_count += 1
        
        # Show progress
        if show_progress and frame_count % progress_interval == 0:
            percentage = (frame_count / total_frames) * 100
            bar_length = 40
            filled_length = int(bar_length * frame_count // total_frames)
            bar = '█' * filled_length + '-' * (bar_length - filled_length)
            print(f'\rProgress: |{bar}| {percentage:.1f}% ({frame_count}/{total_frames})', end='', flush=True)
    
    # Final progress update
    if show_progress:
        percentage = 100
        bar = '█' * 40
        print(f'\rProgress: |{bar}| {percentage:.1f}% ({frame_count}/{total_frames})')
    
    # Release resources
    cap.release()
    out.release()
    
    # Calculate mask statistics
    if selection_coords:
        x1, y1, x2, y2 = selection_coords
        selection_area = (x2 - x1) * (y2 - y1)
        total_pixels = width * height
        selection_percentage = (selection_area / total_pixels) * 100
    else:
        selection_area = 0
        selection_percentage = 0
    
    print(f"\nMask video generated successfully!")
    print(f"  Frames processed: {frame_count}")
    print(f"  Selection area: {selection_area} pixels ({selection_percentage:.2f}% of frame)")
    print(f"  Output file: {output_path}")
    
    return True


def create_demo_video():
    """Create a demo video for testing"""
    print("Creating demo video...")
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter('demo_video.mp4', fourcc, 30.0, (640, 480))
    
    for i in range(90):  # 3 seconds at 30fps
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Moving white rectangle
        x = (i * 5) % 500
        cv2.rectangle(frame, (x, 100), (x+100, 200), (255, 255, 255), -1)
        
        # Add frame number
        cv2.putText(frame, f'Frame {i+1}', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        out.write(frame)
    
    out.release()
    print("Demo video created: demo_video.mp4")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Automatic Video Mask Generator - Create mask videos without GUI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python auto_mask_generator.py video.mp4 --coords 100 100 300 200
  python auto_mask_generator.py video.mp4 --coords 50 50 200 150 -o output_mask.mp4
  python auto_mask_generator.py --demo
        """
    )
    
    parser.add_argument('input_video', nargs='?', help='Input video file path')
    parser.add_argument('--coords', nargs=4, type=int, metavar=('X1', 'Y1', 'X2', 'Y2'),
                       help='Selection coordinates (x1 y1 x2 y2)')
    parser.add_argument('-o', '--output', help='Output mask video file path')
    parser.add_argument('--demo', action='store_true', help='Create and process a demo video')
    parser.add_argument('--no-progress', action='store_true', help='Hide progress bar')
    
    args = parser.parse_args()
    
    try:
        if args.demo:
            # Create demo video and process it
            create_demo_video()
            input_video = 'demo_video.mp4'
            output_video = 'demo_video_mask.mp4'
            # Use coordinates that will capture the moving rectangle
            selection_coords = (100, 100, 300, 200)
            
        elif args.input_video:
            input_video = args.input_video
            
            if not os.path.exists(input_video):
                print(f"Error: Input video not found: {input_video}")
                return 1
            
            # Determine output path
            if args.output:
                output_video = args.output
            else:
                base_name = os.path.splitext(input_video)[0]
                output_video = f"{base_name}_mask.mp4"
            
            # Get selection coordinates
            if args.coords:
                selection_coords = tuple(args.coords)
            else:
                # Default coordinates (center of frame)
                cap = cv2.VideoCapture(input_video)
                if cap.isOpened():
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    cap.release()
                    # Use center area
                    selection_coords = (width//4, height//4, 3*width//4, 3*height//4)
                else:
                    print("Error: Cannot read video properties")
                    return 1
        
        else:
            parser.print_help()
            return 1
        
        # Process the video
        success = create_mask_video(
            input_video,
            output_video,
            selection_coords,
            show_progress=not args.no_progress
        )
        
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())