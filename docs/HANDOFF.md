# Handoff

Last updated: 26 December 2026

## Where we are

| Part | State |
|---|---|
| Repository, README and rules | Done |
| Frappe Helpdesk in Docker | Not started, waiting for decision 1 |
| In Progress status and categories | Not started |
| Frappe extension for status and history | Not started, needs decision 2 |
| Python API | Not started |
| React interface | Not started |
| Sample data | Not started |
| Setup guide, checklist and `AI_USAGE.md` | Not started |
| Fresh clone test | Not started |

## Next step

Get Anto's answer to decision 1 in `DECISIONS.md`. Then add a pinned Docker setup under `frappe/`, run it and create one ticket by hand.

## Findings from the source code

Read in the Frappe v15 and Helpdesk v15 code. Not yet tested on a running site.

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
