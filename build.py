import html
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
CONTENT_DIR = ROOT / "content"
GUIDES_DIR = CONTENT_DIR / "guides"
JOBS_DIR = CONTENT_DIR / "jobs"
PAGES_DIR = CONTENT_DIR / "pages"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def guide_channel(guide: dict) -> str:
    return guide.get("channel", "fix")


def guide_url(guide: dict) -> str:
    return f"/{guide_channel(guide)}/{guide['slug']}/"


def render_brand_wordmark(cfg: dict) -> str:
    prefix = cfg.get("brand_prefix", "Madad").lower()
    suffix = cfg.get("brand_suffix", "Karo").lower()
    return (
        f'<span class="brand-wordmark">'
        f'<span class="brand-madad">{esc(prefix)}</span>'
        f'<span class="brand-karo">{esc(suffix)}</span>'
        f'<span class="brand-tld">.in</span>'
        f'</span>'
    )


def render_ad_slot(cfg: dict, slot_key: str, label: str = "Advertisement") -> str:
    mon = cfg["monetization"]
    if not mon.get("adsense_enabled"):
        return ""
    pub_id = mon.get("adsense_publisher_id", "")
    slot_id = mon.get("slots", {}).get(slot_key, "")
    if not pub_id or "XXXX" in pub_id or not slot_id:
        return ""
    fmt = "fluid" if slot_key == "in_article" else "auto"
    layout_attr = ' data-ad-layout="in-article"' if slot_key == "in_article" else ""
    return (
        f'<div class="ad-container" aria-label="{esc(label)}">'
        f'<div class="ad-label">{esc(label)}</div>'
        f'<ins class="adsbygoogle" style="display:block" '
        f'data-ad-client="{esc(pub_id)}" data-ad-slot="{esc(slot_id)}" '
        f'data-ad-format="{fmt}"{layout_attr} data-full-width-responsive="true"></ins>'
        f'<script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>'
        f'</div>'
    )


def adsense_head_script(cfg: dict) -> str:
    mon = cfg["monetization"]
    pub_id = mon.get("adsense_publisher_id", "")
    if not mon.get("adsense_enabled") or not pub_id or "XXXX" in pub_id:
        return ""
    return (
        f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
        f'?client={esc(pub_id)}" crossorigin="anonymous"></script>'
    )


def render_layout(
    cfg: dict,
    *,
    title: str,
    description: str,
    canonical_path: str,
    body_html: str,
    extra_head: str = "",
    active_nav: str = "",
    extra_scripts: str = "",
) -> str:
    site_url = cfg["site_url"].rstrip("/")
    canonical = f"{site_url}{canonical_path}"
    site_name = cfg["site_name"]
    ads_head = adsense_head_script(cfg)
    wordmark = render_brand_wordmark(cfg)
    brand_mark = esc(cfg.get("brand_mark", "MK"))

    nav_links = [
        ("/", "Home", "home"),
        ("/fix/", "PC Fixes", "channel-fix"),
        ("/jobs/", "Govt Jobs & Forms", "channel-jobs"),
        ("/category/form-errors/", "Form Errors", "form-errors"),
        ("/all-guides/", "All Guides", "all"),
        ("/about/", "About", "about"),
    ]
    nav_html = "\n        ".join(
        f'<a href="{href}" class="{"active" if active_nav == key else ""}">{esc(label)}</a>'
        for href, label, key in nav_links
    )

    return f"""<!DOCTYPE html>
<html lang="{esc(cfg.get("language", "en-IN"))}" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{esc(site_name)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{esc(site_url)}/assets/logo-og.jpg" />
  <meta name="twitter:card" content="summary" />
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg?v=3" />
  <link rel="icon" type="image/png" href="/assets/logo-mark.png?v=3" />
  <link rel="apple-touch-icon" href="/assets/logo-og.jpg" />
  <link rel="stylesheet" href="/assets/style.css?v=3" />
  {ads_head}
  {extra_head}
</head>
<body>
  <div id="read-progress" class="read-progress" aria-hidden="true"></div>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">
        <img class="brand-logo" src="/assets/logo-mark.png?v=3" alt="{esc(site_name)}" width="56" height="28" />
        {wordmark}
      </a>
      <nav id="main-nav" class="main-nav" aria-label="Main navigation">
        {nav_html}
      </nav>
      <div class="header-actions">
        <button id="global-search-open" class="icon-btn search-trigger" type="button" aria-label="Search all guides">&#128269; Search <span class="kbd-hint">Ctrl K</span></button>
        <button id="theme-toggle" class="icon-btn" type="button">Dark</button>
        <button id="mobile-menu-btn" class="icon-btn mobile-menu-btn" type="button" aria-expanded="false" aria-controls="main-nav">Menu</button>
      </div>
    </div>
  </header>

  {body_html}

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <a class="brand" href="/">
            <img class="brand-logo" src="/assets/logo-mark.png?v=3" alt="{esc(site_name)}" width="56" height="28" />
            {wordmark}
          </a>
          <p style="color: var(--text-muted); font-size: 0.9rem; margin: 0.7rem 0 0;">
            {esc(cfg["tagline"])}. Helping Indian students, job aspirants, and families fix Windows &amp; laptop errors safely and fill SSC, RRB, IBPS, and UPSC forms cleanly without cyber-cafe mistakes.
          </p>
        </div>
        <div>
          <h3 style="margin: 0 0 0.65rem; font-size: 1rem;">Popular Channels &amp; Guides</h3>
          <ul class="footer-links">
            <li><a href="/jobs/">Govt Job Form &amp; Sarkari Guides</a></li>
            <li><a href="/jobs/govt-form-photo-signature-thumb-resize-kb-guide/">Photo &amp; Signature KB Resize Rules</a></li>
            <li><a href="/jobs/govt-job-fee-payment-deducted-showing-pending-fix/">Fee Deducted / Payment Pending Fix</a></li>
            <li><a href="/fix/">All PC &amp; Laptop Troubleshooting</a></li>
            <li><a href="/fix/aadhaar-pan-pdf-password-signature-not-verified-fix/">e-Aadhaar PDF Password &amp; Green Tick</a></li>
          </ul>
        </div>
        <div>
          <h3 style="margin: 0 0 0.65rem; font-size: 1rem;">Trust &amp; Legal</h3>
          <ul class="footer-links">
            <li><a href="/about/">About {esc(site_name)}</a></li>
            <li><a href="/contact/">Contact Us</a></li>
            <li><a href="/privacy-policy/">Privacy Policy</a></li>
            <li><a href="/disclaimer/">Disclaimer &amp; Non-Govt Notice</a></li>
            <li><a href="/terms/">Terms &amp; Conditions</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>&copy; {cfg.get("founded_year", 2026)} {esc(site_name)}. All rights reserved.</span>
        <span>{esc(cfg["monetization"]["affiliate_disclosure_short"])}</span>
      </div>
    </div>
  </footer>

  <div id="search-modal" class="search-modal" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Search MadadKaro">
    <div class="search-modal-box">
      <div class="search-modal-head">
        <span aria-hidden="true">&#128269;</span>
        <input id="modal-search-input" class="search-modal-input" type="search" placeholder="Search SSC, RRB, Photo 20KB, Fee Pending, Slow PC, Aadhaar PDF..." autocomplete="off" />
        <button id="modal-search-close" class="icon-btn" type="button" aria-label="Close search">Esc</button>
      </div>
      <div id="modal-search-results" class="search-modal-results"></div>
    </div>
  </div>
  <button id="back-top" class="back-top-btn" type="button" aria-label="Back to top">&uarr; Top</button>

  {extra_scripts}
  <script src="/assets/search-index.js?v=3" defer></script>
  <script src="/assets/app.js?v=3" defer></script>
</body>
</html>
"""


