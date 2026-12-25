# 🧪 QA & Test Engineer Memory

## 🎯 Test Suite Status
- **Last Verified**: 2026-12-25 20:50 +07 (`orchestrator/for-norn-chom` @ `74ffe50`)
- **Quality Gate Outcome**: **100% GREEN — `tsc -b && vite build` 0 ERRORS, `Nong Chompoo` / `น้องชม` & EXPANDED LETTER VERIFIED IN HEADLESS CHROME (`390x844`), 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`) (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --stat main..orchestrator/for-norn-chom`)**:
  - Commit `001a98b`: `feat(for-norn-chom): complete premium interactive birthday experience` (39 files added inside `for-norn-chom/`, 6,076 insertions, 0 existing repo files touched; `node_modules/` and `dist/` gitignored).
- **Verified Requirements in `for-norn-chom/`**:
  - **Build**: `npm run build` (`tsc -b && vite build`) succeeded in `215ms` with `0` errors and `0` warnings.
  - **Live Browser E2E (15/15 checks via `playwright-core` + Google Chrome)**: `0` console errors/warnings, `0` page errors, `0` network 4xx/5xx; `Asia/Bangkok` countdown (`?now=2026-12-25T23:59:50+07:00`), birthday (`2026-12-26`), and post-birthday (`2026-12-28`, zero negatives) verified; Welcome gate blocks audio (`audioCtxBefore: 0`) until `ENTER THE SURPRISE`, unlocking Web Audio piano synth + persistent `MusicPlayer`; Hero scroll, Cake wish/blow/relight, Gift open, Wax-seal Thai letter dialog, FinalSurprise & Replay full state reset, `prefers-reduced-motion: reduce`, and `0` horizontal overflow across `375x812`, `390x844`, and `1440x900` (`>= 44px` touch targets) all verified.
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`5.36s`, Exit Code: 0)
  - `venv/bin/pytest -v`: **70/70 PASSED** (`10.21s`, Exit Code: 0)

---

