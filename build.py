import html
import json
import os
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
CONTENT_DIR = ROOT / "content"
GUIDES_DIR = CONTENT_DIR / "guides"
PAGES_DIR = CONTENT_DIR / "pages"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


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

    nav_links = [
        ("/", "Home", "home"),
        ("/all-guides/", "All Guides", "all"),
        ("/category/speed-performance/", "Slow PC", "speed-performance"),
        ("/category/wifi-network/", "Wi-Fi & BT", "wifi-network"),
        ("/category/errors-updates/", "BSOD & Errors", "errors-updates"),
        ("/category/hardware-battery/", "Battery & Heat", "hardware-battery"),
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
  <meta name="twitter:card" content="summary" />
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg" />
  <link rel="stylesheet" href="/assets/style.css" />
  {ads_head}
  {extra_head}
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">
        <span class="brand-badge">{esc(cfg.get("brand_mark", "PF"))}</span>
        <span>PCFix<span class="brand-sub">India</span></span>
      </a>
      <nav id="main-nav" class="main-nav" aria-label="Main navigation">
        {nav_html}
      </nav>
      <div class="header-actions">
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
            <span class="brand-badge">{esc(cfg.get("brand_mark", "PF"))}</span>
            <span>PCFix<span class="brand-sub">India</span></span>
          </a>
          <p style="color: var(--text-muted); font-size: 0.9rem; margin: 0.7rem 0 0;">
            {esc(cfg["tagline"])}. Built to help Indian students, office users, and families solve everyday Windows 10/11 &amp; laptop issues safely without expensive service-center trips.
          </p>
        </div>
        <div>
          <h3 style="margin: 0 0 0.65rem; font-size: 1rem;">Popular Fixes</h3>
          <ul class="footer-links">
            <li><a href="/fix/laptop-hanging-slow-windows-10-11/">Slow Laptop &amp; Hanging Fix</a></li>
            <li><a href="/fix/wifi-connected-no-internet-windows/">Wi-Fi Connected, No Internet</a></li>
            <li><a href="/fix/blue-screen-bsod-fix-windows/">Blue Screen (BSOD) Recovery</a></li>
            <li><a href="/fix/c-drive-full-free-space-windows/">C Drive Full Red Bar Fix</a></li>
            <li><a href="/fix/laptop-overheating-shutting-down-fix/">Laptop Overheating Guide</a></li>
          </ul>
        </div>
        <div>
          <h3 style="margin: 0 0 0.65rem; font-size: 1rem;">Trust &amp; Legal</h3>
          <ul class="footer-links">
            <li><a href="/about/">About Us</a></li>
            <li><a href="/contact/">Contact Us</a></li>
            <li><a href="/privacy-policy/">Privacy Policy</a></li>
            <li><a href="/disclaimer/">Disclaimer &amp; Affiliate Disclosure</a></li>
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

  {extra_scripts}
  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def render_guide_card(guide: dict, cat_map: dict) -> str:
    cat = cat_map[guide["category"]]
    safety_class = "badge-warn" if "Caution" in guide.get("safety", "") else "badge-safe"
    return f"""<article class="guide-card" data-category="{esc(guide["category"])}">
  <div>
    <div class="card-meta">
      <span class="badge badge-cat">{esc(cat["icon"])} {esc(cat["short_name"])}</span>
      <span class="badge {safety_class}">{esc(guide.get("safety", "Beginner Safe"))}</span>
    </div>
    <h3><a href="/fix/{esc(guide["slug"])}/">{esc(guide["title"])}</a></h3>
    <p>{esc(guide["summary"])}</p>
  </div>
  <div class="card-footer">
    <span>{esc(guide.get("os", "Win 10 & 11"))}</span>
    <span>{esc(guide.get("read_time", "4 min fix"))}</span>
  </div>
</article>"""


def format_gear_url(cfg: dict, item: dict) -> str:
    url = item["url"]
    tag = cfg["monetization"].get("amazon_in_tag", "").strip()
    if tag and "amazon.in" in url and "tag=" not in url:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}tag={tag}"
    return url


