/* PCFixIndia interactive enhancements (search, theme, quick diagnostic, copy commands) */
(function () {
  // 1. Theme toggle
  var root = document.documentElement;
  var saved = localStorage.getItem("pcfix_theme");
  if (saved === "dark" || saved === "light") {
    root.setAttribute("data-theme", saved);
  }
  var themeBtn = document.getElementById("theme-toggle");
  function syncThemeLabel() {
    if (!themeBtn) return;
    var dark = root.getAttribute("data-theme") === "dark";
    themeBtn.textContent = dark ? "Light" : "Dark";
    themeBtn.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
  }
  syncThemeLabel();
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      localStorage.setItem("pcfix_theme", next);
      syncThemeLabel();
    });
  }

  // 2. Mobile menu toggle
  var menuBtn = document.getElementById("mobile-menu-btn");
  var nav = document.getElementById("main-nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // 3. Copy command buttons
  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var targetId = btn.getAttribute("data-copy");
      var codeEl = targetId ? document.getElementById(targetId) : btn.previousElementSibling;
      if (!codeEl) return;
      var text = codeEl.textContent.trim();
      navigator.clipboard.writeText(text).then(function () {
        var orig = btn.textContent;
        btn.textContent = "Copied!";
        setTimeout(function () { btn.textContent = orig; }, 1600);
      });
    });
  });

  // 4. Category filter on homepage / all-guides
  var filterBtns = document.querySelectorAll("[data-filter]");
  var cards = document.querySelectorAll(".guide-card[data-category]");
  if (filterBtns.length && cards.length) {
    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        filterBtns.forEach(function (b) { b.classList.remove("active"); });
        btn.classList.add("active");
        var cat = btn.getAttribute("data-filter");
        cards.forEach(function (c) {
          c.style.display = (cat === "all" || c.getAttribute("data-category") === cat) ? "" : "none";
        });
      });
    });
  }

  // 5. Instant search using embedded window.PCFIX_INDEX
  var searchInput = document.getElementById("site-search");
  var resultsBox = document.getElementById("search-results");
  if (searchInput && resultsBox && Array.isArray(window.PCFIX_INDEX)) {
    function renderResults(query) {
      var q = query.trim().toLowerCase();
      if (!q) {
        resultsBox.classList.remove("open");
        resultsBox.innerHTML = "";
        return;
      }
      var terms = q.split(/\s+/);
      var matches = window.PCFIX_INDEX.filter(function (item) {
        var hay = (item.title + " " + item.summary + " " + item.keywords + " " + item.categoryName).toLowerCase();
        return terms.every(function (t) { return hay.indexOf(t) !== -1; });
      }).slice(0, 7);

      if (!matches.length) {
        resultsBox.innerHTML = '<div class="search-item"><strong>No exact match found</strong><span>Try keywords like slow, Wi-Fi, BSOD, Bluetooth, C drive, battery, USB, printer, sound</span></div>';
      } else {
        resultsBox.innerHTML = matches.map(function (m) {
          return '<a class="search-item" href="' + m.url + '"><strong>' + m.title + '</strong><span>' + m.categoryName + ' · ' + m.readTime + '</span></a>';
        }).join("");
      }
      resultsBox.classList.add("open");
    }

    searchInput.addEventListener("input", function () { renderResults(searchInput.value); });
    document.addEventListener("click", function (e) {
      if (!searchInput.contains(e.target) && !resultsBox.contains(e.target)) {
        resultsBox.classList.remove("open");
      }
    });
  }

  // 6. Quick Diagnostic Wizard on Homepage
  var diagChips = document.querySelectorAll(".diag-chip[data-diag]");
  var diagOut = document.getElementById("diag-output");
  if (diagChips.length && diagOut && window.PCFIX_DIAG) {
    diagChips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        diagChips.forEach(function (c) { c.classList.remove("active"); });
        chip.classList.add("active");
        var key = chip.getAttribute("data-diag");
        var d = window.PCFIX_DIAG[key];
        if (!d) return;
        diagOut.innerHTML =
          "<h3>" + d.heading + "</h3>" +
          "<p>" + d.quickCheck + "</p>" +
          '<a class="diag-link" href="' + d.url + '">Open Full Step-by-Step Guide →</a>';
      });
    });
  }
})();
