# job-feed-starter — Backend track

A small Python job feed over `data/jobs.json` (325 fictional posts).
`jobfeed/feed.py` cleans and filters the posts; `app.py` exposes them
over HTTP with FastAPI. Requires Python 3.10+.

## Setup

```bash
pip install -r requirements.txt
```

## Run the tests

```bash
pytest -q
```

## Start the API

```bash
uvicorn app:app --reload
```

Then open <http://127.0.0.1:8000/docs> for the interactive API docs.

## Endpoints

| Endpoint | Description |
| --- | --- |
| `GET /health` | Returns `{"status": "ok"}`. |
| `GET /jobs` | Fresher-friendly jobs, deduplicated, newest first. |
| `GET /jobs?city=Pune&q=analyst` | Filter by city and title text (`q`). |
| `GET /jobs?fresher_only=false` | Include non-fresher posts too. |

Notes:

- City filtering is case-insensitive and alias-aware: `bangalore`,
  `BANGALORE` and `Bengaluru` all match the same posts, and returned
  records use the normalised city name.
- `q` is a case-insensitive substring match against the job title.
- A post is fresher-friendly when the lowest number in its experience
  range is 0 or 1 (e.g. `0-2 yrs`, `1-3 years`), or it says
  Fresher/Internship.
- Duplicate posts (same company + title + city, ignoring case) are
  returned once, keeping the newest listing.
