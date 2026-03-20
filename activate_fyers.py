"""
activate_fyers.py — Run ONCE to activate your Fyers app
"""
import os
import webbrowser
from dotenv import load_dotenv

load_dotenv()

APP_ID       = os.getenv("FYERS_APP_ID", "")
REDIRECT_URI = os.getenv("FYERS_REDIRECT_URI", "")
CLIENT_ID    = f"{APP_ID}-100"

import urllib.parse
params = urllib.parse.urlencode({
    "client_id"    : CLIENT_ID,
    "redirect_uri" : REDIRECT_URI,
    "response_type": "code",
    "state"        : "activate",
})

# Correct browser-facing auth URL
url = f"https://api-t1.fyers.in/api/v3/generate-authcode?{params}"

print(f"\n  Opening: {url}\n")
print("  1. You'll see a Fyers login page")
print("  2. Log in with your Fyers credentials")
print("  3. Browser will redirect to 127.0.0.1 — that's fine")
print("  4. Done — app is activated\n")

try:
    webbrowser.open(url)
except Exception:
    print("  Copy the URL above into your browser manually.")