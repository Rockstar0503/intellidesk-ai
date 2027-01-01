import { useEffect, useState } from "react";

export default function Users({ api, auth, onError }) {
  const [users, setUsers] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [teams, setTeams] = useState([]);

  const load = () => api.get("/users", auth).then((r) => setUsers(r.data)).catch(onError);
  const loadLookups = () => {
    api.get("/lookups/departments", auth).then((r) => setDepartments(r.data)).catch(onError);
    api.get("/lookups/teams", auth).then((r) => setTeams(r.data)).catch(onError);
  };
  useEffect(() => {
    load();
    loadLookups();
  }, []);

  const change = (id, path, body) =>
    api.patch(`/users/${id}/${path}`, body, auth).then(load).catch(onError);

  // Department and team are saved together
  const move = (u, field, value) =>
    change(u.id, "membership", {
      department_id: u.department_id, team_id: u.team_id, [field]: value ? Number(value) : null,
    });

  const picker = (u, field, label, items) => (
    <select aria-label={`${label} of ${u.name}`} value={u[field] ?? ""} onFocus={loadLookups}
      onChange={(e) => move(u, field, e.target.value)}>
      <option value="">No {label}</option>
      {items.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}
    </select>
  );

  return (
    <section className="card">
      <h2>Users ({users.length})</h2>
      {users.map((u) => (
        <div className="user" key={u.id}>
          <div><b>{u.name}</b><br /><small>{u.email}</small></div>
          {u.role === "admin" ? <span>Admin</span> : (
            <div className="pickers">
              <select aria-label={`Role of ${u.name}`} value={u.role} onChange={(e) => change(u.id, "role", { role: e.target.value })}>
                <option value="employee">Employee</option>
                <option value="engineer">Engineer</option>
                <option value="team_lead">Team Lead</option>
              </select>
              {picker(u, "department_id", "department", departments)}
              {picker(u, "team_id", "team", teams)}
            </div>
          )}
        </div>
      ))}
    </section>
  );
}
