# Notes
- **Broke:** 3 tests failed; real data showed 132 fresher posts instead of 164 and 10 spellings for 7 cities.
- **Root causes:** `normalize_city` looked up aliases with the raw case ("Bangalore" ≠ "bangalore"); `min_years` used the *last* number (`nums[-1]`), so "0-2 yrs" read as 2; `dedupe` keyed on raw strings, so "DATA ANALYST"/"pune" weren't duplicates.
- **Fixes:** lowercase alias lookup; `min()` of the numbers; casefolded company/title + normalized city as dedupe key; `.get()` + `_text()` so missing/None fields don't crash; `utf-8` in `load`; `pytest.ini` so bare `pytest -q` can import `jobfeed`.
- **Added:** `search()` (dedupe → fresher filter → exact city after normalization → case-insensitive title substring → newest first, input never mutated) and FastAPI `GET /jobs?city=&q=&fresher_only=` returning `{"count", "jobs"}`; 200 on empty, 422 on bad params.
- **Tests:** 21 new in `tests/test_search.py` and `tests/test_api.py`; original tests untouched. 24 passed locally (Python 3.12, Windows); also hit the API manually with curl.
- **Discarded:** Frontend track; URL in the dedupe key (every URL is unique, so it would dedupe nothing); pagination, DB, caching, auth.
- **Limitations:** alias map is hard-coded and lossy ("Navi Mumbai" → "Mumbai"); experience parsed by regex; first duplicate wins, not newest; posts with no company/title/city collapse into one.
- **Also:** data is loaded once at startup (restart to reload); dates must be ISO `YYYY-MM-DD`, anything else sorts last. Deploy target is Vercel (root `app.py`); GitHub Pages/Netlify can't run Python.
