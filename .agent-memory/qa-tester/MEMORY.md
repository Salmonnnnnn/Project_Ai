# 🧪 QA & Test Engineer Memory

## 🎯 Test Suite Status
- **Last Verified**: 2026-11-29 15:44 +07 (`frontend/showcase-deployment-and-portability` @ `c0b57d3`, base `6f06e93`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 TESTS PASSED, 0 SYNTAX ERRORS, ALL ROUTE & RELATIVE MEDIA SMOKE CHECKS PASSED (VERDICT: PASS)**
- **Changed Scope Verified (`git diff 6f06e93..HEAD`)**:
  - `9bf382f`: feat(backend): support relative showcase media routing and add zero-cost deploy_showcase script
  - `c0b57d3`: feat(site): make showcase 100% self-contained and portable for static hosting
  - Files touched:
    - `server.py` (+126, -76)
    - `site/index.html` (+136, -20)
    - `site/media/affordable_aesthetic/pins/*.jpg` (10 images mirrored for 100% portable static hosting)
    - `scripts/deploy_showcase.sh` (+148, executable 0755)
    - `.agent-memory/backend-engine/MEMORY.md` (+3)
    - `.agent-memory/frontend-ui/MEMORY.md` (+12)
  - Forbidden files check (`data/company_hq.db`, `obsidian_vault/`, `reports/`): **CONFIRMED UNSTAGED / UNCOMMITTED**
- **Verified Suites & Commands**:
  - `python3 -m py_compile server.py`: **PASSED** (Exit Code: 0)
  - `bash -n scripts/deploy_showcase.sh`: **PASSED** (Exit Code: 0)
  - `node --check` on inline JS in `site/index.html`: **PASSED** (Exit Code: 0, 0 syntax errors)
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (0.71s, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (2.97s, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)
  - Direct HTTP handler smoke checks:
    - `GET /showcase`: **200 OK** (`text/html; charset=utf-8`, 38,232 bytes)
    - `GET /showcase/media/affordable_aesthetic/pins/pin_01_rental_bathroom.jpg`: **200 OK** (`image/jpeg`, 648,615 bytes)
    - `GET /store/media/affordable_aesthetic/pins/pin_02_candle_warmer_bedroom.jpg`: **200 OK** (`image/jpeg`, 680,401 bytes)
    - `GET /media/affordable_aesthetic/pins/pin_03_desk_rain_cloud.jpg`: **200 OK** (`image/jpeg`, 709,793 bytes)
    - `GET /showcase/media/../../server.py`: **404 NOT FOUND** (Path traversal strictly blocked)
    - `GET /showcase/media/affordable_aesthetic/pins/nonexistent.jpg`: **404 NOT FOUND**
    - `GET /media/affordable_aesthetic/pins/nonexistent.jpg`: **404 NOT FOUND**
- **Reusable QA Findings & Contracts**:
  - `./run_tests.sh` runs `tests/test_committee.py` (11 tests); full coverage requires `venv/bin/pytest tests/ -v` (70 tests total).
  - Use `venv/bin/python3` for running Python scripts requiring dependencies like `yfinance` and `pandas`.
  - `server.py` media handler now supports `/showcase/media/`, `/store/media/`, and `/media/` interchangeably with unified prefix stripping, preserving path traversal safeguards via `media_root not in candidate.parents`.
  - `site/index.html` uses relative media paths `media/...` enabling 100% self-contained static hosting (GitHub Pages, Cloudflare Pages, Vercel) while functioning seamlessly with the local Python server.

---

## 📋 Suite Inventory (70 Tests Total — Latest Run: 2026-11-29 15:44 +07)
- `tests/test_committee.py`: **11/11 PASSED** (`./run_tests.sh`, `0.71s`)
- `tests/test_free_llm_quota.py`: **5/5 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_mt5_bridge.py`: **21/21 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_social_hub.py`: **33/33 PASSED** (included in `venv/bin/pytest tests/ -v`)
- Full repository run (`venv/bin/pytest tests/ -v`): **70/70 PASSED** (`2.97s`, Exit Code: 0)
