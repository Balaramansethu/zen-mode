# Water meter readings
Page functions are in `web/page.js`; `makeSender` there passes their JSON to `server/main.py` (arguments: data file, request on standard input).
Run one request: `echo '{"action":"report","month":"2026-11"}' | python3 server/main.py readings.json`
A new data file starts with the October and November readings in `data/start_readings.json`.
Tests: `python3 -m unittest discover -s tests` and `node --test tests/*.test.js`
