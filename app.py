from flask import Flask, request, jsonify
from flask_cors import CORS
import time

from config import API_KEY, CLIENT_ID
from storage import (
    create_transaction,
    get_transaction,
    settle_transaction
)
from webhook import send_webhook

app = Flask(__name__)
CORS(app)


def require_headers():
    if request.headers.get("Authorization") != f"Bearer {API_KEY}":
        return False, "Invalid API key"
    if request.headers.get("X-SBP-Client-Id") != CLIENT_ID:
        return False, "Invalid client ID"
    if not request.headers.get("X-SBP-Request-Id"):
        return False, "Missing request ID"
    return True, None


@app.route("/api/v1/payments/initiate", methods=["POST"])
def initiate_payment():
    ok, error = require_headers()
    if not ok:
        return jsonify({"error": error}), 401

    data = request.json
    request_id = request.headers["X-SBP-Request-Id"]

    # Simulated failure
    if data["amount_cents"] > 100_000:
        return jsonify({"error": "Amount exceeds daily limit"}), 422

    txn = create_transaction(data, request_id)

    return jsonify({
        "sbp_txn_ref": txn["sbp_txn_ref"],
        "approval_url": f"http://localhost:5050/__simulate__/webhook/{txn['sbp_txn_ref']}",
        "processing_state": txn["state"],
        "expires_in_seconds": txn["expires_in"],
        "meta": {"risk_score": "LOW"}
    }), 201


@app.route("/api/v1/payments/<txn_ref>/status", methods=["GET"])
def payment_status(txn_ref):
    ok, error = require_headers()
    if not ok:
        return jsonify({"error": error}), 401

    txn = get_transaction(txn_ref)
    if not txn:
        return jsonify({"error": "Transaction not found"}), 404

    # Auto-settle after 60 seconds
    if txn["state"] == "AWAITING_CUSTOMER" and time.time() - txn["created_at"] > 60:
        settle_transaction(txn_ref)

    response = {
        "sbp_txn_ref": txn_ref,
        "processing_state": txn["state"]
    }

    if txn["state"] == "SETTLED":
        response.update({
            "settled_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(txn["settled_at"])),
            "ledger_entry_id": txn["ledger_entry_id"]
        })

    return jsonify(response)


@app.route("/api/v1/payments/refund", methods=["POST"])
def refund():
    ok, error = require_headers()
    if not ok:
        return jsonify({"error": error}), 401

    data = request.json
    return jsonify({
        "refund_ref": "RFD-{}".format(int(time.time())),
        "refund_state": "REFUND_ACCEPTED"
    })


@app.route("/__simulate__/webhook/<txn_ref>", methods=["POST"])
def simulate_webhook(txn_ref):
    txn = get_transaction(txn_ref)
    if not txn:
        return jsonify({"error": "Not found"}), 404

    payload = {
        "event_type": "PAYMENT_SETTLED",
        "sbp_txn_ref": txn_ref,
        "occurred_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "details": {
            "ledger_entry_id": txn.get("ledger_entry_id"),
            "net_amount": txn["amount_cents"] - 1000
        }
    }

    send_webhook(request.json["callback_url"], payload)
    return jsonify({"status": "webhook scheduled"})


if __name__ == "__main__":
    app.run(port=5050, debug=True)
