import time
import uuid

TRANSACTIONS = {}
REQUEST_CACHE = {}


def create_transaction(data, request_id):
    if request_id in REQUEST_CACHE:
        return REQUEST_CACHE[request_id]

    txn_ref = f"SBP-{uuid.uuid4().hex[:10].upper()}"

    txn = {
        "sbp_txn_ref": txn_ref,
        "amount_cents": data["amount_cents"],
        "currency_code": data["currency_code"],
        "payer": data["payer"],
        "state": "AWAITING_CUSTOMER",
        "created_at": time.time(),
        "expires_in": 300,
    }

    TRANSACTIONS[txn_ref] = txn
    REQUEST_CACHE[request_id] = txn
    return txn


def get_transaction(txn_ref):
    return TRANSACTIONS.get(txn_ref)


def settle_transaction(txn_ref):
    txn = TRANSACTIONS.get(txn_ref)
    if txn:
        txn["state"] = "SETTLED"
        txn["settled_at"] = time.time()
        txn["ledger_entry_id"] = f"LEDGER-{uuid.uuid4().hex[:8].upper()}"
