"""Command line."""
import argparse
import sys
from datetime import date

import render
from billing import Books
from validation import Refused


def build_parser():
    """Give the argument parser for all commands."""
    parser = argparse.ArgumentParser(description="Freelance billing")
    parser.add_argument("--data", default="data")
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    commands = parser.add_subparsers(dest="command", required=True)
    hours = commands.add_parser("hours")
    for name in ("client", "date", "hours", "what"):
        hours.add_argument(name)
    commands.add_parser("invoice").add_argument("month")
    commands.add_parser("paid").add_argument("number")
    commands.add_parser("remind")
    return parser


def main(argv=None):
    """Take command line arguments, run the command, print the result, give an exit code."""
    args = build_parser().parse_args(argv)
    books = Books(args.data)
    try:
        if args.command == "hours":
            books.note(args.client, args.date, args.hours, args.what)
            print("Noted.")
        elif args.command == "invoice":
            made = books.make_invoices(args.month, args.today)
            for label, name, cents in made:
                print(f"{label}  {name}  {render.euros(cents)}")
            if not made:
                print("Nothing to bill.")
        elif args.command == "paid":
            books.pay(args.number, args.today)
            print("Marked paid.")
        else:
            sent = books.remind(args.today)
            print(f"Reminded: {', '.join(sent) or 'nobody'}.")
    except Refused as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
