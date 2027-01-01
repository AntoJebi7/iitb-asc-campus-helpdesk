import { STATUSES, type TicketPage } from "./api";
import { formatTime } from "./formatTime";
import StatusBadge from "./StatusBadge";

type Props = {
  categories: string[];
  status: string;
  category: string;
  tickets: TicketPage | null;
  error: string;
  selectedId: string | null;
  onStatus: (status: string) => void;
  onCategory: (category: string) => void;
  onPage: (page: number) => void;
  onSelect: (id: string) => void;
  onRetry: () => void;
};

export default function TicketList(props: Props) {
  const { tickets, error } = props;
  const filtered = props.status !== "" || props.category !== "";

  return (
    <section className="list" aria-label="Tickets">
      <div className="filters">
        <label>
          Status
          <select value={props.status} onChange={(event) => props.onStatus(event.target.value)}>
            <option value="">All statuses</option>
            {STATUSES.map((status) => (
              <option key={status}>{status}</option>
            ))}
          </select>
        </label>
        <label>
          Category
          <select value={props.category} onChange={(event) => props.onCategory(event.target.value)}>
            <option value="">All categories</option>
            {props.categories.map((category) => (
              <option key={category}>{category}</option>
            ))}
          </select>
        </label>
      </div>

      {error && (
        <div className="alert" role="alert">
          <p>{error}</p>
          <button className="button" onClick={props.onRetry}>
            Try again
          </button>
        </div>
      )}
      {!error && !tickets && <p className="hint">Loading tickets</p>}
      {!error && tickets?.items.length === 0 && (
        <p className="hint">
          {filtered ? "No tickets match these filters." : "No tickets yet. Create the first one."}
        </p>
      )}

      {!error && tickets && tickets.items.length > 0 && (
        <>
          <ul className="rows">
            {tickets.items.map((ticket) => (
              <li key={ticket.id}>
                <button
                  className="row"
                  aria-current={ticket.id === props.selectedId}
                  onClick={() => props.onSelect(ticket.id)}
                >
                  <span className="row-title">{ticket.title}</span>
                  <StatusBadge status={ticket.status} />
                  <span className="row-meta">{ticket.category ?? "No category"}</span>
                  <time className="row-time" dateTime={ticket.created_at}>
                    {formatTime(ticket.created_at)}
                  </time>
                </button>
              </li>
            ))}
          </ul>
          {(tickets.page > 1 || tickets.has_more) && (
            <nav className="pages" aria-label="Pages">
              <button
                className="button"
                disabled={tickets.page === 1}
                onClick={() => props.onPage(tickets.page - 1)}
              >
                Newer
              </button>
              <span>Page {tickets.page}</span>
              <button
                className="button"
                disabled={!tickets.has_more}
                onClick={() => props.onPage(tickets.page + 1)}
              >
                Older
              </button>
            </nav>
          )}
        </>
      )}
    </section>
  );
}
