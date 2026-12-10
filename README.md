# job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a
fresher-only feed and lets you search it. `jobfeed/api.py` serves the search over HTTP with FastAPI.
See `ISSUE.md` for the original task and `NOTES.md` for what was changed.

## Setup (Python 3.10+)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt   # runtime + test/dev tools
```

`requirements.txt` holds only what the deployed API needs (FastAPI).

## Run the tests

```bash
pytest -q
```

## Run the API

```bash
uvicorn jobfeed.api:app --reload
```

Then open http://127.0.0.1:8000/docs, or:

```bash
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
```

### `GET /jobs`

| Query param    | Meaning                                              | Default |
|----------------|------------------------------------------------------|---------|
| `city`         | City name, case-insensitive; aliases like `bangalore` work | all |
| `q`            | Text the job title must contain, case-insensitive    | all     |
| `fresher_only` | Only posts that accept 0-1 years of experience       | `true`  |

Response (`200`, newest first; `count` is `0` when nothing matches):

```json
{"count": 1, "jobs": [{"id": "J156", "title": "Data Analyst", "company": "Acme Labs", "city": "Pune",
  "experience": "0-2 yrs", "posted_on": "2026-11-13", "url": "https://jobs.example.com/156"}]}
```

Invalid parameters (for example `fresher_only=maybe`, or `q` longer than 100 characters) return `422`.

## Deploy (Vercel)

GitHub Pages and Netlify only host static files, so the Python API is deployed on Vercel.
Vercel finds the FastAPI `app` in the root `app.py` and installs `requirements.txt`, so no `vercel.json` is needed.

1. On vercel.com, **Add New → Project**, then import this GitHub repo.
2. Leave the defaults (Framework: FastAPI, no build command), then click **Deploy**.
3. Open `https://<project>.vercel.app/jobs?city=Pune&q=analyst`. The bare URL redirects to `/docs`.

Every push to `main` redeploys automatically.

## Use from Python

```python
from jobfeed.feed import load, search

jobs = load("data/jobs.json")
search(jobs, city="Pune", role_contains="analyst")        # freshers only
search(jobs, city="bangalore", fresher_only=False)         # every experience level
```
