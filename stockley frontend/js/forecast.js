/* ==========================================================================
   forecast.js — the full stock deep-dive. Fixes from the old script:
     - stat cards now use real fields (last_price, day range from prices,
       predicted_next_close from /predict, NOT invented prevClose/beatBaseline)
     - TradingView now uses the free embed-widget-symbol-overview.js script
       (dynamically injected), not `new TradingView.widget(...)` which needs
       the paid tv.js library that was never even loaded
     - fan chart reads {horizon_days, predicted_price, lower_bound,
       upper_bound} -- your forecast.py's actual shape, not {date,predicted,
       lower,upper}
   ========================================================================== */

const Forecast = {
  async render() {
    if (!state.stocks.length) return;
    if (!state.forecast.symbol) state.forecast.symbol = state.stocks[0].symbol;

    this.renderTickerPills();
    this.renderHorizonPills();
    if (!state.forecast.chartsInitialized) {
      this.initCharts();
      state.forecast.chartsInitialized = true;
    }
    await this.loadSymbol();
  },

  renderTickerPills() {
    const wrap = document.getElementById("tickerPills");
    wrap.innerHTML = state.stocks.map((s) =>
      `<button class="pill ${s.symbol === state.forecast.symbol ? "active" : ""}" data-symbol="${s.symbol}">${s.symbol}</button>`
    ).join("");
    wrap.querySelectorAll(".pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.forecast.symbol = btn.dataset.symbol;
        wrap.querySelectorAll(".pill").forEach((b) => b.classList.toggle("active", b === btn));
        this.loadSymbol();
      });
    });
  },

  renderHorizonPills() {
    const wrap = document.getElementById("horizonPills");
    if (wrap.dataset.built) return;
    wrap.dataset.built = "1";
    wrap.innerHTML = Object.keys(CONFIG.TIME_HORIZONS).map((label) =>
      `<button class="pill ${label === state.forecast.horizonLabel ? "active" : ""}" data-label="${label}">${label}</button>`
    ).join("");
    wrap.querySelectorAll(".pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.forecast.horizonLabel = btn.dataset.label;
        state.forecast.days = CONFIG.TIME_HORIZONS[btn.dataset.label];
        wrap.querySelectorAll(".pill").forEach((b) => b.classList.toggle("active", b === btn));
        this.loadHistory();
      });
    });
  },

  initCharts() {
    const candleEl = document.getElementById("candlestickChart");
    const volEl = document.getElementById("volumeChart");

    const candleChart = LightweightCharts.createChart(candleEl, {
      layout: { background: { color: "#1E2329" }, textColor: "#848E9C" },
      grid: { vertLines: { color: "rgba(234,236,239,0.04)" }, horzLines: { color: "rgba(234,236,239,0.04)" } },
      rightPriceScale: { borderColor: "rgba(234,236,239,0.08)" },
      timeScale: { borderColor: "rgba(234,236,239,0.08)" },
      crosshair: { mode: 0 },
      width: candleEl.clientWidth,
      height: candleEl.clientHeight,
    });
    const candleSeries = candleChart.addCandlestickSeries({
      upColor: "#0ECB81", downColor: "#F6465D", borderVisible: false,
      wickUpColor: "#0ECB81", wickDownColor: "#F6465D",
    });

    const volumeChart = LightweightCharts.createChart(volEl, {
      layout: { background: { color: "#1E2329" }, textColor: "#848E9C" },
      grid: { vertLines: { visible: false }, horzLines: { color: "rgba(234,236,239,0.04)" } },
      rightPriceScale: { borderColor: "rgba(234,236,239,0.08)" },
      timeScale: { borderColor: "rgba(234,236,239,0.08)" },
      width: volEl.clientWidth,
      height: volEl.clientHeight,
    });
    const volumeSeries = volumeChart.addHistogramSeries({ priceFormat: { type: "volume" } });

    candleChart.timeScale().subscribeVisibleLogicalRangeChange((range) => {
      if (range) volumeChart.timeScale().setVisibleLogicalRange(range);
    });
    volumeChart.timeScale().subscribeVisibleLogicalRangeChange((range) => {
      if (range) candleChart.timeScale().setVisibleLogicalRange(range);
    });
    window.addEventListener("resize", () => {
      candleChart.applyOptions({ width: candleEl.clientWidth, height: candleEl.clientHeight });
      volumeChart.applyOptions({ width: volEl.clientWidth, height: volEl.clientHeight });
    });

    state.forecast.charts = { candleChart, candleSeries, volumeChart, volumeSeries };
  },

  async loadSymbol() {
    const symbol = state.forecast.symbol;
    document.getElementById("forecastChartLabel").textContent =
      `${symbol} — ${Stocks.get(symbol)?.name || ""}`;
    document.getElementById("tvLink").href = tradingViewLink(symbol);
    this.renderTradingViewWidget(symbol);
    this.renderPeerSelect();
    await this.loadHistory();
  },

  async loadHistory() {
    const symbol = state.forecast.symbol;
    const [detail, prediction] = await Promise.all([
      Api.getStockDetail(symbol, state.forecast.days),
      Api.getPrediction(symbol), // null if 503 (not trained yet)
    ]);
    if (symbol !== state.forecast.symbol) return; // user switched stocks mid-flight

    const prices = detail.prices || [];
    if (!prices.length) return;

    const { candleSeries, volumeSeries } = state.forecast.charts;
    candleSeries.setData(prices.map((r) => ({ time: r.date, open: r.open, high: r.high, low: r.low, close: r.close })));
    volumeSeries.setData(prices.map((r) => ({
      time: r.date, value: r.volume,
      color: r.close >= r.open ? "rgba(14,203,129,0.5)" : "rgba(246,70,93,0.5)",
    })));

    this.renderStatCards(detail, prediction);
    this.renderRawTable(prices);
    await this.loadForecastFan();
  },

  renderStatCards(detail, prediction) {
    const prices = detail.prices || [];
    if (!prices.length) return;
    const last = prices[prices.length - 1];
    const prev = prices.length >= 2 ? prices[prices.length - 2] : null;
    const pctChange = prev ? ((last.close - prev.close) / prev.close) * 100 : null;
    const tail10 = prices.slice(-10);
    const avgVolume = tail10.reduce((sum, r) => sum + r.volume, 0) / tail10.length;

    const predictionCard = prediction
      ? { label: "Predicted Next Close", value: fmt.price(prediction.predicted_next_close, detail.symbol), badge: prediction.predicted_change_pct }
      : { label: "Predicted Next Close", value: "Model not trained yet" };

    const cards = [
      { label: "Last Price", value: fmt.price(detail.last_price ?? last.close, detail.symbol), badge: pctChange },
      { label: "Day Range", value: `${fmt.price(last.low, detail.symbol)} – ${fmt.price(last.high, detail.symbol)}` },
      { label: "Avg Volume (10d)", value: fmt.num(Math.round(avgVolume)) },
      { label: "Sector", value: detail.sector || "N/A" },
      predictionCard,
    ];
    document.getElementById("forecastStatCards").innerHTML = cards.map((c) => `
      <div class="stat-card">
        <div class="stat-label">${c.label}</div>
        <div class="stat-value">${c.value}</div>
        ${c.badge !== undefined ? badgeHtml(c.badge) : ""}
      </div>
    `).join("");
  },

  renderRawTable(prices) {
    const table = document.getElementById("rawDataTable");
    const head = `<thead><tr><th>Date</th><th>Open</th><th>High</th><th>Low</th><th>Close</th><th>Volume</th></tr></thead>`;
    const body = prices.slice().reverse().map((r) => `
      <tr><td>${r.date}</td><td>${r.open.toFixed(2)}</td><td>${r.high.toFixed(2)}</td>
      <td>${r.low.toFixed(2)}</td><td>${r.close.toFixed(2)}</td><td>${fmt.num(r.volume)}</td></tr>
    `).join("");
    table.innerHTML = head + `<tbody>${body}</tbody>`;
  },

  /* -----------------------------------------------------------------------
     TradingView — free Symbol Overview widget, injected fresh each time
     since the script only executes once when appended to the DOM.
     ----------------------------------------------------------------------- */
  renderTradingViewWidget(symbol) {
    const container = document.getElementById("tvWidgetContainer");
    container.innerHTML = `<div class="tradingview-widget-container__widget"></div>`;

    const tvSymbol = toTradingViewSymbol(symbol);
    const config = {
      symbols: [[symbol, `${tvSymbol}|1D`]],
      chartOnly: false, width: "100%", height: 400, locale: "en",
      colorTheme: "dark", isTransparent: true, autosize: true,
      showVolume: false, showMA: false, hideDateRanges: false,
      hideMarketStatus: true, hideSymbolLogo: false,
      scalePosition: "right", scaleMode: "Normal",
      fontFamily: "-apple-system, BlinkMacSystemFont, Trebuchet MS, Roboto, Ubuntu, sans-serif",
      fontSize: "11", noTimeScale: false, valuesTracking: "1",
      changeMode: "price-and-percent", chartType: "area",
      maLineColor: "#F0B90B", maLineWidth: 1, maLength: 9,
      headerFontSize: "medium", lineWidth: 2, lineType: 0,
      dateRanges: ["1d|1", "1m|30", "3m|60", "12m|1D", "60m|1W", "all|1M"],
    };

    const script = document.createElement("script");
    script.type = "text/javascript";
    script.src = "https://s3.tradingview.com/external-embedding/embed-widget-symbol-overview.js";
    script.async = true;
    script.textContent = JSON.stringify(config);
    container.appendChild(script);
  },

  /* -----------------------------------------------------------------------
     Fan chart — real forecast.py shape: points[].horizon_days /
     predicted_price / lower_bound / upper_bound
     ----------------------------------------------------------------------- */
  async loadForecastFan() {
    const symbol = state.forecast.symbol;
    const forecast = await Api.getForecast(symbol); // null if not trained (404/422)
    const msgEl = document.getElementById("fanChartMessage");
    const noteEl = document.getElementById("fanChartNote");

    if (!forecast) {
      msgEl.textContent = `Forecast models not trained yet for ${symbol}. Run python -m app.ml.train_forecast.`;
      noteEl.textContent = "";
      if (state.forecast.fanChart) { state.forecast.fanChart.destroy(); state.forecast.fanChart = null; }
      return;
    }
    msgEl.textContent = "";

    const points = forecast.points || [];
    const labels = [0, ...points.map((p) => p.horizon_days)];
    const mid = [forecast.last_close, ...points.map((p) => p.predicted_price)];
    const upper = [forecast.last_close, ...points.map((p) => p.upper_bound)];
    const lower = [forecast.last_close, ...points.map((p) => p.lower_bound)];

    const ctx = document.getElementById("fanChart").getContext("2d");
    if (state.forecast.fanChart) state.forecast.fanChart.destroy();
    state.forecast.fanChart = new Chart(ctx, {
      type: "line",
      data: {
        labels,
        datasets: [
          { label: "Upper bound", data: upper, borderColor: "rgba(240,185,11,0.25)", pointRadius: 0, fill: "+1", backgroundColor: "rgba(240,185,11,0.08)" },
          { label: "Predicted", data: mid, borderColor: "#F0B90B", borderWidth: 2, pointRadius: 3, pointBackgroundColor: "#F0B90B", fill: false },
          { label: "Lower bound", data: lower, borderColor: "rgba(240,185,11,0.25)", pointRadius: 0, fill: false },
        ],
      },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: "#848E9C" } } },
        scales: {
          x: { title: { display: true, text: "Trading days ahead", color: "#848E9C" }, ticks: { color: "#848E9C" }, grid: { color: "rgba(234,236,239,0.05)" } },
          y: { ticks: { color: "#848E9C" }, grid: { color: "rgba(234,236,239,0.05)" } },
        },
      },
    });

    noteEl.textContent = "The band widens further out because forecast confidence genuinely "
      + "decreases with horizon — this mirrors the walk-forward backtest finding that there's "
      + "no reliable single-stock edge in daily OHLCV history.";
  },

  /* -----------------------------------------------------------------------
     Peer comparison — client-side normalization across up to 6 stocks,
     same approach as the Streamlit version (no comparison endpoint call
     needed for >2 stocks; stocks.py's /comparison is pairwise only).
     ----------------------------------------------------------------------- */
  renderPeerSelect() {
    const wrap = document.getElementById("peerCompareSelect");
    if (wrap.dataset.built) return;
    wrap.dataset.built = "1";

    const defaults = CONFIG.QUICK_ACCESS.map(([sym]) => sym).filter((sym) => Stocks.get(sym));
    state.forecast.peerSymbols = new Set(defaults);

    wrap.innerHTML = state.stocks.map((s) =>
      `<button class="pill ${state.forecast.peerSymbols.has(s.symbol) ? "active" : ""}" data-symbol="${s.symbol}">${s.symbol}</button>`
    ).join("");

    wrap.querySelectorAll(".pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sym = btn.dataset.symbol;
        if (state.forecast.peerSymbols.has(sym)) {
          state.forecast.peerSymbols.delete(sym);
          btn.classList.remove("active");
        } else {
          if (state.forecast.peerSymbols.size >= 6) return; // cap at 6, matches the slice(0,6) below
          state.forecast.peerSymbols.add(sym);
          btn.classList.add("active");
        }
        this.loadPeerChart();
      });
    });

    this.loadPeerChart();
  },

  async loadPeerChart() {
    const symbols = Array.from(state.forecast.peerSymbols || []).slice(0, 6);
    const note = document.getElementById("peerChartNote");

    if (symbols.length < 2) {
      note.textContent = "Pick at least 2 stocks to compare.";
      if (state.forecast.peerChart) { state.forecast.peerChart.destroy(); state.forecast.peerChart = null; }
      return;
    }
    note.textContent = "";

    const colors = ["#F0B90B", "#0ECB81", "#F6465D", "#5B8DEF", "#B57EDC", "#EAECEF"];
    const details = await Promise.all(symbols.map((sym) => Api.getStockDetail(sym, state.forecast.days)));

    const labels = (details[0]?.prices || []).map((r) => r.date);
    const datasets = details.map((d, i) => {
      const prices = d.prices || [];
      const base = prices.length ? prices[0].close : 1;
      return {
        label: symbols[i],
        data: prices.map((r) => ((r.close - base) / base) * 100),
        borderColor: colors[i % colors.length],
        pointRadius: 0, borderWidth: 2, fill: false,
      };
    });

    const ctx = document.getElementById("peerChart").getContext("2d");
    if (state.forecast.peerChart) state.forecast.peerChart.destroy();
    state.forecast.peerChart = new Chart(ctx, {
      type: "line",
      data: { labels, datasets },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: "#848E9C" } } },
        scales: {
          x: { ticks: { color: "#848E9C", maxTicksLimit: 8 }, grid: { color: "rgba(234,236,239,0.05)" } },
          y: { ticks: { color: "#848E9C", callback: (v) => v + "%" }, grid: { color: "rgba(234,236,239,0.05)" } },
        },
      },
    });
  },
};