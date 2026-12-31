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

  return (
    <main>
      <h1>IntelliDesk AI</h1>
      {error && <p role="alert">{error}</p>}
      {!user ? (
        <form key="auth" onSubmit={(e) => submit(e, signIn)}>
          {isNew && <input name="name" placeholder="Name" minLength="2" required />}
          <input name="email" type="email" placeholder="Email" required />
          <input name="password" type="password" placeholder="Password (8+ characters)" minLength="8" required />
          <button>{isNew ? "Create account" : "Log in"}</button>
          <button type="button" onClick={() => setIsNew(!isNew)}>
            {isNew ? "I have an account" : "I am new here"}
          </button>
        </form>
      ) : (
        <>
          <p>Signed in as {user.name} ({user.role})</p>
          <button onClick={() => { setUser(null); setTickets([]); }}>Log out</button>
          <form key="ticket" onSubmit={(e) => submit(e, addTicket)}>
            <input name="title" placeholder="What is the problem?" minLength="3" required />
            <textarea name="description" placeholder="Describe it" minLength="10" required />
            <button>Create ticket</button>
          </form>
          {tickets.length === 0 && <p>No tickets yet. Create your first one above.</p>}
          {tickets.map((t) => (
            <article key={t.id}>
              <h2>#{t.id} {t.title}</h2>
              <p>{t.description}</p>
              <strong>{t.status}</strong>
            </article>
          ))}
        </>
      )}
    </main>
  );
}
