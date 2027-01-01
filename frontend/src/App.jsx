import { useEffect, useState } from "react";
import axios from "axios";
import Users from "./Users";
import Lookups from "./Lookups";
import CategorySelect from "./CategorySelect";
import ResetPassword from "./ResetPassword";
import Attachments from "./Attachments";
import Notifications from "./Notifications";
import TicketExtra from "./TicketExtra";
import Dashboard from "./Dashboard";
import Articles from "./Articles";
import "./App.css";

const api = axios.create({ baseURL: "http://localhost:8000" });
const message = (e) =>
  typeof e.response?.data?.detail === "string"
    ? e.response.data.detail
    : "Check your details and that the backend is running.";

export default function App() {
  const [user, setUser] = useState(null);
  const [isNew, setIsNew] = useState(false);
  const [forgot, setForgot] = useState(false);
  const [notice, setNotice] = useState("");
  const [role, setRole] = useState("employee");
  const [showPassword, setShowPassword] = useState(false);
  const [tickets, setTickets] = useState([]);
  const [search, setSearch] = useState("");
  const [engineers, setEngineers] = useState([]);
  const [filter, setFilter] = useState("All");
  const [ideas, setIdeas] = useState({});
  const [busy, setBusy] = useState(null);
  const [error, setError] = useState("");
  const auth = { headers: { Authorization: `Bearer ${user?.token}` } };
  const isStaff = ["engineer", "team_lead"].includes(user?.role);

  const load = () =>
    api.get("/tickets", auth).then((r) => setTickets(r.data)).catch((e) => setError(message(e)));

  useEffect(() => {
    if (user) load();
    if (isStaff)
      api.get("/tickets/engineers", auth).then((r) => setEngineers(r.data)).catch((e) => setError(message(e)));
  }, [user]);

  async function submit(event, action) {
    event.preventDefault();
    setNotice("");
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
    await api.post("/tickets", { ...data, category_id: data.category_id ? Number(data.category_id) : null }, auth);
    await load();
  };
  const act = (request) =>
    request.then(load).catch((e) => setError(message(e)));
  const assign = (t, change) =>
    act(api.patch(`/tickets/${t.id}/assignment`, { engineer_id: t.assignee_id, priority: t.priority, ...change }, auth));
  const nextSteps = (status) =>
    (isStaff
      ? { New: [["Start work", "In Progress"]], "In Progress": [["Ask user", "Waiting for User"], ["Mark resolved", "Resolved"]], "Waiting for User": [["Resume work", "In Progress"]], ...(user.role === "team_lead" && { Resolved: [["Close ticket", "Closed"]] }) }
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
    api.post("/auth/logout", null, auth).catch(() => {});
    setIdeas({});
    setUser(null);
    setTickets([]);
    setSearch("");
    setShowPassword(false);
    setFilter("All");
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
          <ul className="features">
            <li>🎫 Report a problem in seconds</li>
            <li>📍 Track every step to the fix</li>
            <li>✨ AI suggestions for engineers</li>
          </ul>
        </section>
        {forgot ? <ResetPassword api={api} message={message} onBack={() => setForgot(false)} onDone={(text) => { setForgot(false); setNotice(text); }} /> :
        <form className="card" onSubmit={(e) => submit(e, signIn)}>
          <h2>{isNew ? "Create your account" : "Welcome back"}</h2>
          {notice && <div className="toast ok" role="status"><i>✓</i><span>{notice}</span></div>}
          {alert}
          {isNew && <label>Name<input name="name" minLength="2" required /></label>}
          {isNew && (
            <label>I am an
              <select name="role" value={role} onChange={(e) => setRole(e.target.value)}>
                <option value="employee">Employee</option>
                <option value="engineer">Engineer</option>
              </select>
            </label>
          )}
          {isNew && role === "engineer" && (
            <label>Staff code<input name="staff_code" type="password" required /></label>
          )}
          <label>Email<input name="email" type="email" required /></label>
          <label>Password
            <span className="password">
              <input name="password" type={showPassword ? "text" : "password"} minLength="8" required />
              <button type="button" className="eye" onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? "Hide password" : "Show password"}>
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" />
                  <circle cx="12" cy="12" r="3" />
                  {!showPassword && <path d="M4 4l16 16" />}
                </svg>
              </button>
            </span>
          </label>
          <button>{isNew ? "Create account" : "Log in"}</button>
          <div className="links">
          <button type="button" className="link" onClick={() => { setIsNew(!isNew); setError(""); }}>
            {isNew ? "I already have an account" : "I am new here"}
          </button>
          {!isNew && <button type="button" className="link" onClick={() => { setForgot(true); setError(""); }}>Forgot password?</button>}
          </div>
        </form>}
      </div>
    );
  }

  const steps = ["New", "In Progress", "Waiting for User", "Resolved", "Closed"];
  const slug = (status) => status.replaceAll(" ", "-").toLowerCase();
  const count = (status) =>
    status === "All" ? tickets.length : tickets.filter((t) => t.status === status).length;
  const shown = tickets.filter(
    (t) =>
      (filter === "All" || t.status === filter) &&
      `${t.title} ${t.description}`.toLowerCase().includes(search.toLowerCase())
  );
  const icons = { All: "🗂️", New: "🆕", "In Progress": "🛠️", "Waiting for User": "⏳", Resolved: "✅", Closed: "🔒" };

  return (
    <div className="shell">
      <aside>
        <p className="brand">IntelliDesk AI</p>
        <nav>
          {["All", ...steps].map((s) => (
            <button key={s} className={filter === s ? "active" : ""} onClick={() => setFilter(s)}>
              <span>{icons[s]} {s}</span><em>{count(s)}</em>
            </button>
          ))}
        </nav>
        <div className="me">
          <span className="avatar">{user.name[0].toUpperCase()}</span>
          <div>{user.name}<small>{user.role}</small></div>
          <button onClick={logout}>Log out</button>
        </div>
      </aside>
      <main>
        <div className="hero">
          <Notifications api={api} auth={auth} onNew={load} />
          <h1>Hello, {user.name} 👋</h1>
          <p>{isStaff ? "Here is the support queue." : "Tell us what is wrong and follow the fix here."}</p>
        </div>
        <div className="stats">
          {steps.map((s) => (
            <div key={s} className={slug(s)}><span>{icons[s]}</span><strong>{count(s)}</strong>{s}</div>
          ))}
        </div>
        {alert}
        {user.role !== "employee" && <Dashboard api={api} auth={auth} version={tickets} onError={(e) => setError(message(e))} />}
        {user.role === "admin" && <Users api={api} auth={auth} onError={(e) => setError(message(e))} />}
        {user.role === "admin" && <Articles api={api} auth={auth} onError={(e) => setError(message(e))} />}
        {user.role === "admin" && <Lookups api={api} auth={auth} onError={(e) => setError(message(e))} />}
        {user.role !== "admin" && <div className="columns">
          <form className="card" onSubmit={(e) => submit(e, addTicket)}>
            <h2>Report a problem</h2>
            <label>Title<input name="title" placeholder="VPN is not connecting" minLength="3" required /></label>
            <label>Description<textarea name="description" rows="5" placeholder="What happened, and when?" minLength="10" required /></label>
            <CategorySelect api={api} auth={auth} />
            <button>Create ticket</button>
          </form>
          <section>
            <h2>{filter} tickets</h2>
            <input aria-label="Search tickets" placeholder="🔍 Search tickets" value={search} onChange={(e) => setSearch(e.target.value)} />
            {shown.length === 0 && (
              <p className="empty">{tickets.length ? "No tickets match this view." : "No tickets yet. Report your first problem."}</p>
            )}
            {shown.map((t) => (
              <article key={t.id} className={slug(t.status)}>
                <div className="stub">#{t.id}</div>
                <div className="body">
                  <h3>{t.title}</h3>
                  <p>{t.description}</p>
                  <span className="badge">{t.status}</span>
                  <time>{new Date(t.created_at).toLocaleDateString()}</time>
                  <p className="meta">{t.category ? `${t.category} · ` : ""}{t.priority} priority · {t.assignee_name ? `Assigned to ${t.assignee_name}` : "Not assigned"}</p>
                  {isStaff && t.status !== "Closed" && (
                    <div className="assign">
                      <select aria-label="Assigned engineer" value={t.assignee_id ?? ""}
                        onChange={(e) => assign(t, { engineer_id: e.target.value ? Number(e.target.value) : null })}>
                        <option value="">Not assigned</option>
                        {engineers.map((en) => <option key={en.id} value={en.id}>{en.name}</option>)}
                      </select>
                      <select aria-label="Priority" value={t.priority} onChange={(e) => assign(t, { priority: e.target.value })}>
                        {["Low", "Medium", "High", "Critical"].map((p) => <option key={p}>{p}</option>)}
                      </select>
                    </div>
                  )}
                  <Attachments ticket={t} api={api} auth={auth} canDownload={isStaff} onError={(e) => setError(message(e))} />
                  <TicketExtra key={t.status} ticket={t} api={api} auth={auth} isEngineer={isStaff} onError={(e) => setError(message(e))} />
                  <ol className="track">
                    {steps.map((s, i) => (
                      <li key={s} className={i <= steps.indexOf(t.status) ? "done" : ""}>{s}</li>
                    ))}
                  </ol>
                  <div className="extra">
                    {nextSteps(t.status).map(([label, status]) => (
                      <button key={status} onClick={() => act(api.patch(`/tickets/${t.id}/status`, { status }, auth))}>{label}</button>
                    ))}
                    {isStaff && !ideas[t.id] && (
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
        </div>}
      </main>
    </div>
  );
}
