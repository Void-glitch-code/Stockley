/* ==========================================================================
   auth.js — sidebar login/register + session. Matches the real endpoints:
     register: JSON {email,password} -> 201 UserOut (no token)
     login:    form-encoded {username,password} -> {access_token,token_type}
     me:       GET /auth/me (Bearer) -> UserOut
   ========================================================================== */

const Auth = {
  async init() {
    if (!api.token()) { this.renderLoggedOut(); return; }
    try {
      state.user = await Api.me();
      await Watchlist.load();
      this.renderLoggedIn();
    } catch (_) {
      // token missing/expired/invalid -- Api.me() already triggers logout()
      // via the 401 handler in api.request, but cover the non-401 case too.
      this.logout();
    }
  },

  logout() {
    localStorage.removeItem(CONFIG.TOKEN_KEY);
    state.user = null;
    state.watchlistSymbols = new Set();
    this.renderLoggedOut();
    if (currentPageFromHash() === "watchlist") Watchlist.render();
  },

  renderLoggedIn() {
    const panel = document.getElementById("accountPanel");
    panel.innerHTML = `
      <div class="auth-status">✓ Logged in as ${state.user?.email ?? "you"}</div>
      <button class="btn btn-block" id="logoutBtn">Log out</button>
    `;
    document.getElementById("logoutBtn").addEventListener("click", () => this.logout());
  },

  renderLoggedOut() {
    const panel = document.getElementById("accountPanel");
    panel.innerHTML = `
      <div class="auth-tabs">
        <button class="auth-tab active" data-tab="login">Log in</button>
        <button class="auth-tab" data-tab="register">Sign up</button>
      </div>

      <form class="auth-form active" id="loginForm">
        <label>Email<input type="email" name="email" required></label>
        <label>Password<input type="password" name="password" required></label>
        <p class="auth-error" id="loginError"></p>
        <button type="submit" class="btn btn-primary btn-block">Log in</button>
      </form>

      <form class="auth-form" id="registerForm">
        <label>Email<input type="email" name="email" required></label>
        <label>Password<input type="password" name="password" required minlength="8"></label>
        <p class="auth-error" id="registerError"></p>
        <p class="auth-success" id="registerSuccess"></p>
        <button type="submit" class="btn btn-primary btn-block">Create account</button>
      </form>
    `;

    panel.querySelectorAll(".auth-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        panel.querySelectorAll(".auth-tab").forEach((t) => t.classList.toggle("active", t === tab));
        panel.querySelectorAll(".auth-form").forEach((f) =>
          f.classList.toggle("active", f.id === `${tab.dataset.tab}Form`)
        );
      });
    });

    panel.querySelector("#loginForm").addEventListener("submit", (e) => this.handleLogin(e));
    panel.querySelector("#registerForm").addEventListener("submit", (e) => this.handleRegister(e));
  },

  async handleLogin(e) {
    e.preventDefault();
    const form = e.target;
    const errEl = form.querySelector("#loginError");
    errEl.style.display = "none";
    const { email, password } = Object.fromEntries(new FormData(form).entries());
    try {
      const res = await Api.login(email, password); // {access_token, token_type}
      localStorage.setItem(CONFIG.TOKEN_KEY, res.access_token);
      state.user = await Api.me(); // canonical user object, not just the email we typed
      await Watchlist.load();
      this.renderLoggedIn();
      if (currentPageFromHash() === "watchlist") Watchlist.render();
    } catch (err) {
      errEl.textContent = err.message;
      errEl.style.display = "block";
    }
  },

  async handleRegister(e) {
    e.preventDefault();
    const form = e.target;
    const errEl = form.querySelector("#registerError");
    const okEl = form.querySelector("#registerSuccess");
    errEl.style.display = "none";
    okEl.style.display = "none";
    const { email, password } = Object.fromEntries(new FormData(form).entries());
    try {
      await Api.register(email, password); // 201, no token -- backend doesn't auto-login
      okEl.textContent = "Account created — log in above.";
      okEl.style.display = "block";
      form.reset();
    } catch (err) {
      errEl.textContent = err.message;
      errEl.style.display = "block";
    }
  },
};