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

`frappe/init.sh` checks these commits and stops if a download does not match. The Python packages are pinned in `backend/requirements.txt`.

## Status

In development. The Frappe setup and the Python API work. The interface, setup guide and manual verification checklist are next.
