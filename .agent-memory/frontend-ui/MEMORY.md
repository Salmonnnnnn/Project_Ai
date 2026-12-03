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
- [x] Zero Blank Images & Native Image Visibility (`site/index.html`):
  - Changed `.card-img` default CSS opacity from `opacity: 0;` to `opacity: 1;` so images render immediately and natively across all browsers without waiting for JavaScript `onload`.
  - Added `.card-media.is-loaded::before { display: none; }` to completely remove shimmer skeleton overlay once loaded.
  - Enhanced `handleImgError` to immediately add `loaded` and `is-loaded` classes to the element and parent container upon switching to GitHub Pages URL or Unsplash fallback, preventing stuck loading states.
- [x] 100% Live Verified Amazon ASIN Updates & Guaranteed Search Fallbacks (`site/index.html`):
  - Updated all reported stale/discontinued Amazon listings with 100% verified active ASINs:
    - `prod_02`: `B0BZ53N7RL` (Candle Warmer Lamp Dimmable with Timer)
    - `prod_11`: `B01CKL8HT2` (mDesign Wall Mount Key & Mail Organizer)
    - `prod_12`: `B09WHDWPN5` (INSTY Large Stackable Clear Shoe Boxes)
    - `prod_14`: `B09QWC568X` (WESTREE Dual Monitor Stand Riser Wood)
    - `prod_15`: `B073XR4X72` (Command Large Picture Hanging Strips Damage-Free)
  - Updated fallback search URLs with keyword searches tailored to each live product.
  - Enhanced fallback button UX copy to: `🔎 If unavailable in your country, Search on Amazon ↗` with prominent hover styling for international visitors outside the US.
- [x] Amazon Associates Tag Integration (`site/index.html`):
  - Configured active Amazon Associates affiliate tag `salmonfinds02-20` in `AMAZON_AFFILIATE_CONFIG.associateTag`.
  - Verified `applyAffiliateTracking()`, `buildAmazonProductUrl()`, and `buildAmazonSearchUrl()` automatically append `tag=salmonfinds02-20` across:
    - Direct product URLs (e.g. `https://www.amazon.com/dp/B0BZ53N7RL?tag=salmonfinds02-20`).
    - Search fallback URLs (e.g. `https://www.amazon.com/s?k=...&tag=salmonfinds02-20`).
    - Footer Amazon Storefront link (`https://www.amazon.com/?tag=salmonfinds02-20`).
    - Pinterest pin links (via product cards directing users to tagged affiliate destination pages).
- [x] Verified 100% test pass rate via `verification-runner` (11/11 `./run_tests.sh`, 70/70 pytest suite).
- [x] Pinterest SEO, US Viral Discoverability & Profile Setup Guide (`site/index.html`):
  - Canonical & OpenGraph & Twitter Meta Tags Enhancement:
    - Added `<link rel="canonical" href="https://salmonnnnnn.github.io/Project_Ai/">`
    - Added `<meta property="og:url" content="https://salmonnnnnn.github.io/Project_Ai/">`
    - Added `<meta property="og:site_name" content="Affordable Aesthetic Living">`
    - Added `<meta name="p:domain_verify" content="PINTEREST_DOMAIN_VERIFICATION_KEY">` with instructions for claiming domain on Pinterest.
    - Updated `og:image` and `twitter:image` to absolute canonical URL (`https://salmonnnnnn.github.io/Project_Ai/media/affordable_aesthetic/pins/pin_02_candle_warmer_bedroom.jpg`).
  - Schema.org JSON-LD Rich Snippet for Pinterest & Google Rich Pins:
    - Added structured `@graph` containing `WebSite` (with SearchAction) and `ItemList` indexing all 15 curated items with absolute URLs and canonical pin images.
  - Pinterest 1-Click Publisher Modal Enhancements:
    - Added collapsible "📋 Pinterest Profile & Board Setup Guide" banner with 1-click copy buttons for Profile Name (`Affordable Aesthetic Living | Small Apartment Decor & Amazon Finds`), Profile Bio, and 4 core SEO boards.
    - Added 1-click "📋 Copy Pin" button to each product row in modal for copying preformatted Title, Description, and link if popups are blocked.
    - Verified clean JS syntax with Node AST parser. Commit `a93a5cf` on branch `frontend/pinterest-seo-and-profile-setup`.
