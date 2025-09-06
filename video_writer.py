import cv2
import os
import numpy as np
from utils import show_progress, format_time, check_disk_space, estimate_output_size


class VideoWriter:
    def __init__(self):
        self.output_path = None
        self.writer = None
        self.is_open = False
        self.properties = {}
        
    def setup_writer(self, output_path, width, height, fps, codec='avc1'):
        """Setup video writer with specified parameters"""
        try:
            # Ensure output directory exists
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            # Setup video writer
            fourcc = cv2.VideoWriter_fourcc(*codec)
            self.writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height), False)
            
            if not self.writer.isOpened():
                raise ValueError(f"Failed to create video writer for: {output_path}")
            
            self.output_path = output_path
            self.is_open = True
            self.properties = {
                'width': width,
                'height': height,
                'fps': fps,
                'codec': codec,
                'output_path': output_path
            }
            
            print(f"Video writer setup complete:")
            print(f"  Output: {output_path}")
            print(f"  Resolution: {width}x{height}")
            print(f"  FPS: {fps}")
            print(f"  Codec: {codec}")
            
            return True
            
        except Exception as e:
            print(f"Error setting up video writer: {e}")
            self.cleanup()
            return False
    
    def write_frame(self, frame):
        """Write a single frame to the output video"""
        if not self.is_open or self.writer is None:
            print("Error: Video writer not initialized")
            return False
        
        try:
            self.writer.write(frame)
            return True
        except Exception as e:
            print(f"Error writing frame: {e}")
            return False
    
    def write_frames_batch(self, frames):
        """Write multiple frames to the output video"""
        if not self.is_open or self.writer is None:
            print("Error: Video writer not initialized")
            return False
        
        success_count = 0
        total_frames = len(frames)
        
        try:
            for i, frame in enumerate(frames):
                if self.write_frame(frame):
                    success_count += 1
                
                # Show progress
                if (i + 1) % 30 == 0:
                    show_progress(i + 1, total_frames, "Writing frames")
            
            show_progress(total_frames, total_frames, "Writing frames")
            return success_count == total_frames
            
        except Exception as e:
            print(f"Error writing frames batch: {e}")
            return False
    
    def finalize(self):
        """Finalize and close the video writer"""
        if self.writer:
            try:
                self.writer.release()
                self.is_open = False
                
                # Check if file was created successfully
                if os.path.exists(self.output_path):
                    file_size = os.path.getsize(self.output_path)
                    print(f"Video file created successfully:")
                    print(f"  Path: {self.output_path}")
                    print(f"  Size: {file_size / (1024*1024):.2f} MB")
                    return True
                else:
                    print(f"Error: Output file not created: {self.output_path}")
                    return False
                    
            except Exception as e:
                print(f"Error finalizing video writer: {e}")
                return False
        else:
            print("Warning: Video writer not initialized")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        if self.writer:
            self.writer.release()
            self.writer = None
        self.is_open = False
        self.output_path = None
        self.properties = {}
    
    def get_writer_info(self):
        """Get information about the current writer"""
        return self.properties.copy() if self.properties else None
    
    def is_writer_open(self):
        """Check if writer is currently open"""
        return self.is_open
    
    def create_mask_video_from_selection(self, input_video_path, selection_coords, output_path, show_progress_bar=True):
        """Create a complete mask video from input video and selection"""
        try:
            # Open input video
            cap = cv2.VideoCapture(input_video_path)
            if not cap.isOpened():
                raise ValueError(f"Cannot open input video: {input_video_path}")
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Check disk space
            estimated_size = estimate_output_size(input_video_path, {
                'width': width,
                'height': height,
                'total_frames': total_frames,
                'fps': fps
            })
            
            if not check_disk_space(os.path.dirname(output_path) or '.', estimated_size):
                raise ValueError("Insufficient disk space for output video")
            
            # Setup writer
            if not self.setup_writer(output_path, width, height, fps):
                return False
            
            print(f"Creating mask video...")
            print(f"  Input: {input_video_path}")
            print(f"  Output: {output_path}")
            print(f"  Selection: {selection_coords}")
            
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Create mask for current frame
                mask = np.zeros((height, width), dtype=np.uint8)
                if selection_coords:
                    x1, y1, x2, y2 = selection_coords
                    mask[y1:y2, x1:x2] = 255  # White for selected region
                
                # Write mask frame
                if not self.write_frame(mask):
                    break
                
                frame_count += 1
                
                # Show progress
                if show_progress_bar and frame_count % 30 == 0:
                    show_progress(frame_count, total_frames, "Creating mask")
            
            # Final progress update
            if show_progress_bar:
                show_progress(total_frames, total_frames, "Creating mask")
            
            # Finalize video
            success = self.finalize()
            
            # Release input video
            cap.release()
            
            if success:
                print(f"\nMask video created successfully!")
                print(f"  Frames processed: {frame_count}")
                print(f"  Duration: {format_time(frame_count / fps)}")
            
            return success
            
        except Exception as e:
            print(f"Error creating mask video: {e}")
            self.cleanup()
            return False
    
    def apply_mask_to_video(self, input_video_path, mask_coords, output_path, preserve_original=False):
        """Apply mask to video, either as mask only or masked original"""
        try:
            cap = cv2.VideoCapture(input_video_path)
            if not cap.isOpened():
                raise ValueError(f"Cannot open input video: {input_video_path}")
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Setup writer for color video - Use H.264 for browser compatibility
            if not self.setup_writer(output_path, width, height, fps, 'avc1'):
                return False
            
            print(f"Applying mask to video...")
            
            for frame_num in range(total_frames):
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Create mask
                mask = np.zeros((height, width), dtype=np.uint8)
                if mask_coords:
                    x1, y1, x2, y2 = mask_coords
                    mask[y1:y2, x1:x2] = 255
                
                if preserve_original:
                    # Apply mask to original frame
                    mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                    result = cv2.bitwise_and(frame, mask_3ch)
                else:
                    # Convert mask to color
                    result = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                
                self.write_frame(result)
                
                if frame_num % 30 == 0:
                    show_progress(frame_num + 1, total_frames, "Applying mask")
            
            show_progress(total_frames, total_frames, "Applying mask")
            
            cap.release()
            return self.finalize()
            
        except Exception as e:
            print(f"Error applying mask to video: {e}")
            self.cleanup()
            return False
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.cleanup()