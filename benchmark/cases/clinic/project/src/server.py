"""HTTP front for the website and the front desk."""
import argparse
import json
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import clock
import validation
from service import Clinic, SlotTaken


def handle_post(clinic, path, body, now):
    """Take the clinic, path, parsed body and UTC now; give (status, reply dict)."""
    try:
        if path == "/book":
            item = clinic.book(validation.check_text(body, "name"), validation.check_phone(body),
                               validation.check_text(body, "doctor"),
                               validation.check_slot(body, now))
            return 201, {"id": item["id"]}
        if path == "/cancel":
            clinic.cancel(validation.check_text(body, "id"))
            return 200, {"message": "Your appointment is cancelled."}
        if path == "/move":
            item = clinic.move(validation.check_text(body, "id"), validation.check_slot(body, now))
            return 200, {"id": item["id"]}
        return 404, {"message": "Not found."}
    except validation.Invalid as error:
        return 400, {"message": str(error)}
    except SlotTaken:
        unchanged = " Your appointment is unchanged." if path == "/move" else ""
        return 409, {"message": "That time is taken." + unchanged}


def make_server(data_dir, port, now=clock.now):
    """Take the data folder, a port and a clock; give a server ready to serve."""
    clinic = Clinic(data_dir)

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, data):
            """Take a status and a dict and send them as JSON."""
            payload = json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_POST(self):
            """Read a JSON body and pass it to handle_post."""
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                if not isinstance(body, dict):
                    raise ValueError
            except ValueError:
                return self.reply(400, {"message": "Send a JSON object."})
            self.reply(*handle_post(clinic, self.path, body, now()))

        def do_GET(self):
            """Answer the day list."""
            url = urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                day = date.fromisoformat(query["date"])
                rows = clinic.day_list(query["doctor"], day)
            except (KeyError, ValueError):
                return self.reply(400, {"message": "Use /day?doctor=..&date=YYYY-MM-DD"})
            if url.path != "/day":
                return self.reply(404, {"message": "Not found."})
            self.reply(200, {"appointments": rows})

        def log_message(self, *args):
            """Keep the console quiet."""

    return HTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data")
    parser.add_argument("--port", type=int, default=8080)
    options = parser.parse_args()
    make_server(options.data, options.port).serve_forever()
