# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## Run
- Tests: `pip install pytest flask && pytest -q`
- API: `pip install -r requirements.txt && python app.py` then open `/jobs?city=Pune&q=analyst`
- Deploy: `gunicorn app:app` (Procfile included)