def render_guide_card(guide: dict, cat_map: dict) -> str:
    cat = cat_map[guide["category"]]
    ch = guide_channel(guide)
    safety = guide.get("safety", "Beginner Safe")
    if "Caution" in safety or "Verify" in safety:
        safety_class = "badge-warn"
    else:
        safety_class = "badge-safe"
    href = guide_url(guide)
    footer_left = guide.get("os", "All Govt Portals" if ch == "jobs" else "Win 10 & 11")
    footer_right = guide.get("read_time", "5 min guide")
    return f"""<article class="guide-card" data-channel="{esc(ch)}" data-category="{esc(guide["category"])}">
  <div>
    <div class="card-meta">
      <span class="badge badge-cat">{esc(cat["icon"])} {esc(cat["short_name"])}</span>
      <span class="badge {safety_class}">{esc(safety)}</span>
    </div>
    <h3><a href="{esc(href)}">{esc(guide["title"])}</a></h3>
    <p>{esc(guide["summary"])}</p>
  </div>
  <div class="card-footer">
    <span>{esc(footer_left)}</span>
    <span>{esc(footer_right)}</span>
  </div>
</article>"""


def render_exam_tracker_table(job_guides: list) -> str:
    rows = []
    for g in job_guides:
        info = g.get("exam_info")
        if not info:
            continue
        official_url = info.get("official_url", "")
        official_cell = (
            f'<a href="{esc(official_url)}" target="_blank" rel="noopener noreferrer">{esc(official_url.replace("https://", ""))}</a>'
            if official_url else "&mdash;"
        )
        rows.append(
            f"<tr>"
            f"<td><strong><a href=\"{esc(guide_url(g))}\">{esc(g['short_title'])}</a></strong></td>"
            f"<td>{esc(info.get('board', '-'))}</td>"
            f"<td>{esc(info.get('qualification', '-'))}</td>"
            f"<td>{esc(info.get('fee', '-'))}</td>"
            f"<td>{official_cell}</td>"
            f"<td><a class=\"mini-cta\" href=\"{esc(guide_url(g))}\">Form Guide &rarr;</a></td>"
            f"</tr>"
        )
    if not rows:
        return ""
    return (
        '<div class="tracker-wrap">'
        '<table class="tracker-table">'
        '<thead><tr>'
        '<th>Exam / Form Guide</th>'
        '<th>Board / Agency</th>'
        '<th>Qualification / Scope</th>'
        '<th>Fee &amp; Rules Summary</th>'
        '<th>Official Portal</th>'
        '<th>Walkthrough</th>'
        '</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        '</table>'
        '</div>'
    )


def format_gear_url(cfg: dict, item: dict) -> str:
    url = item["url"]
    tag = cfg["monetization"].get("amazon_in_tag", "").strip()
    if tag and "amazon.in" in url and "tag=" not in url:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}tag={tag}"
    return url


