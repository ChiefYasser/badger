// Interactions: nav colour, scroll reveals, skill inspector.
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

  // ---------------------------------------------------------------- study: tabs, cost chart, problems
  var study = document.querySelector("[data-tabs]");
  if (study) {
    var studyTabs = Array.prototype.slice.call(study.querySelectorAll('[role="tab"]'));
    var openTab = function (tab, focus) {
      studyTabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
      if (focus) tab.focus();
    };
    studyTabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { openTab(tab); });
      tab.addEventListener("keydown", function (event) {
        var step = event.key === "ArrowRight" ? 1 : event.key === "ArrowLeft" ? -1 : 0;
        if (step) { event.preventDefault(); openTab(studyTabs[(i + step + studyTabs.length) % studyTabs.length], true); }
      });
    });

    var chart = study.querySelector("[data-chart]");
    var cursor = chart.querySelector("[data-cursor]");
    var rule = cursor.querySelector("line");
    var tip = cursor.querySelector("[data-tip]");
    var tipLines = tip.querySelectorAll("text");
    var readout = study.querySelector("[data-readout]");
    var d = chart.dataset;
    var left = +d.left, right = +d.right, top = +d.top, bottom = +d.bottom, max = +d.max, ymax = +d.ymax;

    // Phones drop the end-of-line labels (a legend replaces them), so the plot can use the full width.
    var narrow = window.matchMedia("(max-width: 734px)");
    var fit = function () { chart.setAttribute("viewBox", narrow.matches ? "0 0 650 440" : "0 0 800 440"); };
    narrow.addEventListener("change", fit);
    fit();

    var show = function (event) {
      var point = new DOMPoint(event.clientX, event.clientY).matrixTransform(chart.getScreenCTM().inverse());
      var c = Math.round(Math.min(Math.max((point.x - left) / (right - left), 0), 1) * max);
      var at = left + (right - left) * c / max;
      var values = { standard: 7 + Math.max(2 * c, 1), quick: 6 + Math.max(c, 1), badger: 1 };
      rule.setAttribute("x1", at);
      rule.setAttribute("x2", at);
      Object.keys(values).forEach(function (key) {
        var dot = cursor.querySelector('[data-dot="' + key + '"]');
        dot.setAttribute("cx", at);
        dot.setAttribute("cy", bottom - (bottom - top) * values[key] / ymax);
      });
      [c + (c === 1 ? " finding" : " findings"), "Standard: " + values.standard + " calls", "Quick: " + values.quick + " calls", "BADGER target: 1"]
        .forEach(function (text, i) { tipLines[i].textContent = text; });
      cursor.removeAttribute("hidden");
      var box = tip.querySelector("rect");
      var widest = Math.max.apply(null, Array.prototype.map.call(tipLines, function (t) { return t.getComputedTextLength(); }));
      var size = parseFloat(getComputedStyle(tipLines[0]).fontSize);
      var width = widest + 20, height = size * 1.35 * 4 + 12;
      box.setAttribute("width", width);
      box.setAttribute("height", height);
      tipLines.forEach(function (t, i) { t.setAttribute("y", 6 + size * 1.35 * (i + 1) - size * .3); });
      var x = at + 12 + width > right ? at - 12 - width : at + 12;
      tip.setAttribute("transform", "translate(" + x + " " + (top + 8) + ")");
      readout.textContent = c + " findings: standard " + values.standard + " calls, quick " + values.quick + ", BADGER target 1";
    };
    chart.addEventListener("pointermove", show);
    chart.addEventListener("pointerdown", show);
    chart.addEventListener("pointerleave", function (event) {
      if (event.pointerType !== "touch") cursor.setAttribute("hidden", "");
    });

    var explain = study.querySelector("[data-explain]");
    var problems = Array.prototype.slice.call(study.querySelectorAll("[data-problem]"));
    problems.forEach(function (button, i) {
      if (i === 0) button.setAttribute("aria-pressed", "true");
      button.addEventListener("click", function () {
        problems.forEach(function (b) { b.setAttribute("aria-pressed", b === button ? "true" : "false"); });
        explain.textContent = "";
        var lead = document.createElement("b");
        lead.textContent = "Notes: ";
        var name = document.createElement("i");
        name.textContent = button.textContent + ". ";
        explain.append(lead, name, button.dataset.problem);
      });
    });
  }

  // ---------------------------------------------------------------- Policy-as-Code gate
  var policy = document.querySelector("[data-policy]");
  if (policy) {
    var cases = Array.prototype.slice.call(policy.querySelectorAll("[data-case]"));
    var inputView = policy.querySelector("[data-input-view]");
    var verdictView = policy.querySelector("[data-verdict-view]");
    var submit = function (button) {
      var denied = button.dataset.verdict === "DENY";
      cases.forEach(function (b) { b.setAttribute("aria-pressed", b === button ? "true" : "false"); });
      inputView.textContent = button.dataset.input;
      verdictView.className = "verdict " + (denied ? "deny" : "allow");
      verdictView.querySelector("strong").textContent = button.dataset.verdict;
      verdictView.querySelector("span").textContent = button.dataset.message;
      policy.classList.toggle("denied", denied);
      policy.querySelectorAll("[data-rule]").forEach(function (row) {
        row.classList.toggle("hit", row.dataset.rule === button.dataset.fires && button.dataset.fires !== "0");
      });
    };
    cases.forEach(function (b) { b.addEventListener("click", function () { submit(b); }); });
    submit(cases.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; })[0]);
  }

  // Install section: one OS switch shared by every card, copy without the prompts, copy pills.
  var terms = Array.prototype.slice.call(document.querySelectorAll("[data-term]"));
  if (terms.length) {
    var setOs = function (os) {
      terms.forEach(function (term) {
        term.querySelectorAll("[data-os]").forEach(function (b) {
          b.setAttribute("aria-pressed", String(b.getAttribute("data-os") === os));
        });
        term.querySelectorAll("[data-os-panel]").forEach(function (panel) {
          panel.hidden = panel.getAttribute("data-os-panel") !== os;
        });
        term.querySelectorAll(".os-note").forEach(function (note) { note.hidden = os !== "unix"; });
      });
    };
    var platform = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "";
    setOs(/win/i.test(platform) ? "win" : "unix");
    terms.forEach(function (term) {
      term.querySelectorAll("[data-os]").forEach(function (b) {
        b.addEventListener("click", function () { setOs(b.getAttribute("data-os")); });
      });
    });

    var copy = function (text, done) {
      if (!navigator.clipboard) { return; }
      navigator.clipboard.writeText(text).then(done);
    };
    terms.forEach(function (term) {
      var button = term.querySelector("[data-copy-term]");
      var label = button.querySelector("[data-copy-label]");
      var timer;
      button.addEventListener("click", function () {
        var panel = term.querySelector("[data-os-panel]:not([hidden])");
        // Each line without its "$ " or "> " prompt, so the copied text runs as is.
        var lines = Array.prototype.map.call(panel.querySelectorAll(".cmd-line"), function (ln) {
          var clone = ln.cloneNode(true);
          clone.querySelectorAll(".cmd-pr").forEach(function (p) { p.remove(); });
          return clone.textContent;
        });
        copy(lines.join("\n") + "\n", function () {
          button.classList.add("copied");
          label.textContent = "Copied ✓";
          clearTimeout(timer);
          timer = setTimeout(function () { button.classList.remove("copied"); label.textContent = "Copy"; }, 2000);
        });
      });
    });
    // Honeypots: each one stands for a path bots really ask for, and says what the WAF answers.
    var trapLog = document.querySelector(".trap-log");
    var caught = 0;
    document.querySelectorAll(".honeypot").forEach(function (pot) {
      pot.addEventListener("click", function () {
        caught += 1;
        pot.classList.remove("sprung");
        void pot.offsetWidth;
        pot.classList.add("sprung");
        if (trapLog) {
          trapLog.innerHTML = "<b>" + caught + (caught === 1 ? " bot" : " bots") + " caught.</b> " + pot.getAttribute("data-msg");
          trapLog.hidden = false;
        }
      });
    });
    document.querySelectorAll("[data-copy-text]").forEach(function (pill) {
      var timer;
      pill.addEventListener("click", function () {
        copy(pill.getAttribute("data-copy-text"), function () {
          pill.classList.add("copied");
          clearTimeout(timer);
          timer = setTimeout(function () { pill.classList.remove("copied"); }, 2000);
        });
      });
    });
  }

  // Provenance strip: the commit and the server that answered, read live, never assumed.
  var prov = document.querySelector("[data-provenance]");
  if (prov && window.fetch) {
    fetch("version.txt", { cache: "no-store" }).then(function (r) {
      if (!r.ok) { throw new Error("no version"); }
      var served = r.headers.get("x-served-by");
      return r.text().then(function (text) { return { sha: text.trim(), served: served }; });
    }).then(function (info) {
      if (!/^[0-9a-f]{40}$/.test(info.sha)) { throw new Error("bad version"); }
      var link = prov.querySelector("[data-prov-commit]");
      link.textContent = info.sha.slice(0, 7);
      link.href = "https://github.com/ChiefYasser/badger/commit/" + info.sha;
      var k3s = info.served === "badger-k3s";
      prov.querySelector("[data-prov-served]").textContent = k3s ? "served by k3s" : "served by " + (info.served || "the fallback server");
      // Signed image and Kyverno admission are only true when the cluster answered.
      Array.prototype.forEach.call(prov.querySelectorAll("[data-prov-k3s]"), function (el) { el.hidden = !k3s; });
      prov.hidden = false;
    }).catch(function () {
      prov.classList.add("preview");
      prov.querySelector("[data-prov-state]").textContent = "preview: not the live server";
      Array.prototype.forEach.call(prov.querySelectorAll(".wrap > span:not(.prov-dot):not([data-prov-state]), .wrap > .sep"), function (el) { el.hidden = true; });
      prov.hidden = false;
    });
  }
})();
