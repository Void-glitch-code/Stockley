/* ==========================================================================
   utils.js — formatting helpers + TradingView symbol mapping.
   No dependencies on other files. Load first.
   ========================================================================== */

const fmt = {
  price(n, symbol) {
    if (n == null || Number.isNaN(n)) return "—";
    const currency = symbol && symbol.endsWith(".NS") || symbol && symbol.endsWith(".BSE") ? "₹" : "$";
    return currency + Number(n).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  },
  pct(n) {
    if (n == null || Number.isNaN(n)) return "—";
    return (n >= 0 ? "+" : "") + Number(n).toFixed(2) + "%";
  },
  num(n) {
    if (n == null) return "—";
    if (n >= 1e6) return (n / 1e6).toFixed(2) + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
    return String(n);
  },
  badgeClass(n) {
    if (n == null || Number.isNaN(n)) return "badge-muted";
    if (n > 0) return "badge-green";
    if (n < 0) return "badge-red";
    return "badge-flat";
  },
};

function badgeHtml(pct, note) {
  if (pct == null) {
    return `<span class="badge badge-muted"${note ? ` title="${note}"` : ""}>N/A</span>`;
  }
  return `<span class="badge ${fmt.badgeClass(pct)}">${fmt.pct(pct)}</span>`;
}

/* ==========================================================================
   TradingView symbol mapping — mirrors app/ml + Streamlit's logic exactly.
   .NS -> NSE:, .BSE -> BSE:, everything else defaults to NASDAQ (your
   current global quick-access stocks are all NASDAQ-listed). Extend
   GLOBAL_EXCHANGE_OVERRIDES if you add NYSE-listed stocks later.
   ========================================================================== */
const GLOBAL_EXCHANGE_OVERRIDES = {
  AAPL: "NASDAQ", NVDA: "NASDAQ", MSFT: "NASDAQ", GOOGL: "NASDAQ", AMD: "NASDAQ",
};

function toTradingViewSymbol(symbol) {
  if (symbol.endsWith(".NS")) return `NSE:${symbol.slice(0, -3)}`;
  if (symbol.endsWith(".BSE")) return `BSE:${symbol.slice(0, -4)}`;
  const exchange = GLOBAL_EXCHANGE_OVERRIDES[symbol] || "NASDAQ";
  return `${exchange}:${symbol}`;
}

function tradingViewLink(symbol) {
  const tv = toTradingViewSymbol(symbol);
  const [exchange, ticker] = tv.split(":");
  return `https://www.tradingview.com/symbols/${exchange}-${ticker}/`;
}