def render_exam_facts_box(guide: dict) -> str:
    info = guide.get("exam_info")
    if not info:
        return ""
    fields = [
        ("Board / Body", info.get("board")),
        ("Official Portal", info.get("portal")),
        ("Fee Structure", info.get("fee")),
        ("Age Limit", info.get("age_limit")),
        ("Eligibility / Scope", info.get("qualification")),
        ("Photo / Upload Spec", info.get("doc_specs")),
    ]
    items_html = []
    for label, val in fields:
        if not val:
            continue
        if isinstance(val, str) and val.startswith("http"):
            val_html = f'<a href="{esc(val)}" target="_blank" rel="noopener noreferrer">{esc(val)}</a>'
        else:
            val_html = esc(val)
        items_html.append(
            f'<div class="fact-item"><span class="fact-label">{esc(label)}</span><span class="fact-value">{val_html}</span></div>'
        )
    return (
        '<section class="exam-facts">'
        '<h2>Official Portal &amp; Quick Facts Summary</h2>'
        f'<div class="facts-grid">{"".join(items_html)}</div>'
        '</section>'
    )


def render_guide_page(cfg: dict, guide: dict, cat_map: dict, all_guides: list) -> str:
    cat = cat_map[guide["category"]]
    ch = guide_channel(guide)
    site_url = cfg["site_url"].rstrip("/")
    canonical_path = guide_url(guide)
    full_url = f"{site_url}{canonical_path}"

    quick_items = "\n        ".join(f"<li>{esc(item)}</li>" for item in guide.get("quick_fixes", []))

    steps_html_parts = []
    toc_items = []
    howto_steps_ld = []

    for idx, step in enumerate(guide.get("steps", []), start=1):
        step_id = f"step-{idx}"
        toc_items.append(f'<li><a href="#{step_id}">{idx}. {esc(step["title"])}</a></li>')
        cmd_block = ""
        if step.get("command"):
            cmd_id = f"cmd-{idx}"
            cmd_block = (
                f'<div class="cmd-box"><code id="{cmd_id}">{esc(step["command"])}</code>'
                f'<button class="copy-btn" type="button" data-copy="{cmd_id}">Copy</button></div>'
            )
        note_block = ""
        if step.get("note"):
            note_block = f'<div class="callout callout-safe"><strong>Tip:</strong> {step["note"]}</div>'
        warn_block = ""
        if step.get("warning"):
            warn_block = f'<div class="callout callout-warn"><strong>Warning:</strong> {step["warning"]}</div>'

        steps_html_parts.append(
            f'<section id="{step_id}" class="step-card">'
            f'<div class="step-card-head">'
            f'<h3><span class="step-num">{idx}</span> {esc(step["title"])}</h3>'
            f'<button class="step-done-btn" type="button" aria-pressed="false">Mark Done</button>'
            f'</div>'
            f'{step["body_html"]}'
            f'{cmd_block}{note_block}{warn_block}'
            f'</section>'
        )
        if idx == 2:
            ad_mid = render_ad_slot(cfg, "in_article", "Sponsored")
            if ad_mid:
                steps_html_parts.append(ad_mid)

        howto_steps_ld.append({
            "@type": "HowToStep",
            "position": idx,
            "name": step["title"],
            "text": step.get("plain_text", step["title"]),
            "url": f"{full_url}#{step_id}",
        })

    faqs = guide.get("faqs", [])
    faq_html = ""
    faq_ld = []
    if faqs:
        faq_items_html = "\n".join(
            f'<details><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>'
            for f in faqs
        )
        faq_html = f'<section id="faq" style="margin-top:1.75rem;"><h2>Frequently Asked Questions</h2><div class="faq-list">{faq_items_html}</div></section>'
        toc_items.append('<li><a href="#faq">Frequently Asked Questions</a></li>')
        faq_ld = [
            {
                "@type": "Question",
                "name": f["q"],
                "acceptedAnswer": {"@type": "Answer", "text": f["a"]},
            }
            for f in faqs
        ]

    gear_html = ""
    if guide.get("gear"):
        gear_items_html = "\n".join(
            f'<div class="gear-item"><div><strong>{esc(g["name"])}</strong><span>{esc(g["reason"])}</span></div>'
            f'<a class="gear-cta" href="{esc(format_gear_url(cfg, g))}" target="_blank" rel="nofollow sponsored noopener">Check Price on Amazon.in</a></div>'
            for g in guide["gear"]
        )
        gear_html = (
            f'<section class="gear-box">'
            f'<h3>Helpful Replacement Gear (If Hardware Has Failed)</h3>'
            f'<p class="gear-note">{esc(cfg["monetization"]["affiliate_disclosure_short"])}</p>'
            f'<div class="gear-list">{gear_items_html}</div>'
            f'</section>'
        )

    related = [g for g in all_guides if g["slug"] != guide["slug"] and g["category"] == guide["category"]][:3]
    if len(related) < 3:
        same_ch = [g for g in all_guides if g["slug"] != guide["slug"] and guide_channel(g) == ch and g not in related]
        related += same_ch[: 3 - len(related)]
    related_html = "\n".join(
        f'<li><a href="{esc(guide_url(r))}">{esc(r["title"])}</a></li>' for r in related
    )

    ld_graph = [
        {
            "@type": "Article",
            "headline": guide["title"],
            "description": guide["summary"],
            "datePublished": guide.get("published", "2026-12-20"),
            "dateModified": guide.get("updated", "2026-12-20"),
            "author": {"@type": "Organization", "name": cfg["site_name"]},
            "publisher": {"@type": "Organization", "name": cfg["site_name"]},
            "mainEntityOfPage": full_url,
        },
        {
            "@type": "HowTo",
            "name": guide["title"],
            "description": guide["summary"],
            "step": howto_steps_ld,
        },
    ]
    if faq_ld:
        ld_graph.append({"@type": "FAQPage", "mainEntity": faq_ld})

    schema_script = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": ld_graph}) + "</script>"

    top_ad = render_ad_slot(cfg, "top_banner", "Advertisement")
    side_ad = render_ad_slot(cfg, "sidebar", "Advertisement")
    bottom_ad = render_ad_slot(cfg, "bottom_multiplex", "Recommended")

    when_service = ""
    if guide.get("when_to_visit_service_center"):
        when_service = (
            f'<div class="callout callout-danger">'
            f'<strong>When to Visit a Technician:</strong> {esc(guide["when_to_visit_service_center"])}'
            f'</div>'
        )

    channel_crumb_url = "/jobs/" if ch == "jobs" else "/fix/"
    channel_crumb_label = "Govt Jobs & Forms" if ch == "jobs" else "PC Fixes"
    meta_env_label = "Applies to" if ch == "jobs" else "Works on"
    related_heading = "Related Form Guides" if ch == "jobs" else "Related PC Fixes"

    non_govt_notice = ""
    if ch == "jobs":
        non_govt_notice = (
            '<div class="callout callout-warn">'
            '<strong>Informational Guide Notice:</strong> MadadKaro.in is NOT an official government website. '
            'Always confirm closing dates, vacancy changes, and fees on the official board portal before submitting.'
            '</div>'
        )

    body_html = f"""<main class="container">
  {top_ad}
  <div class="article-layout">
    <article class="article-main">
      <nav class="breadcrumbs" aria-label="Breadcrumb">
        <a href="/">Home</a> &rsaquo;
        <a href="{channel_crumb_url}">{channel_crumb_label}</a> &rsaquo;
        <a href="/category/{esc(cat["slug"])}/">{esc(cat["name"])}</a> &rsaquo;
        <span>{esc(guide["short_title"])}</span>
      </nav>
      <h1>{esc(guide["title"])}</h1>
      <div class="article-meta-bar">
        <span>Updated: {esc(guide.get("updated", "Dec 2026"))}</span>
        <span>{meta_env_label}: {esc(guide.get("os", "Windows 10 & 11"))}</span>
        <span>Status: {esc(guide.get("safety", "Beginner Safe"))}</span>
        <span>Time: {esc(guide.get("read_time", "5 mins"))}</span>
      </div>
      <p>{esc(guide["intro"])}</p>

      {non_govt_notice}
      {render_exam_facts_box(guide)}

      <div class="quick-box">
        <h2>30-Second Quick Summary</h2>
        <ul>
          {quick_items}
        </ul>
      </div>

      {"".join(steps_html_parts)}
      {when_service}
      {faq_html}
      {gear_html}
      {bottom_ad}
    </article>

    <aside class="sidebar">
      <div class="side-widget">
        <h3>Jump to Steps</h3>
        <ul class="toc-list">
          {"".join(toc_items)}
        </ul>
      </div>
      {side_ad}
      <div class="side-widget">
        <h3>{related_heading}</h3>
        <ul class="toc-list">
          {related_html}
        </ul>
      </div>
    </aside>
  </div>
</main>"""

    return render_layout(
        cfg,
        title=f"{guide['title']} | {cfg['site_name']}",
        description=guide["summary"],
        canonical_path=canonical_path,
        body_html=body_html,
        extra_head=schema_script,
        active_nav="channel-jobs" if ch == "jobs" else "channel-fix",
    )


