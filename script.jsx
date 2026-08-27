const { useState, useEffect } = React;

function App() {
  const [applications, setApplications] = useState([]);
  const [formData, setFormData] = useState({
    company_name: "",
    job_title: "",
    job_url: "",
    location: "",
    salary_range: "",
    status: "Applied",
    notes: ""
  });

  // Fetch all applications on load
  useEffect(() => {
    fetchApplications();
  }, []);

  const fetchApplications = async () => {
    try {
      const res = await fetch("/api/applications");
      const data = await res.json();
      setApplications(data);
    } catch (err) {
      console.error("Failed to fetch applications", err);
    }
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("/api/applications", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(formData)
      });
      if (res.ok) {
        setFormData({
          company_name: "",
          job_title: "",
          job_url: "",
          location: "",
          salary_range: "",
          status: "Applied",
          notes: ""
        });
        fetchApplications();
      }
    } catch (err) {
      console.error("Failed to create application", err);
    }
  };

  const handleStatusChange = async (id, newStatus) => {
    try {
      await fetch(`/api/applications/${id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: newStatus })
      });
      fetchApplications();
    } catch (err) {
      console.error("Failed to update status", err);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm("Are you sure you want to delete this entry?")) return;
    try {
      await fetch(`/api/applications/${id}`, { method: "DELETE" });
      fetchApplications();
    } catch (err) {
      console.error("Failed to delete application", err);
    }
  };

  return (
    <div className="container">
      <header>
        <h1>Job Application Tracker</h1>
      </header>

      <div className="card">
        <form onSubmit={handleSubmit} className="form-grid">
          <input
            type="text"
            name="company_name"
            placeholder="Company Name *"
            value={formData.company_name}
            onChange={handleChange}
            required
          />
          <input
            type="text"
            name="job_title"
            placeholder="Job Title *"
            value={formData.job_title}
            onChange={handleChange}
            required
          />
          <input
            type="url"
            name="job_url"
            placeholder="Job URL"
            value={formData.job_url}
            onChange={handleChange}
          />
          <input
            type="text"
            name="location"
            placeholder="Location (e.g. Remote, NY)"
            value={formData.location}
            onChange={handleChange}
          />
          <input
            type="text"
            name="salary_range"
            placeholder="Salary Range"
            value={formData.salary_range}
            onChange={handleChange}
          />
          <select name="status" value={formData.status} onChange={handleChange}>
            <option value="Saved">Saved</option>
            <option value="Applied">Applied</option>
            <option value="Interviewing">Interviewing</option>
            <option value="Offer">Offer</option>
            <option value="Rejected">Rejected</option>
          </select>
          <textarea
            name="notes"
            placeholder="Notes (Interview dates, contact person...)"
            value={formData.notes}
            onChange={handleChange}
          ></textarea>
          <button type="submit">Add Application</button>
        </form>
      </div>

      <div className="job-list">
        {applications.map((app) => (
          <div key={app.id} className="job-item">
            <div className="job-info">
              <h3>{app.job_title} at {app.company_name}</h3>
              <p>
                {app.location && <span>📍 {app.location} | </span>}
                {app.salary_range && <span>💰 {app.salary_range} | </span>}
                {app.job_url && <a href={app.job_url} target="_blank" rel="noreferrer">Link</a>}
              </p>
              {app.notes && <p><em>"{app.notes}"</em></p>}
              <span className={`badge ${app.status}`}>{app.status}</span>
            </div>
            <div className="actions">
              <select
                className="status-select"
                value={app.status}
                onChange={(e) => handleStatusChange(app.id, e.target.value)}
              >
                <option value="Saved">Saved</option>
                <option value="Applied">Applied</option>
                <option value="Interviewing">Interviewing</option>
                <option value="Offer">Offer</option>
                <option value="Rejected">Rejected</option>
              </select>
              <button className="btn-delete" onClick={() => handleDelete(app.id)}>Delete</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);