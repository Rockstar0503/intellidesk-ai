import { useEffect, useState } from "react";

export default function Notifications({ api, auth, onNew }) {
  const [items, setItems] = useState([]);
  const [open, setOpen] = useState(false);
  const unread = items.filter((n) => !n.is_read).length;

  const load = () => api.get("/notifications", auth).then((r) => setItems(r.data)).catch(() => {});

  // Ask the backend for news every 10 seconds
  useEffect(() => {
    load();
    const timer = setInterval(load, 10000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    if (unread) onNew();
  }, [unread]);

  function toggle() {
    if (open && unread) api.post("/notifications/read", null, auth).then(load);
    setOpen(!open);
  }

  return (
    <div className="bell">
      <button onClick={toggle}>🔔 Notifications {unread > 0 && <em>{unread}</em>}</button>
      {open && (
        <div className="panel">
          <div className="panel-head">
            <b>Notifications</b>
            <button onClick={toggle} aria-label="Close notifications">✕</button>
          </div>
          <ul>
            {items.length === 0 && <li>No notifications yet.</li>}
            {items.map((n) => (
              <li key={n.id} className={n.is_read ? "" : "unread"}>
                {n.text}
                <small>{new Date(n.created_at + "Z").toLocaleString()}</small>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
