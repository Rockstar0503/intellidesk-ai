import { useEffect, useState } from "react";

export default function CategorySelect({ api, auth }) {
  const [items, setItems] = useState([]);
  useEffect(() => {
    api.get("/lookups/categories", auth).then((r) => setItems(r.data)).catch(() => {});
  }, []);

  return (
    <label>Category (optional)
      <select name="category_id">
        <option value="">Not sure</option>
        {items.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}
      </select>
    </label>
  );
}
