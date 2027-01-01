import { useEffect, useState } from "react";

export default function ResetPassword({ api, message, onBack, onDone }) {
  const [sent, setSent] = useState(false);
  const [toast, setToast] = useState(null);

  // The pop-up closes by itself after 4 seconds
  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), 4000);
    return () => clearTimeout(timer);
  }, [toast]);

  async function submit(event) {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.target));
    try {
      const reply = await api.post(sent ? "/auth/reset" : "/auth/forgot", data);
      if (sent) return onDone(reply.data.message); // password changed: back to log in
      setToast({ text: reply.data.message, ok: true });
      setSent(true);
    } catch (e) {
      setToast({ text: message(e), ok: false });
    }
  }

  return (
    <form className="card" onSubmit={submit} key={sent ? "reset" : "forgot"}>
      <h2>Reset password</h2>
      {toast && (
        <div className={`toast ${toast.ok ? "ok" : "bad"}`} role="status">
          <i>{toast.ok ? "✓" : "!"}</i>
          <span>{toast.text}</span>
        </div>
      )}
      {sent ? (
        <>
          <label>Reset code<input name="code" autoComplete="one-time-code" placeholder="Paste the code" required /></label>
          <label>New password<input name="password" type="password" autoComplete="new-password" minLength="8" required /></label>
        </>
      ) : (
        <label>Email<input name="email" type="email" required /></label>
      )}
      <button>{sent ? "Change password" : "Send reset code"}</button>
      <button type="button" className="link" onClick={onBack}>Back to log in</button>
    </form>
  );
}
