import { useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  timestamp: string;
};

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();

    const trimmed = question.trim();
    if (!trimmed) return;

    // Agregar mensaje del usuario
    const userMessage: ChatMessage = {
      role: "user",
      content: trimmed,
      timestamp: new Date().toISOString(),
    };

    setMessages((m) => [...m, userMessage]);
    setQuestion("");
    setLoading(true);
    setError("");

    try {
      const resp = await fetch(`${API_URL}/query/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: trimmed }),
      });

      if (!resp.ok) {
        const text = await resp.text();
        throw new Error(`Error ${resp.status}: ${text}`);
      }

      const data = await resp.json();

      const assistantMessage: ChatMessage = {
        role: "assistant",
        content: data.answer,
        timestamp: new Date().toISOString(),
      };

      setMessages((m) => [...m, assistantMessage]);
    } catch (err) {
      console.error(err);
      setError("Error llamando al backend. Verifica que esté corriendo.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <div className="chat-container">
        <header className="chat-header">
          <h1>RAG Dev Assistant</h1>
          <span className="badge">Backend: {API_URL}</span>
        </header>

        <div className="chat-window">
          {messages.length === 0 && (
            <div className="empty-state">
              <p>
                Primero ingesta documentos en <code>/ingest</code> y luego
                pregunta aquí 😊
              </p>
            </div>
          )}

          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`message ${msg.role === "user" ? "user" : "assistant"}`}
            >
              <div className="avatar">
                {msg.role === "user" ? "👩" : "🤖"}
              </div>

              <div className="bubble">
                <div className="role">
                  {msg.role === "user" ? "Tú" : "Asistente"}
                </div>

                <div className="content">
                  {msg.content.split("\n").map((line, i) => (
                    <p key={i}>{line}</p>
                  ))}
                </div>
              </div>
            </div>
          ))}

          {loading && (
            <div className="message assistant">
              <div className="avatar">🤖</div>
              <div className="bubble">
                <div className="role">Asistente</div>
                <div className="content">
                  <p>Pensando en la respuesta...</p>
                </div>
              </div>
            </div>
          )}
        </div>

        {error && <div className="error-box">{error}</div>}

        <form className="input-area" onSubmit={handleSend}>
          <input
            type="text"
            placeholder="Escribe tu pregunta..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={loading}
          />
          <button type="submit" disabled={loading || !question.trim()}>
            Enviar
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
