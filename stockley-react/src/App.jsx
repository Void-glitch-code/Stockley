import { useEffect, useState } from "react";
import { Routes, Route } from "react-router-dom";

import {
  TrendingUp,
  ChartNoAxesCombined,
  Star,
  GraduationCap,
} from "lucide-react";

import Sidebar from "./components/layout/Sidebar";
import Topbar from "./components/layout/Topbar";
import Dashboard from "./pages/Dashboard";

import { checkBackend } from "./services/api";

function PlaceholderPage({ title, description, icon: Icon }) {
  return (
    <section className="placeholder-page">
      <div className="eyebrow">STOCKLEY WORKSPACE</div>

      <h1>{title}<span>.</span></h1>

      <p>{description}</p>

      <div className="panel empty-section">
        <Icon size={30} />
        <h3>Module ready for implementation</h3>
        <p>
          This module will connect to your existing FastAPI backend.
        </p>
      </div>
    </section>
  );
}

function BackendStatus() {
  const [status, setStatus] = useState("checking");

  useEffect(() => {
    let active = true;

    checkBackend()
      .then(() => {
        if (active) setStatus("connected");
      })
      .catch(() => {
        if (active) setStatus("offline");
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <span className={`backend-status ${status}`}>
      <span className="indicator-dot" />
      API {status.toUpperCase()}
    </span>
  );
}

export default function App() {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <div className="app-shell">
      <Sidebar
        open={menuOpen}
        onClose={() => setMenuOpen(false)}
      />

      <main className="main-area">
        <Topbar onMenu={() => setMenuOpen(true)} />

        <div className="page-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />

            <Route
              path="/forecast"
              element={
                <PlaceholderPage
                  title="Forecasting"
                  description="Explore machine learning predictions and future price scenarios."
                  icon={TrendingUp}
                />
              }
            />

            <Route
              path="/performance"
              element={
                <PlaceholderPage
                  title="Performance analytics"
                  description="Evaluate historical returns and model performance."
                  icon={ChartNoAxesCombined}
                />
              }
            />

            <Route
              path="/watchlist"
              element={
                <PlaceholderPage
                  title="Your watchlist"
                  description="Follow the stocks that matter to you."
                  icon={Star}
                />
              }
            />

            <Route
              path="/learn"
              element={
                <PlaceholderPage
                  title="Learning centre"
                  description="Build your understanding of financial markets."
                  icon={GraduationCap}
                />
              }
            />
          </Routes>
        </div>

        <footer className="app-footer">
          <span>STOCKLEY © 2026</span>
          <BackendStatus />
          <span>EDUCATION · ANALYTICS · ML</span>
        </footer>
      </main>
    </div>
  );
}