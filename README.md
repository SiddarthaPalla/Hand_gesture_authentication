<<<<<<< HEAD
# Hand Gesture Authentication (OpenCV + MediaPipe + scikit-learn)

A lightweight gesture authentication demo that uses **MediaPipe Hands** to extract 3D hand landmarks and a **RandomForest** classifier to recognize three gestures: `palm`, `peace`, `thumbs_up`. Unlocks when you perform the sequence **palm → peace → thumbs_up** within 6 seconds, holding each for ~0.4s.

## Quick Start

1. **Create & activate a virtual environment (recommended)**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Collect training data from your webcam**
   ```bash
   python capture.py
   ```
   - Press `o` for **palm**, `p` for **peace**, `t` for **thumbs_up**.
   - Try to record 100–200 samples per class from different angles and distances.

4. **Train the model**
   ```bash
   python train_model.py
   ```
   - Saves `gesture_rf.joblib` and `label_encoder.joblib`.

5. **Run authentication**
   ```bash
   python authenticate.py
   ```
   - Press `q` to quit.

## Notes
- Requirements are minimal and CPU-friendly.
- If MediaPipe fails to open the camera, ensure only one app uses the webcam.
- You can change the unlock sequence in `authenticate.py` (the `seq_password` list).



## Quick Start
```bash
bash run.sh
```


## WhatsApp OTP Authentication

This project now supports OTP verification via **WhatsApp** (with automatic fallback for local development).

### Quick Start (CLI)
```bash
python src/run.py
```
- If WhatsApp API is **not configured**, the OTP will be printed to the console (dev mode).
- If configured, you'll receive the OTP on WhatsApp.

### Quick Start (API)
Run:
```bash
python src/app.py
```
Then:
- Send POST to `/send-otp` with JSON `{"phone": "+11234567890"}`
- Then POST to `/verify` with `{"phone": "+11234567890", "code": "123456"}`

### Configure WhatsApp (Choose ONE)

#### Option A: Meta WhatsApp Cloud API
Set environment variables:
```
META_WA_ACCESS_TOKEN=your_token
META_WA_PHONE_ID=your_phone_number_id
```
Docs: https://developers.facebook.com/docs/whatsapp/cloud-api

#### Option B: Twilio WhatsApp
Set environment variables:
```
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
```
Docs: https://www.twilio.com/whatsapp

If neither is set, the app still works in **dev mode** by printing the OTP in the console/API response.

### Notes
- Do not use unofficial WhatsApp libraries; use Meta Cloud API or Twilio to stay within policy.
- The old camera gesture auth is kept as `authenticate.py` placeholder for you to extend.


---

## Gesture-based Authentication (Beta)

This project can authenticate using a **gesture sequence** via webcam.

**Default sequence:** `palm → peace → thumbs_up` (configurable in `auth_config.json`).

### Run
```bash
# (Recommended) in a virtual environment
pip install -r requirements.txt
python src/authenticate_gestures.py
```

On success, it prints **Authenticated!** and can optionally launch an app (e.g., WhatsApp Desktop) if you set `"target_app_command"` in `auth_config.json`.

### Configure
- `gesture_sequence`: list of gesture labels as trained in your model.
- `target_app_command`: OS command to launch after success. Examples:
    - Linux/macOS: `"whatsapp"` (if available in PATH) or `"/Applications/WhatsApp.app/Contents/MacOS/WhatsApp"`
    - Windows: `"C:\\Program Files\\WindowsApps\\5319275A.WhatsAppDesktop_...\\WhatsApp.exe"` or installed exe path.
- `max_total_time_sec`, `per_step_timeout_sec`: timing windows.
- `prediction_smoothing`, `min_confidence`: recognition robustness.
- `camera_index`: change if you have multiple cameras.

### Notes
- This does **not** log you in to any third-party service. It simply unlocks/launches a local app after the gesture sequence is recognized.
- Ensure your model's labels include: `palm`, `peace`, `thumbs_up`. If your labels differ, edit `auth_config.json` accordingly.

=======
# Hand_gesture_authentication
>>>>>>> 76f44f2f465291fc851dd049a874e776e905d79f
