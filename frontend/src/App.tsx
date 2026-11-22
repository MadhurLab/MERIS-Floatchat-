import {
  Activity,
  BarChart3,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  Database,
  Download,
  Filter,
  Globe2,
  History,
  Home,
  Layers3,
  Map as MapIcon,
  Menu,
  MessageSquare,
  Play,
  RefreshCw,
  Save,
  Search,
  Settings,
  Sparkles,
  Thermometer,
  Waves,
  X,
  Zap,
} from "lucide-react";
import {
  MapContainer,
  CircleMarker,
  Popup,
  TileLayer,
  useMap,
} from "react-leaflet";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  BarChart,
  Bar,
  Legend,
} from "recharts";
import { useEffect, useMemo, useState } from "react";
import type { FormEvent, ReactNode } from "react";
import "leaflet/dist/leaflet.css";
import "./App.css";

type View = "home" | "map" | "analysis" | "data" | "learn" | "history" | "saved" | "compare" | "settings";
type Variable = "temperature" | "salinity" | "oxygen";

type FloatPoint = {
  id: string;
  lat: number;
  lon: number;
  temperature: number;
  salinity: number;
  oxygen: number;
  depth: number;
  region: string;
};

type QueryRecord = {
  id: string;
  question: string;
  answer: string;
  timestamp: string;
};

const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

const demoFloats: FloatPoint[] = [
  { id: "2902746", lat: 10.2, lon: 72.4, temperature: 24.2, salinity: 34.9, oxygen: 205, depth: 0, region: "Arabian Sea" },
  { id: "1901517", lat: 14.1, lon: 68.3, temperature: 20.4, salinity: 35.1, oxygen: 190, depth: 500, region: "Arabian Sea" },
  { id: "1901518", lat: 18.2, lon: 75.1, temperature: 17.8, salinity: 35.0, oxygen: 176, depth: 800, region: "Arabian Sea" },
  { id: "6902747", lat: 7.5, lon: 88.8, temperature: 26.1, salinity: 34.5, oxygen: 214, depth: 0, region: "Bay of Bengal" },
  { id: "6902748", lat: 12.4, lon: 91.2, temperature: 19.6, salinity: 34.7, oxygen: 201, depth: 500, region: "Bay of Bengal" },
  { id: "6902749", lat: 17.9, lon: 86.2, temperature: 14.9, salinity: 35.0, oxygen: 164, depth: 1000, region: "Bay of Bengal" },
  { id: "3902101", lat: -12.1, lon: 62.0, temperature: 25.0, salinity: 35.4, oxygen: 218, depth: 0, region: "Indian Ocean" },
  { id: "3902102", lat: -18.3, lon: 76.4, temperature: 13.7, salinity: 35.1, oxygen: 158, depth: 1000, region: "Indian Ocean" },
  { id: "3902103", lat: -25.8, lon: 88.7, temperature: 9.4, salinity: 34.9, oxygen: 145, depth: 1500, region: "Indian Ocean" },
  { id: "4903301", lat: 34.0, lon: -35.0, temperature: 18.9, salinity: 35.2, oxygen: 198, depth: 500, region: "North Atlantic" },
  { id: "4903302", lat: 41.2, lon: -28.4, temperature: 12.8, salinity: 35.4, oxygen: 181, depth: 1000, region: "North Atlantic" },
  { id: "5902201", lat: -32.5, lon: 14.3, temperature: 11.1, salinity: 35.3, oxygen: 170, depth: 1000, region: "South Atlantic" },
];

const profileData = [
  { depth: 0, temperature: 24.2, salinity: 34.9, oxygen: 205 },
  { depth: 100, temperature: 22.1, salinity: 35.0, oxygen: 202 },
  { depth: 250, temperature: 18.6, salinity: 35.1, oxygen: 194 },
  { depth: 500, temperature: 12.1, salinity: 35.0, oxygen: 188 },
  { depth: 750, temperature: 9.1, salinity: 34.9, oxygen: 179 },
  { depth: 1000, temperature: 6.8, salinity: 34.8, oxygen: 168 },
  { depth: 1500, temperature: 4.0, salinity: 34.7, oxygen: 151 },
  { depth: 2000, temperature: 2.1, salinity: 34.6, oxygen: 142 },
];

