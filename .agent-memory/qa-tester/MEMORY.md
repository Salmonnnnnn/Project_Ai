# 🧪 QA & Test Engineer Memory

## 🎯 Test Suite Status
- **Last Verified**: 2026-11-29 15:32 +07 (`frontend/affordable-aesthetic-store-showcase` @ `8513bf0`, base `ee5b257`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 TESTS PASSED, 0 SYNTAX ERRORS, ALL ROUTE & MEDIA SMOKE CHECKS PASSED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff ee5b257..HEAD`)**:
  - `b2694f0`: feat(backend): add /showcase and /store routes and enable affordable aesthetic media serving
  - `8513bf0`: feat(ui): create standalone Affordable Aesthetic Living showcase landing page and link in store studio
  - Files touched:
    - `server.py` (+24, -2)
    - `engine/dashboard_generator.py` (+1)
    - `site/index.html` (+1,069)
    - `media/affordable_aesthetic/pins/*.jpg` (10 images: pin_01 to pin_10)
    - `.agent-memory/backend-engine/MEMORY.md` (+4)
    - `.agent-memory/frontend-ui/MEMORY.md` (+34)
  - Forbidden files check (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNSTAGED / UNCOMMITTED**
- **Verified Suites & Commands**:
  - `python3 -m py_compile server.py engine/dashboard_generator.py`: **PASSED** (Exit Code: 0)
  - `node --check` on inline JS in `site/index.html`: **PASSED** (Exit Code: 0, 0 syntax errors)
  - Python `HTMLParser` on `site/index.html`: **PASSED** (Exit Code: 0)
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (0.70s, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (2.99s, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)
  - Direct HTTP handler smoke checks:
    - `GET /showcase`: **200 OK** (`text/html; charset=utf-8`, 34,228 bytes, keywords verified)
    - `GET /showcase/`: **200 OK**
    - `GET /store`: **200 OK**
    - `GET /store/`: **200 OK**
    - `GET /media/affordable_aesthetic/pins/pin_01_rental_bathroom.jpg`: **200 OK** (`image/jpeg`, 648,615 bytes)
    - `GET /media/affordable_aesthetic/pins/pin_10_lifestraw_purifier.jpg`: **200 OK** (`image/jpeg`, 42,733 bytes)
    - `GET /media/affordable_aesthetic/../../server.py`: **404 NOT FOUND** (Path traversal strictly blocked)
    - `GET /media/affordable_aesthetic/pins/pin_nonexistent.jpg`: **404 NOT FOUND**
- **Reusable QA Findings & Contracts**:
  - `./run_tests.sh` runs `tests/test_committee.py` (11 tests); full coverage requires `venv/bin/pytest tests/ -v` (70 tests total).
  - Use `venv/bin/python3` for running Python scripts requiring dependencies like `yfinance` and `pandas`.
  - `/showcase` and `/store` routes properly serve `site/index.html` with graceful fallback to `reports/latest_dashboard.html`.
  - Media route `/media/affordable_aesthetic/*` enforces strict path traversal protection using `candidate.parents` check against `media_root`.

---

## 📋 Suite Inventory (70 Tests Total — Latest Run: 2026-11-29 15:32 +07)
- `tests/test_committee.py`: **11/11 PASSED** (`./run_tests.sh`, `0.70s`)
- `tests/test_free_llm_quota.py`: **5/5 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_mt5_bridge.py`: **21/21 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_social_hub.py`: **33/33 PASSED** (included in `venv/bin/pytest tests/ -v`)
- Full repository run (`venv/bin/pytest tests/ -v`): **70/70 PASSED** (`2.99s`, Exit Code: 0)
