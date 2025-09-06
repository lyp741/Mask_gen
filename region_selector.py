import cv2
import numpy as np
from utils import validate_selection_coords


class RegionSelector:
    def __init__(self, window_name="Video Player"):
        self.window_name = window_name
        self.selection_active = False
        self.selection_complete = False
        self.start_point = None
        self.end_point = None
        self.current_frame = None
        self.selection_coords = None
        self.mouse_callback_set = False
        
    def start_selection(self, frame):
        """Start region selection process"""
        self.current_frame = frame.copy()
        self.selection_active = False
        self.selection_complete = False
        self.start_point = None
        self.end_point = None
        self.selection_coords = None
        
        # Set up mouse callback if not already set
        if not self.mouse_callback_set:
            cv2.setMouseCallback(self.window_name, self._mouse_callback)
            self.mouse_callback_set = True
        
        print("Region selection started.")
        print("Instructions:")
        print("  - Click and drag to select a region")
        print("  - Press 'SPACE' to confirm selection")
        print("  - Press 'R' to reset selection")
        print("  - Press 'ESC' to cancel")
        
    def _mouse_callback(self, event, x, y, flags, param):
        """Handle mouse events for region selection"""
        if self.current_frame is None:
            return
        
        if event == cv2.EVENT_LBUTTONDOWN:
            # Start selection
            self.selection_active = True
            self.start_point = (x, y)
            self.end_point = (x, y)
            self.selection_complete = False
            
        elif event == cv2.EVENT_MOUSEMOVE and self.selection_active:
            # Update selection while dragging
            self.end_point = (x, y)
            
        elif event == cv2.EVENT_LBUTTONUP and self.selection_active:
            # Complete selection
            self.end_point = (x, y)
            self.selection_active = False
            self.selection_complete = True
            self._finalize_selection()
    
    def _finalize_selection(self):
        """Finalize and validate the selection coordinates"""
        if self.start_point and self.end_point:
            x1, y1 = self.start_point
            x2, y2 = self.end_point
            
            # Validate coordinates
            coords = validate_selection_coords((x1, y1, x2, y2), self.current_frame.shape)
            
            if coords:
                self.selection_coords = coords
                print(f"Selection completed: {coords}")
            else:
                print("Invalid selection. Please select a larger region.")
                self.selection_complete = False
                self.selection_coords = None
    
    def get_selection_coords(self):
        """Get the validated selection coordinates"""
        return self.selection_coords
    
    def draw_selection(self, frame):
        """Draw the current selection rectangle on the frame"""
        if frame is None:
            return None
        
        display_frame = frame.copy()
        
        # Draw selection rectangle if active or complete
        if self.start_point and self.end_point:
            # Determine color based on selection state
            if self.selection_complete:
                color = (0, 255, 0)  # Green for complete
                thickness = 2
            else:
                color = (0, 255, 255)  # Yellow for active
                thickness = 1
            
            # Draw rectangle
            cv2.rectangle(display_frame, self.start_point, self.end_point, color, thickness)
            
            # Draw selection info
            if self.selection_complete and self.selection_coords:
                x1, y1, x2, y2 = self.selection_coords
                width = x2 - x1
                height = y2 - y1
                
                # Add text with dimensions
                font = cv2.FONT_HERSHEY_SIMPLEX
                text = f"Selected: {width}x{height} at ({x1}, {y1})"
                cv2.putText(display_frame, text, (10, 30), font, 0.6, color, 1)
        
        return display_frame
    
    def reset_selection(self):
        """Reset the current selection"""
        self.selection_active = False
        self.selection_complete = False
        self.start_point = None
        self.end_point = None
        self.selection_coords = None
        print("Selection reset.")
    
    def is_selection_complete(self):
        """Check if selection is complete and valid"""
        return self.selection_complete and self.selection_coords is not None
    
    def get_selection_info(self):
        """Get information about the current selection"""
        if not self.selection_coords:
            return None
        
        x1, y1, x2, y2 = self.selection_coords
        return {
            'x1': x1,
            'y1': y1,
            'x2': x2,
            'y2': y2,
            'width': x2 - x1,
            'height': y2 - y1,
            'area': (x2 - x1) * (y2 - y1)
        }
    
    def create_selection_mask(self, frame_shape):
        """Create a binary mask from the selection"""
        if not self.selection_coords:
            return None
        
        mask = np.zeros(frame_shape[:2], dtype=np.uint8)
        x1, y1, x2, y2 = self.selection_coords
        mask[y1:y2, x1:x2] = 255  # White for selected region
        
        return mask
    
    def preview_selection(self, frame):
        """Create a preview of the selected region"""
        if not self.selection_coords or frame is None:
            return None
        
        x1, y1, x2, y2 = self.selection_coords
        return frame[y1:y2, x1:x2].copy()
    
    def adjust_selection(self, dx1, dy1, dx2, dy2):
        """Adjust selection coordinates by given offsets"""
        if not self.selection_coords:
            return False
        
        x1, y1, x2, y2 = self.selection_coords
        new_coords = (x1 + dx1, y1 + dy1, x2 + dx2, y2 + dy2)
        
        # Validate new coordinates
        validated_coords = validate_selection_coords(new_coords, self.current_frame.shape)
        
        if validated_coords:
            self.selection_coords = validated_coords
            self.start_point = (validated_coords[0], validated_coords[1])
            self.end_point = (validated_coords[2], validated_coords[3])
            return True
        
        return False
    
    def cancel_selection(self):
        """Cancel the current selection process"""
        self.reset_selection()
        print("Selection cancelled.")
    
    def cleanup(self):
        """Clean up resources"""
        self.reset_selection()
        self.current_frame = None
        if self.mouse_callback_set:
            cv2.setMouseCallback(self.window_name, lambda *args: None)
            self.mouse_callback_set = False