const trendData = [
  { year: "2020", temperature: 14.8, salinity: 34.86 },
  { year: "2021", temperature: 14.7, salinity: 34.88 },
  { year: "2022", temperature: 14.9, salinity: 34.87 },
  { year: "2023", temperature: 15.1, salinity: 34.91 },
  { year: "2024", temperature: 15.0, salinity: 34.90 },
];

const regionData = [
  { region: "Arabian Sea", temperature: 18.4, salinity: 35.05 },
  { region: "Bay of Bengal", temperature: 20.1, salinity: 34.72 },
  { region: "Indian Ocean", temperature: 16.2, salinity: 35.16 },
  { region: "North Atlantic", temperature: 13.4, salinity: 35.28 },
];

const suggestions = [
  "What is the average temperature between 500 and 1000 dbar?",
  "Show a temperature profile",
  "Compare salinity by region",
  "Find Argo floats near India",
  "Show dissolved oxygen at 200 dbar",
];

const demoAnswers: Record<string, string> = {
  "What is the average temperature between 500 and 1000 dbar?":
    "Demo analysis: average temperature is approximately 10.32 °C across the selected development observations.",
  "Show a temperature profile":
    "Temperature decreases from 24.2 °C at the surface to about 2.1 °C at 2000 dbar in the selected sample profile.",
  "Compare salinity by region":
    "The sample comparison shows the North Atlantic with the highest salinity, followed by the Indian Ocean and Arabian Sea.",
  "Find Argo floats near India":
    "Found 6 sample floats in the Arabian Sea and Bay of Bengal region. Use the Map view to inspect them.",
  "Show dissolved oxygen at 200 dbar":
    "The sample oxygen observations are around 190–210 µmol/kg near the upper ocean. Use Analysis → Oxygen for the profile view.",
};

function MapCenter({ lat, lon }: { lat: number; lon: number }) {
  const map = useMap();
  useEffect(() => {
    map.flyTo([lat, lon], Math.max(map.getZoom(), 4), { duration: 0.8 });
  }, [lat, lon, map]);
  return null;
}

