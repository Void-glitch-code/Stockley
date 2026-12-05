
import { useEffect, useState } from "react";

import {
  Globe,
  TrendingUp,
  Activity,
  Star,
  RefreshCw,
} from "lucide-react";

import StatCard from "../components/dashboard/StatCard";
import MarketChart from "../components/dashboard/MarketChart";

import {
  getStocks,
  getStockChart,
} from "../services/stockService";

import { getTrendingStocks } from "../services/marketService";

// Shared dashboard API request
const requestDashboardData = () =>
  Promise.all([
    getStocks(),
    getTrendingStocks(),
  ]);

export default function Dashboard() {
  // Dashboard data
  const [stocks, setStocks] = useState([]);

  const [trending, setTrending] = useState({
    gainers: [],
    losers: [],
  });

  // Dashboard loading and errors
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Historical chart state
  const [selectedSymbol, setSelectedSymbol] = useState("");
  const [chartDays, setChartDays] = useState(100);

  // null = loading, [] = no records
  const [chartData, setChartData] = useState(null);

  // Initial dashboard loading
  useEffect(() => {
    let cancelled = false;

    requestDashboardData()
      .then(([stocksResult, trendingResult]) => {
        if (cancelled) return;

        const stocksData = Array.isArray(stocksResult)
          ? stocksResult
          : stocksResult?.stocks || [];

        setStocks(stocksData);

        setTrending({
          gainers: trendingResult?.gainers || [],
          losers: trendingResult?.losers || [],
        });

        // Select the first available stock automatically
        setSelectedSymbol(
          stocksData[0]?.symbol || ""
        );

        setError("");
      })
      .catch((err) => {
        if (cancelled) return;

        console.error("Dashboard fetch failed:", err);

        setError(
          err.response?.data?.detail ||
          err.message ||
          "Unable to load market data."
        );
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  // Historical chart API request
  useEffect(() => {
    if (!selectedSymbol) return;

    let cancelled = false;

    getStockChart(selectedSymbol, chartDays)
      .then((result) => {
        if (cancelled) return;

        setChartData(
          Array.isArray(result) ? result : []
        );
      })
      .catch((err) => {
        if (cancelled) return;

        console.error("Chart fetch failed:", err);
        setChartData([]);
      });

    return () => {
      cancelled = true;
    };
  }, [selectedSymbol, chartDays]);

  // Manual dashboard refresh
  const handleRefresh = async () => {
    setLoading(true);
    setError("");

    try {
      const [stocksResult, trendingResult] =
        await requestDashboardData();

      const stocksData = Array.isArray(stocksResult)
        ? stocksResult
        : stocksResult?.stocks || [];

      setStocks(stocksData);

      setTrending({
        gainers: trendingResult?.gainers || [],
        losers: trendingResult?.losers || [],
      });

      // Preserve current selection if it still exists
      const selectedStillExists = stocksData.some(
        (stock) => stock.symbol === selectedSymbol
      );

      if (!selectedStillExists) {
        setSelectedSymbol(
          stocksData[0]?.symbol || ""
        );
        setChartData(null);
      }
    } catch (err) {
      console.error("Dashboard refresh failed:", err);

      setError(
        err.response?.data?.detail ||
        err.message ||
        "Unable to refresh market data."
      );
    } finally {
      setLoading(false);
    }
  };

  // Chart selection handlers
  const handleSymbolChange = (event) => {
    setChartData(null);
    setSelectedSymbol(event.target.value);
  };

  const handlePeriodChange = (days) => {
    if (days === chartDays) return;

    setChartData(null);
    setChartDays(days);
  };

  const moversCount =
    trending.gainers.length + trending.losers.length;

  return (
    <>
      {/* DASHBOARD HEADING */}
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

      {/* ERROR MESSAGE */}
      {error && (
        <div className="panel dashboard-error">
          <p className="negative">{error}</p>

          <button
            className="panel-action"
            onClick={handleRefresh}
            style={{ marginTop: 12 }}
          >
            <RefreshCw size={14} />
            Retry connection
          </button>
        </div>
      )}

      {/* STATISTICS */}
      <section className="stats-grid">
        <StatCard
          title="Indian Markets"
          value="—"
          subtitle="Index integration pending"
          icon={Globe}
        />

        <StatCard
          title="Global Markets"
          value="—"
          subtitle="Index integration pending"
          icon={TrendingUp}
        />

        <StatCard
          title="Available Stocks"
          value={loading ? "..." : stocks.length}
          subtitle="Stocks in your database"
          icon={Activity}
        />

        <StatCard
          title="Market Movers"
          value={loading ? "..." : moversCount}
          subtitle="Gainers and losers"
          icon={Star}
        />
      </section>

      {/* MAIN DASHBOARD GRID */}
      <section className="dashboard-grid">

        {/* MARKET PERFORMANCE CHART */}
        <div className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <div className="eyebrow">
                MARKET INTELLIGENCE
              </div>

              <h2>Market performance</h2>
            </div>

            <select
              className="chart-select"
              value={selectedSymbol}
              onChange={handleSymbolChange}
              disabled={!stocks.length || loading}
            >
              {stocks.map((stock) => (
                <option
                  key={stock.symbol}
                  value={stock.symbol}
                >
                  {stock.symbol}
                </option>
              ))}
            </select>
          </div>

          {/* HISTORICAL PERIOD CONTROLS */}
          <div className="chart-controls">
            {[30, 60, 100].map((days) => (
              <button
                key={days}
                className={
                  chartDays === days
                    ? "chart-period active"
                    : "chart-period"
                }
                onClick={() => handlePeriodChange(days)}
                disabled={!selectedSymbol}
              >
                {days}D
              </button>
            ))}
          </div>

          {/* CHART */}
          <div className="market-chart">
            <MarketChart
              data={chartData || []}
              loading={chartData === null}
              symbol={selectedSymbol}
            />
          </div>
        </div>

        {/* MARKET MOVERS */}
        <div className="panel movers-panel">
          <div className="panel-heading">
            <div>
              <div className="eyebrow">
                MARKET ACTIVITY
              </div>

              <h2>Market movers</h2>
            </div>

            <TrendingUp size={19} className="gold" />
          </div>

          {loading ? (
            <div className="empty-section">
              <Activity size={25} />
              <h3>Loading market data...</h3>
            </div>
          ) : moversCount === 0 ? (
            <div className="empty-section">
              <Activity size={25} />
              <h3>No market movers available</h3>
              <p>
                The backend returned no gainers or losers.
              </p>
            </div>
          ) : (
            <div className="movers-list">
              {[...trending.gainers, ...trending.losers].map(
                (stock, index) => (
                  <div
                    className="mover-item"
                    key={`${stock.symbol}-${index}`}
                  >
                    <div>
                      <strong>{stock.symbol}</strong>
                      <span>{stock.name}</span>
                    </div>

                    <div className="mover-value">
                      <strong>
                        ₹{Number(stock.price).toFixed(2)}
                      </strong>

                      <span
                        className={
                          Number(stock.pct_change) >= 0
                            ? "positive"
                            : "negative"
                        }
                      >
                        {Number(stock.pct_change) > 0 ? "+" : ""}
                        {Number(stock.pct_change).toFixed(2)}%
                      </span>
                    </div>
                  </div>
                )
              )}
            </div>
          )}
        </div>
      </section>

      {/* AVAILABLE STOCKS */}
      <section className="panel watchlist-panel">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">
              PERSONAL TRACKER
            </div>

            <h2>Available stocks</h2>
          </div>

          <button
            className="panel-action"
            onClick={handleRefresh}
            disabled={loading}
          >
            <RefreshCw size={14} />
            Refresh
          </button>
        </div>

        {loading ? (
          <div className="empty-section">
            <Activity size={25} />
            <h3>Loading stocks...</h3>
          </div>
        ) : stocks.length === 0 ? (
          <div className="empty-section">
            <Star size={25} />
            <h3>No stocks found</h3>
            <p>
              Your backend returned an empty stock catalogue.
            </p>
          </div>
        ) : (
          <div className="stock-list">
            {stocks.slice(0, 8).map((stock, index) => (
              <div
                className="mover-item"
                key={stock.symbol || index}
              >
                <div>
                  <strong>{stock.symbol}</strong>
                  <span>{stock.name}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* DISCLAIMER */}
      <div className="dashboard-disclaimer">
        Stockley is an educational market analytics platform.
        Predictions and historical data are not investment guarantees.
      </div>
    </>
  );
}
