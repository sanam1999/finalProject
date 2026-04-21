import { useState, useEffect } from "react";
import {
  AreaChart, Area, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell
} from "recharts";
import {
  FaShieldAlt, FaBug, FaNetworkWired, FaGlobe,
  FaExclamationTriangle, FaCheckCircle, FaTimesCircle,
  FaServer, FaUserShield, FaClock, FaChartLine, FaSyncAlt
} from "react-icons/fa";
import './Home.css';

const scanHistory = [
  { day: "Mon", scans: 14, threats: 2 },
  { day: "Tue", scans: 22, threats: 5 },
  { day: "Wed", scans: 18, threats: 1 },
  { day: "Thu", scans: 31, threats: 8 },
  { day: "Fri", scans: 27, threats: 3 },
  { day: "Sat", scans: 9, threats: 0 },
  { day: "Sun", scans: 16, threats: 4 },
];

const threatTypes = [
  { name: "SQL Injection", value: 34 },
  { name: "XSS", value: 28 },
  { name: "CSRF", value: 15 },
  { name: "Open Ports", value: 13 },
  { name: "Other", value: 10 },
];

const COLORS = ["#3b82f6", "#06b6d4", "#8b5cf6", "#f59e0b", "#6b7280"];

const recentScans = [
  { target: "192.168.1.1", type: "Network", status: "clean", time: "2m ago", score: 98 },
  { target: "app.acmecorp.io", type: "Web App", status: "threat", time: "14m ago", score: 42 },
  { target: "10.0.0.55", type: "Network", status: "warning", time: "31m ago", score: 71 },
  { target: "login.acmecorp.io", type: "Web App", status: "clean", time: "1h ago", score: 95 },
  { target: "mail.acmecorp.io", type: "Web App", status: "threat", time: "2h ago", score: 29 },
];

const perfData = Array.from({ length: 12 }, (_, i) => ({
  h: `${i * 2}:00`,
  cpu: Math.round(30 + ((i * 7) % 50)),
  mem: Math.round(40 + ((i * 5) % 35)),
}));

const statusColor = { clean: "#22c55e", threat: "#ef4444", warning: "#f59e0b" };
const statusIcon = {
  clean: <FaCheckCircle style={{ color: "#22c55e" }} />,
  threat: <FaTimesCircle style={{ color: "#ef4444" }} />,
  warning: <FaExclamationTriangle style={{ color: "#f59e0b" }} />,
};

function ScoreRing({ score }) {
  const r = 20, circ = 2 * Math.PI * r;
  const fill = (score / 100) * circ;
  const color = score > 80 ? "#22c55e" : score > 55 ? "#f59e0b" : "#ef4444";
  return (
    <svg width="50" height="50" viewBox="0 0 50 50">
      <circle cx="25" cy="25" r={r} fill="none" stroke="#1e2a3a" strokeWidth="4" />
      <circle cx="25" cy="25" r={r} fill="none" stroke={color} strokeWidth="4"
        strokeDasharray={`${fill} ${circ}`} strokeLinecap="round"
        transform="rotate(-90 25 25)" />
      <text x="25" y="30" textAnchor="middle" fontSize="10" fontWeight="600" fill={color}>{score}</text>
    </svg>
  );
}