def build_search_index(guides: list, cat_map: dict) -> str:
    items = []
    for g in guides:
        items.append({
            "title": g["title"],
            "summary": g["summary"],
            "keywords": " ".join(g.get("keywords", [])),
            "categoryName": cat_map[g["category"]]["short_name"],
            "readTime": g.get("read_time", "5 min guide"),
            "url": guide_url(g),
        })
    return "window.MADAD_INDEX = " + json.dumps(items) + ";"


def build_diag_data(guides: list) -> str:
    diag = {}
    for g in guides:
        if g.get("diag_key"):
            diag[g["diag_key"]] = {
                "heading": g["short_title"],
                "quickCheck": g["quick_fixes"][0] if g.get("quick_fixes") else g["summary"],
                "url": guide_url(g),
            }
    return "window.MADAD_DIAG = " + json.dumps(diag) + ";"


def render_cat_cards(categories: list, guides: list) -> str:
    cat_counts = {c["slug"]: 0 for c in categories}
    for g in guides:
        cat_counts[g["category"]] = cat_counts.get(g["category"], 0) + 1
    return "\n".join(
        f'<a class="cat-card" href="/category/{esc(c["slug"])}/">'
        f'<div class="cat-icon">{esc(c["icon"])}</div>'
        f'<h3>{esc(c["name"])}</h3>'
        f'<p>{esc(c["description"])}</p>'
        f'<span class="cat-count">{cat_counts.get(c["slug"], 0)} Guides &rarr;</span>'
        f'</a>'
        for c in categories
    )


