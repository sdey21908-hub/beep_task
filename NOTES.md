# NOTES
- **Broke:** `min_years` read the LAST number ("0-2 yrs" -> 2, "1-3 years" -> 3), so real freshers were dropped; the first number is the minimum.
- **Broke:** `normalize_city` looked up aliases case-sensitively ("bangalore" was never mapped), and `dedupe` compared raw case and `?utm_` links, so 25 repeat posts stayed in.
- **Changed:** `min_years` takes the first number; alias lookup uses the lowercased city; `dedupe` key = company + title + normalized city + link without tracking params (lowercased).
- **Changed:** added `search(jobs, city, role_contains, fresher_only=True)` (alias-aware, newest first) and Flask `GET /jobs?city=Pune&q=analyst[&fresher_only=false]` in `app.py`; returns a plain JSON list.
- **Changed:** root `conftest.py`, because bare `pytest -q` failed with `ModuleNotFoundError: jobfeed`; `load()` default path no longer depends on the working directory.
- **Threw away:** deduping on company+title+city alone. 56 such groups have different links or experience (different real posts), so that would delete valid jobs. I key on the link too.
- **Not done:** not deployed (no hosting access from my sandbox; `Procfile` + `requirements.txt` are ready for Render/Railway). No frontend track.
- **Limits:** data has odd rows ("Senior Software Engineer" marked Fresher); I trust the `experience` field and did not filter by title. `role_contains` searches title only.