### Previous Verification: 2026-12-03 23:31 +07 (`main`, branch `frontend/i-dear-you-worldclass-ui` @ `f704304`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 0 SYNTAX ERRORS, 305 DISHES, UI/META & NO-GO RULES VERIFIED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --name-status main...frontend/i-dear-you-worldclass-ui`)**:
  - Commit `f704304`: `feat(i-dear-you): redesign into editorial botanical food discovery app`
  - Files touched:
    - `M .agent-memory/frontend-ui/MEMORY.md`
    - `M site/i-dear-you/index.html`
  - `site/index.html` and forbidden runtime files (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED IN BRANCH DIFF**
- **Verified Requirements in `.worktrees/frontend-i-dear-you-worldclass-ui/site/i-dear-you/index.html`**:
  - **Meta & Copy**: `<title>` and `og:title` = `i dear you — วันนี้กินอะไรดี`, `canonical` and `og:url` = `https://salmonnnnnn.github.io/i-dear-you/`, clean non-cringe copy `วันนี้กินอะไรดี?` present — **VERIFIED**
  - **Interactive UI Controls**: Dual-mode randomizer (`สุ่ม 1 เมนู` | `สุ่ม 3 ตัวเลือก`), search bar, preferences modal (`ตัวกรอง`), favorites drawer (`เมนูโปรด`), and paginated directory (`ดูเพิ่มเติม`) all present — **VERIFIED**
  - **JavaScript Syntax Check**: 1 inline `<script>` block (314,439 chars) passed Node.js `new Function(...)` check with **0 syntax errors** — **VERIFIED**
  - **Dish Database (305 dishes)**:
    - `DISHES.length === 305`, **305 unique IDs (0 duplicates)** — **VERIFIED**
    - No-Go ingredient check: **0 dishes promote pork fat (`มันหมู`/`หมูสามชั้น`/`ขาหมูคากิ`/`แคบหมู`/`คอหมู`/`เบคอน`, while `หมูกรอบ` is allowed), mayonnaise, cheese/cheese sauce, sausage, ketchup, or savory cream** (`SUSPICIOUS_NON_NEGATED_COUNT: 0`, `SUSPICIOUS_SAVORY_CREAM_COUNT: 0`) — **VERIFIED**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.71s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.79s`, Exit Code: 0)

---

### Previous Verification: 2026-12-03 22:07 +07 (`main`, branch `frontend/i-dear-you-url` @ `a90ef9d`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 0 SYNTAX ERRORS, 305 DISHES & `../i-dear-you/` REDIRECT VERIFIED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --name-status main...frontend/i-dear-you-url`)**:
  - Commit `a90ef9d`: `frontend/i-dear-you-url`
  - Files touched:
    - `M .agent-memory/frontend-ui/MEMORY.md`
    - `M site/food-picker/index.html`
    - `A site/i-dear-you/index.html`
  - `site/index.html` and forbidden runtime files (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED IN BRANCH DIFF**
- **Verified Requirements in `.worktrees/frontend-i-dear-you-url/`**:
  - `site/i-dear-you/index.html`: 1 inline `<script>` block passed Node.js `new Function(...)` with **0 syntax errors**; `DISHES.length = 305` with **305 unique IDs** — **VERIFIED**
  - `site/food-picker/index.html`: Valid redirect to `../i-dear-you/` via `<meta http-equiv="refresh" content="0; url=../i-dear-you/" />`, `window.location.replace("../i-dear-you/")`, `<a href="../i-dear-you/">`, and canonical `https://salmonnnnnn.github.io/Project_Ai/i-dear-you/`; 1 inline `<script>` block passed Node.js `new Function(...)` with **0 syntax errors** — **VERIFIED**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.71s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.84s`, Exit Code: 0)

---

### Previous Verification: 2026-12-03 21:53 +07 (`main`, branch `frontend/food-picker-v4-cream-nogo-fat` @ `d744c38`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 0 SYNTAX ERRORS, 305 DISHES & V4 NO-GO/CREAM RULES VERIFIED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --name-status main...frontend/food-picker-v4-cream-nogo-fat`)**:
  - Commit `d744c38`: `feat(food-picker): allow dessert cream/whip, ban pork fat (keep crispy pork), expand to 305 dishes`
  - Files touched:
    - `M site/food-picker/index.html`
    - `M .agent-memory/frontend-ui/MEMORY.md`
  - `site/index.html` and forbidden runtime files (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED IN BRANCH DIFF**
- **Verified Requirements in `.worktrees/frontend-food-picker-v4-cream-nogo-fat/site/food-picker/index.html`**:
  - **`.shield-core-row` Rules**: Present with `ไม่กินมันหมู (หมูกรอบกินได้!)`, `ไม่มีมายองเนส`, `ไม่มีชีส / ซอสชีส`, `ไม่มีไส้กรอก`, `ไม่มีซอสมะเขือเทศ`, `ไม่มีครีมคาว`, and `.core-love-pill` `ของหวานกินครีม/วิปครีมได้!` — **VERIFIED**
  - **JavaScript Syntax Check**: 1 inline `<script>` block passed Node.js `new Function(...)` check with **0 errors** — **VERIFIED**
  - **Dish Database (305 dishes)**:
    - `DISHES.length = 305` (>= 300), **305 unique IDs (0 duplicates)** — **VERIFIED**
    - No-Go ingredient check: **0 dishes promote `มันหมู`/`หมูสามชั้น`/`ขาหมูคากิ`/`แคบหมู`/`คอหมู`/`เบคอน`, mayonnaise, cheese/cheese sauce, sausage, ketchup, or savory cream** (22 dishes feature allowed `หมูกรอบ`; 32 dessert/fruit dishes feature sweet cream/whip; all other keyword matches are explicit negations/disclaimers such as `ไร้ชีส`, `ไม่ราดมายองเนส`, `ไม่ต้องพึ่งครีมซอส`, or substring `mayongchid`) — **VERIFIED**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.59s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.86s`, Exit Code: 0)

---

### Previous Verification: 2026-12-03 21:22 +07 (`main`, branch `frontend/food-picker-200-nogo` @ `53c8bd2`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 0 SYNTAX ERRORS, 240 DISHES & 5 NO-GO EXCLUSIONS VERIFIED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --name-status main...frontend/food-picker-200-nogo`)**:
  - Commit `53c8bd240b9e5c92688467a719a1051613895c63`: `frontend/food-picker-200-nogo`
  - Files touched:
    - `M site/food-picker/index.html`
    - `M .agent-memory/frontend-ui/MEMORY.md`
  - `site/index.html` and forbidden runtime files (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED IN BRANCH DIFF**
- **Verified Requirements in `.worktrees/frontend-food-picker-200-nogo/site/food-picker/index.html`**:
  - **No-Go Shield 5 Exclusions**: All 5 exclusions present (`ไม่มีครีม`, `ไม่มีมายองเนส`, `ไม่มีชีส / ซอสชีส`, `ไม่มีไส้กรอก`, `ไม่มีซอสมะเขือเทศ`) — **VERIFIED**
  - **JavaScript Syntax Check**: 1 inline `<script>` block passed Node.js `new Function(...)` check with **0 errors** — **VERIFIED**
  - **Dish Database (240 dishes)**:
    - `DISHES.length = 240` (>= 200), **240 unique IDs (0 duplicates)** — **VERIFIED**
    - No-Go ingredient check: **0 dishes promote dairy cream, mayonnaise, cheese/cheese sauce, sausage/Chinese sausage, or ketchup** (all matches in `nameTh`/`nameEn`/`reasonTh`/`ingredientsHighlight`/`avoidBadge` are explicit negations/disclaimers such as `ไร้ครีม`, `งดกุนเชียง/ไส้กรอก`, `ไม่โปะชีส`, `ไม่จิ้มมาโย`, `สั่งงดวิปครีม 100%`; `kluay-chueam-kati` uses `Salted Coconut Cream` = Thai coconut milk `กะทิ`, not dairy cream) — **VERIFIED**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.61s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.82s`, Exit Code: 0)

---

### Previous Verification: 2026-12-03 21:03 +07 (`main`, branch `frontend/i-dear-you-food-picker` @ `1d6a6a1`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 0 SYNTAX ERRORS, `i dear you` FOOD PICKER VERIFIED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --name-status main...frontend/i-dear-you-food-picker`)**:
  - Commit `1d6a6a1`: `frontend/i-dear-you-food-picker`
  - Files touched:
    - `M site/food-picker/index.html`
    - `M .agent-memory/frontend-ui/MEMORY.md`
  - `site/index.html` and forbidden runtime files (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED IN BRANCH DIFF**
- **Verified Requirements in `.worktrees/frontend-i-dear-you-food-picker/site/food-picker/index.html`**:
  - **Old Clinical Strings Removed**: `"Global Picky-Eater"`, `"คนกินยาก"`, `"Bloom & Bite"` all **0 occurrences** — **VERIFIED**
  - **`"i dear you"` Branding**: Present in `<title>`, `og:title` (and `twitter:title`), hero header (`h1.hero-title` + `.en-title` + `.hero-subtitle-en`), and share message (`const text = '🌼 i dear you สุ่มเมนูนี้ให้เธอ: ...'`) (7 occurrences total) — **VERIFIED**
  - **JavaScript Syntax Check**: 1 inline `<script>` block passed Node.js `new Function(...)` check with **0 errors** — **VERIFIED**
  - **Dish Database (132 dishes)**:
    - `comfort`: 34, `spicy-mala`: 32, `crispy-dough`: 22, `sweet-banana-mint`: 28, `light-fruit`: 16 (total = 132 >= 120; 132 unique IDs, **0 duplicates**) — **VERIFIED**
    - Cream/Mayo/Cheese check: **0 dishes promote heavy cream, mayonnaise, or cheese** (all mentions are explicit negations/disclaimers such as `"ไร้ครีม • ไร้ชีส • ไร้มายองเนส"` or `no-cheese`/`no-mayo`) — **VERIFIED**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.62s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.81s`, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)

---

### Previous Verification: 2026-12-03 20:50 +07 (`main`, branch `frontend/food-picker-v2` @ `a6df0a7`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 0 SYNTAX ERRORS, FOOD PICKER V2 VERIFIED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --name-status main...frontend/food-picker-v2`)**:
  - Commit `a6df0a7`: `feat(food-picker): expand dish profile to 58 items and add 6-category browser`
  - Files touched:
    - `M site/food-picker/index.html`
    - `M .agent-memory/frontend-ui/MEMORY.md`
  - `site/index.html` and forbidden runtime files (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED IN BRANCH DIFF**
- **Verified Requirements in `.worktrees/frontend-food-picker-v2/site/food-picker/index.html`**:
  - **JavaScript Syntax Check**: 1 `<script>` block (73,049 chars) passed Node.js `new Function(...)` check with **0 errors** — **VERIFIED**
  - **6 Categories & Category Browser**: `CATEGORIES` has 6 entries (`all`, `comfort`, `spicy-mala`, `crispy-dough`, `sweet-banana-mint`, `light-fruit`); `"ดูเมนูทั้งหมดแบ่งตามหมวดหมู่"` Category Browser (`#browseTitleText`, `section.browse-card`) present — **VERIFIED**
  - **Dish Database (58 dishes)**:
    - `comfort`: 15, `spicy-mala`: 15, `crispy-dough`: 8, `sweet-banana-mint`: 14, `light-fruit`: 6 (total = 58) — **VERIFIED**
    - Requested favorites covered: ก๋วยเตี๋ยว, ราเมง, สเต๊กพริกไทยดำ, ข้าวมันไก่, สุกี้, ราดหน้า, ขนมจีบ-ซาลาเปา, ส้มตำ, หมาล่า, ของกรอบ, เมนูแป้ง, กล้วยทุกชนิด, มิ้นท์ช็อก, ขนมหวานจัด, กรีกโยเกิร์ต+กราโนล่า+กล้วย — **VERIFIED**
    - Cream/Mayo/Cheese check: **0 dishes promote heavy cream, mayonnaise, or cheese** (all mentions are explicit negations/disclaimers such as `"ไร้ครีม • ไร้ชีส • ไร้มายองเนส"` or `takoyaki-spicy-no-mayo`) — **VERIFIED**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.56s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.80s`, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)

---

### Previous Verification: 2026-12-03 20:34 +07 (`main`, branch `frontend/global-food-picker` @ `af59900`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 0 SYNTAX ERRORS, BLOOM & BITE GLOBAL FOOD PICKER VERIFIED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff --name-status main...frontend/global-food-picker`)**:
  - Commit `af59900`: `feat(frontend): add standalone Bloom & Bite global food picker web app`
  - Files touched:
    - `A site/food-picker/index.html`
    - `M .agent-memory/frontend-ui/MEMORY.md`
  - `site/index.html` and forbidden runtime files (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED**
- **Verified Requirements in `.worktrees/frontend-global-food-picker/site/food-picker/index.html`**:
  - **OpenGraph Meta Tags**: `og:title`, `og:description`, `og:type="website"` present — **VERIFIED**
  - **JavaScript Syntax Check**: 1 `<script>` block (51,783 chars) passed Node.js `new Function(...)` check with **0 errors** — **VERIFIED**
  - **Dish Database (37 dishes)**:
    - `spicy-sour`: 12, `mala`: 7, `mint-choco`: 6, `banana`: 6, `fruit`: 6 (37 total >= 30) — **VERIFIED**
    - Cream/Mayo/Cheese check: **0 dishes promote cream, mayonnaise, or cheese** (only explicit disclaimers `"No Cheese/Cream"` on `tacos-al-pastor` and `"No Coconut Cream"` on `thai-grilled-banana`) — **VERIFIED**
  - **Interactive Features**: No-Go Shield filters (`hasCoriander`, `hasNuts`, `hasSeafood`), Favorites/History `localStorage` logic, Google Maps search link (`google.com/maps/search`), and share-message copy function (`navigator.clipboard`) — **VERIFIED**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.69s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.76s`, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)

---

### Previous Verification: 2026-11-30 01:38 +07 (`main` @ `d539922`, branch `frontend/pinterest-seo-and-profile-setup` @ `a93a5cf`)
- **Changed Scope Verified (`git diff main...frontend/pinterest-seo-and-profile-setup`)**:
  - Commit `a93a5cf`: `feat(frontend): enhance Pinterest SEO, rich snippets, and profile setup guide`
  - Files touched:
    - `site/index.html` (+451, -4)
  - Forbidden files check (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNTOUCHED / UNCOMMITTED**
- **Verified Requirements in `site/index.html`**:
  - **Canonical URL tag**: `<link rel="canonical" href="https://salmonnnnnn.github.io/Project_Ai/">` — **VERIFIED**
  - **Social & Rich Pin Meta Tags**:
    - `og:url`: `https://salmonnnnnn.github.io/Project_Ai/` — **VERIFIED**
    - `og:site_name`: `Affordable Aesthetic Living` — **VERIFIED**
    - `og:image`: `https://salmonnnnnn.github.io/Project_Ai/media/affordable_aesthetic/pins/pin_02_candle_warmer_bedroom.jpg` (Absolute URL) — **VERIFIED**
    - `twitter:image`: `https://salmonnnnnn.github.io/Project_Ai/media/affordable_aesthetic/pins/pin_02_candle_warmer_bedroom.jpg` (Absolute URL) — **VERIFIED**
  - **Pinterest Domain Verification**:
    - `p:domain_verify`: `<meta name="p:domain_verify" content="PINTEREST_DOMAIN_VERIFICATION_KEY">` — **VERIFIED**
  - **Schema.org JSON-LD**:
    - `@context`: `https://schema.org`
    - `@graph`: Contains `@type: "WebSite"` and `@type: "ItemList"` with 15 curated products — **VALID JSON, PARSED & VERIFIED**
  - **Pinterest Profile & Board Setup Guide**:
    - Embedded in 1-Click Publisher Modal (`#pinGuideBanner`) with copy buttons for Profile Name, Bio, and 4 core boards — **VERIFIED**
  - **Copy Pin Button per Product**:
    - Each item in modal contains `.btn-copy-pin-content` calling `copyPinContent(p.id)` which copies Board name, Title, Description, and Link — **VERIFIED**
  - **HTML & JavaScript AST / Syntax Check**:
    - Node.js syntax parser on all `<script>` tags & JSON-LD: **PASSED (0 errors)**
- **Automated Test Results**:
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (`0.55s`, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (`2.89s`, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)
  - Git working tree audit: Uncommitted user runtime files untouched.
- **Reusable QA Findings & Contracts**:
  - Open Graph and Twitter Card tags use absolute URLs pointing to `https://salmonnnnnn.github.io/Project_Ai/` ensuring Rich Pins and web crawlers can resolve thumbnails.
  - JSON-LD `@graph` validates according to Schema.org standard for both WebSite and ItemList schemas.
  - Verification runner remains strictly read-only on production and test code.

---

## 📋 Suite Inventory (70 Tests Total — Latest Run: 2026-11-30 01:38 +07)
- `tests/test_committee.py`: **11/11 PASSED** (`./run_tests.sh`, `0.55s`)
- `tests/test_free_llm_quota.py`: **5/5 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_mt5_bridge.py`: **21/21 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_social_hub.py`: **33/33 PASSED** (included in `venv/bin/pytest tests/ -v`)
- Full repository run (`venv/bin/pytest tests/ -v`): **70/70 PASSED** (`2.89s`, Exit Code: 0)
