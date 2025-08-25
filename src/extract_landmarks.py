import cv2
import mediapipe as mp
import pickle
import csv
import os

# Gestures to capture
GESTURES = ["palm", "peace", "thumbs_up"]

# MediaPipe hands setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Folder to save dataset
if not os.path.exists("dataset"):
    os.makedirs("dataset")

data = {gesture: [] for gesture in GESTURES}

# Capture landmarks for each gesture
for gesture in GESTURES:
    cap = cv2.VideoCapture(0)
    print(f"Press 'q' to stop capturing for {gesture}")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                landmarks = []
                for lm in hand_landmarks.landmark:
                    landmarks.extend([lm.x, lm.y, lm.z])
                data[gesture].append(landmarks)
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        cv2.imshow("Capture", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
cv2.destroyAllWindows()

# Save as pickle
with open("landmarks.pkl", "wb") as f:
    pickle.dump(data, f)

# Save as CSV
with open("dataset/landmarks.csv", "w", newline="") as f:
    writer = csv.writer(f)
    for gesture, samples in data.items():
        for sample in samples:
            writer.writerow(sample + [gesture])

print("✅ Landmarks captured and saved.")
