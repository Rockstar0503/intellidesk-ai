import { useEffect, useState } from "react";

export default function Dashboard({ api, auth, onError, version }) {
  const [stats, setStats] = useState({});

  useEffect(() => {
    api.get("/stats", auth).then((r) => setStats(r.data)).catch(onError);
  }, [version]);

  return (
    <div className="charts">
      {Object.entries(stats).map(([title, counts]) => {
        const max = Math.max(1, ...Object.values(counts));
        return (
          <section className="card" key={title}>
            <h3>{title}</h3>
            {Object.keys(counts).length === 0 && <small>No data yet</small>}
            {Object.entries(counts).map(([label, value]) => (
              <div className="bar" key={label}>
                <span>{label}</span>
                <div><i style={{ width: `${(value / max) * 100}%` }} /></div>
                <b>{value}</b>
              </div>
            ))}
          </section>
        );
      })}
    </div>
  );
}
