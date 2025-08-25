import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Create hands object
def create_hands(static=False, max_num=1):
    return mp_hands.Hands(
        static_image_mode=static,
        max_num_hands=max_num,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )

# Extract hand landmarks
def get_landmarks(frame, hands):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)
    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        pts = [(lm.x, lm.y, lm.z) for lm in hand_landmarks.landmark]
        return pts, hand_landmarks
    return None, None

# Convert landmarks to features for ML model
def landmarks_to_features(pts):
    if pts is None:
        return None
    return [coord for point in pts for coord in point]

# Draw hand landmarks
def draw_landmarks(frame, hand_landmarks):
    if hand_landmarks:
        mp_drawing.draw_landmarks(
            frame, hand_landmarks, mp_hands.HAND_CONNECTIONS
        )
    return frame

# Define gestures
GESTURE_KEYS = {
    "t": "thumbs_up",
    "p": "peace",
    "o": "palm"
}
