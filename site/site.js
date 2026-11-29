// Nice-O-Meter project site: theme toggle, light/dark images, demo switch, diagram tabs, lightbox,
// the scroll gauge, and section reveals. Works without it: the page shows light images and all text.
(function () {
  "use strict";
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  // Theme. The saved choice wins; with none, follow the device and keep following it.
  const media = matchMedia("(prefers-color-scheme: dark)");
  let saved = null;
  try { saved = localStorage.getItem("nom-theme"); } catch (e) { /* storage blocked */ }
  const themed = $$("img.themed");
  themed.forEach((img) => { img.dataset.light = img.getAttribute("src"); });

  function apply(theme) {
    root.dataset.theme = theme;
    themed.forEach((img) => {
      const src = theme === "dark" && img.dataset.dark ? img.dataset.dark : img.dataset.light;
      if (img.getAttribute("src") !== src) img.setAttribute("src", src);
    });
    const btn = $("#theme-toggle");
    if (btn) btn.setAttribute("aria-label", theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
    sendTheme();
  }
  // The demo page follows the device's theme; demo-shim.js lets this page override it.
  function sendTheme() {
    const frame = $("#demo-frame");
    if (frame && frame.contentWindow) frame.contentWindow.postMessage({nomTheme: root.dataset.theme}, location.origin);
  }
  $("#demo-frame").addEventListener("load", sendTheme);
  apply(saved === "light" || saved === "dark" ? saved : media.matches ? "dark" : "light");
  media.addEventListener("change", (e) => { if (!saved) apply(e.matches ? "dark" : "light"); });
  $("#theme-toggle").addEventListener("click", () => {
    saved = root.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem("nom-theme", saved); } catch (e) { /* storage blocked */ }
    apply(saved);
  });

  // Demo: full page or display view.
  const frame = $("#demo-frame");
  $$(".demo-switch button").forEach((b) => b.addEventListener("click", () => {
    $$(".demo-switch button").forEach((x) => {
      x.classList.toggle("on", x === b);
      x.setAttribute("aria-pressed", String(x === b));
    });
    frame.src = b.dataset.src;
  }));

  // Diagram tabs, with arrow keys between tabs.
  const tabs = $$('[role="tab"]');
  function select(tab) {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
    });
  }
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => select(t));
    t.addEventListener("keydown", (e) => {
      const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (!step) return;
      e.preventDefault();
      const next = tabs[(i + step + tabs.length) % tabs.length];
      select(next);
      next.focus();
    });
  });

  // Lightbox for gallery pictures and diagrams.
  const box = $("#lightbox");
  const boxImg = $("#lightbox-img");
  function open(img, full) {
    boxImg.src = full || img.currentSrc || img.src;
    boxImg.alt = img.alt;
    box.showModal();
  }
  $$(".shot, .zoom").forEach((b) => b.addEventListener("click", () => {
    const img = $("img", b);
    open(img, b.dataset.full);
  }));
  box.addEventListener("click", (e) => { if (e.target === box) box.close(); });

  // Scroll gauge: COAL at the top of the page, SUPER NICE at the bottom.
  const needle = $("#sg-needle");
  const label = $("#sg-label");
  const zones = ["COAL", "NAUGHTY", "OK", "NICE", "SUPER NICE"];
  let ticking = false;
  function update() {
    ticking = false;
    const max = document.documentElement.scrollHeight - innerHeight;
    const f = max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0;
    const n = Math.round(f * 20 - 10);  // niceness -10..+10, one tick per step
    needle.style.transform = `rotate(${n * 8}deg)`;
    label.textContent = zones[n < -6 ? 0 : n < -2 ? 1 : n <= 2 ? 2 : n <= 6 ? 3 : 4];
  }
  addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, {passive: true});
  addEventListener("resize", update);
  update();

  // Sections fade up as they come into view (skipped with reduced motion by the CSS).
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }), {rootMargin: "0px 0px -8% 0px"});
    $$("main > section:not(.hero) .sec-head, .features article, .gallery .shot, .split > *, .build-grid > *, .panel, .faq")
      .forEach((el) => { el.classList.add("reveal"); io.observe(el); });
  }
})();
