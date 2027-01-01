# Project context

This document explains the whole project from zero. Part 1 is in simple words. Part 2 has the technical details. Setup steps are in the [README](../README.md).

---

# Part 1: the simple version

## What did the assignment ask for?

A small campus helpdesk. A student reports a software problem and the support team follows it until it is fixed.

Example:

1. Asha writes: "MATLAB does not open". This is a **ticket** and its status is **Open**.
2. Support starts working on it. The status becomes **In Progress**.
3. Support fixes it and writes a note: "Renewed the licence". The status becomes **Resolved**.
4. The **history** shows each step with its time and the note.

They also ask for a README, an AI usage document and a demo.

## What are the three parts?

Think of a college office:

| Part | In the office | Job |
|---|---|---|
| React | The form the student fills in | The screens people see |
| Python API | The clerk who checks the form | Refuses wrong forms and wrong steps |
| Frappe Helpdesk | The record book | Stores tickets and history |

React never opens the record book. It always goes through the clerk. The assignment requires this.

## What was built and why?

1. **Read the assignment and studied Frappe Helpdesk**, to know what it already does and what is missing.
2. **Installed Frappe Helpdesk with fixed versions.** The official script installs whatever is newest that day. Fixed versions give reviewers the same setup.
3. **Added "In Progress" and five campus categories.** Helpdesk does not have them by default.
4. **Built a small Frappe app** that saves the status and its history together. If one fails, neither is saved. This is the hardest requirement in the assignment.
5. **Built the Python API** that checks every request and refuses wrong ones.
6. **Built the React screens**: the list, the filters, the form, the details and the history.
7. **Added six sample tickets** that one command loads.
8. **Tested everything**, first on the normal setup and then on a fresh clone.

---

# Part 2: the details

## Every requirement and where it is met

| Requirement | Where |
|---|---|
| Create a ticket with title, description, category and requester email | `NewTicketForm.tsx`, `POST /api/tickets` |
| Python checks required fields and email format | `backend/app/schemas.py` |
| New ticket is an HD Ticket with status Open | `backend/app/frappe.py` |
| List newest first, filter by status and category, show details | `TicketList.tsx`, `TicketDetails.tsx`, `GET /api/tickets` |
| Category maps to Frappe's ticket type | `backend/app/frappe.py` |
| In Progress configured in Frappe and documented | `install.py`, README |
| Python rejects invalid moves and a blank resolution note | `backend/app/workflow.py` |
| History shows each change, its time and the note | `TicketDetails.tsx`, `GET /api/tickets/{id}/history` |
| History stored in Frappe and consistent if a write fails | `api.py` in the Frappe app |
| Browser requests go only through Python | `frontend/src/api.ts`, `frontend/vite.config.ts` |
| Python returns only the fields React needs | `backend/app/schemas.py` |
| Sample data with fictional people | `backend/load_sample_data.py` |
| Versions, setup, checklist and private access to Frappe | README and the two `.env.example` files |
| Two AI use examples, with at least one where Anto's judgment changed the outcome | `AI_USAGE.md` |

Out of scope in the assignment, so not built: login, email notifications, SLA setup, public deployment and a separate PostgreSQL database.

## Decisions

The options for each one are in [DECISIONS.md](DECISIONS.md).

| Decision | Choice | Reason |
|---|---|---|
| Versions | Frappe 15.132.1 and Helpdesk 15.3.1, pinned | Matching version-15 branches are easier to reproduce than develop |
| Saving status and history | Small Frappe app | They must save together or not at all. The built-in log mixes in other field changes |
| Python framework | FastAPI | It checks required fields and email format. Its docs page can show rejected requests |
| React code | TypeScript | Already used at work with Next.js and NestJS, so it is easy to read and explain |
| React layout | List and ticket side by side | A status change shows in both places at once |

Version 16 of Frappe and Helpdesk was also available. It needs Python 3.14 and Node 24 and this project needs nothing from it.

## What happens when a ticket is resolved

1. The browser sends `POST /api/tickets/5/status` to the Python API with the new status and a note.
2. `backend/app/schemas.py` checks the shape of the data.
3. `backend/app/main.py` reads the ticket's current status from Frappe.
4. `backend/app/workflow.py` checks that the move is allowed and that a note is present.
5. `backend/app/frappe.py` calls `change_status` in our Frappe app.
6. `frappe/campus_helpdesk/campus_helpdesk/api.py` locks the ticket, checks that the status is still the expected one, saves the ticket and adds the history row.
7. Frappe commits both at the end of the request. Any error before that cancels both.

