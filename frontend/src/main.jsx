import React from "react"
import { createRoot } from "react-dom/client"
import App from "./App"
import "./styles.css"

class ErrorBoundary extends React.Component {
  state = { hasError: false, error: null }

  static getDerivedStateFromError(error) {
    console.error("React ErrorBoundary caught error:", error)
    return { hasError: true, error }
  }

  render() {
    if (this.state.hasError) {
      const { error } = this.state
      return (
        <div style={{ padding: 20, textAlign: "center", color: "#c00" }}>
          <h2>Something went wrong</h2>
          <p>An unexpected error occurred.</p>
          <button
            onClick={() => this.props.children && this.props.children.type !== undefined ? window.location.reload() : null}
            style={{
              marginTop: 12,
              padding: "8px 16px",
              background: "#fff",
              border: "1px solid #c00",
              color: "#c00",
              cursor: "pointer",
              borderRadius: 4,
            }}
          >
            Reload
          </button>
          <small style={{ display: "block", marginTop: 8, color: "#666" }}>
            {process.env.NODE_ENV !== "production" ? `Error: ${error.message}` : ""}
          </small>
        </div>
      )
    }
    return this.props.children
  }
}

createRoot(document.getElementById("root")).render(
  <ErrorBoundary><App /></ErrorBoundary>
)