- [x] Standalone Global Food Randomizer for Picky Eaters (`site/food-picker/index.html`):
  - Built mobile-first single-file web app ("Bloom & Bite — เว็ปสุ่มอาหารทั่วโลกสำหรับคนกินยาก") with Yellow & White Flowers botanical aesthetic (`#FFFEFA`, `#FDF8EB`, `#FACC15`, `#FEF08A`, `#FFFFFF`, `#65A30D`, `#0D9488`), inline SVG chamomile/daisy/buttercup accents, and Google Fonts (`Noto Sans Thai`, `Plus Jakarta Sans`, `Playfair Display`).
  - Implemented active-by-default No-Go Shield (`🚫 ไม่มีครีม`, `🚫 ไม่มีมายองเนส`, `🚫 ไม่มีชีส`) plus `localStorage`-persisted optional filters (`ไม่ใส่ผักชี`, `ไม่ใส่ถั่ว`, `ไม่ใส่อาหารทะเล`).
  - Curated 37 global dishes across 5 craving categories (`spicy-sour`, `mala`, `mint-choco`, `banana`, `fruit`) and 3 regions (`asia`, `americas`, `europe`), all strictly 100% cream/mayo/cheese-free (including cream-free Dark Choco Banoffee).
  - Implemented animated slot-shuffle spinner with yellow & white flower petal canvas confetti burst, Google Maps search link, Thai share-copy toast, Favorites & Spin History drawer (`localStorage`), and OpenGraph meta tags.
  - Verified clean JS syntax via Node `new Function` AST check.
- [x] Expanded Food Profile & Category Browser (`site/food-picker/index.html`, v2):
  - Reorganized Craving Filter Chips & Category Browser into 6 categories: `🌍 สุ่มทั้งหมด (All)`, `🍜 เส้น & จานโปรด` (15), `🌶️ เผ็ดเปรี้ยว & ส้มตำ & หมาล่า` (15), `🥨 ของกรอบ & เมนูแป้ง` (8), `🍌 กล้วย, มิ้นท์ช็อก & หวานฉ่ำ` (14), and `🥣 วันเบาๆ: กรีกโยเกิร์ต & ผลไม้` (6) — 58 dishes total, 100% free of heavy cream, mayonnaise, and cheese.
  - Added dedicated **"📂 ดูเมนูทั้งหมดแบ่งตามหมวดหมู่ (Browse by Category)"** section with category filter tabs, grouped headers (icon, Thai title, subtitle, item count), and clickable mini-cards with active-dish highlighting.
  - Verified `<script>` block passes Node.js `new Function(...)` syntax check with 0 errors.
- [x] "i dear you" Rebrand & 132-Dish Expansion (`site/food-picker/index.html`, branch `frontend/i-dear-you-food-picker`):
  - Replaced "Bloom & Bite" / "Global Picky-Eater Edition" branding across `<title>`, OpenGraph/Twitter meta tags, top bar `.brand-pill`, hero eyebrow pill (`🌼 i dear you • curated for you 💛🤍`), hero `<h1>` (`i dear you 🌼 วันนี้กินอะไรดีน้า?` with `Playfair Display` italic styling), hero subtitle, and Thai share message (`🌼 i dear you สุ่มเมนูนี้ให้เธอ: ...`).
  - Expanded `DISHES` from 58 to **132 unique dishes** (0 duplicate IDs), 100% free of heavy cream, mayonnaise, and cheese: `comfort` (34), `spicy-mala` (32), `crispy-dough` (22), `sweet-banana-mint` (28), `light-fruit` (16).
  - Verified `<script>` syntax via Node.js `new Function(...)` with 0 errors.
