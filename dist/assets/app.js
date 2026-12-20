(function () {
  "use strict";

  var THEME_KEY = "madad_theme";
  var root = document.documentElement;
  var themeBtn = document.getElementById("theme-toggle");

  function applyTheme(theme) {
    if (theme === "dark") {
      root.setAttribute("data-theme", "dark");
      if (themeBtn) themeBtn.textContent = "Light";
    } else {
      root.removeAttribute("data-theme");
      if (themeBtn) themeBtn.textContent = "Dark";
    }
  }

  var savedTheme = null;
  try {
    savedTheme = localStorage.getItem(THEME_KEY);
  } catch (e) {}

  if (savedTheme === "dark" || (!savedTheme && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
    applyTheme("dark");
  } else {
    applyTheme("light");
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem(THEME_KEY, next);
      } catch (e) {}
    });
  }

  // Mobile Menu
  var menuBtn = document.getElementById("mobile-menu-btn");
  var mainNav = document.getElementById("main-nav");
  if (menuBtn && mainNav) {
    menuBtn.addEventListener("click", function () {
      var isOpen = mainNav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
    mainNav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        mainNav.classList.remove("open");
        menuBtn.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Copy Command Buttons
  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var targetId = btn.getAttribute("data-copy");
      var el = targetId ? document.getElementById(targetId) : null;
      var text = el ? el.textContent : "";
      if (!text) return;

      function markCopied() {
        var orig = btn.textContent;
        btn.textContent = "Copied!";
        setTimeout(function () {
          btn.textContent = orig || "Copy";
        }, 1800);
      }

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(markCopied).catch(function () {});
      } else {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try {
          document.execCommand("copy");
          markCopied();
        } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  });

  function escHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function scoreIndexItem(item, terms) {
    var title = (item.title || "").toLowerCase();
    var kw = (item.keywords || "").toLowerCase();
    var cat = (item.categoryName || "").toLowerCase();
    var summary = (item.summary || "").toLowerCase();
    var score = 0;

    for (var i = 0; i < terms.length; i++) {
      var t = terms[i];
      if (!t) continue;
      var hit = false;
      if (title.indexOf(t) !== -1) {
        score += 10;
        hit = true;
      }
      if (kw.indexOf(t) !== -1) {
        score += 7;
        hit = true;
      }
      if (cat.indexOf(t) !== -1) {
        score += 5;
        hit = true;
      }
      if (summary.indexOf(t) !== -1) {
        score += 3;
        hit = true;
      }
      if (!hit) return 0;
    }
    return score;
  }

  function searchIndex(query, limit) {
    var list = Array.isArray(window.MADAD_INDEX) ? window.MADAD_INDEX : [];
    var clean = String(query || "").trim().toLowerCase();
    if (!clean) return list.slice(0, limit || 6);

    var terms = clean.split(/\s+/).filter(Boolean);
    var scored = [];
    for (var i = 0; i < list.length; i++) {
      var s = scoreIndexItem(list[i], terms);
      if (s > 0) scored.push({ item: list[i], score: s });
    }
    scored.sort(function (a, b) {
      return b.score - a.score;
    });
    return scored.slice(0, limit || 8).map(function (entry) {
      return entry.item;
    });
  }

  function renderResultMarkup(items, query) {
    if (!items.length) {
      return (
        '<div class="search-empty">No guides found for "<strong>' +
        escHtml(query) +
        '</strong>". Try SSC, Railway, Aadhaar PDF, Wi-Fi, Photo KB, or Blue Screen.</div>'
      );
    }
    return items
      .map(function (it) {
        return (
          '<a class="search-item" href="' +
          escHtml(it.url) +
          '">' +
          "<strong>" +
          escHtml(it.title) +
          "</strong>" +
          '<small>' +
          escHtml(it.categoryName) +
          " &bull; " +
          escHtml(it.readTime) +
          "</small>" +
          "<span>" +
          escHtml(it.summary) +
          "</span>" +
          "</a>"
        );
      })
      .join("");
  }

  // Hero Search & Quick Tags
  var searchInput = document.getElementById("site-search");
  var searchResults = document.getElementById("search-results");
  var quickTags = document.querySelectorAll(".quick-tag[data-query]");

  function runHeroSearch(q) {
    if (!searchInput || !searchResults) return;
    var trimmed = String(q || "").trim();
    if (!trimmed) {
      searchResults.classList.remove("open");
      searchResults.innerHTML = "";
      return;
    }
    var matches = searchIndex(trimmed, 7);
    searchResults.innerHTML = renderResultMarkup(matches, trimmed);
    searchResults.classList.add("open");
  }

  if (searchInput && searchResults) {
    searchInput.addEventListener("input", function () {
      runHeroSearch(searchInput.value);
    });
    searchInput.addEventListener("focus", function () {
      if (searchInput.value.trim()) {
        runHeroSearch(searchInput.value);
      }
    });
    document.addEventListener("click", function (e) {
      if (
        !searchResults.contains(e.target) &&
        e.target !== searchInput &&
        !(e.target.classList && e.target.classList.contains("quick-tag"))
      ) {
        searchResults.classList.remove("open");
      }
    });
  }

  if (quickTags.length && searchInput) {
    quickTags.forEach(function (tag) {
      tag.addEventListener("click", function () {
        var q = tag.getAttribute("data-query") || "";
        searchInput.value = q;
        searchInput.focus();
        runHeroSearch(q);
      });
    });
  }

  // Universal Spotlight Search Modal (all pages)
  var modal = document.getElementById("search-modal");
  var modalOpenBtn = document.getElementById("global-search-open");
  var modalCloseBtn = document.getElementById("modal-search-close");
  var modalInput = document.getElementById("modal-search-input");
  var modalResults = document.getElementById("modal-search-results");

  function renderModalResults(query) {
    if (!modalResults) return;
    var clean = String(query || "").trim();
    var matches = searchIndex(clean, clean ? 10 : 6);
    var prefix = clean
      ? ""
      : '<div style="padding:0.4rem 0.6rem; font-size:0.78rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.04em;">Popular Guides Right Now</div>';
    modalResults.innerHTML = prefix + renderResultMarkup(matches, clean);
  }

  function openSearchModal() {
    if (!modal) return;
    modal.classList.add("open");
    modal.setAttribute("aria-hidden", "false");
    renderModalResults(modalInput ? modalInput.value : "");
    if (modalInput) {
      setTimeout(function () {
        modalInput.focus();
        modalInput.select();
      }, 20);
    }
  }

  function closeSearchModal() {
    if (!modal) return;
    modal.classList.remove("open");
    modal.setAttribute("aria-hidden", "true");
  }

  if (modalOpenBtn) {
    modalOpenBtn.addEventListener("click", openSearchModal);
  }
  if (modalCloseBtn) {
    modalCloseBtn.addEventListener("click", closeSearchModal);
  }
  if (modal) {
    modal.addEventListener("click", function (e) {
      if (e.target === modal) closeSearchModal();
    });
  }
  if (modalInput) {
    modalInput.addEventListener("input", function () {
      renderModalResults(modalInput.value);
    });
  }

  document.addEventListener("keydown", function (e) {
    if (!modal) return;
    var tag = document.activeElement ? document.activeElement.tagName : "";
    var isInput = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (modal.classList.contains("open")) {
        closeSearchModal();
      } else {
        openSearchModal();
      }
    } else if (e.key === "/" && !isInput && !modal.classList.contains("open")) {
      e.preventDefault();
      openSearchModal();
    } else if (e.key === "Escape" && modal.classList.contains("open")) {
      closeSearchModal();
    }
  });

  // Hub & All-Guides Combined Category + Keyword Filtering
  document.querySelectorAll(".filter-bar").forEach(function (bar) {
    var section = bar.closest(".section") || bar.parentElement;
    var grid = section ? section.querySelector(".guide-grid") : null;
    if (!grid) return;

    var keywordInput = section.querySelector(".hub-search-input");
    var activeFilter = "all";
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".guide-card"));

    var emptyNotice = section.querySelector(".hub-empty-notice");
    if (!emptyNotice) {
      emptyNotice = document.createElement("div");
      emptyNotice.className = "hub-empty-notice callout callout-warn";
      emptyNotice.style.display = "none";
      emptyNotice.style.marginTop = "1rem";
      emptyNotice.textContent = "No matching guides in this filter. Try clearing the search box or switching to All.";
      grid.parentNode.insertBefore(emptyNotice, grid.nextSibling);
    }

    function applyHubFilters() {
      var q = keywordInput ? keywordInput.value.trim().toLowerCase() : "";
      var visible = 0;

      cards.forEach(function (card) {
        var cat = card.getAttribute("data-category") || "";
        var ch = card.getAttribute("data-channel") || "";
        var catOk =
          activeFilter === "all" ||
          (activeFilter.indexOf("channel:") === 0 ? ch === activeFilter.slice(8) : cat === activeFilter);
        var textOk = !q || card.textContent.toLowerCase().indexOf(q) !== -1;

        if (catOk && textOk) {
          card.style.display = "";
          visible++;
        } else {
          card.style.display = "none";
        }
      });

      emptyNotice.style.display = visible === 0 ? "block" : "none";
    }

    bar.querySelectorAll(".filter-pill").forEach(function (pill) {
      pill.addEventListener("click", function () {
        bar.querySelectorAll(".filter-pill").forEach(function (p) {
          p.classList.remove("active");
        });
        pill.classList.add("active");
        activeFilter = pill.getAttribute("data-filter") || "all";
        applyHubFilters();
      });
    });

    if (keywordInput) {
      keywordInput.addEventListener("input", applyHubFilters);
    }
  });

  // 30-Second Quick Problem & Form Finder
  var diagCard = document.querySelector(".diag-card");
  var diagOutput = document.getElementById("diag-output");
  if (diagCard && diagOutput) {
    var diagHeading = diagOutput.querySelector("h3");
    var diagSummary = diagOutput.querySelector("p");
    var diagLink = diagOutput.querySelector(".diag-link");

    diagCard.querySelectorAll(".diag-chip[data-diag]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-diag");
        var data = window.MADAD_DIAG && window.MADAD_DIAG[key];
        if (!data) return;

        diagCard.querySelectorAll(".diag-chip").forEach(function (b) {
          b.classList.remove("active");
        });
        btn.classList.add("active");

        if (diagHeading) diagHeading.textContent = data.heading;
        if (diagSummary) diagSummary.textContent = data.quickCheck;
        if (diagLink) diagLink.setAttribute("href", data.url);
      });
    });
  }

  // Interactive Guide Step Checklist ("Mark Done")
  var stepBtns = document.querySelectorAll(".step-done-btn");
  if (stepBtns.length) {
    var stepStoreKey = "madad_steps:" + window.location.pathname;
    var doneSet = {};
    try {
      var raw = localStorage.getItem(stepStoreKey);
      if (raw) {
        JSON.parse(raw).forEach(function (id) {
          doneSet[id] = true;
        });
      }
    } catch (e) {}

    function saveDoneSteps() {
      try {
        var ids = Object.keys(doneSet).filter(function (k) {
          return doneSet[k];
        });
        localStorage.setItem(stepStoreKey, JSON.stringify(ids));
      } catch (e) {}
    }

    stepBtns.forEach(function (btn) {
      var card = btn.closest(".step-card");
      if (!card || !card.id) return;

      function syncCard(isDone) {
        card.classList.toggle("is-done", isDone);
        btn.textContent = isDone ? "Done \u2713" : "Mark Done";
        btn.setAttribute("aria-pressed", isDone ? "true" : "false");
      }

      if (doneSet[card.id]) {
        syncCard(true);
      }

      btn.addEventListener("click", function () {
        var next = !card.classList.contains("is-done");
        doneSet[card.id] = next;
        syncCard(next);
        saveDoneSteps();
      });
    });
  }

  // Reading Progress Bar & Back-to-Top Button
  var progressBar = document.getElementById("read-progress");
  var backTopBtn = document.getElementById("back-top");

  function onScroll() {
    var scrollTop = window.scrollY || document.documentElement.scrollTop || 0;
    if (progressBar) {
      var docHeight = document.documentElement.scrollHeight - window.innerHeight;
      var pct = docHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / docHeight) * 100)) : 0;
      progressBar.style.width = pct.toFixed(1) + "%";
    }
    if (backTopBtn) {
      backTopBtn.classList.toggle("visible", scrollTop > 360);
    }
  }

  if (progressBar || backTopBtn) {
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  if (backTopBtn) {
    backTopBtn.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
})();
