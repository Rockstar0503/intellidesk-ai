import { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

const api = axios.create({ baseURL: "http://localhost:8000" });
const message = (e) =>
  typeof e.response?.data?.detail === "string"
    ? e.response.data.detail
    : "Check your details and that the backend is running.";

export default function App() {
  const [user, setUser] = useState(null);
  const [isNew, setIsNew] = useState(false);
  const [tickets, setTickets] = useState([]);
  const [search, setSearch] = useState("");
  const [ideas, setIdeas] = useState({});
  const [busy, setBusy] = useState(null);
  const [error, setError] = useState("");
  const auth = { headers: { Authorization: `Bearer ${user?.token}` } };

  const load = () =>
    api.get("/tickets", auth).then((r) => setTickets(r.data)).catch((e) => setError(message(e)));

  useEffect(() => {
    if (user) load();
  }, [user]);

  async function submit(event, action) {
    event.preventDefault();
    const form = event.target;
    setError("");
    try {
      await action(Object.fromEntries(new FormData(form)));
      form.reset();
    } catch (e) {
      setError(message(e));
    }
  }

  const signIn = async (data) => {
    if (isNew) await api.post("/auth/register", data);
    setUser((await api.post("/auth/login", data)).data);
  };
  const addTicket = async (data) => {
    await api.post("/tickets", data, auth);
    await load();
  };
  const act = (request) =>
    request.then(load).catch((e) => setError(message(e)));
  const nextSteps = (status) =>
    (user.role === "engineer"
      ? { New: [["Start work", "In Progress"]], "In Progress": [["Mark resolved", "Resolved"]] }
      : { Resolved: [["Close ticket", "Closed"], ["Still broken", "In Progress"]] })[status] || [];
  async function suggest(id) {
    setBusy(id);
    setError("");
    try {
      const { data } = await api.post(`/tickets/${id}/suggestion`, null, auth);
      setIdeas((old) => ({ ...old, [id]: data }));
    } catch (e) {
      setError(message(e));
      window.scrollTo(0, 0);
    }
    setBusy(null);
  }
  const logout = () => {
    setIdeas({});
    setUser(null);
    setTickets([]);
    setSearch("");
    setError("");
  };

  const alert = error && <p className="alert" role="alert">{error}</p>;

  if (!user) {
    return (
      <div className="login">
        <section className="intro">
          <p className="brand">IntelliDesk AI</p>
          <h1>IT problems, reported and tracked in one place.</h1>
          <p>Raise a ticket and follow its status until it is fixed.</p>
        </section>
        <form className="card" onSubmit={(e) => submit(e, signIn)}>
          <h2>{isNew ? "Create your account" : "Welcome back"}</h2>
          {alert}
          {isNew && <label>Name<input name="name" minLength="2" required /></label>}
          <label>Email<input name="email" type="email" required /></label>
          <label>Password<input name="password" type="password" minLength="8" required /></label>
          <button>{isNew ? "Create account" : "Log in"}</button>
          <button type="button" className="link" onClick={() => { setIsNew(!isNew); setError(""); }}>
            {isNew ? "I already have an account" : "I am new here"}
          </button>
        </form>
      </div>
    );
  }

  const shown = tickets.filter((t) =>
    `${t.title} ${t.description}`.toLowerCase().includes(search.toLowerCase())
  );
  const newCount = tickets.filter((t) => t.status === "New").length;

  return (
    <>
      <header>
        <p className="brand">IntelliDesk AI</p>
        <span>{user.name} ({user.role})</span>
        <button onClick={logout}>Log out</button>
      </header>
      <main>
        <div className="stats">
          <div><strong>{tickets.length}</strong>Total tickets</div>
          <div><strong>{newCount}</strong>New</div>
          <div><strong>{tickets.length - newCount}</strong>Being handled or done</div>
        </div>
        {alert}
        <div className="columns">
          <form className="card" onSubmit={(e) => submit(e, addTicket)}>
            <h2>Report a problem</h2>
            <label>Title<input name="title" placeholder="VPN is not connecting" minLength="3" required /></label>
            <label>Description<textarea name="description" rows="5" placeholder="What happened, and when?" minLength="10" required /></label>
            <button>Create ticket</button>
          </form>
          <section>
            <h2>Tickets</h2>
            <input aria-label="Search tickets" placeholder="Search tickets" value={search} onChange={(e) => setSearch(e.target.value)} />
            {shown.length === 0 && (
              <p className="empty">{tickets.length ? "No tickets match your search." : "No tickets yet. Report your first problem."}</p>
            )}
            {shown.map((t) => (
              <article key={t.id}>
                <div className="stub">#{t.id}</div>
                <div className="body">
                  <h3>{t.title}</h3>
                  <p>{t.description}</p>
                  <span className="badge">{t.status}</span>
                  <time>{new Date(t.created_at).toLocaleDateString()}</time>
                  <div className="extra">
                    {nextSteps(t.status).map(([label, status]) => (
                      <button key={status} onClick={() => act(api.patch(`/tickets/${t.id}/status`, { status }, auth))}>{label}</button>
                    ))}
                    {user.role === "engineer" && !ideas[t.id] && (
                      <button disabled={busy === t.id} onClick={() => suggest(t.id)}>
                        {busy === t.id ? "Thinking..." : "Get AI suggestion"}
                      </button>
                    )}
                    {ideas[t.id] && (
                      <div className="idea">
                        <b>AI suggestion (check before using)</b>
                        <p>{ideas[t.id].category} · {ideas[t.id].priority} priority · {ideas[t.id].team} team</p>
                        <ul>{ideas[t.id].steps.split("\n").map((s, i) => <li key={i}>{s}</li>)}</ul>
                        <small>Source article: {ideas[t.id].source}</small>
                      </div>
                    )}
                    {t.comments.map((c) => (
                      <p key={c.id}><b>{c.author_name}:</b> {c.text}</p>
                    ))}
                    {t.status !== "Closed" && (
                      <form onSubmit={(e) => submit(e, async (data) => { await api.post(`/tickets/${t.id}/comments`, data, auth); await load(); })}>
                        <input name="text" aria-label="Comment" placeholder="Write a comment" required />
                        <button>Send</button>
                      </form>
                    )}
                  </div>
                </div>
              </article>
            ))}
          </section>
        </div>
      </main>
    </>
  );
}
