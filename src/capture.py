import cv2
import os

# Gestures you want in your dataset
GESTURES = ["palm", "peace", "thumbs_up"]

# Where to store images
DATASET_DIR = "dataset"

# How many images per gesture
NUM_IMAGES = 300

# Create dataset folders
for gesture in GESTURES:
    os.makedirs(os.path.join(DATASET_DIR, gesture), exist_ok=True)

cap = cv2.VideoCapture(0)

for gesture in GESTURES:
    print(f"\n➡️ Collecting images for: {gesture}")
    input("Press ENTER when ready...")

    count = 0
    while count < NUM_IMAGES:
        ret, frame = cap.read()
        if not ret:
            continue

        # Show instructions
        cv2.putText(frame, f"Show gesture: {gesture}", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        cv2.imshow("Dataset Capture", frame)

        # Save image
        img_path = os.path.join(DATASET_DIR, gesture, f"{gesture}_{count}.jpg")
        cv2.imwrite(img_path, frame)

        count += 1

        # Break if q is pressed
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()
print("✅ Dataset collection finished!")
