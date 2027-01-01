import { useState, type FormEvent } from "react";
import { ApiError, createTicket, type Ticket } from "./api";

type Props = {
  categories: string[];
  onCreated: (ticket: Ticket) => void;
  onClose: () => void;
};

const EMPTY = { title: "", description: "", category: "", requester_email: "" };

export default function NewTicketForm({ categories, onCreated, onClose }: Props) {
  const [values, setValues] = useState(EMPTY);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [message, setMessage] = useState("");
  const [saving, setSaving] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setErrors({});
    setMessage("");
    try {
      onCreated(await createTicket(values));
    } catch (problem) {
      const error = problem as ApiError;
      setErrors(error.fields);
      setMessage(error.message);
      setSaving(false);
    }
  }

  // The properties shared by every field, including the error from Python.
  const field = (name: keyof typeof EMPTY) => ({
    id: name,
    value: values[name],
    "aria-invalid": name in errors,
    "aria-describedby": name in errors ? `${name}-error` : undefined,
    onChange: (event: { target: { value: string } }) =>
      setValues({ ...values, [name]: event.target.value }),
  });

  const problem = (name: keyof typeof EMPTY) =>
    errors[name] && (
      <p className="field-error" id={`${name}-error`}>
        {errors[name]}
      </p>
    );

  // noValidate turns off the browser's own checks, so Python decides what is valid.
  return (
    <form className="form" onSubmit={submit} noValidate>
      <div className="panel-head">
        <h2>New ticket</h2>
        <button type="button" className="button" onClick={onClose}>
          Close
        </button>
      </div>

      {message && (
        <p className="alert" role="alert">
          {message}
        </p>
      )}

      <div className="field">
        <label htmlFor="title">Title</label>
        <input {...field("title")} />
        {problem("title")}
      </div>
      <div className="field">
        <label htmlFor="description">What is wrong?</label>
        <textarea rows={5} {...field("description")} />
        {problem("description")}
      </div>
      <div className="field">
        <label htmlFor="category">Category</label>
        <select {...field("category")}>
          <option value="">Choose a category</option>
          {categories.map((category) => (
            <option key={category}>{category}</option>
          ))}
        </select>
        {problem("category")}
      </div>
      <div className="field">
        <label htmlFor="requester_email">Your email</label>
        <input type="email" autoComplete="email" {...field("requester_email")} />
        {problem("requester_email")}
      </div>

      <button className="button primary" disabled={saving}>
        {saving ? "Creating" : "Create ticket"}
      </button>
    </form>
  );
}
