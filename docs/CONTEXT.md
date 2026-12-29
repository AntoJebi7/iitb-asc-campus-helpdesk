# Full context: from zero to now

Last updated: 29 December 2026. Work done so far: 26 December 2026.

This document explains the whole project to someone who knows nothing about it, whether that is Anto or a new AI agent. Part 1 is in simple words. Part 2 has the technical details.

---

# Part 1: the simple version

## What is this internship?

- The Application Software Centre (ASC) at IIT Bombay is hiring 5 Software Developer Interns for one year.
- Everyone who applied gets the same assignment. Only the best submissions get an offer.
- There is no offer or shortlist yet. This assignment is the test.
- The circular says a false statement in the submission can cancel an offer. Everything we write must be true.

| Date | What happened |
|---|---|
| 10 December 2026 | IIT Bombay published the circular |
| 14 December 2026 | Anto applied |
| 25 December 2026 | Applications closed |
| 26 December 2026 | The assignment opened, with one week to finish, so about 2 January. Work started the same day |
| **1 January 2027, evening** | **Our target for submitting** |

## What did they ask for?

A small campus helpdesk. A student reports a software problem and the support team follows it until it is fixed.

Example:

1. Asha writes: "MATLAB does not open". This is a **ticket** and its status is **Open**.
2. Support starts working on it. The status becomes **In Progress**.
3. Support fixes it and writes a note: "Renewed the licence". The status becomes **Resolved**.
4. The **history** shows each step with its time and the note.

They also ask for a README, an AI usage document and a 20 minute demo where Anto explains the work.

## What are the three parts?

Think of a college office:

| Part | In the office | Job | State |
|---|---|---|---|
| React | The form the student fills in | The screens people see | **Not started** |
| Python API | The clerk who checks the form | Refuses wrong forms and wrong steps | **Done** |
| Frappe Helpdesk | The record book | Stores tickets and history | **Done** |

React never opens the record book. It always goes through the clerk. The assignment requires this.

## What have we done and why?

1. **Read the assignment and studied Frappe Helpdesk**, to know what it already does and what is missing.
2. **Connected a private GitHub repository**, because the submission is one GitHub link.
3. **Installed Frappe Helpdesk with fixed versions.** The official script installs whatever is newest that day. Fixed versions give reviewers exactly what we have.
4. **Added "In Progress" and five campus categories.** Helpdesk does not have them by default.
5. **Built a small Frappe app** that saves the status and its history together. If one fails, neither is saved. This is the hardest requirement in the assignment.
6. **Built the Python API** that checks every request and refuses wrong ones.
7. **Tested everything**, first on the normal setup and then on a completely fresh copy.

## How much is finished?

| Part | State |
|---|---|
| Frappe Helpdesk | Done |
| Status and history saved together | Done |
| Python API | Done |
| React screens | Not started |
| Sample tickets loader | Not started |
| Final README with setup steps and checklist | Not started. The README has an overview and versions only |
| `AI_USAGE.md` | Not started. True notes are in `AI_NOTES.md` |
| Anto's own checks | Not started |
| Final fresh clone test and demo practice | Not started |

---

# Part 2: the details

## How to work with Anto

- Anto must explain this project in a demo, so understanding matters as much as working code.
- **Start from the simple version above.** Take one small step at a time with an everyday example. Do not send long lists of technical steps.
- Anto may write in Tamil. Reply in simple English.
- Before each design decision, explain the options and ask. Build only after the answer.
- The full rules are in `AGENTS.md`.

## Every requirement and its state

Checked against the assignment document on 29 December 2026.

| Requirement | State |
|---|---|
| Create a ticket with title, description, category and requester email | API done, screen missing |
| Python checks required fields and email format | Done |
| New ticket is an HD Ticket with status Open | Done |
| List newest first, filter by status and category, show details | API done, screens missing |
| Category maps to Frappe's ticket type | Done |
| Open, then In Progress, then Resolved | API done, screen missing |
| In Progress configured in Frappe | Done |
| In Progress setup documented | Missing in README |
| Python rejects invalid moves and a blank resolution note | Done |
| History shows each change, its time and the note | API done, screen missing |
| History stored in Frappe and consistent if a write fails | Done |
| Browser requests go only through Python | To be proven with React |
| Python returns only the fields React needs | Done |
| React source code | Missing |
| Sample data loader with fictional data | Missing |
| README: versions | Done |
| README: setup, run commands, checklist and consistency explanation | Missing |
| Example environment files | Done: `backend/.env.example` and `frappe/.env.example` |
| Instructions for private access to Frappe | Missing in README |
| `AI_USAGE.md` with two short examples, one where Anto's judgment changed the outcome | Missing |
| Verified from a fresh clone | Frappe and API passed. Repeat at the end |
| Reviewers have access before the deadline | Missing. The repository is private |

Out of scope, so do not build: login, email notifications, SLA setup, public deployment and a separate PostgreSQL database.

For the example where Anto's judgment changed the outcome: so far Anto chose the option the AI suggested each time. This example must come from a real moment, such as the React decision or something Anto finds while testing. Do not invent one.

## Decisions so far

Full options are in `DECISIONS.md`.

| Decision | Choice | Reason |
|---|---|---|
| Versions | Frappe 15.132.1 and Helpdesk 15.3.1, pinned | Matching version-15 branches are easier to reproduce than develop |
| Saving status and history | Small Frappe app | They must save together or not at all. The built-in log mixes in other field changes |
| Python framework | FastAPI | It checks required fields and email format. Its docs page can show rejected requests |

Two things to settle before `AI_USAGE.md` is written:

