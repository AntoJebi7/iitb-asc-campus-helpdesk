# Campus Helpdesk

A small helpdesk where students and staff report software issues and the support team tracks them until they are resolved.

Built for the Software Developer Internship assignment at the Application Software Centre, IIT Bombay.

## How it fits together

```
React in the browser  ->  Python API  ->  Frappe Helpdesk
```

- **React** is the interface. It sends every ticket request to the Python API.
- **Python API** validates the data and the workflow rules, then talks to Frappe.
- **Frappe Helpdesk** stores the tickets and their history.

## Features

- Create a ticket with a title, description, category and requester email
- List tickets newest first, filter them by status and category and open their details
- Move a ticket from Open to In Progress to Resolved, with a resolution note required to resolve it
- View the history of status changes for each ticket

## Documents

- [AI_USAGE.md](AI_USAGE.md): two examples of how AI was used and checked
- [docs/CONTEXT.md](docs/CONTEXT.md): the project explained from zero
- [docs/DECISIONS.md](docs/DECISIONS.md): the options and reasons for each design decision

## Versions

| Part | Version | Commit |
|---|---|---|
| Frappe Framework | 15.132.1 | `bbf0eab21ae92782fca79434a4aea45627759115` |
| Frappe Helpdesk | 15.3.1 | `4d85375e4ef6835b54c064d2e5ecef2ab6aa644b` |
| Telephony, required by Helpdesk | 0.0.1 | `ce3eed5283b4145c4d9fd9e79f3fc24aff0a5896` |
| Bench image | `frappe/bench:v5.32.0` | |
| MariaDB | 10.11.20 | |
| Redis | 7.4 | |
| Python for the API | 3.12 | |
| Node.js | 24 | |
| React | 19.3.1 | |
| Vite | 8.4.6 | |
| TypeScript | 7.1.2 | |

`frappe/init.sh` checks these commits and stops if a download does not match. The other packages are pinned in `backend/requirements.txt` and `frontend/package-lock.json`.

## Setup

You need Docker with Compose, Python 3.12, Node.js 24 and Git. Ports 8000, 9000, 8001 and 5173 must be free. Start each part in this order.

### 1. Frappe Helpdesk

From the `frappe/` folder:

```
cp .env.example .env
```

Open `.env` and replace both passwords with your own. Then start it:

```
docker compose up -d
docker compose logs -f frappe
```

The first start installs everything and takes several minutes. It is ready when http://localhost:8000/api/method/ping answers `{"message":"pong"}`. Press Ctrl+C to leave the logs.

Helpdesk is at http://helpdesk.localhost:8000/helpdesk. The user is `Administrator` and the password is your `ADMIN_PASSWORD`.

### 2. Private access to Frappe

Still in `frappe/`, create the API user and its key:

```
docker compose exec frappe bash /workspace/bench.sh api_user.create
```

In the `backend/` folder, copy `.env.example` to `.env` and paste in the `FRAPPE_API_KEY` and `FRAPPE_API_SECRET` that the command printed.

- The key belongs to `campus-api@example.com`, which has only the Agent role.
- Only the Python API reads it. It is never sent to the browser.
- Git ignores `.env` files. Running the command again replaces the secret, so update `backend/.env` if you do.

### 3. Python API

From the `backend/` folder on Windows:

```
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --port 8001
```

On macOS or Linux, use `python3.12 -m venv .venv` and `.venv/bin/python` in place of `.venv\Scripts\python`. This project was built and tested on Windows 11. The macOS and Linux commands were not tested.

http://localhost:8001/api/health should answer `{"api":"ok","frappe":"ok"}`.

### 4. Sample tickets

In a second terminal, from the `backend/` folder:

```
.venv\Scripts\python load_sample_data.py
```

This creates six fictional tickets through the API: two Open, two In Progress and two Resolved. Running it again skips the ones that exist.

### 5. React

From the `frontend/` folder:

```
npm ci
npm run dev
```

Open http://localhost:5173.

## What is configured in Frappe

Installing the `campus_helpdesk` app in `frappe/` sets these up, so nothing needs to be clicked. The code is in `frappe/campus_helpdesk/campus_helpdesk/install.py`.

- **In Progress** is added as an `HD Ticket Status`. Helpdesk does not have it by default.
- **Categories** are `HD Ticket Type` records: Email, Learning Portal, Login and Accounts, Network and Wi-Fi and Software and Licences. The default types Question, Bug and Incident are disabled.
- **Campus Ticket History** is a new DocType that holds one row for each status change.

To add In Progress by hand in another Helpdesk, create an `HD Ticket Status` named `In Progress` with the category `Open`. These manual steps were not tested, because the app adds the status itself.

## How status and history stay consistent

React asks Python to change a status. Python checks the rules, then makes one call to `change_status` in `frappe/campus_helpdesk/campus_helpdesk/api.py`. That function:

1. locks the ticket
2. checks that its status is still the one Python saw
3. saves the new status and the resolution note
4. adds the history row

Steps 3 and 4 are in one database transaction. Frappe commits it only when the whole request succeeds. If either write fails, both are undone and React shows an error.

The lock and step 2 cover two people acting at once. The second request is refused with a 409 and nothing is saved twice.

The history covers changes made through this application, as the brief asks. A status changed directly inside Helpdesk is not added to it.

## Manual verification checklist

Use http://localhost:5173 unless a step says otherwise.

1. **Required fields.** Choose New ticket and submit the empty form. Each field shows an error from Python.
2. **Email format.** Fill in the form with the email `asha@`. Only the email field shows an error.
3. **Create.** Correct the email and submit. The ticket opens with status Open and is first in the list.
4. **Filter.** Choose status Open and the category you used. The ticket is listed. Choose status Resolved and it is not.
5. **In Progress.** Open the ticket and choose Start progress. The status changes and the history shows Open to In Progress with a time.
6. **Blank note.** Choose Resolve ticket with an empty note, then with only spaces. Both are refused and the ticket stays In Progress.
7. **Resolve.** Enter a note and resolve the ticket. The history shows In Progress to Resolved with the note.
8. **Persisted history.** Reload the page and open the ticket again. Its status and both history rows are still there. They are also in Frappe at http://helpdesk.localhost:8000/app/campus-ticket-history.
9. **Invalid transition.** React offers only the next valid status, so use http://localhost:8001/docs. Create a ticket there or note the ID of an Open one. In `POST /api/tickets/{ticket_id}/status`, send `{"status": "Resolved", "note": "Fixed"}`. The answer is 409 and the ticket stays Open.
10. **Failed write.** With a ticket In Progress, run this from `frappe/` to make history writes fail:

    ```
    docker compose exec frappe bash /workspace/bench.sh failure_check.enable
    ```

    Try to resolve the ticket. An error appears, the status stays In Progress and the history has no new row. Turn it off again:

    ```
    docker compose exec frappe bash /workspace/bench.sh failure_check.disable
    ```

11. **Only Python is called.** Open the browser's Network tab and use the app. Every ticket request goes to `/api/...`, which Vite passes to Python on port 8001. None goes to Frappe on port 8000.

## Stop

Press Ctrl+C in the React and Python terminals. In `frappe/`, run `docker compose stop`. The tickets are kept for the next `docker compose up -d`.
