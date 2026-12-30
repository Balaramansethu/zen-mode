# Bakery payroll
Page functions are in `web/page.js`; `makeSender` there passes their JSON to `server/main.py` (arguments: database file, request on standard input).
Run one request: `echo '{"action":"workers"}' | python3 server/main.py payroll.db`
The database is created on first use, with the helpers from `data/workers.json`.
Tests: `python3 -m unittest discover -s tests` and `node --test tests/*.test.js`
