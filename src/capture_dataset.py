import cv2
import os

# Define gesture classes
gestures = ["palm", "peace", "thumbs_up"]

# Create dataset folder
if not os.path.exists("dataset"):
    os.makedirs("dataset")

# Initialize webcam
cap = cv2.VideoCapture(0)

for gesture in gestures:
    gesture_dir = os.path.join("dataset", gesture)
    os.makedirs(gesture_dir, exist_ok=True)

    print(f"\nCollecting images for gesture: {gesture}")
    print("Press 'c' to capture, 'q' to quit this gesture.")

    img_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.putText(frame, f"Gesture: {gesture} | Captured: {img_count}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Capture Dataset", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("c"):  # Capture image
            img_path = os.path.join(gesture_dir, f"{gesture}_{img_count}.jpg")
            cv2.imwrite(img_path, frame)
            img_count += 1
            print(f"Saved {img_path}")
        elif key == ord("q"):  # Quit this gesture
            break

cap.release()
cv2.destroyAllWindows()
