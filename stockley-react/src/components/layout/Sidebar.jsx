
import { NavLink } from "react-router-dom";

import {
  LayoutDashboard,
  TrendingUp,
  ChartNoAxesCombined,
  Star,
  GraduationCap,
  Settings,
  X,
} from "lucide-react";

const links = [
  { name: "Overview", path: "/", icon: LayoutDashboard },
  { name: "Forecasting", path: "/forecast", icon: TrendingUp },
  { name: "Performance", path: "/performance", icon: ChartNoAxesCombined },
  { name: "Watchlist", path: "/watchlist", icon: Star },
  { name: "Learning", path: "/learn", icon: GraduationCap },
];

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && (
        <div className="sidebar-overlay" onClick={onClose} />
      )}

      <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon">
            <ChartNoAxesCombined size={22} />
          </div>

          <span>
            stockley<span className="brand-accent">.</span>
          </span>

          <button className="sidebar-close" onClick={onClose}>
            <X size={19} />
          </button>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          {links.map(({ name, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              end={path === "/"}
              onClick={onClose}
              className={({ isActive }) =>
                `sidebar-link ${isActive ? "active" : ""}`
              }
            >
              <Icon size={19} strokeWidth={1.8} />
              <span>{name}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="learning-card">
            <GraduationCap size={22} />

            <h4>Understand the markets</h4>

            <p>
              Learn financial concepts and understand
              the intelligence behind market movements.
            </p>

            <NavLink to="/learn" onClick={onClose}>
              Explore learning →
            </NavLink>
          </div>

          <div className="user-profile">
            <div className="user-avatar">S</div>

            <div>
              <strong>Stockley User</strong>
              <span>Personal workspace</span>
            </div>

            <Settings size={17} />
          </div>
        </div>
      </aside>
    </>
  );
}
