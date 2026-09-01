import { useState } from "react"

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "")
const ANALYZE_URL = `${API_BASE_URL}/analyze`

const LOADING = "loading"
const IDLE = "idle"
const ERROR = "error"
const DONE = "done"

export default function App() {
  const [code, setCode] = useState("")
  const [status, setStatus] = useState(IDLE)
  const [res, setRes] = useState(null)

  const analyze = async () => {
    if (!code.trim()) {
      setStatus(ERROR)
      setRes({ ok: false, error: "Please paste code before running analysis." })
      return
    }

    setStatus(LOADING)

    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), 15000)

    try {
      const response = await fetch(ANALYZE_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
        signal: controller.signal,
      })

      clearTimeout(timeoutId)

      const contentType = response.headers.get("content-type") || ""
      const payload = contentType.includes("application/json")
        ? await response.json()
        : { detail: await response.text() }

      if (!response.ok) {
        throw new Error(payload.detail || `Request failed with status ${response.status}`)
      }

      setStatus(DONE)
      setRes(payload)
    } catch (error) {
      clearTimeout(timeoutId)
      if (error.name === "AbortError") {
        setStatus(ERROR)
        setRes({ ok: false, error: "Request timed out. Please try again." })
      } else {
        setStatus(ERROR)
        setRes({ ok: false, error: error.message || "Failed to connect to backend" })
      }
    }
  }

  return (
    <div style={{ padding: 20, fontFamily: "sans-serif" }}>
      <h2>CodeVulnHunter - Python Vulnerability Scanner</h2>
      <div>
        <p>Paste your Python code below to analyze for security vulnerabilities:</p>
        <p style={{ marginTop: 4, color: "#666", fontSize: 13 }}>
          Backend endpoint: {API_BASE_URL}
        </p>
      </div>
      <textarea
        style={{ width: "100%", height: 240, marginTop: 8 }}
        value={code}
        onChange={(event) => setCode(event.target.value)}
        placeholder="Enter Python code here..."
      />
      <div style={{ marginTop: 8 }}>
        <button onClick={analyze} disabled={status === LOADING}>
          {status === LOADING ? "Analyzing..." : "Analyze Python Code"}
        </button>
      </div>
      {status === LOADING && (
        <p style={{ color: "#555", marginTop: 12 }}>
          <span className="spinner" /> Running analysis...
        </p>
      )}
      {status === ERROR && (
        <pre style={{ background: "#fff0f0", padding: 12, marginTop: 12, color: "#c00" }}>
          {res?.error || "An unknown error occurred"}
        </pre>
      )}
      {status === DONE && res && (
        <pre style={{ background: "#f4f4f4", padding: 12, marginTop: 12 }}>
          {JSON.stringify(res, null, 2)}
        </pre>
      )}
    </div>
  )
}
