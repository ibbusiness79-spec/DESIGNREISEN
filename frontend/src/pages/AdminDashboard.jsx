import { useEffect, useState } from "react";
import api from "../api/client";

function PriorityBadge({ score }) {
  return <span className={`badge ${score.toLowerCase()}`}>{score}</span>;
}

function AdminDashboard() {
  const [leads, setLeads] = useState([]);
  const [emailPreview, setEmailPreview] = useState(null);
  const [stats, setStats] = useState({
    total_leads: 0,
    high: 0,
    medium: 0,
    low: 0,
    converted: 0,
    conversion_rate: 0,
  });
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      const [leadsRes, statsRes] = await Promise.all([api.get("/leads"), api.get("/stats")]);
      setLeads(leadsRes.data);
      setStats(statsRes.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <section className="card">
      <h2>Lead Operations Dashboard</h2>

      <div className="stats-grid">
        <div className="stat-box"><strong>Total Leads</strong><span>{stats.total_leads}</span></div>
        <div className="stat-box"><strong>High</strong><span>{stats.high}</span></div>
        <div className="stat-box"><strong>Medium</strong><span>{stats.medium}</span></div>
        <div className="stat-box"><strong>Low</strong><span>{stats.low}</span></div>
        <div className="stat-box"><strong>Converted</strong><span>{stats.converted}</span></div>
        <div className="stat-box"><strong>Conversion Rate</strong><span>{stats.conversion_rate}%</span></div>
      </div>

      {loading ? (
        <p>Loading...</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Destination</th>
                <th>Budget</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Created</th>
                <th>Mail</th>
              </tr>
            </thead>
            <tbody>
              {leads.map((lead) => (
                <tr key={lead.id}>
                  <td>{lead.id}</td>
                  <td>{lead.first_name} {lead.last_name}</td>
                  <td>{lead.email}</td>
                  <td>{lead.destination}</td>
                  <td>{lead.budget}</td>
                  <td><PriorityBadge score={lead.score} /></td>
                  <td>{lead.status}</td>
                  <td>{new Date(lead.created_at).toLocaleString()}</td>
                  <td>
                    <button type="button" onClick={() => setEmailPreview(lead)}>
                      Voir email
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {emailPreview && (
        <div className="email-modal-backdrop" onClick={() => setEmailPreview(null)}>
          <div className="email-modal" onClick={(e) => e.stopPropagation()}>
            <h3>Email personnalise envoye</h3>
            <p><strong>Client:</strong> {emailPreview.first_name} {emailPreview.last_name}</p>
            <p><strong>Adresse:</strong> {emailPreview.email}</p>
            <pre>{emailPreview.generated_email || "Aucun contenu email disponible."}</pre>
            <button type="button" className="active" onClick={() => setEmailPreview(null)}>
              Fermer
            </button>
          </div>
        </div>
      )}
    </section>
  );
}

export default AdminDashboard;
