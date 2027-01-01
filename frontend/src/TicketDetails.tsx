import { useEffect, useState, type FormEvent } from "react";
import {
  ApiError,
  changeStatus,
  getHistory,
  getTicket,
  type HistoryEntry,
  type Ticket,
} from "./api";
import { formatTime } from "./formatTime";
import StatusBadge from "./StatusBadge";

type Props = { id: string; onChanged: () => void; onClose: () => void };

export default function TicketDetails({ id, onChanged, onClose }: Props) {
  const [ticket, setTicket] = useState<Ticket | null>(null);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function load() {
    const [nextTicket, nextHistory] = await Promise.all([getTicket(id), getHistory(id)]);
    setTicket(nextTicket);
    setHistory(nextHistory);
  }

  useEffect(() => {
    load().catch((problem: ApiError) => setError(problem.message));
  }, [id]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!ticket?.next_status) return;
    setSaving(true);
    setError("");
    try {
      await changeStatus(id, ticket.next_status, note);
      setNote("");
    } catch (problem) {
      setError((problem as ApiError).message);
    }
    // Load again after a failure too, so the page shows what Frappe really holds.
    await load().catch((problem: ApiError) => setError(problem.message));
    onChanged();
    setSaving(false);
  }

  const resolving = ticket?.next_status === "Resolved";

  return (
    <article>
      <div className="panel-head">
        <h2>{ticket?.title ?? `Ticket ${id}`}</h2>
        <button className="button" onClick={onClose}>
          Close
        </button>
      </div>

      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}
      {!ticket && !error && <p className="hint">Loading ticket</p>}

      {ticket && (
        <>
          <dl className="facts">
            <div>
              <dt>Status</dt>
              <dd>
                <StatusBadge status={ticket.status} />
              </dd>
            </div>
            <div>
              <dt>Ticket</dt>
              <dd>{ticket.id}</dd>
            </div>
            <div>
              <dt>Category</dt>
              <dd>{ticket.category ?? "No category"}</dd>
            </div>
            <div>
              <dt>Requester</dt>
              <dd>{ticket.requester_email}</dd>
            </div>
            <div>
              <dt>Created</dt>
              <dd>{formatTime(ticket.created_at)}</dd>
            </div>
          </dl>

          <h3>Description</h3>
          <p className="text">{ticket.description}</p>

          {ticket.next_status && (
            <form className="action" onSubmit={submit}>
              {resolving && (
                <div className="field">
                  <label htmlFor="note">Resolution note</label>
                  <textarea
                    id="note"
                    rows={3}
                    value={note}
                    onChange={(event) => setNote(event.target.value)}
                  />
                </div>
              )}
              <button className="button primary" disabled={saving}>
                {saving ? "Saving" : resolving ? "Resolve ticket" : "Start progress"}
              </button>
            </form>
          )}

          <h3>History</h3>
          {history.length === 0 ? (
            <p className="text">No status changes yet.</p>
          ) : (
            <ol className="history">
              {history.map((entry) => (
                <li key={entry.changed_at}>
                  <p>
                    <strong>
                      {entry.from_status} to {entry.to_status}
                    </strong>
                    <time dateTime={entry.changed_at}>{formatTime(entry.changed_at)}</time>
                  </p>
                  {entry.note && <p className="text">{entry.note}</p>}
                </li>
              ))}
            </ol>
          )}
        </>
      )}
    </article>
  );
}
