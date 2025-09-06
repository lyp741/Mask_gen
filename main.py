#!/usr/bin/env python3
"""
Video Mask Generator - Main Application
Interactive tool for selecting regions in videos and generating binary mask videos.
"""

import os
import sys
import argparse
import cv2
from pathlib import Path

# Import our modules
from video_player import VideoPlayer
from region_selector import RegionSelector
from mask_generator import MaskGenerator
from video_writer import VideoWriter
from utils import validate_video_file, get_output_filename, format_time


class VideoMaskGenerator:
    def __init__(self):
        self.video_player = VideoPlayer()
        self.region_selector = RegionSelector()
        self.mask_generator = MaskGenerator()
        self.video_writer = VideoWriter()
        self.current_video_path = None
        self.window_name = "Video Player"
        
    def run(self, video_path=None, output_path=None, auto_play=False):
        """Main application loop"""
        print("=== Video Mask Generator ===")
        print("Interactive tool for creating binary mask videos")
        print()
        
        # Get video path if not provided
        if not video_path:
            video_path = self._get_video_path()
        
        if not video_path or not validate_video_file(video_path):
            print("Error: Invalid video file")
            return False
        
        self.current_video_path = video_path
        
        # Determine output path if not provided
        if not output_path:
            output_path = get_output_filename(video_path, "_mask")
        
        print(f"Input video: {video_path}")
        print(f"Output path: {output_path}")
        print()
        
        # Load and setup video
        if not self.video_player.load_video(video_path):
            print("Error: Failed to load video")
            return False
        
        # Create window
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 800, 600)
        
        # Get first frame for selection
        first_frame = self.video_player.get_frame(0)
        if first_frame is None:
            print("Error: Cannot read video frames")
            return False
        
        # Start region selection
        self.region_selector.start_selection(first_frame)
        
        # Main application loop
        success = self._main_loop(auto_play)
        
        # Cleanup
        self.region_selector.cleanup()
        self.video_player.cleanup()
        cv2.destroyAllWindows()

        if success:
            print("\nVideo mask generation completed successfully!")
            print(f"Output file: {output_path}")
        else:
            print("\nVideo mask generation cancelled or failed.")
        
        return success
    
    def _get_video_path(self):
        """Get video path from user input"""
        while True:
            path = input("Enter video file path (or drag and drop): ").strip().strip('"')
            if os.path.isfile(path):
                return path
            else:
                print("File not found. Please try again.")
    
    def _main_loop(self, auto_play=False):
        """Main application loop for video playback and selection"""
        frame_index = 0
        is_playing = auto_play
        selection_complete = False
        
        print("\nControls:")
        print("  SPACE - Play/Pause video")
        print("  LEFT/RIGHT - Previous/Next frame")
        print("  R - Reset selection")
        print("  ENTER - Confirm selection and generate mask")
        print("  ESC - Cancel and exit")
        print("  Mouse - Click and drag to select region")
        print()
        
        while True:
            # Get current frame
            frame = self.video_player.get_frame(frame_index)
            if frame is None:
                break
            
            # Draw selection on frame
            display_frame = self.region_selector.draw_selection(frame)
            
            # Add status text
            self._add_status_text(display_frame, frame_index, is_playing, selection_complete)
            
            # Show frame
            cv2.imshow(self.window_name, display_frame)
            
            # Handle keyboard input
            key = cv2.waitKey(30 if is_playing else 1) & 0xFF
            
            if key == 27:  # ESC - Exit
                return False
            
            elif key == ord(' '):  # SPACE - Play/Pause
                is_playing = not is_playing
            
            elif key == ord('r') or key == ord('R'):  # R - Reset selection
                self.region_selector.reset_selection()
                selection_complete = False
            
            elif key == 13:  # ENTER - Confirm selection
                if self.region_selector.is_selection_complete():
                    selection_complete = True
                    break
                else:
                    print("Please complete a selection first (click and drag with mouse)")
            
            elif key == ord('q') or key == ord('Q'):  # Q - Quick exit
                return False
            
            # Handle frame navigation
            if is_playing:
                frame_index += 1
                if frame_index >= self.video_player.total_frames:
                    frame_index = 0
            else:
                if key == 81 or key == 2:  # LEFT arrow
                    frame_index = max(0, frame_index - 1)
                elif key == 83 or key == 3:  # RIGHT arrow
                    frame_index = min(self.video_player.total_frames - 1, frame_index + 1)
        
        # Generate mask video if selection is complete
        if selection_complete and self.region_selector.is_selection_complete():
            return self._generate_mask_video()
        
        return False
    
    def _add_status_text(self, frame, frame_index, is_playing, selection_complete):
        """Add status information to the frame"""
        if frame is None:
            return
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        height = frame.shape[0]
        
        # Status text
        status_texts = []
        
        # Frame info
        time_str = format_time(frame_index / self.video_player.fps)
        total_time = format_time(self.video_player.total_frames / self.video_player.fps)
        status_texts.append(f"Frame: {frame_index}/{self.video_player.total_frames} ({time_str}/{total_time})")
        
        # Playback status
        status_texts.append(f"Status: {'Playing' if is_playing else 'Paused'}")
        
        # Selection status
        if self.region_selector.is_selection_complete():
            sel_info = self.region_selector.get_selection_info()
            if sel_info:
                status_texts.append(f"Selection: {sel_info['width']}x{sel_info['height']} at ({sel_info['x1']}, {sel_info['y1']})")
        else:
            status_texts.append("Selection: Click and drag to select region")
        
        # Instructions
        status_texts.append("SPACE:Play/Pause  R:Reset  ENTER:Generate  ESC:Exit")
        
        # Draw background rectangle
        text_height = len(status_texts) * 25 + 10
        cv2.rectangle(frame, (0, height - text_height), (400, height), (0, 0, 0), -1)
        
        # Draw text
        for i, text in enumerate(status_texts):
            y = height - text_height + 25 + i * 25
            cv2.putText(frame, text, (10, y), font, 0.5, (255, 255, 255), 1)
    
    def _generate_mask_video(self):
        """Generate the final mask video"""
        selection_coords = self.region_selector.get_selection_coords()
        if not selection_coords:
            print("Error: No valid selection coordinates")
            return False
        
        # Get output path
        output_path = get_output_filename(self.current_video_path, "_mask")
        
        print(f"\nGenerating mask video...")
        print(f"Selection coordinates: {selection_coords}")
        print(f"Output file: {output_path}")
        
        # Set up mask generator
        first_frame = self.video_player.get_frame(0)
        self.mask_generator.set_selection(selection_coords, first_frame.shape)
        
        # Generate mask video
        success = self.mask_generator.generate_mask_video(
            self.current_video_path,
            output_path,
            show_progress_bar=True
        )
        
        if success:
            # Show mask properties
            mask_props = self.mask_generator.get_mask_properties()
            if mask_props:
                print(f"\nMask properties:")
                print(f"  Selection area: {mask_props['selection_area']} pixels")
                print(f"  Selection percentage: {mask_props['selection_percentage']:.2f}%")
                print(f"  Frame dimensions: {mask_props['frame_dimensions'][0]}x{mask_props['frame_dimensions'][1]}")
        
        return success


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Video Mask Generator - Create binary mask videos from selected regions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                                    # Interactive mode
  python main.py video.mp4                          # Specify input video
  python main.py video.mp4 -o output_mask.mp4       # Specify output file
  python main.py video.mp4 --auto-play              # Auto-play video on start
        """
    )
    
    parser.add_argument('--video_path', default='sample_video.mp4', help='Input video file path')
    parser.add_argument('-o', '--output', help='Output mask video file path')
    parser.add_argument('--auto-play', action='store_true', help='Auto-play video on start')
    parser.add_argument('--version', action='version', version='Video Mask Generator 1.0')
    
    args = parser.parse_args()
    
    # Create and run application
    app = VideoMaskGenerator()
    
    try:
        success = app.run(
            video_path=args.video_path,
            output_path=args.output,
            auto_play=args.auto_play
        )
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)



if __name__ == "__main__":
    main()