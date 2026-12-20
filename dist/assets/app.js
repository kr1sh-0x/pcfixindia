/* MadadKaro - Zero-bloat vanilla JS for theme toggle, search, quick finder, copy & filtering */
(function () {
  var root = document.documentElement;
  var themeBtn = document.getElementById("theme-toggle");
  var savedTheme = null;
  try {
    savedTheme = localStorage.getItem("madadkaro_theme") || localStorage.getItem("pcfix_theme");
  } catch (e) {}

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    if (themeBtn) themeBtn.textContent = theme === "dark" ? "Light" : "Dark";
  }

  applyTheme(savedTheme === "dark" ? "dark" : "light");

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem("madadkaro_theme", next);
      } catch (e) {}
    });
  }

  /* Mobile menu toggle */
  var menuBtn = document.getElementById("mobile-menu-btn");
  var mainNav = document.getElementById("main-nav");
  if (menuBtn && mainNav) {
    menuBtn.addEventListener("click", function () {
      var isOpen = mainNav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
  }

  /* Command / declaration copy buttons */
  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var id = btn.getAttribute("data-copy");
      var target = id ? document.getElementById(id) : null;
      if (!target) return;
      var text = target.textContent || "";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          var prev = btn.textContent;
          btn.textContent = "Copied!";
          setTimeout(function () {
            btn.textContent = prev;
          }, 1600);
        });
      }
    });
  });

  /* Filter pills supporting both channel (channel:fix / channel:jobs) and category slug */
  document.querySelectorAll(".filter-bar").forEach(function (bar) {
    var grid = bar.nextElementSibling;
    if (!grid) return;
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".guide-card"));
    var buttons = Array.prototype.slice.call(bar.querySelectorAll("[data-filter]"));
    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var filter = btn.getAttribute("data-filter") || "all";
        buttons.forEach(function (b) {
          b.classList.toggle("active", b === btn);
        });
        cards.forEach(function (card) {
          var cat = card.getAttribute("data-category");
          var ch = card.getAttribute("data-channel");
          var match =
            filter === "all" ||
            (filter.indexOf("channel:") === 0 ? ch === filter.slice(8) : cat === filter);
          card.style.display = match ? "" : "none";
        });
      });
    });
  });

  /* Instant Search across PC Fixes & Govt Job Forms */
  var searchInput = document.getElementById("site-search");
  var resultsBox = document.getElementById("search-results");
  var searchIndex = window.MADAD_INDEX || window.PCFIX_INDEX || [];

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  if (searchInput && resultsBox && searchIndex.length) {
    searchInput.addEventListener("input", function () {
      var q = searchInput.value.trim().toLowerCase();
      if (q.length < 2) {
        resultsBox.classList.remove("open");
        resultsBox.innerHTML = "";
        return;
      }
      var terms = q.split(/\s+/);
      var matches = searchIndex
        .filter(function (item) {
          var hay = (item.title + " " + item.summary + " " + item.keywords + " " + item.categoryName).toLowerCase();
          return terms.every(function (t) {
            return hay.indexOf(t) !== -1;
          });
        })
        .slice(0, 8);

      if (!matches.length) {
        resultsBox.innerHTML = '<div class="search-item"><strong>No matching guides found</strong><span>Try keywords like "slow", "wifi", "aadhaar", "photo", "ssc otr", or "fee pending".</span></div>';
      } else {
        resultsBox.innerHTML = matches
          .map(function (m) {
            return (
              '<a class="search-item" href="' +
              escapeHtml(m.url) +
              '"><strong>' +
              escapeHtml(m.title) +
              "</strong><span>" +
              escapeHtml(m.categoryName) +
              " &bull; " +
              escapeHtml(m.readTime) +
              "</span></a>"
            );
          })
          .join("");
      }
      resultsBox.classList.add("open");
    });

    document.addEventListener("click", function (ev) {
      if (!resultsBox.contains(ev.target) && ev.target !== searchInput) {
        resultsBox.classList.remove("open");
      }
    });
  }

  /* 30-Second Quick Problem & Form Finder */
  var diagData = window.MADAD_DIAG || window.PCFIX_DIAG || {};
  var diagOutput = document.getElementById("diag-output");
  var diagChips = document.querySelectorAll(".diag-chip");
  if (diagOutput && diagChips.length) {
    diagChips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var key = chip.getAttribute("data-diag");
        var entry = key ? diagData[key] : null;
        if (!entry) return;
        diagChips.forEach(function (c) {
          c.classList.toggle("active", c === chip);
        });
        diagOutput.innerHTML =
          "<h3>" +
          escapeHtml(entry.heading) +
          "</h3><p>" +
          escapeHtml(entry.quickCheck) +
          '</p><a class="diag-link" href="' +
          escapeHtml(entry.url) +
          '">Open Full Step-by-Step Guide &rarr;</a>';
      });
    });
  }
})();
