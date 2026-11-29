# 🎨 Frontend UI Specialist Memory

## 🎯 Domain & Responsibilities
- **Domain**: `engine/dashboard_generator.py`, `site/` (Showcase Website), WebGL/Canvas Island
- **Focus**: Responsive 3D layout, mobile UX, theme consistency, image rendering resilience

## 📌 Recent Updates & Completed Work
- [x] Bulletproof Image Loading & 3-Tier Fallback Engine (`site/index.html`):
  - Fixed 404 Unsplash fallback URL for `prod_03` (Rain Cloud Diffuser) with active Unsplash asset.
  - Implemented `getShowcaseBasePrefix()` in `<head>` ensuring correct relative path resolution across GitHub Pages (with/without trailing slash), custom domains, and local routes.
  - Built 3-Tier fallback mechanism:
    1. Primary: Local/CDN high-res 2:3 vertical pin image.
    2. Secondary: Verified Unsplash HD aesthetic fallback (all 15 verified HTTP 200).
    3. Tertiary: Inline SVG warm neutral gradient placeholder with product initials (guaranteed zero broken frames).
  - Added skeleton shimmer loading animation (`cardMediaShimmer`) on `.card-media` and smooth fade-in (`opacity: 1`) on `.card-img.loaded`.
  - Added eager loading for top 3 visible cards and lazy loading for subsequent cards.
- [x] Expanded Showcase to all 15 Curated Products (`prod_01` through `prod_15`):
  - Added entries with ASINs, categories, viral stats, tags, whyEssential copy, and Amazon URLs.
  - Category pill filter counts compute dynamically based on catalog length.
- [x] Amazon URL Resilience & ASIN Fixes (`site/index.html`):
  - Corrected ASINs in `PRODUCTS`: `prod_04` (`B0B97BHS6M`), `prod_05` (`B00DU5SRIY` fixing 9-char typo `B0DU5SRIY`), `prod_12` (`B0892D1YV4`), `prod_14` (`B07H4DML5P`), and `prod_15` (`B0751V859T`).
  - Added `searchFallbackUrl` (`https://www.amazon.com/s?k=...`) to all 15 products plus `AMAZON_AFFILIATE_CONFIG`, `isValidAsin()`, `applyAffiliateTracking()`, `buildAmazonSearchUrl()`, and `buildAmazonProductUrl()`.
  - Added secondary `.btn-search-fallback` ("Unavailable? Search Amazon") link beneath `.card-actions` and wired `#amazonStorefrontLink` in the footer to `https://www.amazon.com` with `rel="nofollow noopener noreferrer"`.
- [x] 1-Click Pinterest Automation Publisher (`site/index.html`):
  - Added 1-Click Pinterest Pin action (`.btn-pin-action`) to all product cards with automatic dynamic Pinterest creation URL builder (`https://www.pinterest.com/pin/create/button/?url=...&media=...&description=...`).
  - Added "⚡ 1-Click Pinterest Publisher" modal drawer with progress tracker badge, 15-product checklist, live board suggestions, and direct 1-click popup window publisher.
  - Implemented persistent localStorage tracking (`affordable_aesthetic_pinned_items_v1`) with "Ready to Pin" vs "Pinned" visual badges, filter tabs (All / Ready / Pinned), and undo/reset functionality.
  - Zero dependencies, pure vanilla JS and CSS matching the warm oat & cream aesthetic palette.
- [x] Verified 100% test pass rate via `verification-runner` (11/11 `./run_tests.sh`, 70/70 pytest suite).
