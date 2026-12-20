# PCFixIndia — Static PC & Laptop Troubleshooting Blog (India SEO + AdSense Ready)

Fast, zero-dependency static website built for **Rs. 0 hosting on Cloudflare Pages**.

## 1. Local Build & Preview
```bash
python build.py
python -m http.server 8080 --directory dist
```

## 2. How to Enable Google AdSense
1. Deploy this site live on Cloudflare Pages (`https://your-site.pages.dev` or a custom `.in` domain).
2. Make sure **About**, **Contact**, **Privacy Policy**, **Disclaimer**, and **Terms** are reachable in the footer (already built).
3. Apply at [Google AdSense](https://www.google.com/adsense/). Once approved, you receive a Publisher ID (`ca-pub-XXXXXXXXXXXXXXXX`) and Ad Unit Slot IDs.
4. Edit `site_config.json`:
   - Set `"site_url"` to your live URL (e.g. `"https://pcfixindia.pages.dev"` or `"https://pcfixindia.in"`).
   - Set `"adsense_publisher_id"` to your real `ca-pub-...` ID.
   - Set `"slots"` IDs (`top_banner`, `in_article`, `sidebar`, `bottom_multiplex`).
   - Change `"adsense_enabled": true`.
5. Run `python build.py` and push to GitHub (Cloudflare Pages auto-redeploys `dist/` and updates `ads.txt` + `<ins class="adsbygoogle">` slots automatically).

## 3. Additional Income Methods Built In
- **Amazon.in Associates Hardware Recommendations:** Add your Amazon India affiliate tag (`"amazon_in_tag": "yourtag-21"`) in `site_config.json`. All hardware fix gear buttons (`SSD`, `RAM`, `Cooling Pad`, `USB Wi-Fi`, `Surge Protector`, `Bluetooth Dongle`) will automatically append `?tag=yourtag-21` with proper `rel="nofollow sponsored"` and disclosure compliance.
- **High-RPM Content Strategy:** Add new daily guides by creating JSON files in `content/guides/` and running `python build.py`.
