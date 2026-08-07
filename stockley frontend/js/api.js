/* ==========================================================================
   api.js — every backend call, matched against your ACTUAL routes:
     app/routes/stocks.py, predict.py, market.py, forecast.py,
     performance.py, watchlist.py, auth.py

   Shapes below are copied from those files, not guessed.
   ========================================================================== */

const CONFIG = {
  API_BASE: "http://localhost:8000/api",
  TOKEN_KEY: "stockley_token",
  TIME_HORIZONS: {
    "1 Month": 21, "3 Months": 63, "6 Months": 126,
    "1 Year": 252, "5 Years": 1260, "10 Years": 2520,
  },
  QUICK_ACCESS: [
    ["AAPL", "Apple"], ["NVDA", "NVIDIA"], ["MSFT", "Microsoft"],
    ["GOOGL", "Alphabet"], ["AMD", "AMD"],
  ],
};

/* -------------------------------------------------------------------------
   Fetch wrapper. `form: true` sends URLSearchParams instead of JSON, needed
   for /auth/login which is OAuth2PasswordRequestForm (form-encoded), not JSON.
   ------------------------------------------------------------------------- */
const api = {
  token() { return localStorage.getItem(CONFIG.TOKEN_KEY); },

  async request(path, { method = "GET", body, auth = false, form = false, query } = {}) {
    let url = CONFIG.API_BASE + path;
    if (query) {
      const qs = new URLSearchParams(Object.entries(query).filter(([, v]) => v != null));
      const s = qs.toString();
      if (s) url += "?" + s;
    }

    const headers = {};
    let payload;
    if (body) {
      if (form) {
        payload = new URLSearchParams(body);
        // Content-Type set automatically by the browser for URLSearchParams bodies
      } else {
        headers["Content-Type"] = "application/json";
        payload = JSON.stringify(body);
      }
    }
    if (auth && this.token()) headers.Authorization = `Bearer ${this.token()}`;

    const res = await fetch(url, { method, headers, body: payload });

    if (res.status === 401 && auth) {
      Auth.logout();
      throw new Error("Session expired — please log in again.");
    }
    if (!res.ok) {
      let msg = `Request failed (${res.status})`;
      try { const j = await res.json(); msg = j.detail || msg; } catch (_) {}
      const err = new Error(msg);
      err.status = res.status;
      throw err;
    }
    if (res.status === 204) return null;
    return res.json();
  },

  get(path, query) { return this.request(path, { query }); },
  getAuth(path, query) { return this.request(path, { query, auth: true }); },
  postJson(path, body, auth = false) { return this.request(path, { method: "POST", body, auth }); },
  postForm(path, body) { return this.request(path, { method: "POST", body, form: true }); },
  del(path, auth = true) { return this.request(path, { method: "DELETE", auth }); },
};

/* -------------------------------------------------------------------------
   Endpoint functions — one per real backend route.
   ------------------------------------------------------------------------- */
const Api = {
  // GET /api/stocks -> [{id, symbol, name, sector, last_price}]
  listStocks() {
    return api.get("/stocks");
  },

  // GET /api/stocks/{symbol}?days=N
  // -> {id, symbol, name, sector, last_price, prices:[{date,open,high,low,close,volume}]}
  getStockDetail(symbol, days = 100) {
    return api.get(`/stocks/${encodeURIComponent(symbol)}`, { days });
  },

  // GET /api/predict/{symbol}
  // -> {symbol, as_of_date, last_close, predicted_next_close, predicted_change_pct,
  //     model_type, shrinkage_alpha, model_trained_at, model_is_stale, stale_warning?}
  // 503 if no model trained yet -- callers should catch and show "not trained" state.
  async getPrediction(symbol) {
    try {
      return await api.get(`/predict/${encodeURIComponent(symbol)}`);
    } catch (err) {
      if (err.status === 503) return null;
      throw err;
    }
  },

  // GET /api/market/trending -> {gainers:[{symbol,name,price,pct_change}], losers:[...]}
  getTrending() {
    return api.get("/market/trending");
  },

  // GET /api/stocks/{symbol}/forecast
  // -> {symbol, last_close, last_date, points:[{horizon_days,predicted_price,lower_bound,upper_bound}]}
  // 404/422 if no forecast models trained for this symbol.
  async getForecast(symbol) {
    try {
      return await api.get(`/stocks/${encodeURIComponent(symbol)}/forecast`);
    } catch (err) {
      if (err.status === 404 || err.status === 422) return null;
      throw err;
    }
  },

  // GET /api/stocks/{symbol}/performance
  // -> {symbol, as_of_date,
  //     returns: {"1W":{pct_change,as_of_date,note}, ..., "YTD":{...}},
  //     volatility: {"1M":{window_days,annualized_pct,note}, "3M":{...}},
  //     fifty_two_week: {low,high,current,position_pct} | null}
  getPerformance(symbol) {
    return api.get(`/stocks/${encodeURIComponent(symbol)}/performance`);
  },

  // POST /api/auth/register  JSON {email,password} -> 201 UserOut {id,email,created_at}
  // Does NOT log the user in -- no token in the response, by design of your backend.
  register(email, password) {
    return api.postJson("/auth/register", { email, password });
  },

  // POST /api/auth/login  FORM-ENCODED {username: email, password}
  // -> {access_token, token_type}
  // NOTE: field is "username" per the OAuth2 spec even though it holds an email.
  login(email, password) {
    return api.postForm("/auth/login", { username: email, password });
  },

  // GET /api/auth/me  (Bearer) -> {id, email, created_at}
  me() {
    return api.getAuth("/auth/me");
  },

  // GET /api/watchlist (Bearer) -> [{symbol,name,sector,last_price,added_at}]
  getWatchlist() {
    return api.getAuth("/watchlist");
  },

  // POST /api/watchlist (Bearer) JSON {symbol} -> 201 same item shape. 409 if already added.
  addToWatchlist(symbol) {
    return api.postJson("/watchlist", { symbol }, true);
  },

  // DELETE /api/watchlist/{symbol} (Bearer) -> 204
  removeFromWatchlist(symbol) {
    return api.del(`/watchlist/${encodeURIComponent(symbol)}`);
  },
};

/* -------------------------------------------------------------------------
   Shared app state + stock lookup, used across every page module.
   ------------------------------------------------------------------------- */
const state = {
  stocks: [],           // [{id,symbol,name,sector,last_price}]
  stocksBySymbol: new Map(),
  user: null,            // {id,email,created_at} | null
  watchlistSymbols: new Set(),

  forecast: {
    symbol: null,
    days: CONFIG.TIME_HORIZONS["6 Months"],
    horizonLabel: "6 Months",
    chartsInitialized: false,
    charts: null,       // {candleChart, candleSeries, volumeChart, volumeSeries}
    fanChart: null,
    peerChart: null,
  },
  performance: { symbol: null },
};

const Stocks = {
  async loadAll() {
    state.stocks = await Api.listStocks();
    state.stocksBySymbol = new Map(state.stocks.map((s) => [s.symbol, s]));
  },
  get(symbol) { return state.stocksBySymbol.get(symbol); },
};