# Decisions

One entry per decision: the question, the options, the choice and Anto's reason.

## 1. Which Frappe and Helpdesk versions to run

The official Docker script installs whatever is newest that day, so two people can get different code.

- **A. Pin the version 15 line:** Frappe v15.132.1 and Helpdesk v15.3.1. The official script also uses Frappe 15.
- **B. Pin the version 16 line:** Frappe v16.68.0 and Helpdesk v16.4.0. Newer, but it needs Python 3.14 and Node 24.
- **C. Keep the official script as it is:** least work, but the versions can change between setups.

Suggested by the AI: A.

**Anto chose A on 26 December 2026.** Reason: Helpdesk and Frappe have matching version-15 branches, so the setup is easier to reproduce than develop.

## 2. How to save the status and its history together

If the status is saved and the history write then fails, the two disagree. The assignment does not allow that.

- **A. Two separate API calls:** easiest, but a failure in between leaves them inconsistent.
- **B. Frappe's built-in change log:** saved together with the ticket, but it mixes in every other field change and the note is not stored as part of each status step.
- **C. Small Frappe app:** one call saves both in one transaction. It means writing and explaining a little Frappe code.

Suggested by the AI: C.

**Anto chose C on 26 December 2026.** Reason: status and history must save together or not at all. The built-in log mixes in other field changes. Anto also discussed the options with a second AI assistant (Claude in chat) before confirming this choice.

## 3. Which Python framework to use for the API

- **A. FastAPI:** checks the fields and email format for us and creates a test page at `/docs`.
- **B. Flask:** small and well known, but the checks are written by hand or need extra packages.
- **C. Django REST Framework:** complete, but it brings a database layer that this project does not use.

Suggested by the AI: A.

**Anto chose A on 26 December 2026.** Reason: it checks required fields and email format. Its docs page can also show rejected requests in the demo.

## 4. React interface

- **Layout:** the list and the ticket side by side or separate pages.
- **Language:** JavaScript has less syntax to explain. TypeScript catches wrong field names early.

**Anto chose TypeScript on 1 January 2027** and asked for the recommended layout, which is the list and the ticket side by side. A status change then shows in both places at once. Reason for TypeScript: Anto already uses it at work with Next.js and NestJS and can read and explain the code.
