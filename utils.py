import cv2
import numpy as np
import os


def get_video_properties(video_path):
    """Extract video properties like fps, resolution, frame count"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {video_path}")
    
    properties = {
        'fps': cap.get(cv2.CAP_PROP_FPS),
        'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'total_frames': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / cap.get(cv2.CAP_PROP_FPS)
    }
    
    cap.release()
    return properties


def create_output_filename(input_path):
    """Generate output filename with _mask suffix"""
    base_name = os.path.splitext(input_path)[0]
    return f"{base_name}_mask.mp4"


def validate_selection_coords(coords, frame_shape):
    """Validate and clamp selection coordinates to frame boundaries"""
    if not coords or len(coords) != 4:
        return None
    
    x1, y1, x2, y2 = coords
    height, width = frame_shape[:2]
    
    # Clamp coordinates to frame boundaries
    x1 = max(0, min(x1, width - 1))
    y1 = max(0, min(y1, height - 1))
    x2 = max(0, min(x2, width - 1))
    y2 = max(0, min(y2, height - 1))
    
    # Ensure x1 < x2 and y1 < y2
    x1, x2 = min(x1, x2), max(x1, x2)
    y1, y2 = min(y1, y2), max(y1, y2)
    
    # Check if selection is valid (minimum size)
    if x2 - x1 < 5 or y2 - y1 < 5:
        return None
    
    return (x1, y1, x2, y2)


def draw_frame_info(frame, frame_num, total_frames, fps):
    """Overlay frame information on the video frame"""
    height, width = frame.shape[:2]
    
    # Create semi-transparent overlay
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (300, 80), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    
    # Add text information
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, f"Frame: {frame_num}/{total_frames}", (20, 35), font, 0.6, (255, 255, 255), 1)
    cv2.putText(frame, f"FPS: {fps:.1f}", (20, 60), font, 0.6, (255, 255, 255), 1)
    
    return frame


def show_progress(current, total, message="Processing"):
    """Display progress information in console"""
    percentage = (current / total) * 100
    bar_length = 40
    filled_length = int(bar_length * current // total)
    
    bar = '█' * filled_length + '-' * (bar_length - filled_length)
    print(f'\r{message}: |{bar}| {percentage:.1f}% ({current}/{total})', end='', flush=True)
    
    if current == total:
        print()  # New line when complete


def check_disk_space(path, required_bytes):
    """Check if there's enough disk space for output"""
    import shutil
    total, used, free = shutil.disk_usage(path)
    return free >= required_bytes


def estimate_output_size(input_path, properties):
    """Estimate output video file size in bytes"""
    # Rough estimation: 1 byte per pixel per frame for grayscale mask
    estimated_bytes = (properties['width'] * properties['height'] * 
                      properties['total_frames'] * 0.1)  # Compressed estimate
    return int(estimated_bytes)


def format_time(seconds):
    """Format time in seconds to HH:MM:SS format"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def create_mask_image(frame_shape, selection_coords):
    """Create a binary mask image from selection coordinates"""
    mask = np.zeros(frame_shape[:2], dtype=np.uint8)
    
    if selection_coords:
        x1, y1, x2, y2 = selection_coords
        mask[y1:y2, x1:x2] = 255  # White for selected region
    
    return mask


def apply_mask_to_frame(frame, mask):
    """Apply binary mask to a video frame"""
    # Convert to 3-channel mask for colored frames
    if len(frame.shape) == 3:
        mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        result = cv2.bitwise_and(frame, mask_3ch)
    else:
        result = cv2.bitwise_and(frame, frame, mask=mask)
    
    return result


def validate_video_file(video_path):
    """Validate that the video file exists and can be opened"""
    if not video_path or not os.path.exists(video_path):
        return False
    
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return False
        
        # Check if we can read at least one frame
        ret, frame = cap.read()
        cap.release()
        
        return ret and frame is not None
    except Exception:
        return False


def get_output_filename(input_path, suffix="_mask"):
    """Generate output filename with suffix"""
    base_name = os.path.splitext(input_path)[0]
    return f"{base_name}{suffix}.mp4"