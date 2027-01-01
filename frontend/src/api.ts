// Every request goes to the Python API. React never calls Frappe.

export const STATUSES = ["Open", "In Progress", "Resolved"];

export type TicketSummary = {
  id: string;
  title: string;
  category: string | null;
  status: string;
  requester_email: string | null;
  created_at: string;
};

export type Ticket = TicketSummary & {
  description: string;
  resolution_note: string | null;
  next_status: string | null;
};

export type HistoryEntry = {
  from_status: string;
  to_status: string;
  note: string | null;
  changed_at: string;
};

export type TicketPage = { items: TicketSummary[]; page: number; has_more: boolean };

export type NewTicket = {
  title: string;
  description: string;
  category: string;
  requester_email: string;
};

export class ApiError extends Error {
  status: number;
  fields: Record<string, string>;

  constructor(message: string, status: number, fields: Record<string, string> = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
  }
}

async function request<T>(path: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      method: body === undefined ? "GET" : "POST",
      headers: body === undefined ? {} : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError("The helpdesk cannot be reached. Check your connection.", 0);
  }

  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    const message = data?.message ?? "The Python API is not answering. Check that it is running.";
    throw new ApiError(message, response.status, data?.fields);
  }
  return data as T;
}

export const getCategories = () => request<string[]>("/categories");

export function getTickets(status: string, category: string, page: number) {
  const query = new URLSearchParams({ page: String(page) });
  if (status) query.set("status", status);
  if (category) query.set("category", category);
  return request<TicketPage>(`/tickets?${query}`);
}

export const getTicket = (id: string) => request<Ticket>(`/tickets/${id}`);

export const getHistory = (id: string) => request<HistoryEntry[]>(`/tickets/${id}/history`);

export const createTicket = (ticket: NewTicket) => request<Ticket>("/tickets", ticket);

export const changeStatus = (id: string, status: string, note: string) =>
  request<Ticket>(`/tickets/${id}/status`, { status, note });
