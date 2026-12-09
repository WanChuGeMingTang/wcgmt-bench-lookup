# WCGMT 3DMark Score Lookup

> A tiny single-file web tool that looks up Time Spy **graphics-score medians** from 3DMark's public leaderboards. Double-click to run — no login, no API key, no data uploaded.

![Demo: 4060 and 5050](assets/lookup-demo.png)

*Demo: real lookups for RTX 4060 (100 samples) and RTX 5050 (8 samples, flagged with `*`).*

## Why

Pricing a used GPU needs a score baseline, but the official 3DMark site shows one result at a time and CPU platforms skew the numbers. This tool pins the convention: read the public leaderboard and take the **median of the top 100 Graphics scores, rounded down** — the same metric used in the WCGMT GPU price sheet.

## Features

- **Single lookup**: type a keyword (unspaced forms like `5060Ti`, `RTX5060Ti`, `9070GRE` work too), pick the exact model from the dropdown, get the result.
- **Batch lookup**: match candidates first → review each row manually → then query. Never silently substitutes a similar model (5050 won't become 4060, 470D won't become 480). Queries run concurrently (up to 6 at a time) — 10 cards finish about 5× faster than one-by-one.
- **CPU tiers**: tries three AM5 tiers by default and uses the CPU with the most valid samples; any single CPU can be selected manually.
- **Result detail**: median, valid sample count, max/min, CPU used, tier, plus a link to verify on 3DMark, with per-tier breakdown.
- **Official-convention comparison**: a button under the single-lookup result pulls up 3DMark's own "Average score" so the two conventions can be compared side by side.
- **Short-sample flag**: fewer than 100 entries are computed from what exists and marked with a red `*` — no padding, no approximation.

## Methodology

- Leaderboard is sorted by graphics score descending; the **top 100** are taken and the median is floored. Fewer than 100 entries are computed from what exists and flagged with a red `*`.
- **Exactly the same convention as the TS column in the WCGMT GPU price sheet** — the two sets of numbers can be compared directly.
- **Note: this is not the same convention as the "Average score" shown on 3DMark's own site.** That figure is the median of **all** results (and the server approximates it, so the value itself jitters by ±1), whereas this tool takes the median of the **top 100**. The wider the sample pool, the bigger the gap — RTX 4060 reads ≈10,601 on the site and 11,420 here. Neither is wrong; they are different conventions. This tool sticks to "matches the price sheet". The single-lookup result includes a **"查官方 Average 对照"** button that pulls up the site's convention for side-by-side comparison.
- When a tier has several CPUs, the one with the **most valid samples** is used.
- Missing samples show "no results" explicitly; no near-match model is substituted.
- Reported scores are **Graphics score**, not the overall score.

## Usage

Download **"显卡跑分速查台.html" from Releases** and open it in Chrome or Edge. Access to `www.3dmark.com` is required; if requests hang, check your network or proxy.

The images (brand logo, end-of-page banner) are embedded as base64 data URIs, so **the file works anywhere — no `assets/` folder needed**.

### Build it yourself

```bash
python make_opt_assets.py                # generates the compressed images in assets/opt/
python build_single.py                   # writes dist/显卡跑分速查台.html
python build_single.py path/to/output.html  # or pick your own output path
```

`index.html` + `assets/` are the sources (images referenced by relative path); `build_single.py` inlines them as data URIs to produce a standalone distributable file.

**On file size**: inlining the originals (85KB SVG + 71KB banner) costs 205KB, but the header logo renders at only 172×35 and the banner at 1000×250 — the full resolution is wasted. `make_opt_assets.py` re-renders them at display size (logo rasterized to 3× as a transparent PNG; banner scaled to 2× width and palette-quantized), cutting it to 45KB. The result is 84KB total — visually indistinguishable from the originals. Re-run both scripts after editing the sources.

## Privacy

Single front-end file. All queries go straight from your browser to 3DMark's public endpoints. No account, no cookies, no analytics, no backend — this project collects and stores nothing.

## Disclaimer

**Unofficial project.** Not affiliated with, endorsed by, or connected to UL Solutions (owner of 3DMark). 3DMark is a trademark of UL Solutions. Data comes from public leaderboards and is provided for personal study and research only — do not resell it. Provided AS-IS, without warranty of accuracy or availability.

## License

MIT — see [LICENSE](LICENSE).
