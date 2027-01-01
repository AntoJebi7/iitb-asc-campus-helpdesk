# AI usage

I used Claude Code for this project. It wrote most of the code and ran most of the checks. I made the decisions, tested the result and can explain it.

## 1. Programming: saving the status and its history together

**Problem.** If the status is saved and the history write then fails, the two disagree. Claude Code gave me three options: two separate API calls, Frappe's built-in change log or a small Frappe app. It suggested the app.

**Prompt.** My message confirming the choice:

> Small Frappe app: status and history must save together or not at all. The built-in log mixes in other field changes.

A second AI assistant, Claude in chat, explained the options to me and helped me word this. I then confirmed the choice.

**Accepted.** One function that saves the status and adds the history row in a single database transaction.

**Rejected.** Two separate calls, because a failure between them leaves a resolved ticket with no history. The built-in log, because it also records every other field change.

**How I verified it.** Claude Code tested it first. I repeated this myself on ticket 0008. I made history writes fail and tried to resolve the ticket. The app showed "Frappe could not save the change. The ticket was not changed." and the ticket stayed In Progress. After I turned the failure off, the ticket resolved and its history had exactly two lines. A blank note was also refused.

**Code.** `change_status` in `frappe/campus_helpdesk/campus_helpdesk/api.py`. The failure test is `failure_check.py` in the same folder. The steps are in the README checklist, step 10.

## 2. Documentation: explaining the project from zero

**Problem.** I have to explain this project, but I could not follow Claude Code's first explanations.

**Prompt.** Translated from Tamil and shortened:

> I don't understand this at all. What have we done from zero until now? Why did we do it? Put all of it together in a context document in the repo and push it.

I also wanted the document as a handover for the next AI session.

**Rejected.** The first explanations. They were long technical lists.

**Accepted.** `docs/CONTEXT.md`, which starts with a simple part that compares the three parts of the app to a college office.

**Changed.** I read the document and compared its requirements table with the feature table in the assignment. The features and the status order matched, but two things were missing:

- "What was tested" did not say that I had also tested a wrong email in the app and Open straight to Resolved in Postman. That request returned 409 on ticket 0009.
- The requirements table had no row for `AI_USAGE.md`.

Claude in chat pointed these out and I checked them myself. Claude Code then fixed both.

**How my judgment changed the outcome.** I rejected the technical lists and asked for the full context from zero. That is why `docs/CONTEXT.md` exists and starts with a simple part.

**Document.** `docs/CONTEXT.md`
