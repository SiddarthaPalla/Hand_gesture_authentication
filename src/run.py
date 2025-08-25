import sys
from pathlib import Path

# Local imports
from otp_auth import run_cli_otp

def main():
    print("=== Welcome to Gesture Auth (with WhatsApp OTP) ===")
    phone = input("Enter your phone in E.164 format (e.g., +14155552671). Press Enter to skip: ").strip() or None
    ok = run_cli_otp(phone_e164=phone, channel="whatsapp")
    if not ok:
        print("Exiting: OTP failed.")
        sys.exit(1)
    print("Logged in! Launching app...")
    # Place to import and run the original behavior (if any)
    print("Gesture module not invoked automatically here to keep CLI simple. You're authenticated.")

if __name__ == "__main__":
    main()
