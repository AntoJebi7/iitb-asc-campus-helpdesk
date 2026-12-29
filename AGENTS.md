# Read this before any work

These rules apply to every AI agent and every account that works in this repository.

## Start here, in this order

1. Read this file in full.
2. Read `docs/CONTEXT.md` in full: the whole project from zero, how to work with Anto and what is left.
3. Read `docs/HANDOFF.md`: what is done, what is next and what is blocked.
4. Read `docs/DECISIONS.md`: what is decided and what still needs Anto's answer.
5. Read `README.md`.
6. Run `git pull`, `git log --oneline -15` and `git status`. If they disagree with the handoff, trust the code and correct the handoff first.
7. Tell Anto in two or three sentences where the work stopped and what you will do next. Only then start.

Do not write code before finishing these steps. If something is unclear, ask.

## The assignment

A small campus helpdesk for the Software Developer Internship at the Application Software Centre, IIT Bombay.

React in the browser -> Python API -> Frappe Helpdesk

| Feature | Required behaviour |
|---|---|
| Create | Title, description, category and requester email. Python checks required fields and email format. Saved as an HD Ticket with status Open. |
| Browse | Newest first, filter by status and category, show details. Category maps to the Frappe ticket type. |
| Resolve | Open to In Progress to Resolved. In Progress is configured in Frappe. Python rejects invalid moves and a blank resolution note. |
| History | Each status change made in the app, its time and any resolution note. Stored in Frappe and consistent with the ticket status if a write fails. |

To submit: source code, Frappe configuration, sample data loader, example environment file, `README.md` with exact versions, setup commands, a manual checklist and a note on consistency. Also `AI_USAGE.md` with two true examples. The setup must work from a fresh clone.

Out of scope: login, email notifications, SLA configuration, public deployment and a separate PostgreSQL database.

## Rules

**Decisions**
- Anto makes the design decisions. Explain the problem, the options and their costs in simple words, then ask. Build only after the answer.
- After each part, explain how it works and where the code is, so Anto can explain it in the demo.
- Record the decision in `docs/DECISIONS.md` on the same day.

**Honesty**
- `AI_USAGE.md` holds only things that really happened. Anto approves each entry before it is written.
- Record a version, command or result only after running it.

**Code**
- React calls only the Python API. Frappe credentials never reach the browser.
- Fictional data only. Never commit keys, passwords or `.env` files.
- Keep it as small as the brief needs. Comments explain why, not what.

**Talking to Anto**
- Reply in simple English, even when Anto writes in Tamil. One small step at a time, with an everyday example.
- Work in one session. Do not hand the work to helper agents.

**Writing**
- No comma before "and" or "or". No em dashes or other long dashes.
- Plain short sentences. No hype words, emoji or filler.

**Git**
- Work on `main`. Small commits with one purpose each, written as `type(scope): summary`. No AI attribution trailer.
- Check the diff before each commit. Never force push.
- Only Anto decides when the repository becomes public.

## Before you stop

Update `docs/HANDOFF.md` and the progress tables in `docs/CONTEXT.md` after every finished part and before ending a session. Commit it with the work and push, so the next agent sees the same state.
