Run:       python3 src/cli.py --data data log 4B DHL A2   |  pickup 4B 123456  |  return 1 (the parcel number)
Daily:     python3 src/cli.py --data data remind          |  shelf list: ... shelves
Texts are appended to data/outbox.jsonl, which the SMS sender picks up.
Tests:     PYTHONPATH=src python3 -m unittest discover tests
