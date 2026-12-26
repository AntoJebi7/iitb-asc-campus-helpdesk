# AI notes

True notes taken during the work. `AI_USAGE.md` will use two of them after Anto approves the text.

An AI assistant (Claude Code) wrote most of the code and ran the checks below. Anto chose between the options. Before the demo, Anto should repeat each check by hand and note the result here.

## Note 1, programming: saving status and history together

- **Question to the AI:** how to keep the ticket status and its history consistent if a write fails.
- **Options the AI gave:** two separate API calls, Frappe's built-in change log or a small Frappe app. It suggested the app.
- **Anto's choice:** the small app. Status and history must save together or not at all and the built-in log mixes in other field changes.
- **Rejected:** two separate calls, because a failure in between leaves them inconsistent.
- **Checked by the AI:** history writes were made to fail on purpose. The resolve request returned an error, the ticket stayed In Progress and no history row was added. Two resolve requests sent at once gave one success and one refusal.
- **Checked by Anto:** not done yet.
- **Where:** `frappe/campus_helpdesk/campus_helpdesk/api.py` and `failure_check.py`.

## Note 2, other task: a setup that can be reproduced

- **Question to the AI:** which versions to run and how to make the setup repeatable.
- **Options the AI gave:** pin version 15, pin version 16 or keep the official script as it is. It suggested version 15.
- **Anto's choice:** pin version 15, because Helpdesk and Frappe have matching version-15 branches and that is easier to reproduce than develop.
- **Rejected:** the official script unchanged, because it installs whatever is newest that day.
- **Changed after a failure:** the AI's first version of `init.sh` stopped while creating the site, because the newer database client requires TLS. The script now turns that off for the local database and continues from the last finished stage.
- **Checked by Anto:** not done yet.
- **Where:** `frappe/init.sh` and `frappe/docker-compose.yml`.

## Other decisions

- FastAPI over Flask and Django REST Framework. Anto's reason: it checks required fields and email format and its docs page can show rejected requests in the demo.
