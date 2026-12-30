"""Command line for the front desk."""
import argparse
import sys
from datetime import date
from pathlib import Path

import reminders
from directory import Directory
from notifier import Notifier
from service import Desk
from store import Store
from validation import InputError


def build_parser():
    """Give the argument parser for all desk commands."""
    parser = argparse.ArgumentParser(description="Parcel desk")
    parser.add_argument("--data", default="data", help="folder with residents.json")
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    commands = parser.add_subparsers(dest="command", required=True)
    log = commands.add_parser("log")
    for name in ("flat", "courier", "shelf"):
        log.add_argument(name)
    pickup = commands.add_parser("pickup")
    pickup.add_argument("flat")
    pickup.add_argument("code")
    commands.add_parser("return").add_argument("parcel_id", type=int)
    commands.add_parser("remind")
    commands.add_parser("shelves")
    return parser


def main(argv=None):
    """Take command line arguments, run the command, print the result, give an exit code."""
    args = build_parser().parse_args(argv)
    data = Path(args.data)
    store = Store(data / "parcels.db")
    directory = Directory(data / "residents.json")
    notifier = Notifier(directory, data / "outbox.jsonl")
    desk = Desk(store, directory, notifier)
    try:
        if args.command == "log":
            parcel_id, _ = desk.log_parcel(args.flat, args.courier, args.shelf, args.today)
            print(f"Parcel {parcel_id} logged and the flat has been texted.")
        elif args.command == "pickup":
            parcel = desk.pick_up(args.flat, args.code)
            print(f"Hand over the {parcel['courier']} parcel from shelf {parcel['shelf']}.")
        elif args.command == "return":
            parcel = desk.send_back(args.parcel_id)
            print(f"Parcel on shelf {parcel['shelf']} goes back to {parcel['courier']}.")
        elif args.command == "remind":
            print(f"Reminders sent for {reminders.run(store, notifier, args.today)} parcel(s).")
        else:
            for p in store.waiting():
                print(f"{p['shelf']}  parcel {p['id']}  flat {p['flat']}  {p['courier']}  since {p['arrived']}")
    except InputError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
