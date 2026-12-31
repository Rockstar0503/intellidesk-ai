import { useState } from "react";

export default function TicketExtra({ ticket, api, auth, isEngineer, onError }) {
  const [view, setView] = useState("");
  const [items, setItems] = useState([]);
  const url = (kind) => `/tickets/${ticket.id}/${kind}`;

  const open = (kind) =>
    api.get(url(kind), auth).then((r) => { setItems(r.data); setView(kind); }).catch(onError);
  const toggle = (kind) => (view === kind ? setView("") : open(kind));

  function addNote(event) {
    event.preventDefault();
    const form = event.target;
    api.post(url("notes"), { text: form.text.value }, auth)
      .then(() => { form.reset(); open("notes"); })
      .catch(onError);
  }

  return (
    <div className="extra">
      <button className="link" onClick={() => toggle("history")}>History</button>
      {isEngineer && <button className="link" onClick={() => toggle("notes")}>Internal notes</button>}
      {view && items.length === 0 && <p>Nothing here yet.</p>}
      {view && items.map((i) => (
        <p key={i.id}>
          <b>{i.author_name}:</b> {i.text}{" "}
          <small>{new Date(i.created_at + "Z").toLocaleString()}</small>
        </p>
      ))}
      {view === "notes" && (
        <form onSubmit={addNote}>
          <input name="text" aria-label="Internal note" placeholder="Note for engineers only" required />
          <button>Save note</button>
        </form>
      )}
    </div>
  );
}