- Anto should say each reason again in their own words and confirm it.
- Version 16 also has matching branches, so a reviewer may ask why not 16. The facts: version 16 needs Python 3.14 and Node 24 and this assignment needs nothing from it.

Not decided yet: the React setup and look.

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

All of this was run by the AI on 26 December 2026, on the normal setup and on a fresh clone with an empty database. Anto has not repeated it yet.

- Create, list, both filters, paging, details and history work.
- Missing fields, a bad email, an unknown category, Open to Resolved, moving backwards, a blank note and a change after Resolved are all rejected.
- With history saves forced to fail, the API returned 502, the ticket stayed In Progress and no history row was added.
- Two resolve requests at the same moment gave one success and one refusal.
- The API user cannot add a history row directly.
- With Frappe stopped, the API answered 502 with a clear message.
- The fresh install took about 5 minutes with the Docker images already downloaded. A first download takes longer.

There are no automated tests. The assignment says manual verification is enough.

## Start everything again

After a restart of the PC, Docker and the API are off. On Anto's PC the project is in `C:\Users\antoa\Projects\IITBombay` and is already installed.

1. Open Docker Desktop and wait until it says it is running.
2. Start Helpdesk:

```powershell
cd C:\Users\antoa\Projects\IITBombay\frappe
docker compose up -d
```

3. Start the API and leave that window open:

```powershell
cd C:\Users\antoa\Projects\IITBombay\backend
.venv\Scripts\python -m uvicorn app.main:app --port 8001
```

4. Open http://localhost:8001/api/health. It should show `{"api":"ok","frappe":"ok"}`.

| Page | Address |
|---|---|
| API test page | http://localhost:8001/docs |
| Helpdesk | http://helpdesk.localhost:8000/helpdesk, user `Administrator`, password is `ADMIN_PASSWORD` in `frappe/.env` |

For a new computer, follow "Run Frappe" and "Run the API" in `HANDOFF.md`.

**If Docker Desktop shows an error about `dockerInference` and closes:** leftover files block it. Rename the folder `C:\Users\antoa\AppData\Local\Docker\run` to another name and open Docker Desktop again. Do not choose "Reset to factory defaults", because that deletes all Docker data on the PC.

**Never run `docker compose down -v`** on the normal setup. It deletes the tickets.

## Things that exist only on Anto's PC

Git ignores these, so a new clone does not have them:

- `frappe/.env` and `backend/.env`, with real passwords and the API key. Never commit or print them.
- The tickets, stored in the Docker volumes `campus-helpdesk_mariadb-data` and `campus-helpdesk_bench-data`. Tickets 0001 to 0005 are a Helpdesk welcome ticket and test tickets.
- `PLAN.md` and `CLAUDE.local.md`, private notes. Everything needed from them is in this repository.

## What is left, in order

1. **Anto tries the API**, slowly, with the three tries below.
2. **React decision.** Explain the options and ask. The AI's early suggestion was React with Vite, which sends `/api` requests to port 8001 so the browser only talks to Python.
3. **React screens:**
   - a form to create a ticket, with errors shown next to the fields
   - a list, newest first, with status and category filters
   - a details page with the next status button, a note box for resolving and the history
   - loading, empty and error states
   - readable near-black text and a layout that works on phones
4. **Sample data loader**, with fictional tickets in each status, created through the Python API so their history is real.
5. **README:** setup and run commands, private access to Frappe, the manual checklist and how status and history stay consistent.
6. **`AI_USAGE.md`:** two short true entries, one programming task and one other task. Each needs a representative prompt, what was accepted, changed or rejected, how it was checked and where it is in the code. Anto approves the text first.
7. **Final fresh clone test**, following only the README.
8. **Demo practice.** Then Anto makes the repository public or gives reviewers access. After that, Anto submits the link.

| Day | Aim |
|---|---|
| 29 December | Anto tries the API, React decision, start React |
| 30 December | Finish React and sample data |
| 31 December | README, `AI_USAGE.md`, fresh clone test |
| 1 January | Demo practice and submission by the evening |

### The three small tries for Anto

At http://localhost:8001/docs, open the green `POST /api/tickets` and click **Try it out**.

1. Click **Execute** without changing anything. Expect code **201**.
2. Change the email to `asha@` and execute. Expect **422**.
3. Put the email back, make the title empty and execute. Expect **422**.

Then continue with a status change, a blank note and the forced history failure. The commands for the failure are in `HANDOFF.md`. Always run `failure_check.disable` afterwards.

## The demo

| Time | What to show |
|---|---|
| 5 minutes | Docker setup, pinned versions, In Progress and the categories |
| 3 minutes | Create a ticket, find it with a filter, resolve it, show the history and one rejected action |
| 3 minutes | Follow one status change from React through Python to Frappe |
| 4 minutes | The two AI examples and how they were checked |
| 10 minutes | Questions |

The brief calls this 20 minutes but the parts add up to 25.

Questions to be ready for:

- **How do status and history stay consistent?** Both are saved in one Frappe transaction. An error cancels both.
- **Why not Frappe's built-in log?** It records every field change. We need each status change with its own note.
- **What if two people click at once?** The ticket is locked. The second request sees that the status has changed and is refused.
- **Can the browser reach Frappe directly?** React only calls the Python API. The Frappe key stays in `backend/.env`.
- **What if someone changes the status inside Helpdesk?** That bypasses our API, so our history does not show it. The brief asks for changes made through the application.

## Still unknown

- The exact deadline time.
- Where to send the GitHub link. Look in the assignment document, the application form receipt and email.
- When the demo will be.

The circular says personal inquiries are not answered, so look for the submission method in the documents first.

The original assignment, circular and email are in Anto's Downloads folder.
