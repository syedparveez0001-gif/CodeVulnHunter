import React from "react"
import { createRoot } from "react-dom/client"
import App from "./App"
import "./styles.css"

class ErrorBoundary extends React.Component {
  state = { hasError: false }
  static getDerivedStateFromError() { return { hasError: true } }
  render() {
    return this.state.hasError
      ? <div style={{ padding: 20, textAlign: "center", color: "#c00" }}>
          <h2>Something went wrong</h2>
          <p>Reload the page and try again.</p>
        </div>
      : this.props.children
  }
}

createRoot(document.getElementById("root")).render(
  <ErrorBoundary><App /></ErrorBoundary>
)