def render_home_page(cfg: dict, guides: list, cat_map: dict) -> str:
    fix_guides = [g for g in guides if guide_channel(g) == "fix"]
    job_guides = [g for g in guides if guide_channel(g) == "jobs"]
    fix_cats = [c for c in cfg["categories"] if c.get("channel") == "fix"]
    job_cats = [c for c in cfg["categories"] if c.get("channel") == "jobs"]

    diag_guides = [g for g in guides if g.get("diag_key")]
    diag_chips = "\n".join(
        f'<button class="diag-chip{" active" if i == 0 else ""}" type="button" data-diag="{esc(g["diag_key"])}">{esc(g["diag_label"])}</button>'
        for i, g in enumerate(diag_guides)
    )
    first_diag = diag_guides[0] if diag_guides else guides[0]

    job_cards_html = "\n".join(render_guide_card(g, cat_map) for g in job_guides[:6])
    fix_cards_html = "\n".join(render_guide_card(g, cat_map) for g in fix_guides[:6])

    exam_board_guides = [g for g in job_guides if g["category"] in ("ssc-railway", "banking-upsc")][:6]
    err_board_guides = [g for g in guides if g["category"] in ("form-errors", "certificates-rules", "digital-portals")][:6]
    pc_board_guides = [g for g in fix_guides if g["category"] != "digital-portals"][:6]

    def render_board_items(items: list) -> str:
        return "\n".join(
            f'<li><a href="{esc(guide_url(g))}"><span>{esc(g["short_title"])}</span>'
            f'<span class="board-tag">{esc(cat_map[g["category"]]["short_name"])}</span></a></li>'
            for g in items
        )

    trending_picks = job_guides[:3] + pc_board_guides[:3]
    trending_pills_html = "\n".join(
        f'<a class="trending-pill" href="{esc(guide_url(g))}">{esc(g["short_title"])}</a>'
        for g in trending_picks
    )

    website_ld = '<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": cfg["site_name"],
        "url": cfg["site_url"],
        "description": cfg["description"],
    }) + "</script>"

    top_ad = render_ad_slot(cfg, "top_banner", "Advertisement")

    body_html = f"""<section class="hero">
  <div class="container hero-grid">
    <div>
      <span class="hero-pill"><span class="live-dot" aria-hidden="true"></span> Live Help Portal &bull; 100% Free for India</span>
      <h1>Solve PC Errors &amp; <span class="hero-gradient-text">Fill Govt Job Forms</span> Without Guesswork</h1>
      <p>Your free Indian help hub: beginner-safe Windows 10/11 &amp; Aadhaar PDF repairs alongside step-by-step SSC, RRB, IBPS, UPSC &amp; India Post form-filling guides.</p>
      <div class="search-wrap">
        <span class="search-icon" aria-hidden="true">&#128269;</span>
        <input id="site-search" class="search-input" type="search" placeholder="Search PC error or govt form (e.g. slow laptop, SSC OTR, photo 20KB, fee pending)..." autocomplete="off" aria-label="Search MadadKaro guides" />
        <div id="search-results" class="search-results" role="region" aria-live="polite"></div>
      </div>
      <div class="quick-tags" aria-label="Popular quick searches">
        <button type="button" class="quick-tag" data-query="photo">Photo 20KB</button>
        <button type="button" class="quick-tag" data-query="SSC">SSC OTR</button>
        <button type="button" class="quick-tag" data-query="Railway">Railway RRB</button>
        <button type="button" class="quick-tag" data-query="fee">Fee Pending</button>
        <button type="button" class="quick-tag" data-query="Aadhaar">Aadhaar Green Tick</button>
        <button type="button" class="quick-tag" data-query="slow">Slow Laptop</button>
      </div>
    </div>

    <div class="diag-card">
      <h2>30-Second Quick Problem &amp; Form Finder</h2>
      <p class="diag-sub">Tap what you are stuck on right now:</p>
      <div class="diag-chips">
        {diag_chips}
      </div>
      <div id="diag-output" class="diag-output">
        <h3>{esc(first_diag["short_title"])}</h3>
        <p>{esc(first_diag["quick_fixes"][0])}</p>
        <a class="diag-link" href="{esc(guide_url(first_diag))}">Open Full Step-by-Step Guide &rarr;</a>
      </div>
    </div>
  </div>
</section>

<div class="trending-strip">
  <div class="container trending-inner">
    <span class="trending-label">&#128293; Trending</span>
    {trending_pills_html}
  </div>
</div>

<main class="container">
  {top_ad}

  <section class="section" style="padding-bottom: 0.75rem;">
    <div class="channel-banner-grid">
      <div class="channel-banner channel-jobs">
        <div>
          <span class="badge badge-jobs">Channel 1 &bull; Aspirants &amp; Sarkari Forms</span>
          <h3 style="margin-top:0.55rem;">Govt Job Forms, Upload &amp; Certificate Guides</h3>
          <p>Step-by-step walkthroughs for SSC, Railway RRB, IBPS, UPSC &amp; India Post GDS — plus fixes for photo KB limits, fee pending errors, and OBC-NCL/EWS formats.</p>
        </div>
        <div><a class="gear-cta" href="/jobs/">Open Govt Jobs Hub ({len(job_guides)} Guides) &rarr;</a></div>
      </div>
      <div class="channel-banner channel-fix">
        <div>
          <span class="badge badge-cat">Channel 2 &bull; Home &amp; Student Computers</span>
          <h3 style="margin-top:0.55rem;">PC, Laptop, Wi-Fi &amp; Aadhaar PDF Fixes</h3>
          <p>Fix hanging Windows laptops, JioFiber/Airtel drops, BSOD crashes, overheating, e-Aadhaar green tick signatures, and DSC EmSigner errors without formatting.</p>
        </div>
        <div><a class="gear-cta" href="/fix/">Open PC Fixes Hub ({len(fix_guides)} Guides) &rarr;</a></div>
      </div>
    </div>

    <div class="bento-boards" aria-label="Quick notice and problem boards">
      <div class="board-card">
        <div class="board-head board-jobs"><span>&#127963;&#65039; Govt Exam Form Guides</span><span>{len(exam_board_guides)}</span></div>
        <ul class="board-list">{render_board_items(exam_board_guides)}</ul>
        <div class="board-foot"><a href="/jobs/">All Govt Form Guides &rarr;</a></div>
      </div>
      <div class="board-card">
        <div class="board-head board-errors"><span>&#128228; Upload, Fee &amp; Cert Fixes</span><span>{len(err_board_guides)}</span></div>
        <ul class="board-list">{render_board_items(err_board_guides)}</ul>
        <div class="board-foot"><a href="/category/form-errors/">All Upload &amp; Fee Fixes &rarr;</a></div>
      </div>
      <div class="board-card">
        <div class="board-head board-pc"><span>&#128187; Top PC, Wi-Fi &amp; PDF Fixes</span><span>{len(pc_board_guides)}</span></div>
        <ul class="board-list">{render_board_items(pc_board_guides)}</ul>
        <div class="board-foot"><a href="/fix/">All {len(fix_guides)} PC Fixes &rarr;</a></div>
      </div>
    </div>
  </section>

  <section class="section" style="padding-top: 1rem;">
    <div class="section-head">
      <div>
        <h2>Sarkari Job Form Quick Reference Tracker</h2>
        <p>Instant fee, eligibility, photo specs &amp; official portal directory (verify notice before applying)</p>
      </div>
      <a href="/jobs/" style="font-weight:700;">All {len(job_guides)} Govt Form Guides &rarr;</a>
    </div>
    {render_exam_tracker_table(job_guides)}
  </section>

  <section class="section" style="padding-top: 0.75rem;">
    <div class="section-head">
      <div>
        <h2>Top Govt Job Form &amp; Error Guides</h2>
        <p>Solve upload errors, fee timeouts, and apply accurately on official portals</p>
      </div>
      <a href="/jobs/" style="font-weight:700;">Browse Govt Channel &rarr;</a>
    </div>
    <div class="guide-grid">
      {job_cards_html}
    </div>
  </section>

  <section class="section" style="padding-top: 0.5rem;">
    <div class="section-head">
      <div>
        <h2>Most Searched PC &amp; Laptop Fixes</h2>
        <p>Verified built-in Windows fixes that protect your personal documents &amp; photos</p>
      </div>
      <a href="/fix/" style="font-weight:700;">Browse All {len(fix_guides)} PC Fixes &rarr;</a>
    </div>
    <div class="guide-grid">
      {fix_cards_html}
    </div>
  </section>

  <section class="section" style="padding-top: 0.5rem;">
    <div class="section-head">
      <div>
        <h2>Browse All Topics by Category</h2>
        <p>{len(guides)} step-by-step tutorials organized cleanly across PC Fixes &amp; Govt Forms</p>
      </div>
      <a href="/all-guides/" style="font-weight:700;">Full Directory ({len(guides)}) &rarr;</a>
    </div>
    <div class="cat-group-title">&#127963;&#65039; Govt Jobs, Form Errors &amp; Certificates</div>
    <div class="cat-grid">
      {render_cat_cards(job_cats, guides)}
    </div>
    <div class="cat-group-title">&#128187; PC, Laptop, Network &amp; Portal Troubleshooting</div>
    <div class="cat-grid">
      {render_cat_cards(fix_cats, guides)}
    </div>
  </section>
</main>"""

    inline_data = f"<script>{build_diag_data(guides)}</script>"
    return render_layout(
        cfg,
        title=f"{cfg['site_name']} — {cfg['tagline']}",
        description=cfg["description"],
        canonical_path="/",
        body_html=body_html,
        extra_head=website_ld,
        active_nav="home",
        extra_scripts=inline_data,
    )


