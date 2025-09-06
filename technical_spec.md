# Video Mask Generation Application - Technical Specification

## System Architecture

### Core Modules

#### 1. VideoPlayer Class
**Purpose**: Handle video loading, playback, and frame extraction
**Key Methods**:
- `load_video(path)`: Load video file and extract properties
- `play()`: Start video playback with OpenCV window
- `pause()`: Pause video playback
- `get_current_frame()`: Return current frame as numpy array
- `get_frame_at_time(timestamp)`: Get specific frame
- `get_video_properties()`: Return fps, width, height, total_frames

**Implementation Details**:
- Use cv2.VideoCapture for video loading
- Store video properties (fps, resolution, frame count)
- Implement frame navigation with keyboard controls
- Display frame number and timestamp overlay

#### 2. RegionSelector Class
**Purpose**: Handle user interaction for region selection
**Key Methods**:
- `start_selection(frame)`: Initialize selection on given frame
- `handle_mouse_event(event, x, y, flags)`: Process mouse callbacks
- `get_selection_coords()`: Return selected rectangle coordinates
- `draw_selection(frame)`: Overlay selection rectangle on frame
- `is_selection_complete()`: Check if selection is finalized

**Implementation Details**:
- Use OpenCV mouse callbacks for rectangle drawing
- Store selection as (x1, y1, x2, y2) coordinates
- Provide visual feedback with semi-transparent overlay
- Allow selection adjustment before finalization

#### 3. MaskGenerator Class
**Purpose**: Generate binary mask from selected region
**Key Methods**:
- `create_mask(frame_shape, selection_coords)`: Create binary mask
- `apply_mask_to_frame(frame, mask)`: Apply mask to single frame
- `process_video(video_path, selection_coords, output_path)`: Process entire video

**Implementation Details**:
- Create numpy array with zeros (black background)
- Set selected region to 255 (white)
- Handle edge cases (selection outside frame boundaries)
- Optimize for video processing speed

#### 4. VideoWriter Class
**Purpose**: Save processed mask video
**Key Methods**:
- `initialize_writer(output_path, fps, frame_size, fourcc)`: Setup video writer
- `write_frame(frame)`: Write single frame to output
- `release()`: Finalize and close video file

**Implementation Details**:
- Use cv2.VideoWriter with MP4 codec
- Match original video properties (fps, resolution)
- Handle codec compatibility across platforms
- Implement proper resource cleanup

## Data Flow

```
Input Video → VideoPlayer → Frame Display → RegionSelector → MaskGenerator → VideoWriter → Output MP4
```

## Key Algorithms

### Region Selection Algorithm
1. Capture mouse down event to start selection
2. Track mouse movement to update rectangle size
3. Capture mouse up event to finalize selection
4. Store coordinates as (x1, y1, x2, y2)

### Mask Generation Algorithm
1. Create zero-filled array with frame dimensions
2. Calculate rectangle boundaries from selection
3. Set rectangle region to 255 (white)
4. Return binary mask array

### Video Processing Algorithm
1. Open input video with VideoCapture
2. Get video properties (fps, resolution, total frames)
3. Initialize VideoWriter with matching properties
4. For each frame:
   - Read frame from input
   - Apply mask using selection coordinates
   - Write processed frame to output
5. Release resources and finalize output

## User Interface Design

### Video Playback Controls
- **Space**: Play/Pause video
- **Left/Right Arrow**: Navigate frames
- **Enter**: Confirm current frame for selection
- **ESC**: Exit application

### Region Selection Controls
- **Mouse Drag**: Draw selection rectangle
- **R**: Reset selection
- **Enter**: Confirm selection
- **ESC**: Cancel selection

### Application Flow
1. Application starts with file selection dialog
2. Video loads and begins playback
3. User navigates to desired frame
4. User draws selection rectangle
5. User confirms selection
6. Progress bar shows mask generation
7. Output video saved with "_mask" suffix

## Error Handling Strategy

### Video Loading Errors
- Invalid file format: Show error dialog, prompt for new file
- Corrupted video: Display error message with details
- Missing codec: Suggest codec installation

### Selection Errors
- No selection made: Prompt user to make selection
- Invalid coordinates: Clamp to frame boundaries
- Selection too small: Warn user about minimum size

### Processing Errors
- Out of memory: Process in chunks, show progress
- Write permission denied: Prompt for alternative location
- Disk space full: Check available space before processing

## Performance Considerations

###