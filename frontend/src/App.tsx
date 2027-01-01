import { useEffect, useState } from "react";
import { ApiError, getCategories, getTickets, type Ticket, type TicketPage } from "./api";
import NewTicketForm from "./NewTicketForm";
import TicketDetails from "./TicketDetails";
import TicketList from "./TicketList";

// What the right side shows: nothing, the form or one ticket.
type Panel = { kind: "none" } | { kind: "new" } | { kind: "ticket"; id: string };

export default function App() {
  const [categories, setCategories] = useState<string[]>([]);
  const [status, setStatus] = useState("");
  const [category, setCategory] = useState("");
  const [page, setPage] = useState(1);
  const [tickets, setTickets] = useState<TicketPage | null>(null);
  const [error, setError] = useState("");
  const [panel, setPanel] = useState<Panel>({ kind: "none" });
  // Increasing this number loads the list again.
  const [reload, setReload] = useState(0);

  useEffect(() => {
    getCategories().then(setCategories, () => setCategories([]));
  }, [reload]);

  useEffect(() => {
    // Ignore an answer that arrives after the filters have changed again.
    let current = true;
    getTickets(status, category, page).then(
      (result) => {
        if (!current) return;
        setTickets(result);
        setError("");
      },
      (problem: ApiError) => current && setError(problem.message),
    );
    return () => {
      current = false;
    };
  }, [status, category, page, reload]);

  const refresh = () => setReload((count) => count + 1);

  function showCreated(ticket: Ticket) {
    // Clear the filters so the new ticket is at the top of the list.
    setStatus("");
    setCategory("");
    setPage(1);
    refresh();
    setPanel({ kind: "ticket", id: ticket.id });
  }

  const close = () => setPanel({ kind: "none" });

  return (
    <div className="app" data-panel={panel.kind === "none" ? "closed" : "open"}>
      <header className="topbar">
        <h1>Campus Helpdesk</h1>
        <button className="button primary" onClick={() => setPanel({ kind: "new" })}>
          New ticket
        </button>
      </header>

      <main className="layout">
        <TicketList
          categories={categories}
          status={status}
          category={category}
          tickets={tickets}
          error={error}
          selectedId={panel.kind === "ticket" ? panel.id : null}
          onStatus={(value) => {
            setStatus(value);
            setPage(1);
          }}
          onCategory={(value) => {
            setCategory(value);
            setPage(1);
          }}
          onPage={setPage}
          onSelect={(id) => setPanel({ kind: "ticket", id })}
          onRetry={refresh}
        />

        <section className="panel" aria-label="Ticket">
          {panel.kind === "none" && (
            <p className="hint">Choose a ticket to see its details and history.</p>
          )}
          {panel.kind === "new" && (
            <NewTicketForm categories={categories} onCreated={showCreated} onClose={close} />
          )}
          {panel.kind === "ticket" && (
            <TicketDetails key={panel.id} id={panel.id} onChanged={refresh} onClose={close} />
          )}
        </section>
      </main>
    </div>
  );
}