def render_channel_hub_page(cfg: dict, channel: str, guides: list, cat_map: dict) -> str:
    ch_guides = [g for g in guides if guide_channel(g) == channel]
    ch_cats = [c for c in cfg["categories"] if c.get("channel") == channel]
    filter_pills = f'<button class="filter-pill active" type="button" data-filter="all">All ({len(ch_guides)})</button>\n' + "\n".join(
        f'<button class="filter-pill" type="button" data-filter="{esc(c["slug"])}">{esc(c["icon"])} {esc(c["short_name"])}</button>'
        for c in ch_cats
    )
    cards_html = "\n".join(render_guide_card(g, cat_map) for g in ch_guides)

    if channel == "jobs":
        title = "Govt Jobs, Sarkari Form & Upload Error Guides"
        desc = "Complete step-by-step form-filling guides for SSC, RRB, IBPS, UPSC, India Post GDS plus photo KB resize, fee pending, and OBC-NCL/EWS certificate fixes."
        tracker_section = (
            '<section class="section" style="padding: 1rem 0 0;">'
            '<h2>Sarkari Job Form Quick Tracker</h2>'
            '<p style="color:var(--text-muted); margin-top:0.2rem;">Non-government informational hub &mdash; verify final notification dates &amp; fee rules on the linked official portal.</p>'
            f'{render_exam_tracker_table(ch_guides)}'
            '</section>'
        )
        canonical_path = "/jobs/"
        active_nav = "channel-jobs"
    else:
        title = "PC, Laptop, Wi-Fi & Aadhaar PDF Troubleshooting"
        desc = "Free Windows 10 & 11 guides for slow laptops, Wi-Fi connected no internet, BSOD crashes, overheating, e-Aadhaar PDF signatures, and DSC portal fixes."
        tracker_section = ""
        canonical_path = "/fix/"
        active_nav = "channel-fix"

    body_html = f"""<main class="container">
  <section class="section">
    <nav class="breadcrumbs"><a href="/">Home</a> &rsaquo; <span>{esc(title)}</span></nav>
    <h1>{esc(title)}</h1>
    <p style="color:var(--text-muted); max-width:68ch;">{esc(desc)}</p>
    <div class="cat-grid" style="margin:1.35rem 0 0.5rem;">
      {render_cat_cards(ch_cats, ch_guides)}
    </div>
    {tracker_section}
    <h2 style="margin-top:2rem;">Step-by-Step Guides ({len(ch_guides)})</h2>
    <div class="hub-toolbar">
      <div class="filter-bar">{filter_pills}</div>
      <input type="search" class="hub-search-input" data-hub-search placeholder="Filter guides by keyword..." aria-label="Filter guides in this channel" />
    </div>
    <div class="guide-grid">{cards_html}</div>
  </section>
</main>"""
    return render_layout(
        cfg,
        title=f"{title} | {cfg['site_name']}",
        description=desc,
        canonical_path=canonical_path,
        body_html=body_html,
        active_nav=active_nav,
    )


