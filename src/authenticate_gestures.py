
import cv2
import time
import joblib
import json
import os
import numpy as np
from collections import deque, Counter

# MediaPipe imports (lazy to avoid crash if not installed)
try:
    import mediapipe as mp
except Exception as e:
    raise SystemExit("ERROR: mediapipe is required. Install via 'pip install mediapipe'") from e

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(THIS_DIR, os.pardir))
MODELS_DIR = os.path.join(ROOT_DIR, "models")

CONFIG_PATH = os.path.join(ROOT_DIR, "auth_config.json")

def load_config():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

def normalize_label(s: str) -> str:
    return s.strip().lower().replace("-", "_").replace(" ", "_")

def get_available_labels(le):
    return [str(x) for x in le.classes_]

def extract_hand_landmarks(image, hands):
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)
    if results.multi_hand_landmarks:
        # Use first detected hand
        hand_landmarks = results.multi_hand_landmarks[0]
        landmarks = []
        for lm in hand_landmarks.landmark:
            landmarks.extend([lm.x, lm.y, lm.z])
        return np.array(landmarks, dtype=np.float32)
    return None

def main():
    cfg = load_config()
    # Load model and encoder
    clf = joblib.load(os.path.join(MODELS_DIR, "gesture_rf.joblib"))
    le = joblib.load(os.path.join(MODELS_DIR, "label_encoder.joblib"))
    labels_available = [normalize_label(x) for x in get_available_labels(le)]

    desired_sequence = [normalize_label(x) for x in cfg.get("gesture_sequence", ["palm", "peace", "thumbs_up"])]
    for g in desired_sequence:
        if g not in labels_available:
            print("[WARN] Desired gesture '%s' not in trained labels: %s" % (g, labels_available))

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.5, min_tracking_confidence=0.5)
    mp_draw = mp.solutions.drawing_utils

    cap = cv2.VideoCapture(cfg.get("camera_index", 0))
    if not cap.isOpened():
        raise SystemExit("ERROR: Could not open camera. Adjust camera_index in auth_config.json.")

    smoothing = int(cfg.get("prediction_smoothing", 6))
    min_conf = float(cfg.get("min_confidence", 0.60))
    per_step_timeout = float(cfg.get("per_step_timeout_sec", 8))
    total_window = float(cfg.get("max_total_time_sec", 20))
    cooldown = float(cfg.get("cooldown_sec", 2.0))

    preds_buffer = deque(maxlen=smoothing)
    seq_index = 0
    start_time = time.time()
    step_start = time.time()
    authenticated = False

    current_label_display = "..."

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            landmarks = extract_hand_landmarks(frame, hands)
            pred_label = None
            pred_prob = 0.0

            if landmarks is not None:
                # Ensure consistent feature length for model
                X = landmarks.reshape(1, -1)
                # Some models may not support predict_proba; handle gracefully
                if hasattr(clf, "predict_proba"):
                    proba = clf.predict_proba(X)[0]
                    idx = int(np.argmax(proba))
                    raw_label = le.inverse_transform([idx])[0]
                    pred_label = raw_label
                    pred_prob = float(proba[idx])
                else:
                    idx = int(clf.predict(X)[0])
                    raw_label = le.inverse_transform([idx])[0]
                    pred_label = raw_label
                    pred_prob = 1.0  # unknown confidence

                norm_label = normalize_label(pred_label)
                preds_buffer.append(norm_label)
                # Majority vote smoothing
                counts = Counter(preds_buffer)
                smooth_label, smooth_count = counts.most_common(1)[0]
                smoothed_conf = smooth_count / len(preds_buffer)

                current_label_display = f"{pred_label} ({pred_prob:.2f})"

                # Check timeouts
                elapsed_total = time.time() - start_time
                elapsed_step = time.time() - step_start
                if elapsed_total > total_window:
                    # Reset sequence if total window exceeded
                    seq_index = 0
                    start_time = time.time()
                    step_start = time.time()

                # Accept gesture if smoothed label matches expected and confidence thresholds
                expected = desired_sequence[seq_index]
                if smooth_label == expected and pred_prob >= min_conf and smoothed_conf >= 0.6:
                    seq_index += 1
                    step_start = time.time()
                    print(f"[OK] Step {seq_index}/{len(desired_sequence)} accepted: {smooth_label}")
                    cv2.putText(frame, f"Accepted: {smooth_label}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)
                    # short cooldown to avoid double counting
                    time.sleep(cooldown)
                    preds_buffer.clear()

                    if seq_index >= len(desired_sequence):
                        authenticated = True
                        break

                # Per-step timeout: if user stuck too long, reset
                if elapsed_step > per_step_timeout:
                    print("[INFO] Step timeout. Resetting sequence.")
                    seq_index = 0
                    step_start = time.time()
                    preds_buffer.clear()

            # UI overlays
            cv2.putText(frame, "Gesture Auth", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255), 2)
            seq_text = " / ".join([
                (g.upper() if i == seq_index else g) for i, g in enumerate(desired_sequence)
            ])
            cv2.putText(frame, f"Sequence: {seq_text}", (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200,200,200), 2)
            cv2.putText(frame, f"Seen: {current_label_display}", (10, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200,200,0), 2)

            cv2.imshow("Gesture Authentication", frame)
            if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()

    if authenticated:
        print("[SUCCESS] Gesture sequence completed. Authenticated!")
        # Optionally launch target app if configured
        cmd = cfg.get("target_app_command", "").strip()
        if cmd:
            try:
                if os.name == "nt":
                    os.startfile(cmd)  # works for .exe paths
                else:
                    # POSIX
                    pid = os.fork()
                    if pid == 0:
                        os.execvp(cmd.split()[0], cmd.split())
            except Exception as e:
                print(f"[WARN] Could not launch target app '{cmd}': {e}")
    else:
        print("[CANCELLED] Authentication not completed.")

if __name__ == "__main__":
    main()
