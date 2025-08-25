import cv2
import os
import pandas as pd
from utils import create_hands, get_landmarks, landmarks_to_features, draw_landmarks, GESTURE_KEYS

# Create dataset folder if it doesn't exist
if not os.path.exists("dataset"):
    os.makedirs("dataset")

# Open webcam
cap = cv2.VideoCapture(0)
hands = create_hands()

print("Press t=thumbs_up, p=peace, o=palm, q=quit")

data = []

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Get hand landmarks
    pts, res = get_landmarks(frame, hands)

    if pts is not None:
        # Draw landmarks on screen
        frame = draw_landmarks(frame, res)

        # Convert landmarks into feature vector
        features = landmarks_to_features(pts)

        # Show window
        cv2.imshow("Collecting Data", frame)

        # Handle key presses
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        elif chr(key) in GESTURE_KEYS:
            gesture_name = GESTURE_KEYS[chr(key)]
            print(f"[INFO] Captured: {gesture_name}")
            data.append([gesture_name] + features)

    else:
        cv2.imshow("Collecting Data", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

# Save collected data to CSV
cap.release()
cv2.destroyAllWindows()

if data:
    df = pd.DataFrame(data)
    df.to_csv("dataset/gestures.csv", mode="a", index=False, header=False)
    print("[INFO] Data saved to dataset/gestures.csv")
else:
    print("[INFO] No data collected.")
