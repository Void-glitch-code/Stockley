
import { Menu, Search, Bell } from "lucide-react";
import { useLocation } from "react-router-dom";

const pageNames = {
  "/": "Overview",
  "/forecast": "Forecasting",
  "/performance": "Performance",
  "/watchlist": "Watchlist",
  "/learn": "Learning Centre",
};

export default function Topbar({ onMenu }) {
  const { pathname } = useLocation();

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button className="menu-button" onClick={onMenu}>
          <Menu size={21} />
        </button>

        <div className="breadcrumb">
          Workspace <span>/</span>
          {pageNames[pathname] || "Stock Details"}
        </div>
      </div>

      <div className="topbar-right">
        <div className="market-indicator">
          <span className="indicator-dot" />
          MARKET DATA
        </div>

        <button className="topbar-icon" aria-label="Search">
          <Search size={19} />
        </button>

        <button className="topbar-icon" aria-label="Notifications">
          <Bell size={19} />
        </button>

        <div className="topbar-avatar">S</div>
      </div>
    </header>
  );
}
