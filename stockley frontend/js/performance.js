/* ==========================================================================
   performance.js — matches performance.py's actual response exactly:
     returns: {"1W":{pct_change,as_of_date,note}, ..., "YTD":{...}}
     volatility: {"1M":{window_days,annualized_pct,note}, "3M":{...}}
     fifty_two_week: {low,high,current,position_pct} | null

   Horizons are 1W/1M/3M/6M/YTD/1Y (NOT 1D -- your backend doesn't compute
   a 1-day return here), and each value is nested, not a bare number.
   ========================================================================== */

const RETURN_HORIZONS = ["1W", "1M", "3M", "6M", "YTD", "1Y"];

const Performance = {
  async render() {
    if (!state.stocks.length) return;
    if (!state.performance.symbol) state.performance.symbol = state.forecast.symbol || state.stocks[0].symbol;

    const select = document.getElementById("performanceSymbolSelect");
    if (!select.dataset.built) {
      select.dataset.built = "1";
      select.innerHTML = state.stocks.map((s) => `<option value="${s.symbol}">${s.symbol} — ${s.name || ""}</option>`).join("");
      select.addEventListener("change", () => {
        state.performance.symbol = select.value;
        this.load();
      });
    }
    select.value = state.performance.symbol;
    await this.load();
  },

  async load() {
    const symbol = state.performance.symbol;
    const s = Stocks.get(symbol);
    document.getElementById("performanceLabel").textContent = `${symbol} — ${s?.name || ""}`;

    let data;
    try {
      data = await Api.getPerformance(symbol);
    } catch (err) {
      document.getElementById("returnsRow").innerHTML = `<p class="muted-message">Couldn't load performance data: ${err.message}</p>`;
      document.getElementById("volRow").innerHTML = "";
      document.getElementById("rangeBarWrap").innerHTML = "";
      return;
    }

    document.getElementById("returnsRow").innerHTML = RETURN_HORIZONS.map((label) => {
      const point = data.returns?.[label];
      return `
        <div class="returns-cell">
          <div class="stat-label">${label}</div>
          ${badgeHtml(point?.pct_change, point?.note)}
        </div>`;
    }).join("");

    const vol1M = data.volatility?.["1M"];
    const vol3M = data.volatility?.["3M"];
    document.getElementById("volRow").innerHTML = `
      <div class="stat-card">
        <div class="stat-label">Volatility (1M, annualized)</div>
        <div class="stat-value">${vol1M?.annualized_pct != null ? vol1M.annualized_pct.toFixed(2) + "%" : "N/A"}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Volatility (3M, annualized)</div>
        <div class="stat-value">${vol3M?.annualized_pct != null ? vol3M.annualized_pct.toFixed(2) + "%" : "N/A"}</div>
      </div>
    `;

    const fw = data.fifty_two_week;
    if (!fw) {
      document.getElementById("rangeBarWrap").innerHTML = `<p class="muted-message">Not enough history for a 52-week range yet.</p>`;
      return;
    }
    const pos = Math.max(0, Math.min(100, fw.position_pct));
    document.getElementById("rangeBarWrap").innerHTML = `
      <div class="card-label">52-Week Range</div>
      <div class="range-bar"><div class="range-bar-marker" style="left:${pos}%;"></div></div>
      <div class="range-labels">
        <span>${fmt.price(fw.low, symbol)}</span>
        <span>Current: ${fmt.price(fw.current, symbol)}</span>
        <span>${fmt.price(fw.high, symbol)}</span>
      </div>
    `;
  },
};