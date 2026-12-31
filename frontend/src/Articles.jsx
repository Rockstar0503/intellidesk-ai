import { useEffect, useState } from "react";

export default function Articles({ api, auth, onError }) {
  const [articles, setArticles] = useState([]);
  const [editing, setEditing] = useState(null);

  const load = () => api.get("/articles", auth).then((r) => setArticles(r.data)).catch(onError);
  useEffect(() => {
    load();
  }, []);

  function save(event) {
    event.preventDefault();
    const form = event.target;
    const data = Object.fromEntries(new FormData(form));
    const request = editing
      ? api.put(`/articles/${editing.id}`, data, auth)
      : api.post("/articles", data, auth);
    request.then(() => { form.reset(); setEditing(null); load(); }).catch(onError);
  }

  const remove = (id) => api.delete(`/articles/${id}`, auth).then(load).catch(onError);

  return (
    <section className="card">
      <h2>Help articles ({articles.length})</h2>
      <form key={editing?.id ?? "new"} className="article-form" onSubmit={save}>
        <label>Title<input name="title" defaultValue={editing?.title} minLength="3" maxLength="100" required /></label>
        <label>Steps<textarea name="content" rows="4" defaultValue={editing?.content} minLength="10" required /></label>
        <button>{editing ? "Save changes" : "Add article"}</button>
        {editing && <button type="button" className="link" onClick={() => setEditing(null)}>Cancel</button>}
      </form>
      {articles.map((a) => (
        <div className="user" key={a.id}>
          <b>{a.title}</b>
          <span>
            <button className="link" onClick={() => setEditing(a)}>Edit</button>
            <button className="link" onClick={() => remove(a.id)}>Delete</button>
          </span>
        </div>
      ))}
    </section>
  );
}
