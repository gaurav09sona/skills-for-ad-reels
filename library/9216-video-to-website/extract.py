import cv2
import os

os.makedirs('frames2', exist_ok=True)
cap = cv2.VideoCapture('gear2.mp4')
if not cap.isOpened():
    print("Error: Could not open gear2.mp4")
    exit(1)

success, img = cap.read()
count = 0
while success and count < 300:
    # Scale width to 1280, maintaining aspect ratio
    height, width = img.shape[:2]
    new_width = 1280
    new_height = int(height * (new_width / width))
    img_resized = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_AREA)

    file_path = f"frames2/frame_{count+1:04d}.webp"
    cv2.imwrite(file_path, img_resized, [cv2.IMWRITE_WEBP_QUALITY, 70])
    success, img = cap.read()
    count += 1

cap.release()
print(f"Extracted {count} frames.")
