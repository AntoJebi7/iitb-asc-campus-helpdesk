# Handoff

Last updated: 1 January 2027, night.

New here? Read `CONTEXT.md` first. It explains the whole project from zero.

## Where we are

| Part | State |
|---|---|
| Repository, README and rules | Done |
| Frappe Helpdesk in Docker | Done. Installs from a fresh clone in one go, in about 5 minutes once the images are downloaded |
| In Progress status and categories | Done, created when the `campus_helpdesk` app is installed |
| Frappe extension for status and history | Done and tested, including a forced history failure |
| Python API | Done and tested |
| React interface | Done and tested in a real browser at 1440px and 375px |
| Sample data | Done: `backend/load_sample_data.py` |
| Setup guide and checklist | Done, in `README.md` |
| `AI_USAGE.md` | Waiting for Anto to approve the two entries |
| Fresh clone test | Passed for Frappe and the API. Repeat it when everything is finished |

## Next step

1. Anto approves the two entries. Then write `AI_USAGE.md` in the root folder.
2. Anto goes through the checklist in `README.md` by hand.
3. Demo practice. Then Anto makes the repository public or gives reviewers access and submits the link. One week from 26 December is 2 January 2027.

## Run the API

From the `backend/` folder, with Python 3.12 and `backend/.env` filled in from `.env.example`.

```
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --port 8001
```

## Run React

From the `frontend/` folder: `npm ci`, then `npm run dev`. It opens at http://localhost:5173.

## Run Frappe

From the `frappe/` folder. The first run takes several minutes.

```
cp .env.example .env          # then set both passwords
docker compose up -d
docker compose logs -f frappe
```

Helpdesk opens at http://helpdesk.localhost:8000/helpdesk. Log in as Administrator with `ADMIN_PASSWORD`.

```
docker compose exec frappe bash /workspace/bench.sh api_user.create         # key for backend/.env
docker compose exec frappe bash /workspace/bench.sh failure_check.enable    # make history writes fail
docker compose exec frappe bash /workspace/bench.sh failure_check.disable
```

## Checked on 26 December 2026

Run over HTTP with the API user's key.

- A ticket sent with status Resolved was still created as Open.
- Open to In Progress and In Progress to Resolved each saved one history row.
- With history writes failing, the resolve request returned an error. The ticket stayed In Progress with no note and no new history row.
- A request with an outdated status returned 409.
- The API user could not create a history row directly. It got 403.
- An unknown ticket returned 404.

The same day, all of this was repeated through the Python API on a fresh clone with an empty database. Missing fields, a bad email, an unknown category, an invalid move, a blank note and a move after Resolved were all rejected. Two resolve requests sent at once gave one 200 and one 409.

## Findings from the source code

Read in the Frappe v15 and Helpdesk v15 code.

- A new HD Ticket always gets the default status, which is Open, whatever status is sent.
- Default statuses are Open, Replied, Resolved and Closed. In Progress must be added as an `HD Ticket Status`.
- Categories map to `HD Ticket Type` records.
- `description` is an HTML field, so user text must be escaped.
- Frappe commits once at the end of a successful POST or PUT request. An exception rolls back every write in that request.
- `HD Ticket Activity` is deprecated in Helpdesk 16. Do not build on it.
- Telephony is required by Helpdesk and has no release tags, so it needs a pinned commit.

## Known traps

- On 1 January the Docker data on Anto's PC was empty and the cause was not found. Helpdesk was installed again from empty and a new API key was saved. If it happens again, run `docker compose up -d`, `api_user.create` and the sample loader.
- Use `127.0.0.1` in `FRAPPE_URL`, not `localhost`. On Windows `localhost` added about two seconds to every request.

- After a PC restart, Docker Desktop may close with an error about `dockerInference`. The fix is in `CONTEXT.md`, under "Start everything again".
- `init.sh` fails inside the container if Windows gives it CRLF line endings. `.gitattributes` keeps it on LF.
- Frappe uses ports 8000 and 9000. Run the Python API on another port.
- The `frappe/bench` image has a newer database client that requires TLS. The local database has none, so `init.sh` turns it off for the client. Without this, creating the site fails.
- Do not edit `init.sh` while the first build is running. Bash reads it as it goes.
- Frappe returns ticket subjects, descriptions and notes with characters such as `<` escaped. The Python API must unescape them once before replying.
- In Git Bash on Windows, set `MSYS_NO_PATHCONV=1` before commands that pass `/workspace` paths.
