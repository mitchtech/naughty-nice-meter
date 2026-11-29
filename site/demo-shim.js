// Stand-in for the gauge's JSON API, so the real web page runs as a demo on the project site.
// Changes stay in this browser tab. Mirrors tools/web_ui_mock.py.
(function () {
  "use strict";
  const CENTER = {Coal: -8, Naughty: -4, OK: 0, Nice: 4, "Super Nice": 8};
  const TZ = ["Pacific/Honolulu", "America/Anchorage", "America/Los_Angeles", "America/Phoenix",
    "America/Denver", "America/Chicago", "America/New_York", "America/Halifax", "America/Sao_Paulo",
    "UTC", "Europe/London", "Europe/Paris", "Europe/Helsinki", "Asia/Kolkata", "Asia/Tokyo",
    "Australia/Sydney", "Pacific/Auckland"];
  const boot = Date.now();
  const now = () => Math.floor(Date.now() / 1000);
  const state = {n: 4, led: 20, led_max: 40, night_start: 22, night_end: 7, pulse_coal: 2300,
    pulse_center: 1500, pulse_super: 650, reset_hour: 0, daily_reset: false, hold: false, tz: "America/New_York", clock: true, ha: true,
    name: "Nice-O-Meter (demo)", version: "2026.10.2", release: "demo"};
  let pin = "";
  const log = [[-6.8, 0, 2], [-6.2, 2, 1], [-5.5, 3, 1], [-4.9, 4, 0], [-4.1, 2, 1], [-3.6, -1, 0],
    [-3.0, -3, 0], [-2.4, -1, 1], [-1.8, 1, 1], [-1.1, 4, 1], [-0.6, 2, 0], [-0.2, 4, 1]]
    .map(([d, v, s]) => ({t: now() + Math.round(d * 86400), v, s}));
  const zone = (n) => n < -6 ? "Coal" : n < -2 ? "Naughty" : n <= 2 ? "OK" : n <= 6 ? "Nice" : "Super Nice";
  const json = (code, body) => Promise.resolve(new Response(JSON.stringify(body),
    {status: code, headers: {"Content-Type": "application/json"}}));

  function setValue(key, value) {
    const v = Number(value);
    if (key === "niceness" || key === "nudge") {
      if (!Number.isFinite(v)) return 400;
      const target = Math.max(-10, Math.min(10, Math.round(key === "nudge" ? state.n + v : v)));
      if (target !== state.n) { state.n = target; log.push({t: now(), v: target, s: 1}); }
      return 200;
    }
    if (key === "zone") return value in CENTER ? setValue("niceness", CENTER[value]) : 400;
    if (key === "tz") { if (!TZ.includes(value)) return 400; state.tz = value; return 200; }
    if (key === "hold" || key === "daily_reset") { state[key] = value === "1"; return 200; }
    if (key === "pin") { pin = value; return 200; }
    if (["led", "night_start", "night_end", "reset_hour", "pulse_coal", "pulse_center", "pulse_super"]
      .includes(key)) {
      if (!Number.isFinite(v)) return 400;
      state[key] = v;
      return 200;
    }
    return 400;
  }

  const realFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    const url = new URL(typeof input === "string" ? input : input.url, location.href);
    const path = url.pathname;
    if (path.endsWith("/api/state")) {
      const s = Object.assign({}, state, {zone: zone(state.n), epoch: now(),
        uptime: Math.floor((Date.now() - boot) / 1000), pin_set: !!pin});
      if (url.searchParams.has("full")) s.timezones = TZ;
      return json(200, s);
    }
    if (path.endsWith("/api/log")) return json(200, log.slice(-200));
    if (path.endsWith("/api/set")) {
      const form = new URLSearchParams(init && init.body ? String(init.body) : "");
      if (pin && form.get("pin") !== pin) return json(401, {error: "pin"});
      const code = setValue(form.get("key") || "", form.get("value") || "");
      return json(code, code === 200 ? {ok: true} : {error: "bad request"});
    }
    if (path.endsWith("/update")) {
      return Promise.resolve(new Response("This is a demo: there is no gauge to update.", {status: 401}));
    }
    return realFetch(input, init);
  };

  // The project site's light/dark toggle: it posts {nomTheme: "light" | "dark"} to this frame, and
  // the page's dark-mode rules are switched on or off to match. Without a message the page
  // follows the device, as on a real gauge.
  const original = new WeakMap();
  function setTheme(theme) {
    for (const sheet of document.styleSheets) {
      let rules;
      try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const rule of rules) {
        if (!rule.media) continue;
        if (!original.has(rule)) original.set(rule, rule.media.mediaText);
        const text = original.get(rule);
        if (!/prefers-color-scheme:\s*dark/.test(text)) continue;
        rule.media.mediaText = theme === "dark" ? "all" : theme === "light" ? "not all" : text;
      }
    }
    document.documentElement.style.colorScheme = theme === "dark" || theme === "light" ? theme : "";
  }
  window.addEventListener("message", function (e) {
    if (e.origin === location.origin && e.data && e.data.nomTheme) setTheme(e.data.nomTheme);
  });

  document.addEventListener("DOMContentLoaded", function () {
    const note = document.createElement("div");
    note.textContent = "Demo: this is the gauge's real web page running in your browser. Changes stay in this tab.";
    note.style.cssText = "background:#2e7d32;color:#fff;text-align:center;padding:8px 16px;font:14px system-ui,sans-serif";
    document.body.prepend(note);
  });
})();
