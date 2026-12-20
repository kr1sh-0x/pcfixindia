(function () {
  "use strict";

  // 1. Dark / Light Theme Toggle
  var THEME_KEY = "madad_theme";
  var root = document.documentElement;
  var themeBtn = document.getElementById("theme-toggle");

  function applyTheme(theme) {
    if (theme === "dark") {
      root.setAttribute("data-theme", "dark");
      if (themeBtn) themeBtn.textContent = "\u2600\ufe0f Light";
    } else {
      root.removeAttribute("data-theme");
      if (themeBtn) themeBtn.textContent = "\ud83c\udf19 Dark";
    }
  }

  var savedTheme = null;
  try {
    savedTheme = localStorage.getItem(THEME_KEY);
  } catch (e) {}

  if (
    savedTheme === "dark" ||
    (!savedTheme && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches)
  ) {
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

  // 2. Mobile Menu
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

  // 3. Copy Command Buttons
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

  function getIndexList() {
    return Array.isArray(window.MADAD_INDEX) ? window.MADAD_INDEX : [];
  }

  function findByUrl(url) {
    var list = getIndexList();
    for (var i = 0; i < list.length; i++) {
      if (list[i].url === url) return list[i];
    }
    return null;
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
    var list = getIndexList();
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
          "<small>" +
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

  // 4. Slide-Over Quick Preview Drawer
  var drawer = document.getElementById("detail-drawer");
  var drawerBackdrop = document.getElementById("drawer-backdrop");
  var drawerClose = document.getElementById("drawer-close");
  var drawerBadge = document.getElementById("drawer-badge");
  var drawerBody = document.getElementById("drawer-body");

  function closeDrawer() {
    if (!drawer) return;
    drawer.classList.remove("open");
    drawer.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
  }

  function openDrawer(item) {
    if (!drawer || !drawerBody || !item) return;

    if (drawerBadge) {
      var label =
        item.categorySlug === "form-errors"
          ? "Form Error Fix"
          : item.channel === "jobs"
          ? "Govt Job Guide"
          : "PC & Tech Fix";
      drawerBadge.textContent = label + " \u2022 " + (item.categoryName || "");
      drawerBadge.className =
        "badge " +
        (item.categorySlug === "form-errors"
          ? "badge-forms"
          : item.channel === "jobs"
          ? "badge-jobs"
          : "badge-cat");
    }

    var factsHtml = "";
    if (item.examInfo) {
      var rows = Object.keys(item.examInfo)
        .map(function (k) {
          return (
            '<div class="drawer-fact-row"><div class="drawer-fact-k">' +
            escHtml(k) +
            '</div><div>' +
            escHtml(item.examInfo[k]) +
            "</div></div>"
          );
        })
        .join("");
      factsHtml =
        '<h4 style="margin:1rem 0 0.4rem; font-size:0.78rem; text-transform:uppercase; letter-spacing:0.05em; color:var(--text-muted);">Official Facts Summary</h4>' +
        '<div class="drawer-facts">' +
        rows +
        "</div>";
    }

    var stepsHtml = "";
    if (Array.isArray(item.steps) && item.steps.length) {
      var li = item.steps
        .map(function (st, idx) {
          return (
            '<li><span class="drawer-step-num">' +
            (idx + 1) +
            '</span><div><strong>' +
            escHtml(st.title) +
            '</strong><div style="color:var(--text-muted); margin-top:0.15rem;">' +
            escHtml(st.text) +
            "</div></div></li>"
          );
        })
        .join("");
      stepsHtml =
        '<h4 style="margin:1rem 0 0.4rem; font-size:0.78rem; text-transform:uppercase; letter-spacing:0.05em; color:var(--text-muted);">Step-by-Step Solution Highlights</h4>' +
        '<ul class="drawer-step-list">' +
        li +
        "</ul>";
    }

    var quickHtml = "";
    if (Array.isArray(item.quickFixes) && item.quickFixes.length) {
      quickHtml =
        '<div class="quick-box" style="margin:1rem 0;"><h2>30-Second Quick Checks</h2><ul>' +
        item.quickFixes
          .map(function (q) {
            return "<li>" + escHtml(q) + "</li>";
          })
          .join("") +
        "</ul></div>";
    }

    drawerBody.innerHTML =
      "<h2>" +
      escHtml(item.title) +
      "</h2>" +
      '<p style="color:var(--text-muted); margin:0 0 1rem;">' +
      escHtml(item.summary) +
      "</p>" +
      factsHtml +
      quickHtml +
      stepsHtml +
      '<div style="margin-top:1.25rem; display:flex; gap:0.75rem; flex-wrap:wrap;">' +
      '<a class="btn-primary btn-orange" href="' +
      escHtml(item.url) +
      '">Open Full Step-by-Step Guide &rarr;</a>' +
      "</div>";

    drawer.classList.add("open");
    drawer.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
  }

  if (drawerBackdrop) drawerBackdrop.addEventListener("click", closeDrawer);
  if (drawerClose) drawerClose.addEventListener("click", closeDrawer);

  document.addEventListener("click", function (e) {
    var previewTrigger = e.target.closest ? e.target.closest("[data-preview-url]") : null;
    if (!previewTrigger) return;
    // Allow Ctrl+Click / Shift+Click on <a> links to open full guide natively
    if (previewTrigger.tagName === "A" && (e.ctrlKey || e.metaKey || e.shiftKey)) return;
    var url = previewTrigger.getAttribute("data-preview-url");
    var found = findByUrl(url);
    if (found) {
      e.preventDefault();
      openDrawer(found);
    }
  });

  // 5. Homepage Live Help Directory & Hero Search Sync
  var dirGrid = document.getElementById("directory-grid");
  var dirCount = document.getElementById("directory-count");
  var dirEmpty = document.getElementById("directory-empty");
  var dirReset = document.getElementById("directory-reset");
  var dirTabs = document.querySelectorAll("[data-dir-tab]");
  var searchInput = document.getElementById("site-search");
  var clearHeroBtn = document.getElementById("clear-hero-search");
  var searchResults = document.getElementById("search-results");
  var quickTags = document.querySelectorAll(".quick-tag[data-query]");

  var activeDirTab = "all";
  var initialDirHtml = dirGrid ? dirGrid.innerHTML : "";
  var initialDirCountText = dirCount ? dirCount.textContent : "";

  function cardBadgeClass(it) {
    if (it.categorySlug === "form-errors") return "badge-forms";
    if (it.channel === "jobs") return "badge-jobs";
    return "badge-cat";
  }

  function renderDirectoryCard(it) {
    return (
      '<article class="guide-card">' +
      "<div>" +
      '<div class="card-meta">' +
      '<span class="badge ' +
      cardBadgeClass(it) +
      '">' +
      escHtml(it.categoryName) +
      "</span>" +
      '<span class="badge badge-safe">' +
      escHtml(it.readTime) +
      "</span>" +
      "</div>" +
      '<h3><a href="' +
      escHtml(it.url) +
      '">' +
      escHtml(it.title) +
      "</a></h3>" +
      "<p>" +
      escHtml(it.summary) +
      "</p>" +
      "</div>" +
      '<div class="card-footer">' +
      "<span>" +
      escHtml(it.os || "") +
      "</span>" +
      '<span class="card-actions-row">' +
      '<button class="preview-btn" type="button" data-preview-url="' +
      escHtml(it.url) +
      '">Quick View</button>' +
      '<a class="read-link" href="' +
      escHtml(it.url) +
      '">Open &rarr;</a>' +
      "</span>" +
      "</div>" +
      "</article>"
    );
  }

  function filterDirectory() {
    if (!dirGrid) return;
    var q = searchInput ? searchInput.value.trim() : "";

    if (activeDirTab === "all" && !q) {
      dirGrid.innerHTML = initialDirHtml;
      if (dirCount) dirCount.textContent = initialDirCountText;
      if (dirEmpty) dirEmpty.style.display = "none";
      return;
    }

    var base = getIndexList();
    if (q) {
      base = searchIndex(q, 26);
    }

    var filtered = base.filter(function (it) {
      if (activeDirTab === "all") return true;
      if (activeDirTab === "pc") return it.channel === "fix";
      if (activeDirTab === "forms") return it.categorySlug === "form-errors";
      if (activeDirTab === "jobs") return it.channel === "jobs";
      return true;
    });

    if (dirCount) {
      dirCount.textContent =
        "Showing " +
        filtered.length +
        (filtered.length === 1 ? " solution" : " solutions") +
        (q ? ' for "' + q + '"' : "");
    }

    if (!filtered.length) {
      dirGrid.innerHTML = "";
      if (dirEmpty) dirEmpty.style.display = "block";
      return;
    }

    if (dirEmpty) dirEmpty.style.display = "none";
    dirGrid.innerHTML = filtered.map(renderDirectoryCard).join("");
  }

  function setDirTab(tab) {
    activeDirTab = tab || "all";
    dirTabs.forEach(function (btn) {
      btn.classList.toggle("active", btn.getAttribute("data-dir-tab") === activeDirTab);
    });
    filterDirectory();
  }

  if (dirTabs.length) {
    dirTabs.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setDirTab(btn.getAttribute("data-dir-tab"));
      });
    });
  }

  if (dirReset) {
    dirReset.addEventListener("click", function () {
      if (searchInput) searchInput.value = "";
      if (clearHeroBtn) clearHeroBtn.classList.remove("visible");
      if (searchResults) searchResults.classList.remove("open");
      setDirTab("all");
    });
  }

  function runHeroSearch(q) {
    var trimmed = String(q || "").trim();
    if (clearHeroBtn) clearHeroBtn.classList.toggle("visible", !!trimmed);
    filterDirectory();
    if (!searchResults) return;
    if (!trimmed) {
      searchResults.classList.remove("open");
      searchResults.innerHTML = "";
      return;
    }
    var matches = searchIndex(trimmed, 7);
    searchResults.innerHTML = renderResultMarkup(matches, trimmed);
    searchResults.classList.add("open");
  }

  if (searchInput) {
    searchInput.addEventListener("input", function () {
      runHeroSearch(searchInput.value);
    });
    searchInput.addEventListener("focus", function () {
      if (searchInput.value.trim()) runHeroSearch(searchInput.value);
    });
  }

  if (clearHeroBtn && searchInput) {
    clearHeroBtn.addEventListener("click", function () {
      searchInput.value = "";
      runHeroSearch("");
      searchInput.focus();
    });
  }

  if (searchResults && searchInput) {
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
        activeDirTab = "all";
        dirTabs.forEach(function (btn) {
          btn.classList.toggle("active", btn.getAttribute("data-dir-tab") === "all");
        });
        runHeroSearch(q);
        var dirSection = document.getElementById("directory");
        if (dirSection) dirSection.scrollIntoView({ behavior: "smooth" });
      });
    });
  }

  // 6. Universal Spotlight Search Modal (Ctrl+K / / / Esc)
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
      : '<div style="padding:0.45rem 0.65rem; font-size:0.75rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.05em;">Popular Guides Right Now</div>';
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

  if (modalOpenBtn) modalOpenBtn.addEventListener("click", openSearchModal);
  if (modalCloseBtn) modalCloseBtn.addEventListener("click", closeSearchModal);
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
    var tag = document.activeElement ? document.activeElement.tagName : "";
    var isInput = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (modal && modal.classList.contains("open")) {
        closeSearchModal();
      } else {
        openSearchModal();
      }
    } else if (e.key === "/" && !isInput && !(modal && modal.classList.contains("open"))) {
      e.preventDefault();
      openSearchModal();
    } else if (e.key === "Escape") {
      if (drawer && drawer.classList.contains("open")) closeDrawer();
      if (modal && modal.classList.contains("open")) closeSearchModal();
    }
  });

  // 7. Hub & All-Guides Combined Category + Keyword Filtering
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
      emptyNotice.textContent =
        "No matching guides in this filter. Try clearing the search box or switching to All.";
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

  // 8. Built-in Utilities: Photo & Signature Specs Checker + Age Cut-Off Calculator
  var PHOTO_SPECS = {
    ssc: {
      photo: "Live webcam / mySSC App capture required on ssc.gov.in (plain light wall, both ears visible, no spectacles/cap).",
      sign: "10 KB - 20 KB | approx. 4.0 cm x 2.0 cm (JPG/JPEG, horizontal black or dark-blue ink on white paper)."
    },
    upsc: {
      photo: "20 KB - 300 KB | 350x350 px to 1000x1000 px JPG (check latest CSE notice for Name + Date printed on photo).",
      sign: "20 KB - 300 KB | JPG format + single PDF (20-300 KB) of Govt Photo ID card."
    },
    rrb: {
      photo: "30 KB - 70 KB | 35 mm x 45 mm (min 320x240 px, plain white background, no sunglasses).",
      sign: "30 KB - 70 KB | 50 mm x 20 mm (running black-ink handwriting, NEVER block capital letters)."
    },
    ibps: {
      photo: "20 KB - 50 KB | 200 x 230 px JPG + webcam Live Photo capture at application step.",
      sign: "10 KB - 20 KB (140x60 px) | Left Thumb: 20-50 KB (240x240 px) | Handwritten Declaration: 50-100 KB."
    },
    gds: {
      photo: "Up to 50 KB | 200 x 230 px JPG (recent clear color passport photo).",
      sign: "Up to 20 KB | 140 x 60 px JPG (clean black-ink signature on white paper)."
    }
  };

  var examSpecSelect = document.getElementById("exam-spec-select");
  var specsOutput = document.getElementById("specs-output");

  function updatePhotoSpecs() {
    if (!examSpecSelect || !specsOutput) return;
    var spec = PHOTO_SPECS[examSpecSelect.value] || PHOTO_SPECS.ssc;
    specsOutput.innerHTML =
      '<div class="spec-box">' +
      '<h4 style="color:var(--accent);">Photograph</h4>' +
      "<p>" +
      escHtml(spec.photo) +
      "</p>" +
      "</div>" +
      '<div class="spec-box">' +
      '<h4 style="color:var(--primary);">Signature &amp; Extras</h4>' +
      "<p>" +
      escHtml(spec.sign) +
      "</p>" +
      "</div>";
  }

  if (examSpecSelect && specsOutput) {
    examSpecSelect.addEventListener("change", updatePhotoSpecs);
    updatePhotoSpecs();
  }

  var dobInput = document.getElementById("dob-input");
  var cutoffInput = document.getElementById("cutoff-input");
  var ageResultText = document.getElementById("age-result-text");
  var calcAgeBtn = document.getElementById("calc-age-btn");

  function calculateExactAge() {
    if (!dobInput || !cutoffInput || !ageResultText) return;
    var dobVal = dobInput.value;
    var cutVal = cutoffInput.value;
    if (!dobVal || !cutVal) {
      ageResultText.textContent = "Select both dates";
      return;
    }
    var dob = new Date(dobVal + "T00:00:00");
    var cut = new Date(cutVal + "T00:00:00");
    if (isNaN(dob.getTime()) || isNaN(cut.getTime()) || cut < dob) {
      ageResultText.textContent = "Cut-off must be after DOB";
      return;
    }
    var years = cut.getFullYear() - dob.getFullYear();
    var months = cut.getMonth() - dob.getMonth();
    var days = cut.getDate() - dob.getDate();

    if (days < 0) {
      months -= 1;
      var prevMonthDays = new Date(cut.getFullYear(), cut.getMonth(), 0).getDate();
      days += prevMonthDays;
    }
    if (months < 0) {
      years -= 1;
      months += 12;
    }
    ageResultText.textContent = years + " Years, " + months + " Months, " + days + " Days";
  }

  if (dobInput && cutoffInput && ageResultText) {
    dobInput.addEventListener("change", calculateExactAge);
    cutoffInput.addEventListener("change", calculateExactAge);
    if (calcAgeBtn) calcAgeBtn.addEventListener("click", calculateExactAge);
    document.querySelectorAll(".preset-chip[data-cutoff]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        cutoffInput.value = btn.getAttribute("data-cutoff") || "2026-08-01";
        calculateExactAge();
      });
    });
    calculateExactAge();
  }

  // 9. Interactive Guide Step Checklist ("Mark Done")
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

      if (doneSet[card.id]) syncCard(true);

      btn.addEventListener("click", function () {
        var next = !card.classList.contains("is-done");
        doneSet[card.id] = next;
        syncCard(next);
        saveDoneSteps();
      });
    });
  }

  // 10. Reading Progress Bar & Back-to-Top Button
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