## Files

| File | What it does |
|---|---|
| `frappe/docker-compose.yml` | Starts MariaDB, Redis and Frappe |
| `frappe/init.sh` | Installs the pinned versions on the first run and starts Helpdesk |
| `frappe/bench.sh` | Runs one function of our Frappe app |
| `frappe/campus_helpdesk/campus_helpdesk/install.py` | Adds In Progress and the categories and disables Question, Bug and Incident |
| `.../api.py` | `change_status`, which saves status and history together |
| `.../api_user.py` | Creates the limited Frappe user and key for the Python API |
| `.../failure_check.py` | Makes history saves fail on purpose, for testing and the demo |
| `.../doctype/campus_ticket_history/` | The history table |
| `backend/app/main.py` | The API addresses and error answers |
| `backend/app/schemas.py` | What the API accepts and returns |
| `backend/app/workflow.py` | The allowed status moves and the note rule |
| `backend/app/frappe.py` | The only Python file that talks to Frappe |
| `backend/app/text.py` | Converts between plain text and the HTML that Frappe stores |
| `backend/app/config.py` | Reads `backend/.env` |
| `backend/load_sample_data.py` | Creates the sample tickets through the API |
| `frontend/src/api.ts` | Every request React makes, all to Python |
| `frontend/src/App.tsx` | Holds the filters, the page and which ticket is open |
| `frontend/src/TicketList.tsx` | The filters and the list |
| `frontend/src/NewTicketForm.tsx` | The form, with Python's errors next to the fields |
| `frontend/src/TicketDetails.tsx` | The details, the next status button and the history |
| `frontend/vite.config.ts` | Passes `/api` requests to Python on port 8001 |

## The API

| Request | Purpose |
|---|---|
| `GET /api/health` | Is the API connected to Frappe? |
| `GET /api/categories` | The five categories |
| `POST /api/tickets` | Create a ticket. Fields: `title`, `description`, `category`, `requester_email` |
| `GET /api/tickets` | List, newest first. Optional: `status`, `category`, `page`, `page_size` |
| `GET /api/tickets/{id}` | Details, including `next_status` for the button in React |
| `POST /api/tickets/{id}/status` | Change status. Fields: `status`, `note` |
| `GET /api/tickets/{id}/history` | Status history, oldest first |

Categories: Email, Learning Portal, Login and Accounts, Network and Wi-Fi, Software and Licences.

Every handled error has the form `{"message": "...", "fields": {"field_name": "..."}}`, so React can show it next to the field.

| Code | Meaning |
|---|---|
| 201 | Ticket created |
| 422 | The data is wrong: missing field, bad email, unknown category or blank note |
| 409 | The move is not allowed now or someone else changed the ticket first |
| 404 | No such ticket |
| 502 or 504 | Frappe failed, is not running or took too long |

## What was tested

An AI assistant ran the API checks on 26 December 2026 and the React checks in a real browser on 1 January 2027. Anto then tested these by hand:

- A wrong email in the app was refused.
- Open straight to Resolved, sent from Postman on ticket 0009, returned 409.
- A blank resolution note was refused.
- With history saves forced to fail, ticket 0008 stayed In Progress. After the failure was turned off, it resolved and its history had exactly two rows.

All checks together:

- Create, list, both filters, paging, details and history work.
- Missing fields, a bad email, an unknown category, Open to Resolved, moving backwards, a blank note and a change after Resolved are all rejected.
- With history saves forced to fail, the API returned 502, the ticket stayed In Progress and no history row was added.
- Two resolve requests at the same moment gave one success and one refusal.
- The API user cannot add a history row directly.
- With Frappe stopped, the API answered 502 with a clear message.
- A fresh clone was installed and passed the same browser checks. Frappe was installed twice from an empty database. It took about 5 minutes with the Docker images already downloaded and about 15 minutes with the download.

There are no automated tests. The assignment says manual verification is enough.

## Known limits and traps

- A status changed directly inside Helpdesk bypasses this application, so it is not added to the history. The assignment asks for changes made through the application.
- On Windows, `localhost` added about two seconds to each request from Python to Frappe. `FRAPPE_URL` uses `127.0.0.1` for this reason.
- The `frappe/bench` image has a newer database client that requires TLS. The local database has none, so `init.sh` turns it off for the client.
- `init.sh` needs LF line endings. `.gitattributes` keeps them on Windows.
- `docker compose down -v` deletes the tickets. `docker compose stop` keeps them.
