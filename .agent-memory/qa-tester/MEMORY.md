# 🧪 QA & Test Engineer Memory

## 🎯 Test Suite Status
- **Last Verified**: 2026-11-29 14:04 +07 (`orchestrator/trend-curation-and-quant-edge` @ `fb6df91`, base `main` @ `bad8672`)
- **Quality Gate Outcome**: **100% GREEN — 70/70 TESTS PASSED, 0 SYNTAX ERRORS, SMOKE CHECKS PASSED**
- **Changed Scope Verified (`git diff main..HEAD`)**:
  - `8e6f9dc`: `data/social_workspace.json` (10 curated viral Amazon products `amz_viral_01`..`amz_viral_10`, 4 viral content queue items), `engine/social_hub.py` (filtering, profile/product normalization, frontend action aliases), `server.py` (workspace query filters + binary/base64 `/api/social/upload` handling).
  - `fb6df91`: `agents/technical_agent.py` (D1+H1 confluence, regime RSI, Bollinger/volatility contraction, MACD momentum, ATR+pivot SL/TP keeping RR in `[1.50, 2.00]`), `agents/risk_agent.py` (Fractional Kelly capped at `1.0%–1.5%`, RR hard gate `>= 1.3`, marginal warning `1.30–1.49`, drawdown throttle), `agents/cio_agent.py` (confluence-gated consensus with `WAIT / PENDING LIMIT` action contract preserving `AutoPortfolioBot` safety).
- **Verified Suites & Commands**:
  - `venv/bin/python3 -m py_compile agents/cio_agent.py agents/risk_agent.py agents/technical_agent.py engine/social_hub.py server.py`: **PASSED** (Exit Code: 0)
  - `./run_tests.sh` (`tests/test_committee.py`): **11/11 PASSED** (0.70s, Exit Code: 0)
  - `venv/bin/pytest tests/test_social_hub.py -v`: **33/33 PASSED** (0.34s, Exit Code: 0)
  - `venv/bin/pytest tests/ -v`: **70/70 PASSED** (2.84s, Exit Code: 0 — `test_committee`: 11, `test_free_llm_quota`: 5, `test_mt5_bridge`: 21, `test_social_hub`: 33)
  - Read-only smoke (`SocialHub` workspace filtering on `data/social_workspace.json`, `TechnicalAgent`/`RiskAgent`/`CIOAgent` aligned bullish, neutral pending limit, and RR `< 1.3` rejection gates): **PASSED** (Exit Code: 0)
  - `node --check` on inline `<script>` in `reports/latest_dashboard.html` (1 script block, 1,353,426 bytes HTML): **PASSED** (Exit Code: 0)
- **Reusable QA Findings & Contracts**:
  - `./run_tests.sh` runs only `tests/test_committee.py` (11 tests); always also run `venv/bin/pytest tests/ -v` to cover all 70 repository tests.
  - `AutoPortfolioBot.sync_and_execute()` (`engine/portfolio_bot.py`) opens trades if `"BUY"` or `"SELL"` appears as a substring in `cio_verdict["action"]`; keep non-executing limit signals as `"WAIT / PENDING LIMIT (LONG ON DIP | SHORT ON RALLY)"`.
  - `_default_workspace_data()` in `engine/social_hub.py` preserves 3 default queue items / 5 default basket items for isolated temp-dir tests while `data/social_workspace.json` supplies the live 10-product Amazon basket.
  - Note: Working tree has pre-existing runtime/user state modifications (`data/company_hq.db`, `obsidian_vault/`, `reports/latest_dashboard.html`); do not reset or overwrite them during verification.

---

## 📋 Suite Inventory (70 Tests Total — Latest Run: 2026-11-29 14:04 +07)
- `tests/test_committee.py`: **11/11 PASSED** (`./run_tests.sh`, `0.70s`)
- `tests/test_free_llm_quota.py`: **5/5 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_mt5_bridge.py`: **21/21 PASSED** (included in `venv/bin/pytest tests/ -v`)
- `tests/test_social_hub.py`: **33/33 PASSED** (`venv/bin/pytest tests/test_social_hub.py -v`, `0.34s`)
- Full repository run (`venv/bin/pytest tests/ -v`): **70/70 PASSED** (`2.84s`, Exit Code: 0)

