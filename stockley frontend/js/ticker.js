/* ==========================================================================
   ticker.js — the scrolling tape. Fed from /market/trending's gainers+losers
   (10 stocks, 1 request) rather than a full 30-stock live feed, since your
   stocks.py has no bulk price-change field. The "8/30 beat baseline" badge
   is a static string reflecting your real reported walk-forward result --
   not a per-stock API call.
   ========================================================================== */

const Ticker = {
  async render() {
    const track = document.getElementById("tickerTrack");
    let trending;
    try {
      trending = await Api.getTrending();
    } catch (err) {
      track.innerHTML = `<span class="ticker-loading">Couldn't load market data: ${err.message}</span>`;
      return;
    }

    const combined = [...(trending.gainers || []), ...(trending.losers || [])];
    if (!combined.length) {
      track.innerHTML = `<span class="ticker-loading">No market data yet.</span>`;
      return;
    }

    const items = combined.map((s) => {
      const dir = s.pct_change >= 0 ? "ticker-up" : "ticker-down";
      return `<span class="ticker-item">
        <span class="ticker-symbol">${s.symbol}</span>
        <span class="ticker-price">${fmt.price(s.price, s.symbol)}</span>
        <span class="${dir}">${fmt.pct(s.pct_change)}</span>
      </span>`;
    });

    const withBadge = [];
    items.forEach((item, i) => {
      withBadge.push(item);
      if (i % 5 === 4) {
        withBadge.push(`<span class="ticker-badge">8/30 stocks beat baseline · walk-forward backtested</span>`);
      }
    });

    const html = withBadge.join("");
    track.innerHTML = html + html; // duplicate content so the -50% CSS loop is seamless
  },
};