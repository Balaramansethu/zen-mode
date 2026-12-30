"""Reads one JSON request on standard input and writes one JSON answer."""
import json
import sys

import service
from payslip import payslip
from rules import Refused
from store import Store

ACTIONS = {
    "workers": service.list_workers,
    "save_hours": service.save_hours,
    "run": service.run_payroll,
    "payslip": payslip,
    "change_rate": service.change_rate,
}


def handle(body, store):
    """Takes the request dict and the store, gives the answer dict."""
    action = ACTIONS.get(body.get("action")) if isinstance(body, dict) else None
    if action is None:
        return {"ok": False, "message": "Unknown request."}
    try:
        return {"ok": True, **action(store, body)}
    except Refused as reason:
        return {"ok": False, "message": str(reason)}


if __name__ == "__main__":
    try:
        request = json.load(sys.stdin)
    except ValueError:
        request = None
    print(json.dumps(handle(request, Store(sys.argv[1]))))
