"""
WhatsApp OTP sender using either:
1) Meta WhatsApp Cloud API
2) Twilio WhatsApp

It falls back gracefully if env vars are missing.
"""
import os
import json
import requests

def _send_via_meta_cloud(phone_e164: str, text: str) -> bool:
    """
    Send WhatsApp message via Meta Cloud API.
    Requires env vars:
      META_WA_ACCESS_TOKEN, META_WA_PHONE_ID
    """
    token = os.getenv("META_WA_ACCESS_TOKEN")
    phone_id = os.getenv("META_WA_PHONE_ID")
    if not token or not phone_id:
        return False
    url = f"https://graph.facebook.com/v17.0/{phone_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": phone_e164.replace("+", ""),
        "type": "text",
        "text": {"body": text}
    }
    try:
        resp = requests.post(url, headers=headers, data=json.dumps(data), timeout=15)
        return resp.ok
    except Exception:
        return False

def _send_via_twilio(phone_e164: str, text: str) -> bool:
    """
    Send WhatsApp message via Twilio's API.
    Requires env vars:
      TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM (e.g., 'whatsapp:+14155238886')
    """
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    tok = os.getenv("TWILIO_AUTH_TOKEN")
    wa_from = os.getenv("TWILIO_WHATSAPP_FROM")
    if not sid or not tok or not wa_from:
        return False
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    payload = {
        "From": wa_from,
        "To": f"whatsapp:{phone_e164}",
        "Body": text
    }
    try:
        resp = requests.post(url, data=payload, auth=(sid, tok), timeout=15)
        return resp.ok
    except Exception:
        return False

def send_whatsapp_message(phone_e164: str, text: str) -> bool:
    """
    Try Meta Cloud first, then Twilio. Return True if sent.
    """
    if _send_via_meta_cloud(phone_e164, text):
        return True
    if _send_via_twilio(phone_e164, text):
        return True
    return False