def render_category_page(cfg: dict, cat: dict, guides: list, cat_map: dict) -> str:
    cat_guides = [g for g in guides if g["category"] == cat["slug"]]
    ch = cat.get("channel", "fix")
    parent_url = "/jobs/" if ch == "jobs" else "/fix/"
    parent_label = "Govt Jobs & Forms" if ch == "jobs" else "PC Fixes"
    cards_html = "\n".join(render_guide_card(g, cat_map) for g in cat_guides)
    body_html = f"""<main class="container">
  <section class="section">
    <nav class="breadcrumbs"><a href="/">Home</a> &rsaquo; <a href="{parent_url}">{parent_label}</a> &rsaquo; <span>{esc(cat["name"])}</span></nav>
    <h1>{esc(cat["icon"])} {esc(cat["name"])}</h1>
    <p style="color:var(--text-muted); max-width:65ch; margin-bottom:1.5rem;">{esc(cat["description"])}</p>
    <div class="guide-grid">
      {cards_html}
    </div>
  </section>
</main>"""
    return render_layout(
        cfg,
        title=f"{cat['name']} | {cfg['site_name']}",
        description=cat["description"],
        canonical_path=f"/category/{cat['slug']}/",
        body_html=body_html,
        active_nav=cat["slug"] if cat["slug"] == "form-errors" else f"channel-{ch}",
    )


def render_all_guides_page(cfg: dict, guides: list, cat_map: dict) -> str:
    fix_count = sum(1 for g in guides if guide_channel(g) == "fix")
    job_count = sum(1 for g in guides if guide_channel(g) == "jobs")
    filter_pills = (
        f'<button class="filter-pill active" type="button" data-filter="all">All ({len(guides)})</button>\n'
        f'<button class="filter-pill" type="button" data-filter="channel:jobs">Govt Jobs &amp; Forms ({job_count})</button>\n'
        f'<button class="filter-pill" type="button" data-filter="channel:fix">PC &amp; Laptop Fixes ({fix_count})</button>\n'
        + "\n".join(
            f'<button class="filter-pill" type="button" data-filter="{esc(c["slug"])}">{esc(c["icon"])} {esc(c["short_name"])}</button>'
            for c in cfg["categories"]
        )
    )
    cards_html = "\n".join(render_guide_card(g, cat_map) for g in guides)
    body_html = f"""<main class="container">
  <section class="section">
    <nav class="breadcrumbs"><a href="/">Home</a> &rsaquo; <span>All Guides</span></nav>
    <h1>All {len(guides)} Guides: PC Fixes &amp; Govt Job Forms</h1>
    <p style="color:var(--text-muted); max-width:68ch;">Complete directory of free step-by-step computer troubleshooting articles, Aadhaar PDF repairs, and Sarkari form-filling guides on {esc(cfg["site_name"])}.</p>
    <div class="hub-toolbar" style="margin-top:1.2rem;">
      <div class="filter-bar">{filter_pills}</div>
      <input type="search" class="hub-search-input" data-hub-search placeholder="Filter all {len(guides)} guides..." aria-label="Filter all guides" />
    </div>
    <div class="guide-grid">{cards_html}</div>
  </section>
</main>"""
    return render_layout(
        cfg,
        title=f"All Guides ({len(guides)}) | {cfg['site_name']}",
        description=f"Browse all {len(guides)} Windows troubleshooting and Indian govt job form guides on {cfg['site_name']}.",
        canonical_path="/all-guides/",
        body_html=body_html,
        active_nav="all",
    )


def render_static_page(cfg: dict, page: dict) -> str:
    body_html = f"""<main class="container">
  <article class="page-card">
    <nav class="breadcrumbs"><a href="/">Home</a> &rsaquo; <span>{esc(page["title"])}</span></nav>
    <h1>{esc(page["title"])}</h1>
    {page["body_html"]}
  </article>
</main>"""
    return render_layout(
        cfg,
        title=f"{page['title']} | {cfg['site_name']}",
        description=page["description"],
        canonical_path=f"/{page['slug']}/",
        body_html=body_html,
        active_nav=page["slug"],
    )