def render_guide_page(cfg: dict, guide: dict, cat_map: dict, all_guides: list) -> str:
    cat = cat_map[guide["category"]]
    site_url = cfg["site_url"].rstrip("/")
    canonical_path = f"/fix/{guide['slug']}/"
    full_url = f"{site_url}{canonical_path}"

    quick_items = "\n        ".join(f"<li>{item}</li>" for item in guide.get("quick_fixes", []))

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
            f'<h3><span class="step-num">{idx}</span> {esc(step["title"])}</h3>'
            f'{step["body_html"]}'
            f'{cmd_block}{note_block}{warn_block}'
            f'</section>'
        )
        # Insert unobtrusive in-article AdSense slot after step 2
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
        related += [g for g in all_guides if g["slug"] != guide["slug"] and g not in related][: 3 - len(related)]
    related_html = "\n".join(
        f'<li><a href="/fix/{esc(r["slug"])}/">{esc(r["title"])}</a></li>' for r in related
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

    body_html = f"""<main class="container">
  {top_ad}
  <div class="article-layout">
    <article class="article-main">
      <nav class="breadcrumbs" aria-label="Breadcrumb">
        <a href="/">Home</a> &rsaquo;
        <a href="/category/{esc(cat["slug"])}/">{esc(cat["name"])}</a> &rsaquo;
        <span>{esc(guide["short_title"])}</span>
      </nav>
      <h1>{esc(guide["title"])}</h1>
      <div class="article-meta-bar">
        <span>Updated: {esc(guide.get("updated", "Dec 2026"))}</span>
        <span>Works on: {esc(guide.get("os", "Windows 10 & 11"))}</span>
        <span>Safety: {esc(guide.get("safety", "Beginner Safe"))}</span>
        <span>Time: {esc(guide.get("read_time", "5 mins"))}</span>
      </div>
      <p>{esc(guide["intro"])}</p>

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
        <h3>Related PC Fixes</h3>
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
        active_nav=guide["category"],
    )


def build_search_index(guides: list, cat_map: dict) -> str:
    items = []
    for g in guides:
        items.append({
            "title": g["title"],
            "summary": g["summary"],
            "keywords": " ".join(g.get("keywords", [])),
            "categoryName": cat_map[g["category"]]["short_name"],
            "readTime": g.get("read_time", "4 min fix"),
            "url": f"/fix/{g['slug']}/",
        })
    return "window.PCFIX_INDEX = " + json.dumps(items) + ";"


def build_diag_data(guides: list) -> str:
    diag = {}
    for g in guides:
        if g.get("diag_key"):
            diag[g["diag_key"]] = {
                "heading": g["short_title"],
                "quickCheck": g["quick_fixes"][0] if g.get("quick_fixes") else g["summary"],
                "url": f"/fix/{g['slug']}/",
            }
    return "window.PCFIX_DIAG = " + json.dumps(diag) + ";"


def render_home_page(cfg: dict, guides: list, cat_map: dict) -> str:
    cat_counts = {c["slug"]: 0 for c in cfg["categories"]}
    for g in guides:
        cat_counts[g["category"]] = cat_counts.get(g["category"], 0) + 1

    cat_cards = "\n".join(
        f'<a class="cat-card" href="/category/{esc(c["slug"])}/">'
        f'<div class="cat-icon">{esc(c["icon"])}</div>'
        f'<h3>{esc(c["name"])}</h3>'
        f'<p>{esc(c["description"])}</p>'
        f'<span class="cat-count">{cat_counts.get(c["slug"], 0)} Guides &rarr;</span>'
        f'</a>'
        for c in cfg["categories"]
    )

    filter_pills = '<button class="filter-pill active" type="button" data-filter="all">All Fixes</button>\n' + "\n".join(
        f'<button class="filter-pill" type="button" data-filter="{esc(c["slug"])}">{esc(c["icon"])} {esc(c["short_name"])}</button>'
        for c in cfg["categories"]
    )

    cards_html = "\n".join(render_guide_card(g, cat_map) for g in guides)

    diag_chips = "\n".join(
        f'<button class="diag-chip{" active" if i == 0 else ""}" type="button" data-diag="{esc(g["diag_key"])}">{esc(g["diag_label"])}</button>'
        for i, g in enumerate(guides)
        if g.get("diag_key")
    )
    first_diag = next((g for g in guides if g.get("diag_key")), guides[0])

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
      <span class="hero-pill">100% Free &bull; Safe Windows 10/11 Guides</span>
      <h1>Fix Everyday Computer &amp; Laptop Problems Yourself</h1>
      <p>Clear, beginner-safe troubleshooting guides written for everyday users in India — from hanging laptops, JioFiber Wi-Fi drops, and C drive full warnings to Blue Screen crashes.</p>
      <div class="search-wrap">
        <span class="search-icon" aria-hidden="true">&#128269;</span>
        <input id="site-search" class="search-input" type="search" placeholder="Search problem (e.g. slow laptop, Wi-Fi no internet, BSOD, Bluetooth)..." autocomplete="off" aria-label="Search PC fix guides" />
        <div id="search-results" class="search-results" role="region" aria-live="polite"></div>
      </div>
    </div>

    <div class="diag-card">
      <h2>30-Second Quick Problem Finder</h2>
      <p class="diag-sub">Tap what is happening on your PC right now:</p>
      <div class="diag-chips">
        {diag_chips}
      </div>
      <div id="diag-output" class="diag-output">
        <h3>{esc(first_diag["short_title"])}</h3>
        <p>{first_diag["quick_fixes"][0]}</p>
        <a class="diag-link" href="/fix/{esc(first_diag["slug"])}/">Open Full Step-by-Step Guide &rarr;</a>
      </div>
    </div>
  </div>
</section>

<main class="container">
  {top_ad}

  <section class="section">
    <div class="section-head">
      <div>
        <h2>Browse by Problem Category</h2>
        <p>Focused solutions for India&apos;s top searched PC, laptop &amp; peripheral issues</p>
      </div>
      <a href="/all-guides/" style="font-weight:700;">View All {len(guides)} Guides &rarr;</a>
    </div>
    <div class="cat-grid">
      {cat_cards}
    </div>
  </section>

  <section class="section" style="padding-top: 0.5rem;">
    <div class="section-head">
      <div>
        <h2>Most Searched PC &amp; Laptop Fixes</h2>
        <p>Verified steps that protect your personal files and photos</p>
      </div>
    </div>
    <div class="filter-bar">
      {filter_pills}
    </div>
    <div class="guide-grid">
      {cards_html}
    </div>
  </section>
</main>"""

    inline_data = f"<script>{build_search_index(guides, cat_map)}\n{build_diag_data(guides)}</script>"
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


def render_category_page(cfg: dict, cat: dict, guides: list, cat_map: dict) -> str:
    cat_guides = [g for g in guides if g["category"] == cat["slug"]]
    cards_html = "\n".join(render_guide_card(g, cat_map) for g in cat_guides)
    body_html = f"""<main class="container">
  <section class="section">
    <nav class="breadcrumbs"><a href="/">Home</a> &rsaquo; <span>{esc(cat["name"])}</span></nav>
    <h1>{esc(cat["icon"])} {esc(cat["name"])}</h1>
    <p style="color:var(--text-muted); max-width:65ch; margin-bottom:1.5rem;">{esc(cat["description"])}</p>
    <div class="guide-grid">
      {cards_html}
    </div>
  </section>
</main>"""
    return render_layout(
        cfg,
        title=f"{cat['name']} Fixes | {cfg['site_name']}",
        description=cat["description"],
        canonical_path=f"/category/{cat['slug']}/",
        body_html=body_html,
        active_nav=cat["slug"],
    )


def render_all_guides_page(cfg: dict, guides: list, cat_map: dict) -> str:
    filter_pills = '<button class="filter-pill active" type="button" data-filter="all">All ({len(guides)})</button>\n'.replace("{len(guides)}", str(len(guides))) + "\n".join(
        f'<button class="filter-pill" type="button" data-filter="{esc(c["slug"])}">{esc(c["icon"])} {esc(c["short_name"])}</button>'
        for c in cfg["categories"]
    )
    cards_html = "\n".join(render_guide_card(g, cat_map) for g in guides)
    body_html = f"""<main class="container">
  <section class="section">
    <nav class="breadcrumbs"><a href="/">Home</a> &rsaquo; <span>All Guides</span></nav>
    <h1>All PC &amp; Laptop Troubleshooting Guides</h1>
    <p style="color:var(--text-muted); max-width:65ch;">Complete directory of free step-by-step computer fixes for Windows 10, Windows 11, Wi-Fi, printers, pen drives, and hardware.</p>
    <div class="filter-bar" style="margin-top:1.2rem;">{filter_pills}</div>
    <div class="guide-grid">{cards_html}</div>
  </section>
</main>"""
    return render_layout(
        cfg,
        title=f"All Troubleshooting Guides | {cfg['site_name']}",
        description=f"Browse all {len(guides)} step-by-step Windows and laptop repair guides on {cfg['site_name']}.",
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

    guides = [load_json(p) for p in sorted(GUIDES_DIR.glob("*.json"))]
    guides.sort(key=lambda g: g.get("priority", 99))

    static_pages = [load_json(p) for p in sorted(PAGES_DIR.glob("*.json"))]

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    # Copy assets & Cloudflare headers
    shutil.copytree(ROOT / "assets", DIST / "assets")
    if (DIST / "assets" / "_headers").exists():
        shutil.move(str(DIST / "assets" / "_headers"), str(DIST / "_headers"))

    # Favicon SVG
    favicon_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="16" fill="#1d4ed8"/>'
        '<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        'font-family="Arial, sans-serif" font-weight="900" font-size="28" fill="#ffffff">PF</text>'
        '</svg>'
    )
    write_page("assets/favicon.svg", favicon_svg)

    urls_for_sitemap = []
    today = date.today().isoformat()

    # Home
    write_page("index.html", render_home_page(cfg, guides, cat_map))
    urls_for_sitemap.append(("/", "1.0", today))

    # All Guides
    write_page("all-guides/index.html", render_all_guides_page(cfg, guides, cat_map))
    urls_for_sitemap.append(("/all-guides/", "0.9", today))

    # Categories
    for cat in cfg["categories"]:
        write_page(f"category/{cat['slug']}/index.html", render_category_page(cfg, cat, guides, cat_map))
        urls_for_sitemap.append((f"/category/{cat['slug']}/", "0.85", today))

    # Guides
    for g in guides:
        write_page(f"fix/{g['slug']}/index.html", render_guide_page(cfg, g, cat_map, guides))
        urls_for_sitemap.append((f"/fix/{g['slug']}/", "0.9", g.get("updated", today)))

    # Static trust pages
    for page in static_pages:
        write_page(f"{page['slug']}/index.html", render_static_page(cfg, page))
        urls_for_sitemap.append((f"/{page['slug']}/", "0.5", today))

    # 404 Page
    not_found_body = """<main class="container">
  <div class="page-card" style="text-align:center;">
    <h1>404 &mdash; Fix Guide Not Found</h1>
    <p style="color:var(--text-muted);">The page you looked for may have moved. Browse all computer &amp; laptop fixes below.</p>
    <p style="margin-top:1.3rem;"><a class="gear-cta" href="/">Back to Home &rarr;</a> &nbsp; <a class="gear-cta" href="/all-guides/">Browse All Guides</a></p>
  </div>
</main>"""
    write_page("404.html", render_layout(cfg, title=f"Page Not Found | {cfg['site_name']}", description="Page not found.", canonical_path="/404.html", body_html=not_found_body))

    # robots.txt
    site_url = cfg["site_url"].rstrip("/")
    robots = f"User-agent: *\nAllow: /\n\nSitemap: {site_url}/sitemap.xml\n"
    write_page("robots.txt", robots)

    # ads.txt
    pub_id = cfg["monetization"]["adsense_publisher_id"]
    if cfg["monetization"].get("adsense_enabled") and "XXXX" not in pub_id:
        ads_txt = f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0\n"
    else:
        ads_txt = "# Replace ca-pub-XXXXXXXXXXXXXXXX with your AdSense publisher ID and set adsense_enabled=true in site_config.json\n# google.com, ca-pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0\n"
    write_page("ads.txt", ads_txt)

    # sitemap.xml
    url_nodes = "\n".join(
        f"  <url><loc>{esc(site_url + path)}</loc><lastmod>{esc(lastmod)}</lastmod><priority>{prio}</priority></url>"
        for path, prio, lastmod in urls_for_sitemap
    )
    sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_nodes}\n</urlset>\n'
    write_page("sitemap.xml", sitemap)

    print(f"Built {len(urls_for_sitemap)} pages + 404.html + sitemap.xml + robots.txt + ads.txt into {DIST}")


if __name__ == "__main__":
    main()
