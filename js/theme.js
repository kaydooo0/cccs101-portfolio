/* PART 1: Sun/moon light/dark toggle. The button is the pixel sun (light mode); pressing it swings in the pixel moon (dark mode) and back.
   Remembers the choice; with no choice, the device setting is used (see style.css). */
(function () {
  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem("theme"); } catch (e) {}
  if (saved === "light" || saved === "dark") { root.setAttribute("data-theme", saved); }

  function isDark() {
    var t = root.getAttribute("data-theme");
    if (t) { return t === "dark"; }
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
  }

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.getElementById("theme-toggle");
    if (!btn) { return; }
    /* Sprite-only button: the label names what a click will do. The sun/moon swap itself is done by CSS (--night in style.css). */
    function label() {
      var text = isDark() ? "Switch to light mode" : "Switch to dark mode";
      btn.setAttribute("aria-label", text);
      btn.setAttribute("title", text);
    }
    label();
    var burstTimer = null;
    btn.addEventListener("click", function () {
      var next = isDark() ? "light" : "dark";
      root.setAttribute("data-theme", next);
      label();
      try { localStorage.setItem("theme", next); } catch (e) {}
      /* Restart the sparkle burst (CSS class .swap) on every press */
      btn.classList.remove("swap");
      void btn.offsetWidth;
      btn.classList.add("swap");
      window.clearTimeout(burstTimer);
      burstTimer = window.setTimeout(function () { btn.classList.remove("swap"); }, 900);
    });
  });
})();

/* PART 2: Scroll sky. Sets --scroll on <html>: 0 at the top (space), 1 at the bottom (ground).
   The value glides toward the real scroll position a little each frame, so the sky never jumps. */
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var target = 0, current = 0, running = false;

  function show() { root.style.setProperty("--scroll", current.toFixed(4)); }

  function frame() {
    current += (target - current) * 0.12;
    if (Math.abs(target - current) < 0.0005) { current = target; running = false; }
    show();
    if (running) { window.requestAnimationFrame(frame); }
  }

  function request() {
    var max = root.scrollHeight - window.innerHeight;
    target = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    if (reduce.matches) { current = target; show(); return; }
    if (!running) { running = true; window.requestAnimationFrame(frame); }
  }

  window.addEventListener("scroll", request, { passive: true });
  window.addEventListener("resize", request);
  document.addEventListener("DOMContentLoaded", request);
})();