def write_page(rel_path: str, content: str):
    out = DIST / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main():
    cfg = load_json(ROOT / "site_config.json")
    cat_map = {c["slug"]: c for c in cfg["categories"]}

    pc_guides = [load_json(p) for p in sorted(GUIDES_DIR.glob("*.json"))]
    for g in pc_guides:
        g.setdefault("channel", "fix")

    job_guides = [load_json(p) for p in sorted(JOBS_DIR.glob("*.json"))]
    for g in job_guides:
        g.setdefault("channel", "jobs")

    guides = sorted(pc_guides + job_guides, key=lambda g: (0 if guide_channel(g) == "jobs" else 1, g.get("priority", 99)))
    static_pages = [load_json(p) for p in sorted(PAGES_DIR.glob("*.json"))]

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    shutil.copytree(ROOT / "assets", DIST / "assets")
    if (DIST / "assets" / "_headers").exists():
        shutil.move(str(DIST / "assets" / "_headers"), str(DIST / "_headers"))

    favicon_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<defs>'
        '<linearGradient id="mkbg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#064e5b"/>'
        '<stop offset="100%" stop-color="#082f49"/>'
        '</linearGradient>'
        '<linearGradient id="mkloop" x1="0" y1="0.5" x2="1" y2="0.5">'
        '<stop offset="0%" stop-color="#ff6a00"/>'
        '<stop offset="48%" stop-color="#ff9a2e"/>'
        '<stop offset="56%" stop-color="#14b8a6"/>'
        '<stop offset="100%" stop-color="#2dd4bf"/>'
        '</linearGradient>'
        '</defs>'
        '<rect width="64" height="64" rx="16" fill="url(#mkbg)"/>'
        '<path d="M18 41c-5.5 0-9.5-4-9.5-9s4-9 9.5-9c6.5 0 11 6.5 14 9 3-2.5 7.5-9 14-9 5.5 0 9.5 4 9.5 9s-4 9-9.5 9c-6.5 0-11-6.5-14-9-3 2.5-7.5 9-14 9z" '
        'fill="none" stroke="url(#mkloop)" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg>'
    )
    write_page("assets/favicon.svg", favicon_svg)
    write_page("assets/search-index.js", build_search_index(guides, cat_map))

    urls_for_sitemap = []
    today = date.today().isoformat()

    write_page("index.html", render_home_page(cfg, guides, cat_map))
    urls_for_sitemap.append(("/", "1.0", today))

    write_page("fix/index.html", render_channel_hub_page(cfg, "fix", guides, cat_map))
    urls_for_sitemap.append(("/fix/", "0.95", today))

    write_page("jobs/index.html", render_channel_hub_page(cfg, "jobs", guides, cat_map))
    urls_for_sitemap.append(("/jobs/", "0.95", today))

    write_page("all-guides/index.html", render_all_guides_page(cfg, guides, cat_map))
    urls_for_sitemap.append(("/all-guides/", "0.9", today))

    for cat in cfg["categories"]:
        write_page(f"category/{cat['slug']}/index.html", render_category_page(cfg, cat, guides, cat_map))
        urls_for_sitemap.append((f"/category/{cat['slug']}/", "0.85", today))

    for g in guides:
        rel_out = f"{guide_channel(g)}/{g['slug']}/index.html"
        write_page(rel_out, render_guide_page(cfg, g, cat_map, guides))
        urls_for_sitemap.append((guide_url(g), "0.9", g.get("updated", today)))

    for page in static_pages:
        write_page(f"{page['slug']}/index.html", render_static_page(cfg, page))
        urls_for_sitemap.append((f"/{page['slug']}/", "0.5", today))

    not_found_body = """<main class="container">
  <div class="page-card" style="text-align:center;">
    <h1>404 &mdash; Page Not Found</h1>
    <p style="color:var(--text-muted);">The guide you looked for may have moved. Choose a channel below to browse all tutorials.</p>
    <p style="margin-top:1.3rem;">
      <a class="gear-cta" href="/jobs/">Govt Jobs &amp; Forms &rarr;</a> &nbsp;
      <a class="gear-cta" href="/fix/">PC &amp; Laptop Fixes &rarr;</a> &nbsp;
      <a class="gear-cta" href="/">Home</a>
    </p>
  </div>
</main>"""
    write_page("404.html", render_layout(cfg, title=f"Page Not Found | {cfg['site_name']}", description="Page not found.", canonical_path="/404.html", body_html=not_found_body))

    site_url = cfg["site_url"].rstrip("/")
    write_page("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {site_url}/sitemap.xml\n")

    pub_id = cfg["monetization"]["adsense_publisher_id"]
    if cfg["monetization"].get("adsense_enabled") and "XXXX" not in pub_id:
        ads_txt = f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0\n"
    else:
        ads_txt = "# Replace ca-pub-XXXXXXXXXXXXXXXX with your AdSense publisher ID and set adsense_enabled=true in site_config.json\n# google.com, ca-pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0\n"
    write_page("ads.txt", ads_txt)

    url_nodes = "\n".join(
        f"  <url><loc>{esc(site_url + path)}</loc><lastmod>{esc(lastmod)}</lastmod><priority>{prio}</priority></url>"
        for path, prio, lastmod in urls_for_sitemap
    )
    write_page("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_nodes}\n</urlset>\n')

    print(f"Built {len(urls_for_sitemap)} pages ({len(pc_guides)} PC + {len(job_guides)} Jobs) + 404/sitemap/robots/ads.txt into {DIST}")


if __name__ == "__main__":
    main()
