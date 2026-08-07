/* ==========================================================================
   watchlist.js — matches watchlist.py exactly:
     GET  /watchlist (Bearer) -> [{symbol,name,sector,last_price,added_at}]
     POST /watchlist (Bearer) JSON {symbol} -> 201 same shape, 409 if duplicate
     DELETE /watchlist/{symbol} (Bearer) -> 204
   ========================================================================== */

const Watchlist = {
  items: [], // full watchlist items from the backend, not just symbols

  async load() {
    if (!state.user) { this.items = []; return; }
    try {
      this.items = await Api.getWatchlist();
      state.watchlistSymbols = new Set(this.items.map((i) => i.symbol));
    } catch (_) {
      this.items = [];
    }
  },

  render() {
    const loggedOut = document.getElementById("watchlistLoggedOut");
    const loggedIn = document.getElementById("watchlistLoggedIn");
    if (!state.user) {
      loggedOut.style.display = "block";
      loggedIn.style.display = "none";
      return;
    }
    loggedOut.style.display = "none";
    loggedIn.style.display = "block";

    const addSelect = document.getElementById("watchlistAddSelect");
    if (!addSelect.dataset.bound) {
      addSelect.dataset.bound = "1";
      document.getElementById("watchlistAddBtn").addEventListener("click", () => this.add(addSelect.value));
    }
    const available = state.stocks.filter((s) => !state.watchlistSymbols.has(s.symbol));
    addSelect.innerHTML = available.map((s) => `<option value="${s.symbol}">${s.symbol} — ${s.name || ""}</option>`).join("");

    const container = document.getElementById("watchlistItems");
    if (!this.items.length) {
      container.innerHTML = `<p class="muted-message">Your watchlist is empty. Add a stock above.</p>`;
      return;
    }
    container.innerHTML = this.items.map((item) => `
      <div class="watchlist-row">
        <div>
          <div class="watchlist-row-symbol">${item.symbol}</div>
          <div class="watchlist-row-name">${item.name || ""}</div>
        </div>
        <div style="display:flex; align-items:center; gap:12px;">
          <div class="watchlist-row-price">${fmt.price(item.last_price, item.symbol)}</div>
          <button class="btn btn-danger" data-remove="${item.symbol}">Remove</button>
        </div>
      </div>
    `).join("");
    container.querySelectorAll("[data-remove]").forEach((btn) => {
      btn.addEventListener("click", () => this.remove(btn.dataset.remove));
    });
  },

  async add(symbol) {
    if (!symbol) return;
    try {
      const item = await Api.addToWatchlist(symbol);
      this.items.push(item);
      state.watchlistSymbols.add(symbol);
      this.render();
    } catch (err) {
      alert(err.message); // e.g. 409 "already in your watchlist"
    }
  },

  async remove(symbol) {
    try {
      await Api.removeFromWatchlist(symbol);
      this.items = this.items.filter((i) => i.symbol !== symbol);
      state.watchlistSymbols.delete(symbol);
      this.render();
    } catch (err) {
      alert(err.message);
    }
  },
};