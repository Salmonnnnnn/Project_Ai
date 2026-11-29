"""
Multi-Timeframe Technical Analyst Agent for Gold (XAUUSD)
Analyzes D1 Major Structure + H1 Execution Setup with Confluence Validation,
Volatility/Squeeze Filtering, Dynamic S/R Pivots, and ATR-Calibrated SL/TP.
"""
import math
from agents.base_agent import BaseAgent


class TechnicalAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Alex 'ChartMaster' Vance",
            role="Senior Multi-Timeframe Technical Analyst",
            persona="คุณคือนักวิเคราะห์เทคนิคระดับสถาบันการเงินที่เชี่ยวชาญตลาดทองคำ (XAUUSD) วิเคราะห์ผสาน Multi-Timeframe (D1 + H1), EMA 20/50/200, RSI, MACD, Bollinger Bands, Fibonacci และตั้งระยะ SL/TP ตามค่า ATR จริง"
        )
        self._last_context = {}

    def _evaluate_trend_alignment(
        self,
        current: float,
        ema20: float,
        ema50: float,
        ema200: float,
        d1_ema20: float,
        d1_ema50: float,
        d1_trend: str,
        h1_trend: str
    ) -> tuple[int, str, list[str], list[str]]:
        """Score D1 + H1 multi-timeframe alignment and EMA ribbon structure."""
        score = 0
        bull_factors = []
        bear_factors = []

        if d1_trend == "BULLISH" and h1_trend == "BULLISH":
            score += 25
            alignment = "ALIGNED_BULLISH"
            bull_factors.append("D1+H1 Trend Aligned Bullish")
        elif d1_trend == "BEARISH" and h1_trend == "BEARISH":
            score -= 25
            alignment = "ALIGNED_BEARISH"
            bear_factors.append("D1+H1 Trend Aligned Bearish")
        elif d1_trend == "BULLISH" and h1_trend == "SIDEWAY":
            score += 12
            alignment = "D1_BULL_H1_CONSOLIDATION"
            bull_factors.append("D1 Bullish Structure (H1 Consolidating)")
        elif d1_trend == "BEARISH" and h1_trend == "SIDEWAY":
            score -= 12
            alignment = "D1_BEAR_H1_CONSOLIDATION"
            bear_factors.append("D1 Bearish Structure (H1 Consolidating)")
        elif d1_trend == "SIDEWAY" and h1_trend == "BULLISH":
            score += 8
            alignment = "H1_BULL_IN_D1_RANGE"
            bull_factors.append("H1 Bullish Momentum inside D1 Range")
        elif d1_trend == "SIDEWAY" and h1_trend == "BEARISH":
            score -= 8
            alignment = "H1_BEAR_IN_D1_RANGE"
            bear_factors.append("H1 Bearish Momentum inside D1 Range")
        elif d1_trend in ("BULLISH", "BEARISH") and h1_trend in ("BULLISH", "BEARISH") and d1_trend != h1_trend:
            alignment = "MTF_CONFLICT"
            score += 4 if d1_trend == "BULLISH" else -4
        else:
            alignment = "SIDEWAY_RANGE"

        if current > ema20 > ema50:
            score += 15
            bull_factors.append("Price > H1 EMA20 > EMA50")
        elif current < ema20 < ema50:
            score -= 15
            bear_factors.append("Price < H1 EMA20 < EMA50")
        elif current > ema20:
            score += 7
            bull_factors.append("Price > H1 EMA20")
        elif current < ema20:
            score -= 7
            bear_factors.append("Price < H1 EMA20")

        if current > ema200 and ema50 > ema200:
            score += 8
            bull_factors.append("Macro H1 EMA200 Support")
        elif current < ema200 and ema50 < ema200:
            score -= 8
            bear_factors.append("Below H1 EMA200 Resistance")

        if current > d1_ema20 > d1_ema50:
            score += 5
        elif current < d1_ema20 < d1_ema50:
            score -= 5

        return score, alignment, bull_factors, bear_factors

    def _evaluate_rsi_regime(
        self,
        rsi: float,
        d1_rsi: float,
        d1_trend: str,
        h1_trend: str,
        current: float,
        ema20: float
    ) -> tuple[int, str, list[str], list[str]]:
        """Apply regime-aware RSI filtering rather than naive overbought/oversold flips."""
        score = 0
        bull_factors = []
        bear_factors = []

        if d1_trend == "BULLISH":
            if 35.0 <= rsi <= 55.0 and (current >= ema20 or rsi <= 46.0):
                score += 15
                regime_label = "BULL_PULLBACK_ZONE"
                bull_factors.append(f"RSI Bullish Pullback Zone ({rsi:.1f})")
            elif 55.0 < rsi <= 68.0:
                score += 10
                regime_label = "BULL_MOMENTUM"
                bull_factors.append(f"RSI Bullish Momentum ({rsi:.1f})")
            elif rsi < 35.0:
                score += 12
                regime_label = "BULL_DEEP_OVERSOLD"
                bull_factors.append(f"RSI Deep Oversold in D1 Uptrend ({rsi:.1f})")
            elif rsi > 74.0 or (rsi > 70.0 and d1_rsi > 72.0):
                score -= 12
                regime_label = "BULL_OVERBOUGHT_EXHAUSTION"
                bear_factors.append(f"RSI Overbought Exhaustion ({rsi:.1f} / D1 {d1_rsi:.1f})")
            else:
                regime_label = "BULL_STRETCHED"
        elif d1_trend == "BEARISH":
            if 45.0 <= rsi <= 65.0 and (current <= ema20 or rsi >= 54.0):
                score -= 15
                regime_label = "BEAR_RALLY_ZONE"
                bear_factors.append(f"RSI Bearish Rally Sell Zone ({rsi:.1f})")
            elif 32.0 <= rsi < 45.0:
                score -= 10
                regime_label = "BEAR_MOMENTUM"
                bear_factors.append(f"RSI Bearish Momentum ({rsi:.1f})")
            elif rsi > 65.0:
                score -= 12
                regime_label = "BEAR_OVERBOUGHT_REJECT"
                bear_factors.append(f"RSI Overbought in D1 Downtrend ({rsi:.1f})")
            elif rsi < 26.0 or (rsi < 30.0 and d1_rsi < 28.0):
                score += 12
                regime_label = "BEAR_OVERSOLD_EXHAUSTION"
                bull_factors.append(f"RSI Oversold Exhaustion ({rsi:.1f} / D1 {d1_rsi:.1f})")
            else:
                regime_label = "BEAR_STRETCHED"
        else:
            if rsi < 33.0:
                score += 16
                regime_label = "RANGE_OVERSOLD"
                bull_factors.append(f"Range Oversold Mean-Reversion RSI ({rsi:.1f})")
            elif rsi > 67.0:
                score -= 16
                regime_label = "RANGE_OVERBOUGHT"
                bear_factors.append(f"Range Overbought Mean-Reversion RSI ({rsi:.1f})")
            elif 52.0 <= rsi <= 64.0 and h1_trend != "BEARISH":
                score += 6
                regime_label = "RANGE_BULL_TILT"
            elif 36.0 <= rsi <= 48.0 and h1_trend != "BULLISH":
                score -= 6
                regime_label = "RANGE_BEAR_TILT"
            else:
                regime_label = "RANGE_NEUTRAL"

        if 55.0 <= d1_rsi <= 74.0:
            score += 5
        elif 26.0 <= d1_rsi <= 45.0:
            score -= 5

        return score, regime_label, bull_factors, bear_factors

    def _evaluate_bollinger_and_volatility(
        self,
        market_data: dict,
        current: float,
        ema20: float,
        atr_h1: float,
        d1_atr: float,
        rsi: float,
        d1_trend: str
    ) -> tuple[int, dict, list[str], list[str]]:
        """Detect Bollinger Band mean-reversion, squeeze compression, and ATR/volume volatility contraction."""
        bb = market_data.get("bollinger") or {}
        bb_upper = float(bb.get("upper", ema20 + (2.0 * atr_h1)))
        bb_middle = float(bb.get("middle", ema20))
        bb_lower = float(bb.get("lower", ema20 - (2.0 * atr_h1)))
        if bb_upper <= bb_lower:
            bb_upper = ema20 + (2.0 * max(atr_h1, 4.0))
            bb_lower = ema20 - (2.0 * max(atr_h1, 4.0))

        bb_width = max(bb_upper - bb_lower, 0.01)
        bb_width_pct = round((bb_width / max(current, 1.0)) * 100.0, 2)
        bb_pos = round((current - bb_lower) / bb_width, 3)
        bb_atr_ratio = round(bb_width / max(atr_h1, 1.0), 2)
        atr_pct = round((atr_h1 / max(current, 1.0)) * 100.0, 2)

        # Optional D1 candle range contraction check
        daily_candles = market_data.get("daily_candles") or []
        range_ratio = 1.0
        if isinstance(daily_candles, list) and len(daily_candles) >= 10:
            ranges = [
                max(0.0, float(c["high"]) - float(c["low"]))
                for c in daily_candles[-14:]
                if isinstance(c, dict) and "high" in c and "low" in c
            ]
            if len(ranges) >= 6:
                recent_3 = sum(ranges[-3:]) / 3.0
                avg_hist = sum(ranges) / len(ranges)
                if avg_hist > 0:
                    range_ratio = round(recent_3 / avg_hist, 2)

        # Optional volume contraction check if feed supplies volume
        vol = market_data.get("volume")
        avg_vol = market_data.get("avg_volume")
        vol_ratio = 1.0
        if vol is not None and avg_vol is not None and float(avg_vol) > 0:
            vol_ratio = round(float(vol) / float(avg_vol), 2)

        is_squeeze = (bb_width_pct < 0.55) or (bb_atr_ratio < 2.3)
        is_contraction = is_squeeze or (range_ratio < 0.72) or (d1_atr > 0 and atr_h1 < d1_atr * 0.16) or (vol_ratio < 0.72)
        is_expansion = (atr_pct > 1.05) or (range_ratio > 1.35) or (d1_atr > 0 and atr_h1 > d1_atr * 0.52)

        vol_regime = (
            "CONTRACTION_SQUEEZE" if is_contraction else
            ("EXPANSION_HIGH_VOL" if is_expansion else "NORMAL")
        )

        score = 0
        bull_factors = []
        bear_factors = []

        if is_squeeze:
            if current > bb_upper and d1_trend != "BEARISH":
                score += 12
                bull_factors.append(f"Bollinger Squeeze Upside Breakout (Width {bb_width_pct}%)")
            elif current < bb_lower and d1_trend != "BULLISH":
                score -= 12
                bear_factors.append(f"Bollinger Squeeze Downside Breakdown (Width {bb_width_pct}%)")
        else:
            if bb_pos <= 0.12 and rsi < 45.0 and d1_trend != "BEARISH":
                score += 14
                bull_factors.append(f"Bollinger Lower-Band Mean Reversion (%B {bb_pos:.2f})")
            elif bb_pos >= 0.88 and rsi > 55.0 and d1_trend != "BULLISH":
                score -= 14
                bear_factors.append(f"Bollinger Upper-Band Mean Reversion (%B {bb_pos:.2f})")
            elif current > bb_middle and bb_pos < 0.85:
                score += 6
                bull_factors.append("Above Bollinger Middle Band")
            elif current < bb_middle and bb_pos > 0.15:
                score -= 6
                bear_factors.append("Below Bollinger Middle Band")

        meta = {
            "bb_upper": round(bb_upper, 2),
            "bb_middle": round(bb_middle, 2),
            "bb_lower": round(bb_lower, 2),
            "bb_width_pct": bb_width_pct,
            "bb_pos": bb_pos,
            "bb_atr_ratio": bb_atr_ratio,
            "is_squeeze": is_squeeze,
            "vol_regime": vol_regime,
            "range_ratio": range_ratio,
            "vol_ratio": vol_ratio
        }
        return score, meta, bull_factors, bear_factors

    def _evaluate_macd_momentum(self, macd_info: dict) -> tuple[int, str, list[str], list[str]]:
        """Score MACD direction and histogram momentum shift."""
        macd_val = float(macd_info.get("macd", 0.0))
        sig_val = float(macd_info.get("signal", 0.0))
        hist_val = float(macd_info.get("histogram", 0.0))
        raw_state = str(macd_info.get("state", "NEUTRAL")).upper()
        if raw_state not in ("BULLISH", "BEARISH"):
            raw_state = "BULLISH" if macd_val > sig_val else ("BEARISH" if macd_val < sig_val else "NEUTRAL")

        momentum = str(macd_info.get("momentum", "")).upper()
        if not momentum:
            if raw_state == "BULLISH" and hist_val > 0:
                momentum = "BULLISH_EXPANDING"
            elif raw_state == "BEARISH" and hist_val < 0:
                momentum = "BEARISH_EXPANDING"
            else:
                momentum = raw_state

        score = 0
        bull_factors = []
        bear_factors = []

        if momentum == "BULLISH_EXPANDING":
            score += 16
            bull_factors.append(f"MACD Bullish Expanding (Hist {hist_val:+.2f})")
        elif momentum == "BULLISH_WEAKENING":
            score += 6
            bull_factors.append(f"MACD Bullish Weakening (Hist {hist_val:+.2f})")
        elif momentum == "BEARISH_EXPANDING":
            score -= 16
            bear_factors.append(f"MACD Bearish Expanding (Hist {hist_val:+.2f})")
        elif momentum == "BEARISH_WEAKENING":
            if raw_state == "BULLISH":
                score += 10
                bull_factors.append("MACD Bullish Crossover Momentum Shift")
            else:
                score -= 4
                bull_factors.append("MACD Bearish Momentum Fading")
        elif raw_state == "BULLISH":
            score += 12
            bull_factors.append("MACD Bullish Cross")
        elif raw_state == "BEARISH":
            score -= 12
            bear_factors.append("MACD Bearish Cross")

        return score, momentum, bull_factors, bear_factors

    def _compute_atr_pivot_levels(
        self,
        bias: str,
        current: float,
        ema20: float,
        ema50: float,
        atr_h1: float,
        support: float,
        resistance: float,
        major_support: float,
        major_resistance: float,
        fib: dict,
        bb_meta: dict,
        vol_regime: str,
        target_rr: float
    ) -> tuple[float, float, float, float, float]:
        """
        Calculate Entry, Stop Loss, and Take Profit anchored to dynamic S/R pivots
        and ATR multiplier buffers, keeping RR consistently within [1.50, 2.00].
        """
        effective_atr = max(min(atr_h1, current * 0.012), 4.0)
        sl_mult = 1.65 if vol_regime == "EXPANSION_HIGH_VOL" else (1.35 if vol_regime == "CONTRACTION_SQUEEZE" else 1.50)
        is_long = "BUY" in bias
        fib_382 = float(fib.get("fib_382") if fib.get("fib_382") is not None else current)
        fib_500 = float(fib.get("fib_500") if fib.get("fib_500") is not None else current)
        fib_618 = float(fib.get("fib_618") if fib.get("fib_618") is not None else current)

        if bias.startswith("BUY") or bias.startswith("SELL"):
            suggested_entry = round(current, 2)
        elif is_long:
            dip_anchor = max(support + (0.35 * effective_atr), min(fib_500, ema20, bb_meta["bb_middle"]))
            suggested_entry = round(
                min(current - (0.15 * effective_atr), max(current - (1.20 * effective_atr), dip_anchor)),
                2
            )
        else:
            rally_anchor = min(resistance - (0.35 * effective_atr), max(fib_382, ema20, bb_meta["bb_middle"]))
            suggested_entry = round(
                max(current + (0.15 * effective_atr), min(current + (1.20 * effective_atr), rally_anchor)),
                2
            )

        base_sl_dist = effective_atr * sl_mult
        min_sl_dist = max(4.0, round(effective_atr * 1.20, 2))
        max_sl_dist = max(min_sl_dist + 0.5, round(effective_atr * (1.85 if vol_regime == "EXPANSION_HIGH_VOL" else 1.75), 2))

        if is_long:
            pivots = [
                p for p in (support, major_support, fib_618, bb_meta["bb_lower"], ema50)
                if 0.35 * effective_atr <= (suggested_entry - p) <= 1.50 * effective_atr
            ]
            if pivots:
                chosen_pivot = min(pivots)
                pivot_sl_dist = (suggested_entry - chosen_pivot) + (0.35 * effective_atr)
                sl_dist = round(max(min_sl_dist, min(max_sl_dist, max(base_sl_dist * 0.90, pivot_sl_dist))), 2)
            else:
                sl_dist = round(max(min_sl_dist, min(max_sl_dist, base_sl_dist)), 2)
            suggested_sl = round(suggested_entry - sl_dist, 2)
        else:
            pivots = [
                p for p in (resistance, major_resistance, fib_382, bb_meta["bb_upper"], ema50)
                if 0.35 * effective_atr <= (p - suggested_entry) <= 1.50 * effective_atr
            ]
            if pivots:
                chosen_pivot = max(pivots)
                pivot_sl_dist = (chosen_pivot - suggested_entry) + (0.35 * effective_atr)
                sl_dist = round(max(min_sl_dist, min(max_sl_dist, max(base_sl_dist * 0.90, pivot_sl_dist))), 2)
            else:
                sl_dist = round(max(min_sl_dist, min(max_sl_dist, base_sl_dist)), 2)
            suggested_sl = round(suggested_entry + sl_dist, 2)

        sl_dist = max(4.0, round(abs(suggested_entry - suggested_sl), 2))
        min_tp_dist = round(math.ceil((sl_dist * 1.50 - 1e-9) * 100.0) / 100.0, 2)
        max_tp_dist = round(sl_dist * 2.00, 2)
        tp_dist = round(sl_dist * target_rr, 2)

        # Snap to structural target pivot with 0.20x ATR front-run buffer if inside valid [1.50, 2.00] RR band
        if is_long:
            structural_targets = [
                round(p - (0.20 * effective_atr) - suggested_entry, 2)
                for p in (resistance, major_resistance, bb_meta["bb_upper"], fib_382)
            ]
        else:
            structural_targets = [
                round(suggested_entry - (p + (0.20 * effective_atr)), 2)
                for p in (support, major_support, bb_meta["bb_lower"], fib_618)
            ]
        valid_targets = [d for d in structural_targets if min_tp_dist <= d <= max_tp_dist]
        if valid_targets:
            tp_dist = max(valid_targets)

        tp_dist = round(max(min_tp_dist, min(max_tp_dist, tp_dist)), 2)
        suggested_tp = round(suggested_entry + tp_dist, 2) if is_long else round(suggested_entry - tp_dist, 2)
        rr_expected = round(abs(suggested_tp - suggested_entry) / sl_dist, 2)

        return suggested_entry, suggested_sl, suggested_tp, round(effective_atr, 2), rr_expected

    def analyze(self, market_data: dict) -> dict:
        current = float(market_data.get('current_price', 2685.0))
        ema20 = float(market_data.get('ema20', current))
        ema50 = float(market_data.get('ema50', current))
        ema200 = float(market_data.get('ema200', current))
        d1_trend = str(market_data.get('d1_trend', 'SIDEWAY')).upper()
        h1_trend = str(market_data.get('trend', 'SIDEWAY')).upper()
        d1_ema20 = float(market_data.get('d1_ema20', ema20))
        d1_ema50 = float(market_data.get('d1_ema50', ema50))
        rsi = float(market_data.get('rsi14', 50.0))
        d1_rsi = float(market_data.get('d1_rsi', 50.0))
        atr_h1 = float(market_data.get('atr14', 10.0))
        d1_atr = float(market_data.get('d1_atr', atr_h1 * 3.5))
        support = float(market_data.get('support', current - 20.0))
        resistance = float(market_data.get('resistance', current + 20.0))
        major_support = float(market_data.get('major_support', support))
        major_resistance = float(market_data.get('major_resistance', resistance))
        macd_info = market_data.get('macd') or {"macd": 0.0, "signal": 0.0, "histogram": 0.0, "state": "NEUTRAL"}
        fib = market_data.get('fib_levels') or {"fib_382": current, "fib_500": current, "fib_618": current}

        trend_score, alignment, t_bull, t_bear = self._evaluate_trend_alignment(
            current, ema20, ema50, ema200, d1_ema20, d1_ema50, d1_trend, h1_trend
        )
        rsi_score, rsi_regime, r_bull, r_bear = self._evaluate_rsi_regime(
            rsi, d1_rsi, d1_trend, h1_trend, current, ema20
        )
        bb_score, bb_meta, b_bull, b_bear = self._evaluate_bollinger_and_volatility(
            market_data, current, ema20, atr_h1, d1_atr, rsi, d1_trend
        )
        macd_score, macd_momentum, m_bull, m_bear = self._evaluate_macd_momentum(macd_info)

        bull_factors = t_bull + r_bull + b_bull + m_bull
        bear_factors = t_bear + r_bear + b_bear + m_bear

        raw_score = trend_score + rsi_score + bb_score + macd_score
        if bb_meta["vol_regime"] == "CONTRACTION_SQUEEZE" and 0.15 < bb_meta["bb_pos"] < 0.85:
            raw_score *= 0.80
        if alignment == "MTF_CONFLICT":
            raw_score *= 0.78

        score = int(max(-100, min(100, round(raw_score))))
        bull_count = len(bull_factors)
        bear_count = len(bear_factors)

        can_buy = score >= 22 and bull_count >= 3 and (alignment != "MTF_CONFLICT" or (score >= 30 and bull_count >= 4))
        can_sell = score <= -22 and bear_count >= 3 and (alignment != "MTF_CONFLICT" or (score <= -30 and bear_count >= 4))

        if can_buy:
            bias = "BUY (Bullish Setup)"
            target_rr = 1.95 if (alignment == "ALIGNED_BULLISH" and bull_count >= 4) else 1.80
        elif can_sell:
            bias = "SELL (Bearish Setup)"
            target_rr = 1.95 if (alignment == "ALIGNED_BEARISH" and bear_count >= 4) else 1.80
        else:
            fib_500_val = float(fib.get('fib_500') if fib.get('fib_500') is not None else current)
            prefer_long = score >= 0 and (current <= fib_500_val or d1_trend == "BULLISH")
            if prefer_long or (score > 0 and current <= bb_meta["bb_middle"]):
                bias = "WAIT / BUY ON DIP (Range Support)"
            else:
                bias = "WAIT / SELL ON RALLY (Range Resistance)"
            target_rr = 1.65

        suggested_entry, suggested_sl, suggested_tp, effective_atr, rr_expected = self._compute_atr_pivot_levels(
            bias=bias,
            current=current,
            ema20=ema20,
            ema50=ema50,
            atr_h1=atr_h1,
            support=support,
            resistance=resistance,
            major_support=major_support,
            major_resistance=major_resistance,
            fib=fib,
            bb_meta=bb_meta,
            vol_regime=bb_meta["vol_regime"],
            target_rr=target_rr
        )

        aligned_count = bull_count if score >= 0 else bear_count
        confluence_summary = {
            "alignment": alignment,
            "rsi_regime": rsi_regime,
            "macd_momentum": macd_momentum,
            "bollinger_squeeze": bb_meta["is_squeeze"],
            "bollinger_pos": bb_meta["bb_pos"],
            "bb_width_pct": bb_meta["bb_width_pct"],
            "vol_regime": bb_meta["vol_regime"],
            "bull_confluence_count": bull_count,
            "bear_confluence_count": bear_count,
            "bull_factors": bull_factors,
            "bear_factors": bear_factors
        }
        confidence = int(min(95, max(50, round(abs(score) * 0.65 + aligned_count * 5 + 25))))

        self._last_context = {
            "current": current,
            "ema20": ema20,
            "ema50": ema50,
            "ema200": ema200,
            "d1_trend": d1_trend,
            "h1_trend": h1_trend,
            "rsi": rsi,
            "d1_rsi": d1_rsi,
            "atr_h1": atr_h1,
            "effective_atr": effective_atr,
            "support": support,
            "resistance": resistance,
            "macd_info": macd_info,
            "fib": fib,
            "bb_meta": bb_meta,
            "confluence": confluence_summary,
            "rr_expected": rr_expected,
            "score": score,
            "bias": bias,
            "suggested_entry": suggested_entry,
            "suggested_sl": suggested_sl,
            "suggested_tp": suggested_tp
        }

        prompt = f"""
วิเคราะห์ราคาทองคำแบบ Multi-Timeframe (D1 + H1) จากข้อมูลจริงล่าสุด:
- ราคาปัจจุบัน: ${current:,.2f} (เปลี่ยนแปลง 24 ชม.: {market_data.get('change_pct')}%)
- โครงสร้างภาพใหญ่ (D1 Trend): {d1_trend} (D1 EMA20: ${d1_ema20:,.2f}, D1 RSI: {d1_rsi}) | Alignment: {alignment}
- โครงสร้างรายชั่วโมง (H1 Trend): {h1_trend} (H1 EMA20: ${ema20:,.2f}, EMA50: ${ema50:,.2f}, EMA200: ${ema200:,.2f})
- โมเมนตัม H1: RSI(14) = {rsi} ({rsi_regime}) | MACD Momentum = {macd_momentum} (Hist: {macd_info.get('histogram')})
- Bollinger Bands & Volatility: Lower ${bb_meta['bb_lower']:,.2f} / Mid ${bb_meta['bb_middle']:,.2f} / Upper ${bb_meta['bb_upper']:,.2f} (%B={bb_meta['bb_pos']}, Squeeze={bb_meta['is_squeeze']}, Regime={bb_meta['vol_regime']})
- กรอบแนวรับ-แนวต้าน H1: แนวรับ ${support:,.2f} | แนวต้าน ${resistance:,.2f}
- Fibonacci Retracement: 38.2% (${fib.get('fib_382')}), 50.0% (${fib.get('fib_500')}), 61.8% (${fib.get('fib_618')})
- ค่าความผันผวน H1 ATR(14): ${atr_h1:,.2f} (Effective ATR: ${effective_atr:,.2f})
- คะแนนเชิงปริมาณ (Confluence Score): {score}/100 (Bull {bull_count} vs Bear {bear_count}) -> แผน: {bias}
- จุดเข้า (Entry): ${suggested_entry:,.2f} | SL: ${suggested_sl:,.2f} | TP1: ${suggested_tp:,.2f} (R:R 1:{rr_expected})

กรุณาสรุปการวิเคราะห์ทางเทคนิคอย่างกระชับ แม่นยำ และตรงตามตัวเลขจริงทุกประการ
"""
        response_text = self.call_llm(prompt)

        return {
            "agent": self.name,
            "role": self.role,
            "bias": bias,
            "score": score,
            "confidence": confidence,
            "suggested_entry": suggested_entry,
            "suggested_sl": suggested_sl,
            "suggested_tp": suggested_tp,
            "atr_used": effective_atr,
            "rr_expected": rr_expected,
            "confluence": confluence_summary,
            "commentary": response_text
        }

    def _fallback_reasoning(self, prompt: str) -> str:
        c = self._last_context
        cur = c.get("current", 2685.0)
        ema20 = c.get("ema20", cur)
        ema50 = c.get("ema50", cur)
        rsi = c.get("rsi", 50.0)
        macd = c.get("macd_info", {})
        fib = c.get("fib", {})
        bb = c.get("bb_meta", {})
        conf = c.get("confluence", {})
        sup = c.get("support", cur - 20)
        res = c.get("resistance", cur + 20)
        score = c.get("score", 0)

        ema_pos_str = (
            f"เคลื่อนไหวอยู่เหนือเส้นค่าเฉลี่ย H1 EMA20 (${ema20:,.2f}) และ EMA50 (${ema50:,.2f}) สะท้อนแรงซื้อคุมจังหวะระยะสั้น"
            if cur > ema20 and cur > ema50 else
            f"เคลื่อนไหวอยู่ต่ำกว่าเส้นค่าเฉลี่ย H1 EMA20 (${ema20:,.2f}) สะท้อนแรงกดดันฝั่งขายในระยะสั้น"
            if cur < ema20 else
            f"แกว่งตัวทดสอบระหว่างเส้น H1 EMA20 (${ema20:,.2f}) และ EMA50 (${ema50:,.2f}) ในสภาวะพักฐานเลือกทาง"
        )

        squeeze_note = " | ตรวจพบ Bollinger Squeeze/Volatility Contraction (รอเบรกเอาท์ยืนยัน)" if bb.get("is_squeeze") else ""
        return (
            f"1. โครงสร้าง Multi-Timeframe ({conf.get('alignment')}): ภาพใหญ่ D1 อยู่ในโหมด {c.get('d1_trend')} ขณะที่ราคาปัจจุบัน (${cur:,.2f}) {ema_pos_str}\n"
            f"2. โมเมนตัมและโซนสำคัญ: RSI(14)={rsi} ({conf.get('rsi_regime')}), MACD={conf.get('macd_momentum')} (Hist: {macd.get('histogram', 0)}), "
            f"BB %B={bb.get('bb_pos')} (กรอบ ${bb.get('bb_lower', sup):,.2f}-${bb.get('bb_upper', res):,.2f}){squeeze_note} "
            f"แนวรับสำคัญ ${sup:,.2f} (Fib 61.8%: ${fib.get('fib_618')}) และแนวต้าน ${res:,.2f} (Fib 38.2%: ${fib.get('fib_382')})\n"
            f"3. แผนเข้าเทรดตามค่า ATR & S/R Pivots: คะแนน Confluence รวม {score:+d}/100 (Bull {conf.get('bull_confluence_count')} vs Bear {conf.get('bear_confluence_count')}) "
            f"แนะนำ '{c.get('bias')}' Entry ${c.get('suggested_entry'):,.2f} | SL ${c.get('suggested_sl'):,.2f} | TP1 ${c.get('suggested_tp'):,.2f} (R:R 1:{c.get('rr_expected')})"
        )
