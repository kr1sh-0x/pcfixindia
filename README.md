# MadadKaro (`madadkaro.in`) — PC Fixes & Govt Job Form Guides (India SEO + AdSense Ready)

Fast, zero-dependency static portal built for **Rs. 0 hosting on Cloudflare Pages**, combining two high-traffic Indian utility channels under one domain:
1. **`/fix/`** — Step-by-step Windows 10/11, laptop, Wi-Fi, e-Aadhaar PDF, and DSC portal troubleshooting guides.
2. **`/jobs/`** — Sarkari exam form-filling tutorials (SSC, RRB, IBPS, UPSC, India Post GDS), photo/signature KB rules, fee pending fixes, and Central OBC-NCL/EWS certificate guidelines.

## 1. Local Build & Preview
```bash
python build.py
python -m http.server 8080 --directory dist
```

## 2. How to Enable Google AdSense
1. Make sure `madadkaro.in` DNS is active and all compliance pages (**About**, **Contact**, **Privacy Policy**, **Disclaimer & Non-Govt Notice**, **Terms**) load cleanly.
2. Apply at [Google AdSense](https://www.google.com/adsense/). Once approved, you receive a Publisher ID (`ca-pub-XXXXXXXXXXXXXXXX`) and Ad Unit Slot IDs.
3. Edit `site_config.json`:
   - Set `"adsense_publisher_id"` to your real `ca-pub-...` ID.
   - Set `"slots"` IDs (`top_banner`, `in_article`, `sidebar`, `bottom_multiplex`).
   - Change `"adsense_enabled": true`.
4. Run `python build.py` and redeploy `dist/` (which updates `ads.txt` and `<ins class="adsbygoogle">` slots automatically).

## 3. Additional Income & Growth
- **Amazon.in Associates Hardware Recommendations:** Add `"amazon_in_tag": "yourtag-21"` in `site_config.json`. Replacement hardware cards on PC Fix pages (`SSD`, `RAM`, `Cooling Pad`, `USB Wi-Fi`, `Surge Protector`, `USB Pen Drive`) automatically append `?tag=yourtag-21` with `rel="nofollow sponsored"`.
- **Add New Guides:** Add JSON files under `content/guides/` (for PC & portal fixes) or `content/jobs/` (for govt job & form guides), then run `python build.py`.
