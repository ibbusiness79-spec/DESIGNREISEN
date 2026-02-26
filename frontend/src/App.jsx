import { useState } from "react";
import CustomerLeadForm from "./components/CustomerLeadForm";
import AdminDashboard from "./pages/AdminDashboard";

function App() {
  const [view, setView] = useState("customer");

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand-wrap">
          <h1 className="brand-logo">LeadLux</h1>
          <p className="brand-tagline">Luxury Travel Lead Management</p>
        </div>
        <nav>
          <button className={view === "customer" ? "active" : ""} onClick={() => setView("customer")}>
            Customer Form
          </button>
          <button className={view === "dashboard" ? "active" : ""} onClick={() => setView("dashboard")}>
            Admin Dashboard
          </button>
        </nav>
      </header>

      <main>{view === "customer" ? <CustomerLeadForm /> : <AdminDashboard />}</main>
    </div>
  );
}

export default App;
