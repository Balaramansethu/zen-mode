"""Command line for the box office."""
import argparse
import sys

from sales import BoxOffice
from validation import Refused


def euros(cents):
    """Take an amount in cents and give it as euro text."""
    return f"{cents // 100}.{cents % 100:02d} EUR"


def build_parser():
    """Give the argument parser for all commands."""
    parser = argparse.ArgumentParser(description="Box office")
    parser.add_argument("--data", default="data")
    commands = parser.add_subparsers(dest="command", required=True)
    buy = commands.add_parser("buy")
    for name in ("name", "email", "show", "quantity", "token"):
        buy.add_argument(name)
    commands.add_parser("door").add_argument("code")
    commands.add_parser("refund").add_argument("order_id", type=int)
    commands.add_parser("report")
    return parser


def main(argv=None):
    """Take command line arguments, run the command, print the result, give an exit code."""
    args = build_parser().parse_args(argv)
    office = BoxOffice(args.data)
    try:
        if args.command == "buy":
            order_id, left = office.buy(args.name, args.email, args.show, args.quantity, args.token)
            print(f"Order {order_id} sold. {left} seats left.")
        elif args.command == "door":
            if not office.admit(args.code):
                print("Do not let in.")
                return 1
            print("Let in.")
        elif args.command == "refund":
            print(f"Refunded {euros(office.refund(args.order_id))}.")
        else:
            for title, tickets, cents in office.report():
                print(f"{title}: {tickets} tickets, {euros(cents)}")
    except Refused as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
