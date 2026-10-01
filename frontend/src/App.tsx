import {
  BarChart3,
  Database,
  Globe2,
  Home,
  Layers3,
  MessageSquare,
  Search,
  Settings,
  Sparkles,
  Waves,
} from "lucide-react";
import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

type QueryResult = {
  user_message?: string;
  parsed_query?: {
    status?: string;
    query?: {
      variables?: string[];
      operation?: string;
      filters?: {
        pressure?: {
          min_pressure?: number | null;
          max_pressure?: number | null;
          unit?: string;
        };
      };
    };
    clarification_question?: string | null;
  };
  result?: {
    success?: boolean;
    message?: string;
    values?: {
      column: string;
      value: string;
    }[];
    provenance?: {
      dataset_name?: string;
      dataset_version?: string;
      source?: string;
      execution_engine?: string;
      qc_policy?: string;
      measurement_mode?: string;
    };
  };
};

function App() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [queryResult, setQueryResult] = useState<QueryResult | null>(null);
  const [error, setError] = useState("");

  const runQuery = async (message?: string) => {
    const userMessage = (message ?? query).trim();

    if (!userMessage || loading) {
      return;
    }

    setQuery(userMessage);
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/api/query`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({
          message: userMessage,
        }),
      });

      if (!response.ok) {
        throw new Error(`MERIS API returned HTTP ${response.status}`);
      }

      const data: QueryResult = await response.json();

      setQueryResult(data);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Unable to connect to the MERIS API.";

      setError(message);
      setQueryResult(null);
    } finally {
      setLoading(false);
    }
  };

  const averageTemperature =
    queryResult?.result?.values?.find(
      (item) => item.column === "average_temperature",
    )?.value ?? "10.3";

  const observationCount =
    queryResult?.result?.values?.find(
      (item) => item.column === "observation_count",
    )?.value ?? "134,551";

  const pressureRange =
    queryResult?.parsed_query?.query?.filters?.pressure;

  const pressureText =
    pressureRange?.min_pressure != null &&
    pressureRange?.max_pressure != null
      ? `${pressureRange.min_pressure}–${pressureRange.max_pressure} dbar`
      : "500–1000 dbar";

  return (
    <div className="meris-app">
      {/* =====================================================
          SIDEBAR
          ===================================================== */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <Waves size={22} />
          </div>

          <div>
            <div className="brand-name">MERIS</div>
            <div className="brand-subtitle">Ocean Intelligence</div>
          </div>
        </div>

        <nav className="sidebar-nav">
          <div className="nav-section">WORKSPACE</div>

          <button className="nav-item active">
            <Home size={18} />
            <span>Global View</span>
          </button>

          <button className="nav-item">
            <BarChart3 size={18} />
            <span>My Analysis</span>
          </button>

          <button className="nav-item">
            <Database size={18} />
            <span>Saved Queries</span>
          </button>

          <button className="nav-item">
            <Layers3 size={18} />
            <span>Compare</span>
          </button>

          <div className="nav-section">SYSTEM</div>

          <button className="nav-item">
            <Globe2 size={18} />
            <span>Data Explorer</span>
          </button>

          <button className="nav-item">
            <Settings size={18} />
            <span>Settings</span>
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="engine-status">
            <span className="status-dot" />

            <div>
              <strong>MERIS Engine</strong>
              <small>DuckDB connected</small>
            </div>
          </div>
        </div>
      </aside>

      {/* =====================================================
          MAIN CONTENT
          ===================================================== */}
      <main className="main-content">
        {/* ---------- TOPBAR ---------- */}

        <header className="topbar">
          <div className="topbar-links">
            <span className="topbar-active">Home</span>
            <span>Map</span>
            <span>Analysis</span>
            <span>Data</span>
            <span>Learn</span>
          </div>

          <div className="topbar-version">
            <span className="live-dot" />
            Development Dataset
          </div>
        </header>

        {/* =================================================
            HERO
            ================================================= */}

        <section className="hero">
          <div>
            <div className="eyebrow">
              <Sparkles size={15} />
              CONVERSATIONAL OCEAN INTELLIGENCE
            </div>

            <h1>
              Explore the ocean
              <br />
              through <span>conversation.</span>
            </h1>

            <p>
              Ask questions about ARGO observations in natural language.
              MERIS converts your question into a scientific query and
              executes it against verified ocean data.
            </p>
          </div>

          {/* ---------- QUERY BOX ---------- */}

          <div className="query-box">
            <div className="query-icon">
              <MessageSquare size={20} />
            </div>

            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter") {
                  void runQuery();
                }
              }}
              type="text"
              placeholder="Ask MERIS about the ocean..."
              disabled={loading}
            />

            <button
              className="query-button"
              onClick={() => void runQuery()}
              disabled={loading || !query.trim()}
            >
              <Search size={18} />

              {loading ? "Querying..." : "Explore"}
            </button>
          </div>

          {/* ---------- SUGGESTIONS ---------- */}

          <div className="suggestions">
            <button
              onClick={() =>
                void runQuery(
                  "What is the average temperature between 500 and 1000 dbar?",
                )
              }
            >
              Average temperature between 500–1000 dbar
            </button>

            <button
              onClick={() =>
                void runQuery("Show a temperature profile for float 1901517")
              }
            >
              Show a temperature profile
            </button>

            <button
              onClick={() =>
                void runQuery(
                  "What is the average salinity between 10 and 20 degrees north?",
                )
              }
            >
              Compare salinity by region
            </button>
          </div>

          {/* ---------- ERROR ---------- */}

          {error && (
            <div className="query-error">
              <strong>MERIS connection error</strong>
              <span>{error}</span>
            </div>
          )}

          {/* ---------- QUERY RESULT ---------- */}

          {queryResult && (
            <div className="query-result">
              <div className="query-result-header">
                <div>
                  <span className="card-label">LATEST RESULT</span>

                  <h3>
                    {queryResult.parsed_query?.query?.operation === "average"
                      ? "Average measurement"
                      : "MERIS query result"}
                  </h3>
                </div>

                <span className="result-status">
                  {queryResult.result?.success ? "VERIFIED" : "FAILED"}
                </span>
              </div>

              <div className="result-main">
                <strong>{averageTemperature}°C</strong>

                <span>
                  Average temperature at {pressureText}
                </span>
              </div>

              <div className="result-meta">
                <span>
                  {observationCount} observations
                </span>

                <span>
                  {queryResult.result?.provenance?.execution_engine ??
                    "DuckDB"}
                </span>

                <span>
                  {queryResult.result?.provenance?.dataset_version ??
                    "development-v1"}
                </span>
              </div>
            </div>
          )}
        </section>

        {/* =================================================
            DASHBOARD
            ================================================= */}

        <section className="dashboard-grid">
          {/* ---------- GLOBAL VIEW ---------- */}

          <div className="ocean-card globe-card">
            <div className="card-header">
              <div>
                <span className="card-label">GLOBAL VIEW</span>
                <h2>ARGO Ocean Field</h2>
              </div>

              <button className="icon-button">
                <Globe2 size={18} />
              </button>
            </div>

            <div className="ocean-visual">
              <div className="glow glow-one" />
              <div className="glow glow-two" />

              <div className="globe">
                <div className="latitude latitude-1" />
                <div className="latitude latitude-2" />
                <div className="latitude latitude-3" />

                <div className="longitude longitude-1" />
                <div className="longitude longitude-2" />
                <div className="longitude longitude-3" />

                <span className="float float-1" />
                <span className="float float-2" />
                <span className="float float-3" />
                <span className="float float-4" />
                <span className="float float-5" />
              </div>

              <div className="globe-caption">
                <span className="status-dot" />
                ARGO observations
              </div>
            </div>
          </div>

          {/* ---------- INSIGHTS ---------- */}

          <div className="insights-column">
            <div className="section-title">
              <div>
                <span className="card-label">DATASET</span>
                <h2>Ocean Insights</h2>
              </div>
            </div>

            <div className="insight-card">
              <Database size={20} />

              <div>
                <strong>421K+</strong>
                <span>measurements loaded</span>
              </div>
            </div>

            <div className="insight-card">
              <Waves size={20} />

              <div>
                <strong>2,513</strong>
                <span>ARGO profiles indexed</span>
              </div>
            </div>

            <div className="insight-card">
              <Globe2 size={20} />

              <div>
                <strong>32</strong>
                <span>platforms represented</span>
              </div>
            </div>

            <div className="dataset-card">
              <div className="dataset-card-top">
                <span>DATA SOURCE</span>
                <span className="dataset-badge">ARGO</span>
              </div>

              <h3>Development Dataset</h3>

              <p>
                Pressure, temperature and salinity observations with
                provenance metadata and QC information.
              </p>

              <div className="dataset-meta">
                <span>development-v1</span>
                <span>DuckDB</span>
              </div>
            </div>
          </div>
        </section>

        {/* =================================================
            BOTTOM GRID
            ================================================= */}

        <section className="bottom-grid">
          {/* ---------- ANALYSIS ---------- */}

          <div className="ocean-card analysis-card">
            <div className="card-header">
              <div>
                <span className="card-label">ANALYSIS</span>
                <h2>Temperature by Pressure</h2>
              </div>

              <span className="unit-badge">°C</span>
            </div>

            <div className="chart">
              <div className="chart-line line-one" />
              <div className="chart-line line-two" />
              <div className="chart-line line-three" />

              <div className="chart-area">
                <div className="chart-fill" />
                <div className="chart-path" />
              </div>

              <div className="chart-labels">
                <span>0</span>
                <span>100</span>
                <span>500</span>
                <span>1000+</span>
              </div>
            </div>
          </div>

          {/* ---------- QUERY ACTIVITY ---------- */}

          <div className="ocean-card activity-card">
            <div className="card-header">
              <div>
                <span className="card-label">RECENT</span>
                <h2>Query Activity</h2>
              </div>
            </div>

            <div className="activity-item">
              <div className="activity-icon">
                <Sparkles size={16} />
              </div>

              <div>
                <strong>Average temperature</strong>
                <span>{pressureText}</span>
              </div>

              <small>{averageTemperature}°C</small>
            </div>

            <div className="activity-item">
              <div className="activity-icon">
                <Waves size={16} />
              </div>

              <div>
                <strong>Salinity analysis</strong>
                <span>10°N–20°N</span>
              </div>

              <small>35.6 PSU</small>
            </div>

            <div className="activity-item">
              <div className="activity-icon">
                <Globe2 size={16} />
              </div>

              <div>
                <strong>Platform profile</strong>
                <span>1901517</span>
              </div>

              <small>ARGO</small>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;