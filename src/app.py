from flask import Flask, request, jsonify
import os
from otp_auth import generate_otp
from whatsapp_otp import send_whatsapp_message

app = Flask(__name__)

# In-memory store (demo only)
SESSION_OTP = {}

@app.route("/")
def home():
    return "API: POST /send-otp {phone:'+11234567890'} then POST /verify {phone, code}"

@app.route("/send-otp", methods=["POST"])
def send_otp():
    data = request.get_json(force=True, silent=True) or {}
    phone = data.get("phone")
    if not phone:
        return jsonify({"ok": False, "error": "phone is required (+E.164)"}), 400
    code = generate_otp()
    SESSION_OTP[phone] = code
    sent = send_whatsapp_message(phone, f"Your verification code is: {code}")
    if not sent:
        # Dev fallback
        return jsonify({"ok": True, "dev_otp": code, "note": "WhatsApp not configured; OTP returned for dev."})
    return jsonify({"ok": True})

@app.route("/verify", methods=["POST"])
def verify():
    data = request.get_json(force=True, silent=True) or {}
    phone = data.get("phone")
    code = data.get("code")
    if not phone or not code:
        return jsonify({"ok": False, "error": "phone and code are required"}), 400
    if SESSION_OTP.get(phone) == code:
        del SESSION_OTP[phone]
        return jsonify({"ok": True, "message": "verified"})
    return jsonify({"ok": False, "error": "invalid code"}), 400

if __name__ == "__main__":
    app.run(debug=True)
