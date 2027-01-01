import { useEffect, useState } from "react";

function List({ kind, title, api, auth, onError }) {
  const [items, setItems] = useState([]);
  const load = () => api.get(`/lookups/${kind}`, auth).then((r) => setItems(r.data)).catch(onError);
  useEffect(() => {
    load();
  }, []);

  function add(event) {
    event.preventDefault();
    const form = event.target;
    api.post(`/lookups/${kind}`, { name: form.name.value }, auth)
      .then(() => { form.reset(); load(); })
      .catch(onError);
  }

  return (
    <section className="card">
      <h3>{title}</h3>
      <form className="article-form" onSubmit={add}>
        <input name="name" aria-label={`New name for ${title}`} placeholder="Name" minLength="2" maxLength="60" required />
        <button>Add</button>
      </form>
      {items.map((i) => (
        <div className="user" key={i.id}>
          <span>{i.name}</span>
          <button className="link" onClick={() => api.delete(`/lookups/${kind}/${i.id}`, auth).then(load).catch(onError)}>Remove</button>
        </div>
      ))}
    </section>
  );
}

export default function Lookups(props) {
  return (
    <div className="charts">
      <List kind="departments" title="Departments" {...props} />
      <List kind="teams" title="Support teams" {...props} />
      <List kind="categories" title="Categories" {...props} />
    </div>
  );
}
