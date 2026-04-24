import { useState } from "react"

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "")
const ANALYZE_URL = `${API_BASE_URL}/analyze`

export default function App() {
  const [code, setCode] = useState("")
  const [res, setRes] = useState(null)

  const analyze = async () => {
    if (!code.trim()) {
      setRes({ ok: false, error: "Please paste code before running analysis." })
      return
    }

    setRes({ loading: true })

    try {
      const response = await fetch(ANALYZE_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      })

      const contentType = response.headers.get("content-type") || ""
      const payload = contentType.includes("application/json")
        ? await response.json()
        : { detail: await response.text() }

      if (!response.ok) {
        throw new Error(payload.detail || `Request failed with status ${response.status}`)
      }

      setRes(payload)
    } catch (error) {
      setRes({ ok: false, error: error.message || "Failed to connect to backend" })
    }
  }

  return (
    <div style={{ padding: 20, fontFamily: "sans-serif" }}>
      <h2>CodeVulnHunter - Python Vulnerability Scanner</h2>
      <div>
        <p>Paste your Python code below to analyze for security vulnerabilities:</p>
        <p style={{ marginTop: 4, color: "#666", fontSize: 13 }}>
          Backend endpoint: {API_BASE_URL || "same origin"}
        </p>
      </div>
      <textarea
        style={{ width: "100%", height: 240, marginTop: 8 }}
        value={code}
        onChange={(event) => setCode(event.target.value)}
        placeholder="Enter Python code here..."
      />
      <div style={{ marginTop: 8 }}>
        <button onClick={analyze}>Analyze Python Code</button>
      </div>
      <pre style={{ background: "#f4f4f4", padding: 12, marginTop: 12 }}>
        {JSON.stringify(res, null, 2)}
      </pre>
    </div>
  )
}
