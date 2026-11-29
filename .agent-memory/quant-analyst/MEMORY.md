# 📈 Quantitative Analyst & Trading Memory

## 📊 Market Model & Instrument
- **Primary Asset**: Gold (`XAUUSD` / `GC=F`)
- **Correlations**: US Dollar Index (`DX-Y.NYB`), US 10-Year Treasury Yield (`^TNX`)
- **Timeframes**: Multi-Timeframe Analysis (`D1` Major Trend, `H1` Execution & Structure)

## 🤖 Committee Specialist Agents (`agents/`)
- `technical_agent.py`: Multi-factor Confluence scoring (D1+H1 trend alignment, EMA 20/50/200 stack, regime-filtered H1/D1 RSI, Bollinger %B mean-reversion & squeeze detection, MACD histogram momentum shifts, ATR/D1-range/volume contraction). Entry/SL/TP anchored to S/R/Fib/BB pivots with ATR buffers keeping R:R strictly in `[1.50, 2.00]`.
- `macro_agent.py`: DXY inverted correlation, US10Y yield, central-bank floor, news sentiment.
- `debater_agent.py`: Bull vs Bear/Red-Team adversarial synthesis + Stop-Hunt trap zones (`trap_zone_low`/`trap_zone_high`).
- `risk_agent.py`: Fractional Kelly sizing (`f* = (p * b - q) / b`) capped within `1.0% - 1.5%` per trade, drawdown throttle (`max_drawdown_r >= 3.5`), floored `0.01` lot sizing, and R:R gates (`>= 1.3` hard gate, `>= 1.5` recommended).
- `cio_agent.py`: Confluence-gated weighted consensus (`0.50*TA + 0.25*Macro + 0.25*Debate` with conflict/PF/RR multipliers). Scores in `[-22, +22]` or failing pillar confluence emit `WAIT / PENDING LIMIT (LONG ON DIP | SHORT ON RALLY)`. Returns structured `primary_plan` (with confirmation requirements) and `alternative_plan` (with invalidation criteria).

## ⚙️ Interface & Risk Rules
- **Conservative Risk Cap**: `MAX_CONSERVATIVE_RISK_PCT = 1.5%`, `MIN_CONSERVATIVE_RISK_PCT = 1.0%` for valid setups; `actual_risk_pct > 3.5%` (from min `0.01` lot on small accounts) triggers hard rejection.
- **R:R Gates**: `< 1.3` -> `approved = False`; `1.30–1.49` -> marginal warning + risk capped at `1.0%`; `>= 1.5` -> optimal.
- **Action String Contract (`portfolio_bot.py` / `main.py`)**: `AutoPortfolioBot.sync_and_execute()` opens paper trades whenever `"BUY"` or `"SELL"` appears as a substring in `cio_verdict["action"]`. Non-executing limit plans must use `"WAIT / PENDING LIMIT (LONG ON DIP)"` or `"WAIT / PENDING LIMIT (SHORT ON RALLY)"` (avoid `"BUY"`/`"SELL"` substrings inside `WAIT` strings).
- **Backward-Compatible Keys**: Preserve all existing return keys (`score` int, `bias`, `suggested_entry/sl/tp`, `atr_used`, `approved`, `rr_ratio`, `rr_numeric`, `recommended_lot`, `actual_dollar_risk`, `actual_risk_pct`, `action`, `weighted_score`, `conviction_pct`, `final_entry/sl/tp1/tp2`, `alternative_plan`, `executive_summary`).
