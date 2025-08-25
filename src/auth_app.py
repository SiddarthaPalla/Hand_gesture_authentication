import cv2
import joblib
import os
import webbrowser
import subprocess
from utils import create_hands, get_landmarks, landmarks_to_features, draw_landmarks
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Load trained model
MODEL_PATH = "models/gesture_model.pkl"
clf = joblib.load(MODEL_PATH)

# Expected sequence of gestures
SEQUENCE = ["palm", "peace", "thumbs_up"]

def open_application(app_name):
    """Open local app if available, else fallback to web."""
    if app_name == "whatsapp":
        path = os.getenv("WHATSAPP_PATH")
        fallback = "https://web.whatsapp.com"
    elif app_name == "telegram":
        path = os.getenv("TELEGRAM_PATH")
        fallback = "https://web.telegram.org"
    elif app_name == "chrome":
        path = os.getenv("CHROME_PATH")
        fallback = "https://www.google.com"
    else:
        print(f"[ERROR] Unknown app: {app_name}")
        return

    if path and os.path.exists(path):
        print(f"[INFO] Launching {app_name} locally...")
        subprocess.Popen([path])
    else:
        print(f"[WARN] {app_name} path not found: {path}")
        print(f"[INFO] Falling back to {app_name} web version...")
        webbrowser.open(fallback)

def main(app_choice):
    hands = create_hands()
    cap = cv2.VideoCapture(0)

    print(f"[INFO] Show the sequence: {' → '.join(SEQUENCE)}")
    step = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        pts, landmarks = get_landmarks(frame, hands)
        features = landmarks_to_features(pts)

        if features is not None:
            pred = clf.predict([features])[0]

            if pred == SEQUENCE[step]:
                print(f"[INFO] Step {step+1}/{len(SEQUENCE)} matched: {pred}")
                step += 1

                if step == len(SEQUENCE):
                    print(f"[SUCCESS] Authentication successful! Opening {app_choice}...")
                    open_application(app_choice)
                    break

        # Draw landmarks
        draw_landmarks(frame, landmarks)

        cv2.imshow("Auth App", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    app_choice = input("Enter app to open (whatsapp/telegram/chrome): ").strip().lower()
    main(app_choice)
