import cv2
import numpy as np

# Create a simple test video
# Use H.264 codec for browser compatibility
fourcc = cv2.VideoWriter_fourcc(*'avc1')
out = cv2.VideoWriter('sample_video.mp4', fourcc, 30.0, (640, 480))

for i in range(90):  # 3 seconds at 30fps
    # Create a frame with moving rectangle
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    # Moving white rectangle
    x = (i * 5) % 500
    cv2.rectangle(frame, (x, 100), (x+100, 200), (255, 255, 255), -1)
    # Add some text
    cv2.putText(frame, f'Frame {i+1}', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    out.write(frame)

out.release()
print('Sample video created: sample_video.mp4')