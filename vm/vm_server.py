# vm_server.py
# Simple Flask server to receive clipboard data and place it into the VM clipboard.
# Usage: python vm_server.py --port 5001 --secret YOUR_SECRET

from flask import Flask, request, jsonify
import argparse
import pyperclip
import logging
import os
from datetime import datetime

app = Flask(__name__)

# Simple logger (writes audit to vm_paste.log)
LOG_FILE = "vm_paste.log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()])

@app.route("/paste", methods=["POST"])
def paste():
    data = request.get_json(force=True, silent=True)
    if not data:
        logging.info("No JSON received")
        return jsonify({"success": False, "msg": "No JSON body"}), 400

    token = data.get("token")
    payload = data.get("data")
    origin = data.get("origin", "host")

    # validate token
    if token != app.config.get("SECRET"):
        logging.warning(f"Unauthorized paste attempt from {request.remote_addr}")
        return jsonify({"success": False, "msg": "Unauthorized"}), 401

    if not payload:
        logging.info("Empty payload")
        return jsonify({"success": False, "msg": "Empty data"}), 400

    # size limit (safety)
    MAX_LEN = 200_000
    if len(payload) > MAX_LEN:
        logging.warning("Payload too large, rejected")
        return jsonify({"success": False, "msg": "Payload too large"}), 413

    # write to clipboard
    try:
        pyperclip.copy(payload)
        # audit log
        short = payload[:120].replace("\n", "\\n")
        logging.info(f"PASTE from={origin} size={len(payload)} preview={short}")
        return jsonify({"success": True, "msg": "Pasted into VM clipboard"})
    except Exception as e:
        logging.exception("Clipboard write failed")
        return jsonify({"success": False, "msg": "Clipboard write failed: " + str(e)}), 500

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VM Clipboard Paste Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to listen on")
    parser.add_argument("--port", type=int, default=5001, help="Port")
    parser.add_argument("--secret", required=True, help="Shared secret token")
    args = parser.parse_args()
    app.config["SECRET"] = args.secret

    print(f"Starting VM paste server on {args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=False)
