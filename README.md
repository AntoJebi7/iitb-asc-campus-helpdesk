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

## Status

In development. Versions, setup commands and the manual verification checklist will be added as each part is built and checked.
