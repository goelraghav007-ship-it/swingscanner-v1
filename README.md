# Nifty 500 Intraday Scanner — Fyers API

## Project Structure

```
nifty_scanner/
├── main.py                  ← Entry point — run this
├── .env                     ← Your credentials (never share this)
├── requirements.txt         ← pip install -r requirements.txt
│
├── config/
│   ├── __init__.py
│   └── settings.py          ← All configuration constants
│
├── auth/
│   ├── __init__.py
│   └── fyers_auth.py        ← Fyers auto-login (TOTP + PIN, fully automated)
│
├── data/
│   ├── __init__.py
│   ├── symbols.py           ← Fetches Nifty 500 symbol list from NSE
│   └── candles.py           ← Fetches intraday OHLCV candles from Fyers
│
├── indicators/
│   ├── __init__.py
│   └── technical.py         ← SMA44 + MACD computation
│
├── scanner/
│   ├── __init__.py
│   ├── conditions.py        ← The 3 signal conditions
│   ├── watchlist.py         ← Persistent watchlist (JSON)
│   └── engine.py            ← Main scan loop
│
├── alerts/
│   ├── __init__.py
│   └── notify.py            ← Terminal + sound + desktop + email alerts
│
├── reports/
│   ├── __init__.py
│   └── html_report.py       ← HTML report builder
│
└── utils/
    ├── __init__.py
    └── logger.py            ← Signal log for SEBI 5-year record keeping
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Create your Fyers app
1. Go to https://myapi.fyers.in/dashboard/
2. Click **Create App**
3. Fill in:
   - App Name: `NiftyScanner`
   - Redirect URL: `https://www.google.com`
   - Permissions: check **Data APIs**
4. Note your **App ID** and **Secret Key**

### 3. Enable TOTP on your Fyers account
1. Go to https://myaccount.fyers.in/ManageAccount
2. Enable **External 2FA TOTP**
3. Copy the **TOTP Key** (the text string, not just the QR code)
4. Scan the QR with Google Authenticator too (for your own login)

### 4. Set up your .env file
```
FYERS_APP_ID=XXXXXX
FYERS_SECRET_KEY=XXXXXX
FYERS_CLIENT_ID=TK01234
FYERS_PIN=1234
FYERS_TOTP_KEY=ABCDEFGHIJKLMNOP
FYERS_REDIRECT_URI=https://www.google.com

# Optional email alerts
ALERT_EMAIL_FROM=you@gmail.com
ALERT_EMAIL_TO=you@gmail.com
ALERT_EMAIL_PASS=your_gmail_app_password
```

### 5. Run
```bash
python main.py
```

### Optional flags
```bash
python main.py --interval 15     # 15-minute candles
python main.py --refresh 3       # rescan every 3 minutes
python main.py --verbose         # print every stock evaluated
```

## How it works

The scanner runs every 5 minutes during market hours (9:15 AM – 3:30 PM IST, Mon–Fri).

**Three conditions must ALL be true:**
1. 44-period SMA is rising (today > 5 bars ago)
2. Current candle is green AND close is within 2% of SMA44
3. MACD (12/26/9) bullish crossover on this candle

Stocks passing 1+2 but not 3 go into the **watchlist** — the moment MACD crosses they are promoted instantly.

## Token refresh
Fyers token is refreshed **automatically every day** using your TOTP key + PIN.
No manual steps needed after initial setup.

## Legal
This tool is intended for use by SEBI-registered Research Analysts (RA).
All signals are logged to `logs/signal_log.json` for 5-year SEBI record-keeping compliance.
