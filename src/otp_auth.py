import os
import random
import time
from typing import Optional
from pathlib import Path

from .whatsapp_otp import send_whatsapp_message

def generate_otp(n: int = 6) -> str:
    return "".join(str(random.randint(0, 9)) for _ in range(n))

def run_cli_otp(phone_e164: Optional[str] = None, channel: str = "whatsapp") -> bool:
    """
    CLI OTP flow. If WhatsApp env isn't configured, it prints the OTP to console
    so the project still runs for development/demo.
    """
    otp = generate_otp()
    sent = False
    if channel == "whatsapp" and phone_e164:
        sent = send_whatsapp_message(phone_e164, f"Your verification code is: {otp}")
    # Fallback
    if not sent:
        print("[DEV] WhatsApp not configured. Use this OTP to continue:", otp)

    for attempt in range(3):
        user_code = input("Enter the OTP: ").strip()
        if user_code == otp:
            print("✅ OTP verified.")
            return True
        else:
            print("❌ Incorrect OTP. Try again.")
    print("Too many attempts.")
    return False
