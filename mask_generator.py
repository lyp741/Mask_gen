import cv2
import numpy as np
from utils import create_mask_image, show_progress, format_time


class MaskGenerator:
    def __init__(self):
        self.selection_coords = None
        self.frame_shape = None
        self.mask_video = None
        self.is_generated = False
        
    def set_selection(self, selection_coords, frame_shape):
        """Set the selection coordinates and frame dimensions"""
        self.selection_coords = selection_coords
        self.frame_shape = frame_shape
        self.is_generated = False
        
        if selection_coords:
            print(f"Mask selection set: {selection_coords}")
            print(f"Frame dimensions: {frame_shape[1]}x{frame_shape[0]}")
        else:
            print("Warning: No selection coordinates provided")
    
    def generate_mask_for_frame(self, frame):
        """Generate binary mask for a single frame"""
        if frame is None:
            return None
        
        if self.selection_coords is None:
            # Return black frame if no selection
            return np.zeros(frame.shape[:2], dtype=np.uint8)
        
        return create_mask_image(frame.shape, self.selection_coords)
    
    def generate_mask_video(self, input_video_path, output_video_path, fps=None, show_progress_bar=True):
        """Generate complete mask video from input video"""
        if not self.selection_coords:
            print("Error: No selection coordinates set")
            return False
        
        try:
            # Open input video
            cap = cv2.VideoCapture(input_video_path)
            if not cap.isOpened():
                raise ValueError(f"Cannot open input video: {input_video_path}")
            
            # Get video properties
            if fps is None:
                fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Validate frame dimensions
            if (height, width) != self.frame_shape[:2]:
                print(f"Warning: Video dimensions ({width}x{height}) don't match selection frame {self.frame_shape[:2]}")
            
            # Setup video writer - Use H.264 codec for browser compatibility
            fourcc = cv2.VideoWriter_fourcc(*'avc1')
            out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height), False)  # False for grayscale
            
            if not out.isOpened():
                raise ValueError(f"Cannot create output video: {output_video_path}")
            
            print(f"Generating mask video...")
            print(f"  Input: {input_video_path}")
            print(f"  Output: {output_video_path}")
            print(f"  Resolution: {width}x{height}")
            print(f"  FPS: {fps}")
            print(f"  Total frames: {total_frames}")
            print(f"  Selection: {self.selection_coords}")
            
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Generate mask for current frame
                mask = self.generate_mask_for_frame(frame)
                
                # Write mask frame to output video
                out.write(mask)
                
                frame_count += 1
                
                # Show progress
                if show_progress_bar and frame_count % 30 == 0:  # Update every 30 frames
                    show_progress(frame_count, total_frames, "Generating mask")
            
            # Final progress update
            if show_progress_bar:
                show_progress(total_frames, total_frames, "Generating mask")
            
            # Release resources
            cap.release()
            out.release()
            
            self.is_generated = True
            
            print(f"\nMask video generated successfully!")
            print(f"  Frames processed: {frame_count}")
            print(f"  Output file: {output_video_path}")
            
            return True
            
        except Exception as e:
            print(f"Error generating mask video: {e}")
            return False
    
    def generate_preview_mask(self, frame):
        """Generate a preview mask for display"""
        if frame is None:
            return None
        
        mask = self.generate_mask_for_frame(frame)
        
        # Convert to 3-channel for colored display
        if len(frame.shape) == 3:
            mask_colored = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
            # Make mask semi-transparent green overlay
            preview = frame.copy()
            preview[mask > 0] = preview[mask > 0] * 0.5 + np.array([0, 255, 0]) * 0.5
            return preview
        else:
            return mask
    
    def get_mask_properties(self):
        """Get properties of the generated mask"""
        if not self.selection_coords or not self.frame_shape:
            return None
        
        x1, y1, x2, y2 = self.selection_coords
        height, width = self.frame_shape[:2]
        
        return {
            'selection_area': (x2 - x1) * (y2 - y1),
            'selection_percentage': ((x2 - x1) * (y2 - y1) / (width * height)) * 100,
            'selection_coords': self.selection_coords,
            'frame_dimensions': (width, height),
            'white_pixels': (x2 - x1) * (y2 - y1),
            'black_pixels': (width * height) - (x2 - x1) * (y2 - y1)
        }
    
    def save_mask_image(self, frame, output_path):
        """Save a single mask image"""
        if frame is None:
            return False
        
        mask = self.generate_mask_for_frame(frame)
        
        try:
            cv2.imwrite(output_path, mask)
            print(f"Mask image saved: {output_path}")
            return True
        except Exception as e:
            print(f"Error saving mask image: {e}")
            return False
    
    def create_inverted_mask(self, frame):
        """Create inverted mask (black selected region, white background)"""
        if frame is None:
            return None
        
        normal_mask = self.generate_mask_for_frame(frame)
        inverted_mask = cv2.bitwise_not(normal_mask)
        return inverted_mask
    
    def apply_mask_to_video(self, input_video_path, output_video_path, apply_to_original=False):
        """Apply mask to video (either mask only or masked original)"""
        if not self.selection_coords:
            print("Error: No selection coordinates set")
            return False
        
        try:
            cap = cv2.VideoCapture(input_video_path)
            if not cap.isOpened():
                raise ValueError(f"Cannot open input video: {input_video_path}")
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Use H.264 codec for browser compatibility
            fourcc = cv2.VideoWriter_fourcc(*'avc1')
            out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height), True)  # True for color
            
            print(f"Applying mask to video...")
            
            for frame_num in range(total_frames):
                ret, frame = cap.read()
                if not ret:
                    break
                
                mask = self.generate_mask_for_frame(frame)
                
                if apply_to_original:
                    # Apply mask to original frame
                    mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                    result = cv2.bitwise_and(frame, mask_3ch)
                else:
                    # Use mask as result
                    result = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                
                out.write(result)
                
                if frame_num % 30 == 0:
                    show_progress(frame_num + 1, total_frames, "Applying mask")
            
            show_progress(total_frames, total_frames, "Applying mask")
            
            cap.release()
            out.release()
            
            print(f"\nMask applied successfully!")
            return True
            
        except Exception as e:
            print(f"Error applying mask to video: {e}")
            return False
    
    def reset(self):
        """Reset the mask generator"""
        self.selection_coords = None
        self.frame_shape = None
        self.mask_video = None
        self.is_generated = False
        print("Mask generator reset.")