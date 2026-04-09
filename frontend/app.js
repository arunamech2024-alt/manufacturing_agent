const { useState, useEffect } = React;
const { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend, ResponsiveContainer 
} = Recharts;

const API_BASE = window.location.origin;

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchSchedule = async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await fetch(`${API_BASE}/generate-schedule`);
      if (!resp.ok) throw new Error("Failed to fetch schedule");
      const result = await resp.json();
      if (result.error) throw new Error(result.error);
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const simulateEvent = async (eventType, targetId = null) => {
    setLoading(true);
    try {
      const resp = await fetch(`${API_BASE}/simulate-event`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ event_type: eventType, target_id: targetId })
      });
      const result = await resp.json();
      if (result.error) throw new Error(result.error);
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSchedule();
  }, []);

  return (
    <div className="app-container">
      {/* Sidebar */}
      <div className="sidebar">
        <div className="brand">
          🏭
          ProdAI
        </div>
        
        <div 
          className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`}
          onClick={() => setActiveTab('dashboard')}
        >
          📊 Dashboard
        </div>
        <div 
          className={`nav-item ${activeTab === 'simulation' ? 'active' : ''}`}
          onClick={() => setActiveTab('simulation')}
        >
          ⚡ Simulation
        </div>
        <div 
          className={`nav-item ${activeTab === 'insights' ? 'active' : ''}`}
          onClick={() => setActiveTab('insights')}
        >
          💡 Insights
        </div>
      </div>

      {/* Main Content */}
      <div className="main-content">
        {loading && <div style={{textAlign: 'center', marginTop: '20vh'}}><div className="loader"></div><p>Processing...</p></div>}
        {error && <div className="alert alert-danger">Error: {error}</div>}
        
        {!loading && !error && data && (
          <React.Fragment>
            {activeTab === 'dashboard' && <Dashboard data={data} />}
            {activeTab === 'simulation' && <SimulationPanel data={data} simulateEvent={simulateEvent} />}
            {activeTab === 'insights' && <InsightsPanel data={data} />}
          </React.Fragment>
        )}
      </div>
    </div>
  );
}

function Dashboard({ data }) {
  // Prep chart data
  const chartData = Object.keys(data.utilization).map(key => ({
    name: data.utilization[key].name,
    Utilization: data.utilization[key].utilization_pct
  }));

  return (
    <div>
      <h1>Production Dashboard</h1>
      
      {data.bottleneck && (
        <div className="alert alert-danger" style={{backgroundColor: 'rgba(239,68,68,0.2)', border: '1px solid #ef4444'}}>
          <strong>⚠️ Bottleneck Detected:</strong> {data.utilization[data.bottleneck].name} is operating at maximum capacity.
        </div>
      )}

      <div className="grid-2">
        <div className="glass-card">
          <h2>Machine Utilization</h2>
          <div style={{ width: '100%', height: 300 }}>
            <ResponsiveContainer>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <RechartsTooltip cursor={{fill: 'transparent'}} contentStyle={{backgroundColor: '#1e293b', border: 'none', borderRadius: '8px', color: '#fff'}} />
                <Bar dataKey="Utilization" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-card">
          <h2>Summary Metrics</h2>
          <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
             <div style={{padding: '1rem', background: 'rgba(255,255,255,0.05)', borderRadius: '8px'}}>
                <div style={{color: '#94a3b8', fontSize: '0.9rem'}}>Makespan (Total Hours)</div>
                <div style={{fontSize: '2rem', fontWeight: 'bold', color: '#10b981'}}>{data.makespan} hrs</div>
             </div>
             <div style={{padding: '1rem', background: 'rgba(255,255,255,0.05)', borderRadius: '8px'}}>
                <div style={{color: '#94a3b8', fontSize: '0.9rem'}}>Total Jobs Scheduled</div>
                <div style={{fontSize: '2rem', fontWeight: 'bold', color: '#3b82f6'}}>{data.schedule.length}</div>
             </div>
          </div>
        </div>
      </div>

      <div className="glass-card">
        <h2>Schedule Timeline</h2>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Job ID</th>
                <th>Order ID</th>
                <th>Machine</th>
                <th>Start (Hr)</th>
                <th>End (Hr)</th>
                <th>Visual Timeline</th>
              </tr>
            </thead>
            <tbody>
              {data.schedule.map((job, idx) => {
                 const mName = data.utilization[job.machine_id]?.name || job.machine_id;
                 const maxEnd = data.makespan || 1;
                 const startPct = (job.start / maxEnd) * 100;
                 const widthPct = ((job.end - job.start) / maxEnd) * 100;
                 
                 return (
                  <tr key={idx}>
                    <td>{job.job_id}</td>
                    <td>{job.order_id}</td>
                    <td><span className="badge" style={{background: 'rgba(255,255,255,0.1)'}}>{mName}</span></td>
                    <td>{job.start}</td>
                    <td>{job.end}</td>
                    <td style={{width: '30%', minWidth: '200px'}}>
                       <div style={{width: '100%', background: 'rgba(255,255,255,0.05)', height: '20px', borderRadius: '4px', position: 'relative'}}>
                          <div className="gantt-bar" style={{
                            position: 'absolute', 
                            left: `${startPct}%`, 
                            width: `${widthPct}%`
                          }}></div>
                       </div>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function SimulationPanel({ data, simulateEvent }) {
  // Check which machines are currently available
  const machines = data.machines || [];
  
  return (
    <div>
      <h1>Real-time Event Simulation</h1>
      <p style={{marginBottom: '2rem'}}>Inject live factory disruptions to test the AI's re-scheduling capabilities.</p>

      <div className="grid-3">
        <div className="glass-card">
          <h3 style={{marginBottom: '1rem', color: '#ef4444'}}>Machine Breakdown</h3>
          <p style={{fontSize: '0.9rem', marginBottom: '1rem'}}>Simulate an unexpected failure of a machine. The orchestrator must instantly reroute tasks.</p>
          <div style={{display: 'flex', flexDirection: 'column', gap: '0.5rem'}}>
             {machines.map(m => (
               <button 
                  key={m.id} 
                  className="btn btn-danger" 
                  onClick={() => simulateEvent('breakdown', m.id)}
                  disabled={!m.available}
                  style={{opacity: m.available ? 1 : 0.5}}
               >
                 Break {m.name}
               </button>
             ))}
          </div>
        </div>

        <div className="glass-card">
          <h3 style={{marginBottom: '1rem', color: '#f59e0b'}}>Supply Chain Delay</h3>
          <p style={{fontSize: '0.9rem', marginBottom: '1rem'}}>Simulate raw material unavailablility.</p>
          <button className="btn btn-warning" onClick={() => simulateEvent('material_delay', 'Steel Rod')}>
            Delay Steel Rods
          </button>
        </div>

        <div className="glass-card">
          <h3 style={{marginBottom: '1rem', color: '#10b981'}}>Priority Injection</h3>
          <p style={{fontSize: '0.9rem', marginBottom: '1rem'}}>A VIP customer drops an urgent "do-it-now" order.</p>
          <button className="btn btn-primary" onClick={() => simulateEvent('urgent_order')}>
            Add Urgent Order
          </button>
        </div>
      </div>

      <div className="glass-card">
        <h2>Event Log</h2>
        <div style={{background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '8px', minHeight: '150px', fontFamily: 'monospace', color: '#34d399'}}>
           {data.events && data.events.length > 0 ? (
             data.events.map((ev, i) => <div key={i}>&gt; {ev}</div>)
           ) : (
             <div>No events recorded. System is running optimally.</div>
           )}
        </div>
        <div style={{marginTop: '1rem', textAlign: 'right'}}>
          <button className="btn" style={{background: 'rgba(255,255,255,0.1)', color: '#fff'}} onClick={() => simulateEvent('reset')}>
             Reset Simulation State
          </button>
        </div>
      </div>
    </div>
  );
}

function InsightsPanel({ data }) {
  return (
    <div>
      <h1>AI Insights & Efficiency</h1>
      <p style={{marginBottom: '2rem'}}>Smart recommendations generated based on the current schedule.</p>

      <div className="glass-card">
         <h2>Actionable Recommendations</h2>
         <ul style={{listStyleType: 'none', padding: 0, display: 'flex', flexDirection: 'column', gap: '1rem'}}>
           {data.insights && data.insights.map((insight, idx) => (
             <li key={idx} style={{
                padding: '1rem', 
                background: 'rgba(255,255,255,0.05)', 
                borderRadius: '8px',
                borderLeft: insight.includes('🔴') ? '4px solid #ef4444' : 
                           insight.includes('🟡') ? '4px solid #f59e0b' : 
                           insight.includes('🟠') ? '4px solid #f97316' : '4px solid #10b981'
             }}>
               {insight}
             </li>
           ))}
         </ul>
      </div>
    </div>
  );
}


const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
