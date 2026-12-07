# job-feed-starter

Python job feed over 325 fictional posts in `data/jobs.json`. Cleans/filters fresher roles in `jobfeed/feed.py` and exposes search via a small FastAPI app.

## Stack

- Python 3.11+
- FastAPI + Uvicorn
- pytest (+ httpx for API `TestClient`)

## Setup

```bash
pip install -r requirements.txt
```

## Tests

```bash
pytest -q
```

Original feed tests: `tests/test_feed.py`. Search + API tests: `tests/test_search.py`, `tests/test_api.py`.

## Run the API

From the repo root:

```bash
uvicorn jobfeed.api:app --reload
```

App: `http://127.0.0.1:8000`

### Example requests

```bash
# Fresher jobs (default)
curl "http://127.0.0.1:8000/jobs"

# City + title substring
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"

# Include non-fresher roles
curl "http://127.0.0.1:8000/jobs?fresher_only=false"
```

Returns a JSON list sorted by `posted_on` (newest first). See `ISSUE.md` / `NOTES.md` for task notes.
