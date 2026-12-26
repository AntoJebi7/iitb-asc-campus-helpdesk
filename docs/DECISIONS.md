# Decisions

One entry per decision: the question, the options, the choice and Anto's reason.

## Decided

None yet.

## Waiting for Anto

### 1. Which Frappe and Helpdesk versions to run

The official Docker script installs whatever is newest that day, so two people can get different code.

- **A. Pin the version 15 line:** Frappe v15.132.1 and Helpdesk v15.3.1. The official script also uses Frappe 15.
- **B. Pin the version 16 line:** Frappe v16.68.0 and Helpdesk v16.4.0. Newer, but it needs Python 3.14 and Node 24.
- **C. Keep the official script as it is:** least work, but the versions can change between setups.

Suggested by the AI: A.

### 2. How to save the status and its history together

To be explained and decided before the Frappe extension is built.
