# Handoff

Last updated: 26 December 2026

## Where we are

| Part | State |
|---|---|
| Repository, README and rules | Done |
| Frappe Helpdesk in Docker | Runs on this PC. Not yet tested from an empty start in one go |
| In Progress status and categories | Done, created when the `campus_helpdesk` app is installed |
| Frappe extension for status and history | Done and tested, including a forced history failure |
| Python API | Not started |
| React interface | Not started |
| Sample data | Not started |
| Setup guide, checklist and `AI_USAGE.md` | Not started |
| Fresh clone test | Not started |

## Next step

Explain the Python API options to Anto and get decision 3 in `DECISIONS.md`. Then build the API in `backend/`.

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

- `init.sh` fails inside the container if Windows gives it CRLF line endings. `.gitattributes` keeps it on LF.
- Frappe uses ports 8000 and 9000. Run the Python API on another port.
- The `frappe/bench` image has a newer database client that requires TLS. The local database has none, so `init.sh` turns it off for the client. Without this, creating the site fails.
- Do not edit `init.sh` while the first build is running. Bash reads it as it goes.
- Frappe returns ticket subjects, descriptions and notes with characters such as `<` escaped. The Python API must unescape them once before replying.
- In Git Bash on Windows, set `MSYS_NO_PATHCONV=1` before commands that pass `/workspace` paths.
