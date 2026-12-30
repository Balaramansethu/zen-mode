Run:    python3 src/cli.py --data data buy "Ana Ruiz" ana@example.com jazz 2 tok_visa
        python3 src/cli.py --data data door CODE  |  refund ORDER_ID  |  report
Emails are appended to data/outbox.jsonl. The card processor is a local stand-in:
tokens starting "tok_declined" are refused. There is one till, one command at a time.
Tests:  PYTHONPATH=src python3 -m unittest discover tests
