# 🧪 QA & Test Engineer Memory

## 🎯 Test Suite Status
- **Last Verified**: 2026-11-30 00:35 +07 (`main` @ `001d833`, branch `frontend/wire-amazon-affiliate-tag`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 PYTEST TESTS PASSED (11/11 `./run_tests.sh`), 15/15 PRODUCTS VALIDATED WITH ACTIVE AFFILIATE TAG, 0 JS SYNTAX ERRORS (VERDICT: PASS)**
- **Changed Scope Verified (`git diff d829cc8..001d833`)**:
  - `001d833`: feat(showcase): configure active Amazon Associates tag salmonfinds02-20
  - Files touched:
    - `site/index.html` (+1, -1)
    - `.agent-memory/frontend-ui/MEMORY.md` (+7, -0)
  - Forbidden files check (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNSTAGED / UNCOMMITTED (Standard runtime states preserved)**
- **Verified Suites & Commands**:
  - `node` AST & syntax check on all `<script>` tags in `site/index.html`: **PASSED** (Exit Code: 0, 0 syntax errors across 2 inline script blocks)
  - `AMAZON_AFFILIATE_CONFIG.associateTag` in `site/index.html`: **VERIFIED** (`associateTag: "salmonfinds02-20"`)
  - Rendered Amazon Product & Search URLs (15/15 products present and validated):
    - `prod_01`: `https://www.amazon.com/dp/B0BLSCY6PR?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_02`: `https://www.amazon.com/dp/B0BZ53N7RL?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_03`: `https://www.amazon.com/dp/B0C1S3QLND?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_04`: `https://www.amazon.com/dp/B0B97BHS6M?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_05`: `https://www.amazon.com/dp/B00DU5SRIY?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_06`: `https://www.amazon.com/dp/B07PWV84GP?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_07`: `https://www.amazon.com/dp/B00PBX3L7K?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_08`: `https://www.amazon.com/dp/B0CX7VJ6WD?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_09`: `https://www.amazon.com/dp/B01G6C18EC?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_10`: `https://www.amazon.com/dp/B006QF3TW4?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_11`: `https://www.amazon.com/dp/B01CKL8HT2?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_12`: `https://www.amazon.com/dp/B09WHDWPN5?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_13`: `https://www.amazon.com/dp/B008I25368?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_14`: `https://www.amazon.com/dp/B09QWC568X?tag=salmonfinds02-20` — **VERIFIED**
    - `prod_15`: `https://www.amazon.com/dp/B073XR4X72?tag=salmonfinds02-20` — **VERIFIED**
    - All search fallback URLs also verified containing `tag=salmonfinds02-20`.
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (0.74s, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (3.29s, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)
  - Git working tree audit: Uncommitted user runtime files untouched.
- **Reusable QA Findings & Contracts**:
  - `AMAZON_AFFILIATE_CONFIG` centrally injects `associateTag: "salmonfinds02-20"` into `applyAffiliateTracking`.
  - Both direct DP links (`/dp/{ASIN}?tag=...`) and search fallback links (`/s?k=...&tag=...`) successfully propagate the affiliate tag query parameter.
  - Verification runner remains strictly read-only on production/test code.

---

## 📋 Suite Inventory (70 Tests Total — Latest Run: 2026-11-30 00:35 +07)
- `tests/test_committee.py`: **11/11 PASSED** (`./run_tests.sh`, `0.74s`)
- `tests/test_free_llm_quota.py`: **5/5 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_mt5_bridge.py`: **21/21 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_social_hub.py`: **33/33 PASSED** (included in `venv/bin/pytest tests/ -v`)
- Full repository run (`venv/bin/pytest tests/ -v`): **70/70 PASSED** (`3.29s`, Exit Code: 0)
