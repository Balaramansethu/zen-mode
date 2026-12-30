Note:   python3 src/cli.py --data data hours obrien 2027-01-12 2.5 "Contract, pages 1-6"
Month:  python3 src/cli.py --data data invoice 2027-01
Later:  python3 src/cli.py --data data paid INV-0001  |  remind (daily)
Invoices land in data/invoices/, emails in data/outbox.jsonl (picked up by the mail sender).
Tests:  PYTHONPATH=src python3 -m unittest discover tests
