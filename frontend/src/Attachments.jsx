import { useEffect, useState } from "react";
import { createPortal } from "react-dom";

export default function Attachments({ ticket, api, auth, canDownload, onError }) {
  const [files, setFiles] = useState([]);
  const [preview, setPreview] = useState(null);
  const url = `/tickets/${ticket.id}/attachments`;

  const load = () => api.get(url, auth).then((r) => setFiles(r.data)).catch(onError);
  useEffect(() => {
    load();
  }, []);

  function upload(event) {
    const input = event.target;
    const body = new FormData();
    body.append("file", input.files[0]);
    api.post(url, body, auth).then(load).catch(onError).finally(() => (input.value = ""));
  }

  // The request needs the login token, so the file is fetched first and then shown
  const view = (f) =>
    api.get(`${url}/${f.id}`, { ...auth, responseType: "blob" })
      .then((r) => setPreview({ name: f.filename, type: r.data.type, src: URL.createObjectURL(r.data) }))
      .catch(onError);

  function close() {
    URL.revokeObjectURL(preview.src);
    setPreview(null);
  }

  return (
    <div className="extra">
      {files.map((f) => (
        <button className="link" key={f.id} onClick={() => view(f)}>📎 {f.filename}</button>
      ))}
      <label>Attach a screenshot or PDF
        <input type="file" accept=".png,.jpg,.jpeg,.pdf" onChange={upload} />
      </label>
      {preview && createPortal(
        <div className="overlay" onClick={close}>
          <div className="viewer" role="dialog" aria-label={preview.name} onClick={(e) => e.stopPropagation()}>
            <div className="viewer-head">
              <b>{preview.name}</b>
              <span>
                {canDownload && (
                  <a className="download" href={preview.src} download={preview.name}>⬇ Download</a>
                )}
                <button onClick={close}>✕ Close</button>
              </span>
            </div>
            {preview.type === "application/pdf"
              ? <iframe src={preview.src} title={preview.name} />
              : <img src={preview.src} alt={preview.name} />}
          </div>
        </div>,
        document.body
      )}
    </div>
  );
}
