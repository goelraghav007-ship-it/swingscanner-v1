"""
main.py
───────
Nifty 500 Swing Trading Scanner — Fyers API

Backend only. All UI lives in frontend.html.
Open http://localhost:5000 in your browser after running.

Usage:
    python main.py
    python main.py --verbose
    python main.py --port 8080
"""

import os
import sys
import datetime
import argparse
import threading
import webbrowser

from auth.fyers_auth import connect_fyers
from data.symbols import fetch_nifty500
from scanner.watchlist import (
    load_watchlist, clean_watchlist, save_watchlist,
    load_alert_log, clean_alert_log, save_alert_log,
)
from scanner.engine import run_scan
from utils.logger import get_log_summary

try:
    from flask import Flask, jsonify, send_file
except ImportError:
    sys.exit("❌  Flask not installed. Run: pip install flask")

app = Flask(__name__)

# ── Shared scan state ─────────────────────────────────────────────────────────
_state = {
    "signals"        : [],
    "watchlist_items": [],
    "scan_time"      : None,
    "total_scanned"  : 0,
    "scanning"       : False,
    "error"          : None,
}
_fyers   = None
_symbols = None


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_file(
        os.path.join(os.path.dirname(__file__), "frontend.html")
    )


@app.route("/api/results")
def results():
    return jsonify({
        "scanning"       : _state["scanning"],
        "scan_time"      : _state["scan_time"],
        "total_scanned"  : _state["total_scanned"],
        "signals"        : _state["signals"],
        "watchlist_items": _state["watchlist_items"],
        "error"          : _state["error"],
    })


@app.route("/api/rescan", methods=["POST"])
def rescan():
    if not _state["scanning"]:
        threading.Thread(target=_do_scan, daemon=True).start()
    return jsonify({"status": "started"})


# ── Scan ──────────────────────────────────────────────────────────────────────
def _do_scan():
    global _fyers, _symbols
    _state["scanning"] = True
    _state["error"]    = None
    try:
        watchlist = clean_watchlist(load_watchlist())
        alert_log = clean_alert_log(load_alert_log())
        save_watchlist(watchlist)
        save_alert_log(alert_log)

        signals, watchlist_items = run_scan(
            fyers     = _fyers,
            symbols   = _symbols,
            interval  = "D",
            watchlist = watchlist,
            alert_log = alert_log,
        )

        _state["signals"]         = signals
        _state["watchlist_items"] = watchlist_items
        _state["scan_time"]       = datetime.datetime.now().strftime("%d %b %Y %H:%M:%S")
        _state["total_scanned"]   = len(_symbols)

    except Exception as e:
        _state["error"] = str(e)
    finally:
        _state["scanning"] = False


# ── Entry point ───────────────────────────────────────────────────────────────
def main():
    global _fyers, _symbols

    parser = argparse.ArgumentParser(description="Nifty 500 Swing Trading Scanner")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--port",    type=int, default=5000)
    args = parser.parse_args()

    print("\n╔══════════════════════════════════════════════════════════════╗")
    print("║     Nifty 500 Swing Trading Scanner — Fyers API             ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    _fyers   = connect_fyers()
    _symbols = fetch_nifty500()

    summary = get_log_summary()
    print(f"\n📋  Signal log : {summary['total_signals']} signals across {summary['days_logged']} day(s)")
    print(f"    Stocks     : {len(_symbols)}")

    print(f"\n🔄  Starting scan in background …")
    threading.Thread(target=_do_scan, daemon=True).start()

    url = f"http://localhost:{args.port}"
    print(f"🌐  Opening {url} …")
    print(f"    Press Ctrl+C to stop.\n")
    threading.Timer(1.5, lambda: webbrowser.open(url)).start()

    app.run(host="0.0.0.0", port=args.port, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
