Server:    python3 src/server.py --data data --port 8080
           POST /book {name,phone,doctor,time:"2027-01-12T09:00"}  /cancel {id}  /move {id,time}
           GET /day?doctor=garcia&date=2027-01-12
Reminders: python3 src/reminders.py --data data   (run hourly; texts go to data/outbox.jsonl)
Tests:     PYTHONPATH=src python3 -m unittest discover tests