export default function Home() {
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  return (
    <div className="dash-root">

      {/* Header */}
      <div className="dash-header">
        <div className="dash-header-left">
          <FaShieldAlt className="dash-logo-icon" />
          <div>
            <h1 className="dash-title">Security Dashboard</h1>
            <p className="dash-subtitle">Acme Corp &nbsp;·&nbsp; Last sync 2 min ago</p>
          </div>
        </div>
        <div className="dash-header-right">
          <span className="dash-live-dot" />
          <span className="dash-time">
            {time.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit", second: "2-digit" })}
          </span>
          <button className="dash-refresh-btn"><FaSyncAlt /> Refresh</button>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="dash-stat-grid">
        {[
          { label: "Total Scans", value: "137", sub: "+12 today", icon: <FaChartLine />, accent: "#3b82f6" },
          { label: "Threats Found", value: "23", sub: "5 critical", icon: <FaBug />, accent: "#ef4444" },
          { label: "Systems Clean", value: "109", sub: "79.6% clean", icon: <FaCheckCircle />, accent: "#22c55e" },
          { label: "Active Monitors", value: "14", sub: "3 paused", icon: <FaServer />, accent: "#8b5cf6" },
          { label: "Avg Scan Time", value: "4.2s", sub: "−0.8s vs last week", icon: <FaClock />, accent: "#06b6d4" },
          { label: "Protected Users", value: "82", sub: "Acme Corp", icon: <FaUserShield />, accent: "#f59e0b" },
        ].map((c) => (
          <div className="dash-stat-card" key={c.label}>
            <div className="dash-stat-icon" style={{ background: c.accent + "22", color: c.accent }}>
              {c.icon}
            </div>
            <div>
              <p className="dash-stat-value" style={{ color: c.accent }}>{c.value}</p>
              <p className="dash-stat-label">{c.label}</p>
              <p className="dash-stat-sub">{c.sub}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="dash-charts-row">

        {/* Area chart */}
        <div className="dash-card dash-card-wide">
          <div className="dash-card-header">
            <FaNetworkWired className="dash-card-icon" style={{ color: "#3b82f6" }} />
            <h2 className="dash-card-title">Weekly Scan Activity</h2>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <AreaChart data={scanHistory} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
              <defs>
                <linearGradient id="gScans" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="gThreats" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#ef4444" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2a3a" />
              <XAxis dataKey="day" tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
              <Tooltip contentStyle={{ background: "#0d1117", border: "1px solid #1e2a3a", borderRadius: 8, color: "#e2e8f0" }} />
              <Area type="monotone" dataKey="scans" stroke="#3b82f6" fill="url(#gScans)" strokeWidth={2} />
              <Area type="monotone" dataKey="threats" stroke="#ef4444" fill="url(#gThreats)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
          <div className="dash-legend">
            <span className="dash-legend-dot" style={{ background: "#3b82f6" }} /> Scans &nbsp;&nbsp;
            <span className="dash-legend-dot" style={{ background: "#ef4444" }} /> Threats
          </div>
        </div>

        {/* Pie chart */}
        <div className="dash-card">
          <div className="dash-card-header">
            <FaBug className="dash-card-icon" style={{ color: "#ef4444" }} />
            <h2 className="dash-card-title">Threat Breakdown</h2>
          </div>
          <ResponsiveContainer width="100%" height={160}>
            <PieChart>
              <Pie data={threatTypes} cx="50%" cy="50%" innerRadius={42} outerRadius={68}
                dataKey="value" paddingAngle={3}>
                {threatTypes.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
              </Pie>
              <Tooltip contentStyle={{ background: "#0d1117", border: "1px solid #1e2a3a", borderRadius: 8, color: "#e2e8f0" }} />
            </PieChart>
          </ResponsiveContainer>
          <div className="dash-pie-legend">
            {threatTypes.map((t, i) => (
              <div key={t.name} className="dash-pie-item">
                <span className="dash-legend-dot" style={{ background: COLORS[i] }} />
                <span className="dash-pie-label">{t.name}</span>
                <span className="dash-pie-val">{t.value}%</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Bottom Row */}
      <div className="dash-bottom-row">

        {/* Recent scans table */}
        <div className="dash-card dash-card-wide">
          <div className="dash-card-header">
            <FaGlobe className="dash-card-icon" style={{ color: "#06b6d4" }} />
            <h2 className="dash-card-title">Recent Scans</h2>
          </div>
          <table className="dash-table">
            <thead>
              <tr>
                <th>Target</th><th>Type</th><th>Status</th><th>Score</th><th>Time</th>
              </tr>
            </thead>
            <tbody>
              {recentScans.map((s, i) => (
                <tr key={i}>
                  <td className="dash-mono">{s.target}</td>
                  <td><span className="dash-badge">{s.type}</span></td>
                  <td>
                    <span className="dash-status" style={{ color: statusColor[s.status] }}>
                      {statusIcon[s.status]}&nbsp;{s.status}
                    </span>
                  </td>
                  <td><ScoreRing score={s.score} /></td>
                  <td className="dash-muted">{s.time}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Performance + Company */}
        <div className="dash-card">
          <div className="dash-card-header">
            <FaServer className="dash-card-icon" style={{ color: "#8b5cf6" }} />
            <h2 className="dash-card-title">System Performance</h2>
          </div>
          <ResponsiveContainer width="100%" height={160}>
            <LineChart data={perfData} margin={{ top: 4, right: 8, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2a3a" />
              <XAxis dataKey="h" tick={{ fill: "#64748b", fontSize: 9 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: "#64748b", fontSize: 9 }} axisLine={false} tickLine={false} domain={[0, 100]} />
              <Tooltip contentStyle={{ background: "#0d1117", border: "1px solid #1e2a3a", borderRadius: 8, color: "#e2e8f0" }} />
              <Line type="monotone" dataKey="cpu" stroke="#8b5cf6" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="mem" stroke="#06b6d4" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
          <div className="dash-legend" style={{ marginTop: 6, marginBottom: 16 }}>
            <span className="dash-legend-dot" style={{ background: "#8b5cf6" }} /> CPU &nbsp;&nbsp;
            <span className="dash-legend-dot" style={{ background: "#06b6d4" }} /> Memory
          </div>

          {/* Company details */}
          <div className="dash-company">
            <h3 className="dash-company-title">Company Details</h3>
            {[
              ["Company", "Acme Corp"],
              ["Plan", "Enterprise"],
              ["Region", "Asia-Pacific"],
              ["Admin", "admin@acmecorp.io"],
              ["License", "Valid · Expires Dec 2026"],
            ].map(([k, v]) => (
              <div className="dash-company-row" key={k}>
                <span className="dash-company-key">{k}</span>
                <span className="dash-company-val">{v}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

    </div>
  );
}