// Interactions: nav colour, scroll reveals, skill inspector, pipeline gates.
(function () {
  "use strict";

  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------------------------------------------------------------- nav: capsule on scroll, theme, active section
  var nav = document.querySelector("[data-nav]");
  var darks = Array.prototype.slice.call(document.querySelectorAll("[data-dark]"));
  var links = Array.prototype.slice.call(nav.querySelectorAll("nav a"));
  var pill = nav.querySelector(".nav-pill");
  var targets = links.map(function (a) { return document.querySelector(a.getAttribute("href")); });
  var current = null;

  function movePill(link) {
    if (!link) { pill.style.opacity = "0"; return; }
    pill.style.opacity = "1";
    pill.style.width = link.offsetWidth + "px";
    pill.style.transform = "translateX(" + link.offsetLeft + "px)";
  }

  function updateNav() {
    var y = nav.getBoundingClientRect().top + nav.offsetHeight / 2;
    nav.classList.toggle("scrolled", window.scrollY > 40);
    nav.classList.toggle("on-dark", darks.some(function (s) { var r = s.getBoundingClientRect(); return r.top <= y && r.bottom > y; }));
    var probe = window.innerHeight * 0.35, active = null;
    targets.forEach(function (t, i) {
      var r = t && t.getBoundingClientRect();
      if (r && r.top <= probe && r.bottom > probe) active = links[i];
    });
    if (active !== current) {
      links.forEach(function (a) { a.classList.toggle("active", a === active); });
      current = active;
      movePill(active);
    }
  }
  links.forEach(function (a) { a.addEventListener("mouseenter", function () { movePill(a); }); });
  nav.querySelector("nav").addEventListener("mouseleave", function () { movePill(current); });
  window.addEventListener("scroll", updateNav, { passive: true });
  window.addEventListener("resize", function () { current = undefined; updateNav(); });
  updateNav();

  // ---------------------------------------------------------------- scroll reveals
  var reveals = document.querySelectorAll(".reveal");
  if (reduced || !("IntersectionObserver" in window)) {
    reveals.forEach(function (el) { el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add("in"); io.unobserve(entry.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach(function (el) { io.observe(el); });
  }

  // ---------------------------------------------------------------- skill inspector
  var inspector = document.querySelector("[data-inspector]");
  if (inspector) {
    var tabs = Array.prototype.slice.call(inspector.querySelectorAll('[role="tab"]'));
    function selectTab(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { selectTab(tab); });
      tab.addEventListener("keydown", function (event) {
        var step = event.key === "ArrowRight" ? 1 : event.key === "ArrowLeft" ? -1 : 0;
        if (step) { event.preventDefault(); selectTab(tabs[(i + step + tabs.length) % tabs.length], true); }
      });
    });

    inspector.querySelectorAll(".panel").forEach(function (panel) {
      var buttons = Array.prototype.slice.call(panel.querySelectorAll("[data-finding]"));
      var chip = panel.querySelector("[data-chip]");
      buttons.forEach(function (button) {
        button.addEventListener("click", function () {
          buttons.forEach(function (b) {
            var on = b === button;
            b.setAttribute("aria-pressed", on ? "true" : "false");
            document.getElementById(b.dataset.finding).hidden = !on;
          });
          chip.className = "chip " + button.dataset.status;
          chip.textContent = button.dataset.label;
        });
      });
    });
  }

  // ---------------------------------------------------------------- pipeline gates
  var gates = document.querySelector("[data-gates]");
  if (gates) {
    var steps = Array.prototype.slice.call(gates.querySelectorAll("[data-gate]"));
    var beam = gates.querySelector("[data-beam]");
    var cmd = gates.querySelector("[data-console-cmd]");
    var out = gates.querySelector("[data-console-out]");
    var breaker = gates.querySelector("[data-break]");
    var FAIL = 3;
    var active = 0, timer = null, userDriven = false;

    function show(index) {
      var broken = breaker.checked;
      var stop = broken ? Math.min(index, FAIL) : index;
      active = stop;
      steps.forEach(function (s, i) {
        s.classList.toggle("done", i < stop);
        s.classList.toggle("active", i === stop);
        s.classList.toggle("failed", broken && i === FAIL && stop === FAIL);
        s.classList.toggle("locked", broken && i > FAIL);
      });
      var step = steps[stop];
      var failed = broken && stop === FAIL;
      gates.classList.toggle("is-failed", failed);
      beam.style.transform = "scaleX(" + (stop + 1) / steps.length + ")";
      cmd.textContent = "$ " + step.dataset.run;
      out.textContent = failed ? "[✗] " + step.dataset.fail : "[✓] " + step.dataset.ok;
    }

    function stopAuto() { clearInterval(timer); timer = null; }
    function startAuto() {
      stopAuto();
      if (reduced || userDriven) return;
      timer = setInterval(function () {
        var last = breaker.checked ? FAIL : steps.length - 1;
        show(active >= last ? 0 : active + 1);
      }, 2200);
    }

    steps.forEach(function (step, i) {
      function take() { userDriven = true; stopAuto(); show(i); }
      step.addEventListener("click", take);
      step.addEventListener("mouseenter", take);
      step.addEventListener("focus", take);
    });
    breaker.addEventListener("change", function () {
      userDriven = false;
      show(0);
      startAuto();
    });

    show(0);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) startAuto(); else stopAuto();
      }, { threshold: 0.4 }).observe(gates);
    } else {
      startAuto();
    }
  }
})();
