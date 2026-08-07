/* ==========================================================================
   router.js — hash-based routing + boot sequence. Load this LAST; it's the
   only file that assumes every other module (Stocks, Ticker, Dashboard,
   Forecast, Performance, Watchlist, Auth) already exists.
   ========================================================================== */

const PAGES = ["dashboard", "forecast", "performance", "watchlist", "learn"];

function currentPageFromHash() {
  const raw = (location.hash || "#/dashboard").replace(/^#\//, "");
  return PAGES.includes(raw) ? raw : "dashboard";
}

function renderPage(page) {
  document.querySelectorAll(".page").forEach((el) => {
    el.classList.toggle("active", el.id === `page-${page}`);
  });
  document.querySelectorAll(".nav-link").forEach((el) => {
    el.classList.toggle("active", el.dataset.page === page);
  });

  if (page === "dashboard") Dashboard.render();
  if (page === "forecast") Forecast.render();
  if (page === "performance") Performance.render();
  if (page === "watchlist") Watchlist.render();
  // "learn" is static markup already in index.html -- nothing to render yet
}

window.addEventListener("hashchange", () => renderPage(currentPageFromHash()));

(async function init() {
  try {
    await Stocks.loadAll();
  } catch (err) {
    document.getElementById("tickerTrack").innerHTML =
      `<span class="ticker-loading">Couldn't reach the backend (${err.message}) — check CONFIG.API_BASE in api.js and that uvicorn is running.</span>`;
    return;
  }
  await Ticker.render();
  await Auth.init();
  renderPage(currentPageFromHash());
})();