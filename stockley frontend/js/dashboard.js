/* ==========================================================================
   dashboard.js — quick-access grid (5 fixed global stocks, live price+%
   from a lightweight 5-day detail call, same as the Streamlit version's
   fetch_quick_stats) and market movers (straight from /market/trending).
   ========================================================================== */

const Dashboard = {
  async render() {
    if (!state.stocks.length) return;
    await Promise.all([this.renderQuickGrid(), this.renderMovers()]);
  },

  async renderQuickGrid() {
    const grid = document.getElementById("quickAccessGrid");
    const symbols = state.stocks.map((s) => s.symbol);

    const tiles = await Promise.all(CONFIG.QUICK_ACCESS.map(async ([sym, displayName]) => {
      if (!symbols.includes(sym)) {
        return `<div class="quick-tile">
          <div class="quick-tile-name">${displayName}</div>
          <div class="quick-tile-symbol">${sym}</div>
          <div class="quick-tile-price">Not tracked yet</div>
        </div>`;
      }
      let pct = null, price = null;
      try {
        const detail = await Api.getStockDetail(sym, 5);
        const prices = detail.prices || [];
        price = detail.last_price ?? (prices.length ? prices[prices.length - 1].close : null);
        if (prices.length >= 2) {
          const prev = prices[prices.length - 2].close;
          const last = prices[prices.length - 1].close;
          pct = ((last - prev) / prev) * 100;
        }
      } catch (_) { /* leave price/pct null, tile still renders */ }

      return `<div class="quick-tile" data-symbol="${sym}">
        <div class="quick-tile-name">${displayName}</div>
        <div class="quick-tile-symbol">${sym}</div>
        <div class="quick-tile-price">${fmt.price(price, sym)}</div>
        ${badgeHtml(pct)}
      </div>`;
    }));

    grid.innerHTML = tiles.join("");
    grid.querySelectorAll(".quick-tile[data-symbol]").forEach((tile) => {
      tile.addEventListener("click", () => {
        state.forecast.symbol = tile.dataset.symbol;
        location.hash = "#/forecast";
      });
    });
  },

  async renderMovers() {
    let trending;
    try {
      trending = await Api.getTrending();
    } catch (err) {
      document.getElementById("gainersList").innerHTML = `<p class="muted-message">${err.message}</p>`;
      document.getElementById("losersList").innerHTML = "";
      return;
    }

    const row = (s) => `
      <div class="movers-row" data-symbol="${s.symbol}" style="cursor:pointer;">
        <div>
          <div class="movers-row-symbol">${s.symbol}</div>
          <div class="movers-row-name">${s.name || ""}</div>
        </div>
        <div class="movers-row-right">
          <div class="movers-row-price">${fmt.price(s.price, s.symbol)}</div>
          ${badgeHtml(s.pct_change)}
        </div>
      </div>`;

    document.getElementById("gainersList").innerHTML = (trending.gainers || []).map(row).join("")
      || `<p class="muted-message">No gainers to show.</p>`;
    document.getElementById("losersList").innerHTML = (trending.losers || []).map(row).join("")
      || `<p class="muted-message">No losers to show.</p>`;

    document.querySelectorAll("#gainersList .movers-row, #losersList .movers-row").forEach((el) => {
      el.addEventListener("click", () => {
        state.forecast.symbol = el.dataset.symbol;
        location.hash = "#/forecast";
      });
    });
  },
};