# Video Mask Generator

A Python application that allows you to select a region from a video and generate a mask video where the selected region is white and everything else is black.

## Features

- 🎥 **Video Playback**: Play, pause, and navigate through video frames
- 🎯 **Region Selection**: Interactive mouse-based region selection
- 🎨 **Mask Generation**: Create binary mask videos (white selected region, black background)
- 💾 **MP4 Export**: Save mask videos with original video properties
- ⌨️ **Keyboard Controls**: Intuitive controls for video navigation and selection

## Requirements

- Python 3.7+
- OpenCV (cv2)
- NumPy

## Installation

1. Clone or download this repository
2. Install required dependencies:
```bash
pip install opencv-python numpy
```

## Usage

### Basic Usage
```bash
python main.py
```

### Select Video File
1. Run the application
2. A file dialog will appear - select your video file
3. The video will start playing automatically

### Video Controls
- **Space**: Play/Pause video
- **Left/Right Arrow**: Navigate frame by frame
- **Enter**: Confirm current frame for region selection
- **ESC**: Exit application

### Region Selection
1. Pause the video at your desired frame
2. Press **Enter** to start region selection
3. Click and drag to draw a rectangle around your target region
4. Press **Enter** to confirm selection or **ESC** to cancel
5. The application will process the entire video and create the mask

### Output
- Mask video will be saved in the same directory as the input video
- Filename format: `[original_name]_mask.mp4`
- The mask video will have the same duration and FPS as the original

## Example Workflow

1. **Start Application**:
   ```bash
   python main.py
   ```

2. **Select Video**:
   - Choose `example_video.mp4` from file dialog

3. **Navigate to Frame**:
   - Use arrow keys or space to find the perfect frame
   - Press **Enter** when ready

4. **Draw Selection**:
   - Click and drag to draw rectangle around target object
   - Adjust as needed

5. **Generate Mask**:
   - Press **Enter** to confirm selection
   - Wait for processing to complete
   - Find `example_video_mask.mp4` in the same folder

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Space | Play/Pause |
| ←/→ | Previous/Next Frame |
| Enter | Confirm Frame/Selection |
| ESC | Cancel/Exit |
| R | Reset Selection (during selection) |

## Technical Details

### Video Processing
- Uses OpenCV for video I/O and processing
- Maintains original video properties (FPS, resolution, duration)
- Optimized for performance with frame-by-frame processing

### Mask Generation
- Creates binary mask (0 for black, 255 for white)
- Applies consistent mask across all frames
- Handles edge cases and boundary conditions

### Supported Formats
- Input: Most common video formats (MP4, AVI, MOV, etc.)
- Output: MP4 format with H.264 codec

## Troubleshooting

### Common Issues

**Video won't load:**
- Ensure video file is not corrupted
- Check file format compatibility
- Verify file permissions

**Selection not working:**
- Click and drag smoothly
- Ensure mouse is over the video window
- Try resetting selection with 'R' key

**Output video is black:**
- Check if selection was properly confirmed
- Verify output directory permissions
- Ensure sufficient disk space

**Application crashes:**
- Check Python version compatibility
- Verify all dependencies are installed
- Try with a smaller video file

### Performance Tips

- For large videos, ensure adequate RAM (2GB+ recommended)
- Close other applications to free up system resources
- Consider processing shorter video segments for testing

## File Structure
```
video_mask_gen/
├── main.py              # Main application
├── video_player.py      # Video playback module
├── region_selector.py   # Region selection module
├── mask_generator.py    # Mask creation module
├── video_writer.py      # Video export module
├── utils.py            # Utility functions
└── README.md           # This file
```

## Development

### Adding Features
- Extend `VideoPlayer` class for additional playback controls
- Modify `RegionSelector` for different selection shapes
- Enhance `MaskGenerator` for advanced mask effects

### Customization
- Adjust mask colors in `mask_generator.py`
- Modify output video codec in `video_writer.py`
- Customize UI appearance in respective modules

## License

This project is open source and available