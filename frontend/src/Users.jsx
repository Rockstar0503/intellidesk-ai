import { useEffect, useState } from "react";

export default function Users({ api, auth, onError }) {
  const [users, setUsers] = useState([]);

  const load = () => api.get("/users", auth).then((r) => setUsers(r.data)).catch(onError);
  useEffect(() => {
    load();
  }, []);

  const setRole = (id, role) =>
    api.patch(`/users/${id}/role`, { role }, auth).then(load).catch(onError);

  return (
    <section className="card">
      <h2>Users ({users.length})</h2>
      {users.map((u) => (
        <div className="user" key={u.id}>
          <div><b>{u.name}</b><br /><small>{u.email}</small></div>
          {u.role === "admin" ? (
            <span>Admin</span>
          ) : (
            <select aria-label={`Role of ${u.name}`} value={u.role} onChange={(e) => setRole(u.id, e.target.value)}>
              <option value="employee">Employee</option>
              <option value="engineer">Engineer</option>
            </select>
          )}
        </div>
      ))}
    </section>
  );
}