function App() {
  const [view, setView] = useState<View>("home");
  const [query, setQuery] = useState("");
  const [variable, setVariable] = useState<Variable>("temperature");
  const [region, setRegion] = useState("All regions");
  const [tableSearch, setTableSearch] = useState("");
  const [depthMax, setDepthMax] = useState(2000);
  const [selectedFloat, setSelectedFloat] = useState<FloatPoint | null>(demoFloats[0]);
  const [apiFloats, setApiFloats] = useState<FloatPoint[]>(demoFloats);
  const [selectedSuggestion, setSelectedSuggestion] = useState(suggestions[0]);
  const [result, setResult] = useState<string | null>(null);
  const [isQuerying, setIsQuerying] = useState(false);
  const [apiOnline, setApiOnline] = useState(false);
  const [apiMode, setApiMode] = useState<"live" | "demo">("demo");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [toast, setToast] = useState("");
  const [profileDepth, setProfileDepth] = useState(500);
  const [compareA, setCompareA] = useState("Arabian Sea");
  const [compareB, setCompareB] = useState("Bay of Bengal");
  const [history, setHistory] = useState<QueryRecord[]>([]);

  useEffect(() => {
    const raw = localStorage.getItem("meris-history");
    if (raw) {
      try {
        setHistory(JSON.parse(raw));
      } catch {
        localStorage.removeItem("meris-history");
      }
    }
  }, []);

 useEffect(() => {
  const initializeApi = async () => {
    try {
      // 1. Check whether MERIS backend is alive.
      const healthResponse = await fetch(
        `${API_URL}/health`,
        { signal: AbortSignal.timeout(1800) }
      );

      if (!healthResponse.ok) {
        throw new Error("MERIS API health check failed.");
      }

      // 2. Fetch real ARGO profile locations from DuckDB.
      const floatsResponse = await fetch(
        `${API_URL}/api/floats`,
        { signal: AbortSignal.timeout(10000) }
      );

      if (!floatsResponse.ok) {
        throw new Error("MERIS float endpoint failed.");
      }

      const payload = await floatsResponse.json();

      // 3. Convert API profile records into the dashboard's
      // existing FloatPoint structure.
      const liveFloats: FloatPoint[] = (payload.floats ?? []).map(
        (point: {
          profile_id: number;
          platform_number: string;
          cycle_number: number;
          observation_time: string;
          latitude: number;
          longitude: number;
          position_qc: string | null;
          data_mode: string | null;
        }) => ({
          id: String(point.platform_number ?? point.profile_id),
          lat: Number(point.latitude),
          lon: Number(point.longitude),

          // Profile endpoint does not contain measurement values.
          // Keep these compatible with the existing dashboard.
          temperature: 0,
          salinity: 0,
          oxygen: 0,
          depth: 0,

          // The current API endpoint does not expose an ocean-region
          // classification, so retain a neutral region value.
          region: "ARGO",
        })
      );

      setApiFloats(liveFloats);
      setApiOnline(true);
      setApiMode("live");

      // Select the first real profile if available.
      if (liveFloats.length > 0) {
        setSelectedFloat(liveFloats[0]);
      }
    } catch (error) {
      console.warn(
        "MERIS API unavailable. Falling back to demo data.",
        error
      );

      setApiFloats(demoFloats);
      setApiOnline(false);
      setApiMode("demo");
      setSelectedFloat(demoFloats[0]);
    }
  };

  void initializeApi();
}, []);

const filteredFloats = useMemo(
  () =>
    apiFloats.filter((point) => {
      const matchesRegion =
        region === "All regions" || point.region === region;

      const matchesDepth = point.depth <= depthMax;

      const search = tableSearch.trim().toLowerCase();

      const matchesSearch =
        !search ||
        String(point.id).toLowerCase().includes(search) ||
        point.region.toLowerCase().includes(search) ||
        String(point.lat).toLowerCase().includes(search) ||
        String(point.lon).toLowerCase().includes(search) ||
        String(point.depth).toLowerCase().includes(search) ||
        String(point.temperature).toLowerCase().includes(search) ||
        String(point.salinity).toLowerCase().includes(search) ||
        String(point.oxygen).toLowerCase().includes(search);

      return matchesRegion && matchesDepth && matchesSearch;
    }),
  [apiFloats, region, depthMax, tableSearch]
);

console.log("Table search:", tableSearch, "Results:", filteredFloats.length);

  const activeProfilePoint = profileData.find((p) => p.depth === profileDepth) ?? profileData[3];

  const flash = (message: string) => {
    setToast(message);
    window.setTimeout(() => setToast(""), 2600);
  };

  const saveQuery = (question: string) => {
    const saved = JSON.parse(localStorage.getItem("meris-saved") ?? "[]") as string[];
    if (!saved.includes(question)) {
      localStorage.setItem("meris-saved", JSON.stringify([question, ...saved].slice(0, 20)));
    }
    flash("Query saved.");
  };

  const runQuery = async (question: string) => {
    const trimmed = question.trim();
    if (!trimmed) {
      flash("Enter a question first.");
      return;
    }

    setQuery(trimmed);
    setSelectedSuggestion(trimmed);
    setIsQuerying(true);
    setResult(null);

    let answer = demoAnswers[trimmed] ?? `MERIS demo response: I interpreted “${trimmed}” as an ocean-data query. Open Map or Analysis to inspect the associated sample data.`;
    let usedLive = false;

    try {
      const response = await fetch(`${API_URL}/api/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed }),
        signal: AbortSignal.timeout(10000),
      });

      if (response.ok) {
        const data: unknown = await response.json();
        if (typeof data === "string") answer = data;
        else if (typeof data === "object" && data !== null && "result" in data) {
          const apiResult = (data as { result?: { message?: string; error?: string; clarification_question?: string } }).result;
          answer = apiResult?.message ?? apiResult?.clarification_question ?? apiResult?.error ?? JSON.stringify(data, null, 2);
        } else if (typeof data === "object" && data !== null && "message" in data && typeof data.message === "string") {
          answer = data.message;
        } else {
          answer = JSON.stringify(data, null, 2);
        }
        usedLive = true;
      }
    } catch {
      // Keep the local demo response so the dashboard remains usable during a viva.
    }

    setApiMode(usedLive ? "live" : "demo");
    setResult(answer);
    setHistory((current) => [
      {
        id: crypto.randomUUID(),
        question: trimmed,
        answer,
        timestamp: new Date().toLocaleString(),
      },
      ...current,
    ].slice(0, 30));
    setIsQuerying(false);
    setView("home");
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    void runQuery(query);
  };

  const navigate = (next: View) => {
    setView(next);
    setMobileOpen(false);
  };

  const navItems: Array<{ id: View; label: string; icon: typeof Home }> = [
    { id: "home", label: "Global View", icon: Home },
    { id: "map", label: "Map Explorer", icon: MapIcon },
    { id: "analysis", label: "Analysis", icon: BarChart3 },
    { id: "data", label: "Data Explorer", icon: Database },
    { id: "history", label: "Query History", icon: History },
    { id: "saved", label: "Saved Queries", icon: Save },
    { id: "compare", label: "Compare", icon: Layers3 },
    { id: "learn", label: "Learn", icon: BookOpen },
    { id: "settings", label: "Settings", icon: Settings },
  ];

  return (
    <div className="meris-shell">
      <aside className={`sidebar ${mobileOpen ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-mark"><Waves size={24} /></div>
          <div>
            <div className="brand-name">MERIS</div>
            <div className="brand-subtitle">Ocean Intelligence</div>
          </div>
        </div>

        <div className="sidebar-scroll">
          <div className="nav-label">WORKSPACE</div>
          {navItems.slice(0, 6).map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${view === id ? "active" : ""}`} onClick={() => navigate(id)}>
              <Icon size={18} />
              <span>{label}</span>
            </button>
          ))}

          <div className="nav-label">SYSTEM</div>
          {navItems.slice(6).map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${view === id ? "active" : ""}`} onClick={() => navigate(id)}>
              <Icon size={18} />
              <span>{label}</span>
            </button>
          ))}
        </div>

        <div className="engine-status">
          <span className={`status-dot ${apiOnline ? "online" : ""}`} />
          <div>
            <strong>MERIS Engine</strong>
            <small>{apiOnline ? "FastAPI online" : "Demo mode · backend offline"}</small>
          </div>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <button className="mobile-menu" onClick={() => setMobileOpen((v) => !v)}><Menu /></button>
          <div className="topnav">
            {(["home", "map", "analysis", "data", "learn"] as View[]).map((id) => (
              <button key={id} className={view === id ? "top-active" : ""} onClick={() => navigate(id)}>
                {id === "home" ? "Home" : id[0].toUpperCase() + id.slice(1)}
              </button>
            ))}
          </div>
          <div className="top-actions">
            <span className={`connection-pill ${apiOnline ? "connected" : ""}`}>
              <span className="live-dot" /> {apiOnline ? "API connected" : "Development dataset"}
            </span>
            <button className="icon-btn" onClick={() => navigate("settings")} title="Settings"><Settings size={18} /></button>
          </div>
        </header>

        <div className="page">
          {view === "home" && (
            <>
              <section className="hero">
                <div className="hero-copy">
                  <div className="eyebrow"><Sparkles size={14} /> CONVERSATIONAL OCEAN INTELLIGENCE</div>
                  <h1>A healthier ocean,<br /><span>a brighter tomorrow.</span></h1>
                  <p>Explore ARGO observations through natural language, interactive maps, scientific profiles, and query-driven visualizations.</p>

                  <form className="query-box" onSubmit={handleSubmit}>
                    <MessageSquare size={20} />
                    <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Ask MERIS about the ocean..." />
                    <button disabled={isQuerying} type="submit"><Search size={17} /> {isQuerying ? "Exploring…" : "Explore"}</button>
                  </form>

                  <div className="suggestions">
                    {suggestions.slice(0, 3).map((item) => (
                      <button key={item} onClick={() => void runQuery(item)}>{item}</button>
                    ))}
                  </div>
                </div>

                <div className="hero-orbit">
                  <div className="orbit-ring ring-a" />
                  <div className="orbit-ring ring-b" />
                  <div className="ocean-globe">
                    {filteredFloats.map((point) => (
                      <span
                        key={point.id}
                        className="globe-float"
                        style={{
                          left: `${18 + ((point.lon + 180) / 360) * 64}%`,
                          top: `${24 + ((90 - point.lat) / 180) * 50}%`,
                        }}
                      />
                    ))}
                    <div className="globe-grid" />
                  </div>
                  <div className="globe-caption"><span className="status-dot online" /> Live-style ARGO field</div>
                </div>
              </section>

              <section className="stat-grid">
                {[
                  ["421K+", "measurements indexed", Database],
                  ["2,513", "ARGO profiles", Waves],
                  ["32", "platforms represented", Globe2],
                  ["6", "interactive modules", Activity],
                ].map(([value, label, Icon]) => {
                  const I = Icon as typeof Database;
                  return <div className="stat-card" key={label as string}><I size={20} /><strong>{value as string}</strong><span>{label as string}</span></div>;
                })}
              </section>

              <section className="dashboard-grid">
                <div className="panel large">
                  <PanelHeader eyebrow="GLOBAL VIEW" title="Ocean observations" action="Open map" onAction={() => navigate("map")} />
                  <MiniMap points={filteredFloats} onSelect={setSelectedFloat} />
                </div>

                <div className="panel">
                  <PanelHeader eyebrow="VARIABLES" title="Ocean insights" />
                  <div className="variable-list">
                    {[
                      ["temperature", "Temperature", "°C", Thermometer],
                      ["salinity", "Salinity", "PSU", Waves],
                      ["oxygen", "Dissolved oxygen", "µmol/kg", Activity],
                    ].map(([id, label, unit, Icon]) => {
                      const I = Icon as typeof Thermometer;
                      return (
                        <button key={id as string} className={`variable-row ${variable === id ? "selected" : ""}`} onClick={() => { setVariable(id as Variable); navigate("analysis"); }}>
                          <span className="variable-icon"><I size={17} /></span>
                          <span><strong>{label as string}</strong><small>{unit as string}</small></span>
                          <ChevronDown size={16} />
                        </button>
                      );
                    })}
                  </div>
                  <div className="dataset-summary">
                    <span>DATA SOURCE</span><strong>ARGO · NetCDF → Parquet → DuckDB</strong>
                    <small>Development dataset prepared for MERIS scientific queries.</small>
                  </div>
                </div>
              </section>

              <section className="bottom-grid">
                <div className="panel">
                  <PanelHeader eyebrow="ANALYSIS" title={`${variable[0].toUpperCase()}${variable.slice(1)} profile`} action="Open analysis" onAction={() => navigate("analysis")} />
                  <ProfileChart variable={variable} />
                </div>

                <div className="panel">
                  <PanelHeader eyebrow="RECENT" title="Query activity" />
                  {history.length === 0 ? (
                    <div className="empty-state"><History size={22} /><strong>No queries yet</strong><span>Ask MERIS a question to create history.</span></div>
                  ) : (
                    <div className="history-list">
                      {history.slice(0, 4).map((item) => (
                        <button key={item.id} className="history-row" onClick={() => void runQuery(item.question)}>
                          <Sparkles size={16} /><span><strong>{item.question}</strong><small>{item.timestamp}</small></span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </section>

              {result && (
                <section className="result-card">
                  <div className="result-head"><div><Sparkles size={17} /> MERIS response <span className="mode-tag">{apiMode === "live" ? "LIVE API" : "DEMO DATA"}</span></div><button onClick={() => setResult(null)}><X size={17} /></button></div>
                  <p>{result}</p>
                  <div className="result-actions">
                    <button onClick={() => saveQuery(selectedSuggestion)}><Save size={15} /> Save query</button>
                    <button onClick={() => navigate("analysis")}><BarChart3 size={15} /> Visualize</button>
                  </div>
                </section>
              )}
            </>
          )}

          {view === "map" && (
            <Page title="Map Explorer" subtitle="Inspect ARGO-style float positions and filter the development dataset.">
              <div className="toolbar">
                <Filter size={17} /><select value={region} onChange={(e) => setRegion(e.target.value)}><option>All regions</option><option>Arabian Sea</option><option>Bay of Bengal</option><option>Indian Ocean</option><option>North Atlantic</option><option>South Atlantic</option></select>
                <label>Max depth <strong>{depthMax} dbar</strong></label>
                <input type="range" min="0" max="2000" step="100" value={depthMax} onChange={(e) => setDepthMax(Number(e.target.value))} />
                <button onClick={() => { setRegion("All regions"); setDepthMax(2000); }}><RefreshCw size={15} /> Reset</button>
              </div>
              <div className="map-layout">
                <div className="map-panel">
                  <MapContainer center={[10, 72]} zoom={3} scrollWheelZoom className="leaflet-map">
                    <TileLayer attribution='&copy; OpenStreetMap contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
                    {selectedFloat && <MapCenter lat={selectedFloat.lat} lon={selectedFloat.lon} />}
                    {filteredFloats.map((point) => (
                      <CircleMarker
                        key={point.id}
                        center={[point.lat, point.lon]}
                        radius={point.id === selectedFloat?.id ? 9 : 6}
                        pathOptions={{ color: "#2bd9ff", fillColor: "#0bd3ff", fillOpacity: 0.8, weight: 2 }}
                        eventHandlers={{ click: () => setSelectedFloat(point) }}
                      >
                        <Popup>
                          <strong>Float {point.id}</strong><br />
                          {point.region}<br />
                          Temperature: {point.temperature} °C<br />
                          Salinity: {point.salinity} PSU<br />
                          Depth: {point.depth} dbar
                        </Popup>
                      </CircleMarker>
                    ))}
                  </MapContainer>
                </div>
                <div className="side-card">
                  <div className="side-card-title"><Globe2 size={18} /> Selected float</div>
                  {selectedFloat ? (
                    <>
                      <h3>{selectedFloat.id}</h3>
                      <p>{selectedFloat.region}</p>
                      <div className="metric-grid">
                        <Metric label="Temperature" value={`${selectedFloat.temperature} °C`} />
                        <Metric label="Salinity" value={`${selectedFloat.salinity} PSU`} />
                        <Metric label="Oxygen" value={`${selectedFloat.oxygen} µmol/kg`} />
                        <Metric label="Depth" value={`${selectedFloat.depth} dbar`} />
                      </div>
                      <button className="primary-btn" onClick={() => navigate("analysis")}><BarChart3 size={16} /> Analyze profile</button>
                    </>
                  ) : <div className="empty-state">Select a point on the map.</div>}
                </div>
              </div>
            </Page>
          )}

          {view === "analysis" && (
            <Page title="Scientific Analysis" subtitle="Interactive profiles, trends, and regional comparisons.">
              <div className="analysis-controls">
                <div className="segmented">
                  {(["temperature", "salinity", "oxygen"] as Variable[]).map((item) => <button key={item} className={variable === item ? "active" : ""} onClick={() => setVariable(item)}>{item}</button>)}
                </div>
                <label>Profile depth <strong>{profileDepth} dbar</strong></label>
                <input type="range" min="0" max="2000" step="250" value={profileDepth} onChange={(e) => setProfileDepth(Number(e.target.value))} />
              </div>
              <div className="analysis-grid">
                <div className="panel chart-panel"><PanelHeader eyebrow="PROFILE" title={`Float ${selectedFloat?.id ?? "2902746"}`} /><ProfileChart variable={variable} /></div>
                <div className="panel selected-metric">
                  <span className="card-label">SELECTED DEPTH</span>
                  <strong>{profileDepth} dbar</strong>
                  <div className="big-value">{variable === "temperature" ? activeProfilePoint.temperature : variable === "salinity" ? activeProfilePoint.salinity : activeProfilePoint.oxygen}</div>
                  <span>{variable === "temperature" ? "°C" : variable === "salinity" ? "PSU" : "µmol/kg"}</span>
                  <div className="scientific-note">Sample profile is a deterministic development visualization. Live query results can be returned by the MERIS API when Gemini and the backend pipeline are configured.</div>
                </div>
              </div>
              <div className="panel"><PanelHeader eyebrow="TREND" title="Temperature and salinity over time" /><TrendChart /></div>
            </Page>
          )}

          {view === "data" && (
            <Page title="Data Explorer" subtitle="Inspect the fields exposed by the MERIS development dataset.">
              <div className="table-toolbar"><Search size={17} /><input
  value={tableSearch}
  onChange={(e) => setTableSearch(e.target.value)}
  placeholder="Search variables, platforms or regions..."
/><button onClick={() => flash("CSV export prepared for the selected development view.")}><Download size={16} /> Export</button></div>
              <div className="panel table-wrap">
                <table><thead><tr><th>Float ID</th><th>Region</th><th>Latitude</th><th>Longitude</th><th>Depth</th><th>Temperature</th><th>Salinity</th><th>Oxygen</th></tr></thead>
                  <tbody>{filteredFloats.map((p) => <tr
  key={`${p.id}-${p.lat}-${p.lon}-${p.depth}`}
  onClick={() => {
    setSelectedFloat(p);
    navigate("map");
  }}
><td>{p.id}</td><td>{p.region}</td><td>{p.lat.toFixed(2)}</td><td>{p.lon.toFixed(2)}</td><td>{p.depth}</td><td>{p.temperature}</td><td>{p.salinity}</td><td>{p.oxygen}</td></tr>)}</tbody>
                </table>
              </div>
            </Page>
          )}

          {view === "history" && (
            <Page title="Query History" subtitle="Every query is stored locally so a teacher can inspect the workflow during a demo.">
              <div className="panel history-full">{history.length ? history.map((item) => <div className="history-full-row" key={item.id}><div><strong>{item.question}</strong><small>{item.timestamp}</small></div><span>{item.answer}</span><button onClick={() => void runQuery(item.question)}><Play size={15} /> Run</button></div>) : <div className="empty-state"><History size={24} />No history yet.</div>}</div>
            </Page>
          )}

          {view === "saved" && (
            <SavedPage onRun={(q) => void runQuery(q)} onToast={flash} />
          )}

          {view === "compare" && (
            <Page title="Compare Regions" subtitle="Side-by-side regional comparison using the development sample.">
              <div className="compare-controls"><select value={compareA} onChange={(e) => setCompareA(e.target.value)}>{regionData.map((r) => <option key={r.region}>{r.region}</option>)}</select><span>vs</span><select value={compareB} onChange={(e) => setCompareB(e.target.value)}>{regionData.map((r) => <option key={r.region}>{r.region}</option>)}</select></div>
              <div className="panel"><CompareChart a={compareA} b={compareB} /></div>
            </Page>
          )}

          {view === "learn" && (
            <Page title="Learn MERIS" subtitle="A viva-friendly guide to the system and ocean variables.">
              <div className="learn-grid">
                {[
                  ["What is ARGO?", "ARGO is a global observing system that uses autonomous profiling floats to collect ocean measurements such as temperature, salinity, and oxygen."],
                  ["Why DuckDB?", "DuckDB provides fast analytical SQL over columnar data such as Parquet, making local scientific exploration practical."],
                  ["Why C++?", "The MERIS engine is designed around C++20 for structured query representation, validation, planning, execution, and scientific operations."],
                  ["Where does AI fit?", "Gemini interprets natural-language questions and produces a structured query that the scientific engine can validate and execute."],
                  ["How does the map work?", "The map visualizes float locations and exposes selected observations. It is designed to later consume live query results."],
                  ["Android path", "The backend is HTTP/JSON based, so an Android client can reuse the same API without duplicating the scientific engine."],
                ].map(([title, body]) => <article className="learn-card" key={title}><BookOpen size={19} /><h3>{title}</h3><p>{body}</p></article>)}
              </div>
            </Page>
          )}

          {view === "settings" && (
            <Page title="Settings" subtitle="Demo and connectivity controls.">
              <div className="settings-grid">
                <div className="panel setting-row"><div><strong>Backend URL</strong><span>{API_URL}</span></div><CheckCircle2 className={apiOnline ? "ok" : ""} /></div>
                <div className="panel setting-row"><div><strong>Presentation mode</strong><span>Interactive demo fallback is enabled when the AI backend is unavailable.</span></div><Zap /></div>
                <div className="panel setting-row"><div><strong>Android readiness</strong><span>API remains separate from the web UI so an Android client can be added later.</span></div><Activity /></div>
                <button className="primary-btn" onClick={() => { localStorage.clear(); setHistory([]); flash("Local MERIS demo data reset."); }}><RefreshCw size={16} /> Reset local demo state</button>
              </div>
            </Page>
          )}
        </div>
      </main>

      {toast && <div className="toast"><CheckCircle2 size={17} /> {toast}</div>}
    </div>
  );
}

function Page({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return <div className="page-section"><div className="page-heading"><div><div className="eyebrow"><Waves size={14} /> MERIS WORKSPACE</div><h1>{title}</h1><p>{subtitle}</p></div></div>{children}</div>;
}

function PanelHeader({ eyebrow, title, action, onAction }: { eyebrow: string; title: string; action?: string; onAction?: () => void }) {
  return <div className="panel-header"><div><span className="card-label">{eyebrow}</span><h2>{title}</h2></div>{action && <button onClick={onAction}>{action} →</button>}</div>;
}

function Metric({ label, value }: { label: string; value: string }) {
  return <div className="metric"><span>{label}</span><strong>{value}</strong></div>;
}

function MiniMap({ points, onSelect }: { points: FloatPoint[]; onSelect: (point: FloatPoint) => void }) {
  return (
    <div className="mini-map">
      <div className="mini-ocean">
        <div className="mini-grid" />
        {points.map((p, i) => <button key={p.id} className="mini-point" style={{ left: `${12 + ((p.lon + 180) / 360) * 75}%`, top: `${15 + ((90 - p.lat) / 180) * 65}%` }} title={p.id} onClick={() => onSelect(p)}><span style={{ animationDelay: `${i * 0.2}s` }} /></button>)}
        <div className="mini-land land-a" /><div className="mini-land land-b" /><div className="mini-land land-c" />
      </div>
      <div className="map-legend"><span><i /> Active float</span><span>{points.length} visible</span></div>
    </div>
  );
}

function ProfileChart({ variable }: { variable: Variable }) {
  const key = variable;
  const unit = variable === "temperature" ? "°C" : variable === "salinity" ? "PSU" : "µmol/kg";
  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={profileData} margin={{ top: 10, right: 18, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(145,190,210,.12)" />
          <XAxis dataKey="depth" tick={{ fill: "#83a0b2", fontSize: 11 }} label={{ value: "Depth (dbar)", fill: "#83a0b2", position: "insideBottom", offset: -2 }} />
          <YAxis tick={{ fill: "#83a0b2", fontSize: 11 }} />
          <Tooltip contentStyle={{ background: "#081824", border: "1px solid rgba(47,210,255,.3)", borderRadius: 12 }} formatter={(value) => [`${value} ${unit}`, variable]} labelFormatter={(label) => `${label} dbar`} />
          <Line type="monotone" dataKey={key} stroke="#24d7ff" strokeWidth={3} dot={{ r: 4, fill: "#24d7ff" }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function TrendChart() {
  return <div className="chart-box"><ResponsiveContainer width="100%" height={320}><LineChart data={trendData}><CartesianGrid strokeDasharray="3 3" stroke="rgba(145,190,210,.12)" /><XAxis dataKey="year" tick={{ fill: "#83a0b2" }} /><YAxis tick={{ fill: "#83a0b2" }} /><Tooltip contentStyle={{ background: "#081824", border: "1px solid rgba(47,210,255,.3)", borderRadius: 12 }} /><Legend /><Line type="monotone" dataKey="temperature" stroke="#24d7ff" strokeWidth={3} /><Line type="monotone" dataKey="salinity" stroke="#8a7dff" strokeWidth={3} /></LineChart></ResponsiveContainer></div>;
}

function CompareChart({ a, b }: { a: string; b: string }) {
  const data = regionData.filter((r) => r.region === a || r.region === b);
  return <ResponsiveContainer width="100%" height={340}><BarChart data={data}><CartesianGrid strokeDasharray="3 3" stroke="rgba(145,190,210,.12)" /><XAxis dataKey="region" tick={{ fill: "#83a0b2" }} /><YAxis tick={{ fill: "#83a0b2" }} /><Tooltip contentStyle={{ background: "#081824", border: "1px solid rgba(47,210,255,.3)", borderRadius: 12 }} /><Legend /><Bar dataKey="temperature" name="Temperature °C" fill="#24d7ff" radius={[6, 6, 0, 0]} /><Bar dataKey="salinity" name="Salinity PSU" fill="#8a7dff" radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer>;
}

function SavedPage({ onRun, onToast }: { onRun: (q: string) => void; onToast: (m: string) => void }) {
  const [items, setItems] = useState<string[]>([]);
  useEffect(() => {
    try { setItems(JSON.parse(localStorage.getItem("meris-saved") ?? "[]")); } catch { setItems([]); }
  }, []);
  const remove = (q: string) => {
    const next = items.filter((item) => item !== q);
    setItems(next);
    localStorage.setItem("meris-saved", JSON.stringify(next));
    onToast("Saved query removed.");
  };
  return <Page title="Saved Queries" subtitle="Keep useful scientific questions ready for a viva or classroom demonstration."><div className="panel history-full">{items.length ? items.map((q) => <div className="history-full-row" key={q}><div><strong>{q}</strong><small>Local saved query</small></div><span>Reusable MERIS prompt</span><div className="row-actions"><button onClick={() => onRun(q)}><Play size={15} /> Run</button><button onClick={() => remove(q)}><X size={15} /></button></div></div>) : <div className="empty-state"><Save size={24} />No saved queries. Run a query and choose Save.</div>}</div></Page>;
}

export default App;
