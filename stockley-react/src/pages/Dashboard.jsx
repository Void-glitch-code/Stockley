import {
  Globe,
  TrendingUp,
  Activity,
  Star,
  ArrowUpRight,
} from "lucide-react";

import StatCard from "../components/dashboard/StatCard";
import MarketChart from "../components/dashboard/MarketChart";

export default function Dashboard() {
  return (
    <>
      <section className="dashboard-heading">
        <div>
          <div className="eyebrow">
            YOUR MARKET INTELLIGENCE
          </div>

          <h1>
            Market overview<span>.</span>
          </h1>

          <p>
            Understand the markets. Explore the data.
            Discover the patterns.
          </p>
        </div>

        <div className="dashboard-tag">
          <Activity size={15} />
          Educational analytics
        </div>
      </section>

      <section className="stats-grid">
        <StatCard
          title="Indian Markets"
          value="—"
          subtitle="Awaiting market data"
          icon={Globe}
        />

        <StatCard
          title="Global Markets"
          value="—"
          subtitle="Awaiting market data"
          icon={TrendingUp}
        />

        <StatCard
          title="Market Movers"
          value="—"
          subtitle="Awaiting market data"
          icon={Activity}
        />

        <StatCard
          title="Watchlist"
          value="—"
          subtitle="Your tracked stocks"
          icon={Star}
        />
      </section>

      <section className="dashboard-grid">
        <div className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <div className="eyebrow">
                MARKET INTELLIGENCE
              </div>
              <h2>Market performance</h2>
            </div>

            <button className="panel-action">
              Historical analysis
              <ArrowUpRight size={15} />
            </button>
          </div>

          <div className="chart-controls">
            <span className="chart-active-label">Market index</span>
            <span>1D</span>
            <span>1W</span>
            <span>1M</span>
            <span>1Y</span>
            <span>ALL</span>
          </div>

          <div className="market-chart">
            <MarketChart />
          </div>
        </div>

        <div className="panel movers-panel">
          <div className="panel-heading">
            <div>
              <div className="eyebrow">MARKET ACTIVITY</div>
              <h2>Market movers</h2>
            </div>

            <TrendingUp size={19} className="gold" />
          </div>

          <div className="empty-section">
            <Activity size={25} />
            <h3>Awaiting market data</h3>
            <p>Top gainers and losers will appear here.</p>
          </div>
        </div>
      </section>

      <section className="panel watchlist-panel">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">PERSONAL TRACKER</div>
            <h2>Watchlist overview</h2>
          </div>

          <button className="panel-action">
            View all <ArrowUpRight size={15} />
          </button>
        </div>

        <div className="empty-section watchlist-empty">
          <Star size={25} />
          <h3>Your watchlist starts here</h3>
          <p>
            Track Indian and international stocks in one place.
          </p>
        </div>
      </section>

      <div className="dashboard-disclaimer">
        Stockley is an educational market analytics platform.
        Predictions and historical data are not investment guarantees.
      </div>
    </>
  );
}