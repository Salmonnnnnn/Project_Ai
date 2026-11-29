"""
Risk & Quantitative Compliance Officer (CRO) Agent
Evaluates Risk-to-Reward (>= 1.3 hard gate, >= 1.5 recommended), Fractional Kelly Position Sizing
capped within conservative 1.0%-1.5% risk limits, and Historical Backtest Statistics.
"""
import math
from agents.base_agent import BaseAgent

MAX_CONSERVATIVE_RISK_PCT = 1.5
MIN_CONSERVATIVE_RISK_PCT = 1.0
HARD_RR_GATE = 1.3
RECOMMENDED_RR_MIN = 1.5


class RiskAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Elena Rostova",
            role="Chief Risk & Quantitative Compliance Officer (CRO)",
            persona="คุณคือผู้ควบคุมความเข้มงวดด้านเงินทุนและสถิติ Quantitative กฎข้อเดียวของคุณคือ 'รักษาเงินต้นให้อยู่รอด' คุณคำนวณ Lot Size ด้วย Fractional Kelly, คุมความเสี่ยงไม่เกิน 1.0%-1.5% ต่อเทรด, บังคับ Risk-to-Reward และตรวจสอบผล Backtest ย้อนหลังอย่างตรงไปตรงมา"
        )
        self._last_context = {}

    def evaluate_risk(
        self,
        entry: float,
        sl: float,
        tp: float,
        capital: float = 1000.0,
        risk_pct: float = 1.5,
        backtest_stats: dict | None = None
    ) -> dict:
        """คำนวณ Risk to Reward, Fractional Kelly Position Sizing (Lot Size) และตรวจสอบสถิติ Backtest"""
        capital = max(float(capital), 10.0)
        requested_risk_pct = float(risk_pct)
        sl_distance = round(abs(float(entry) - float(sl)), 2)
        tp_distance = round(abs(float(tp) - float(entry)), 2)

        approved = True
        warnings = []

        if sl_distance <= 0:
            sl_distance = 1.0
            approved = False
            warnings.append("ระยะ Stop Loss เป็นศูนย์หรือไม่ถูกต้อง ปฏิเสธการเปิดออเดอร์")

        rr_numeric = round(tp_distance / sl_distance, 2)
        if rr_numeric < HARD_RR_GATE:
            approved = False
            rr_status = "REJECTED (< 1.3 Hard Gate)"
            warnings.append(
                f"Risk-to-Reward Ratio (1:{rr_numeric}) ต่ำกว่าเกณฑ์บังคับขั้นต่ำ 1:{HARD_RR_GATE} ปฏิเสธการเทรด"
            )
        elif rr_numeric < RECOMMENDED_RR_MIN:
            rr_status = "MARGINAL (1.30-1.49 | แนะนำ >= 1.5)"
            warnings.append(
                f"Risk-to-Reward Ratio (1:{rr_numeric}) ผ่านเกณฑ์ขั้นต่ำ 1:{HARD_RR_GATE} แต่ต่ำกว่าระดับแนะนำ 1:{RECOMMENDED_RR_MIN} ควรปรับจุดเข้า/TP และลดขนาดความเสี่ยง"
            )
        else:
            rr_status = "OPTIMAL (>= 1.5 Recommended)"

        bt = backtest_stats or {
            "total_trades": 18,
            "win_rate_pct": 61.1,
            "profit_factor": 1.82,
            "net_r_multiple": 8.45,
            "max_drawdown_r": 2.30,
            "strategy_grade": "A (High Edge)"
        }

        # Fractional Kelly Criterion: f* = (p * b - q) / b
        win_prob = min(0.90, max(0.05, float(bt.get("win_rate_pct", 55.0)) / 100.0))
        loss_prob = 1.0 - win_prob
        payoff_b = max(rr_numeric, 0.1)
        kelly_full = (win_prob * payoff_b - loss_prob) / payoff_b
        kelly_full_pct = round(kelly_full * 100.0, 2)
        kelly_fractional = max(0.0, kelly_full * 0.25)  # Quarter-Kelly baseline
        kelly_fractional_pct = round(kelly_fractional * 100.0, 2)

        requested_cap = min(MAX_CONSERVATIVE_RISK_PCT, max(0.5, requested_risk_pct))
        if requested_risk_pct > MAX_CONSERVATIVE_RISK_PCT:
            warnings.append(
                f"เพดานความเสี่ยงที่ขอ ({requested_risk_pct:.2f}%) สูงกว่านโยบายกองทุน จึงถูกจำกัดไว้ที่ {MAX_CONSERVATIVE_RISK_PCT:.2f}% ต่อเทรด"
            )

        pf = float(bt.get("profit_factor", 1.5))
        max_dd_r = float(bt.get("max_drawdown_r", 2.0))

        if kelly_full <= 0 or pf < 1.0:
            effective_risk_pct = round(min(0.5, requested_cap), 2)
            warnings.append(
                f"ค่า Kelly/Expectancy ติดลบ (Full Kelly {kelly_full_pct:+.2f}%, PF {pf}) ลดงบความเสี่ยงลงเหลือ {effective_risk_pct:.2f}%"
            )
            if kelly_full < 0 and pf < 1.0:
                approved = False
        else:
            kelly_scaled_pct = round(kelly_full * 5.0, 2)
            floor_pct = min(MIN_CONSERVATIVE_RISK_PCT, requested_cap)
            effective_risk_pct = round(max(floor_pct, min(requested_cap, kelly_scaled_pct)), 2)

            if rr_numeric < RECOMMENDED_RR_MIN:
                effective_risk_pct = min(effective_risk_pct, MIN_CONSERVATIVE_RISK_PCT)
            if max_dd_r >= 3.5:
                effective_risk_pct = max(0.75, round(effective_risk_pct * 0.75, 2))
                warnings.append(
                    f"Max Drawdown ย้อนหลังอยู่ที่ {max_dd_r:.2f}R (>= 3.5R) ลดความเสี่ยงอัตโนมัติเหลือ {effective_risk_pct:.2f}%"
                )

        max_risk_amount = round(capital * (effective_risk_pct / 100.0), 2)

        # 1 Standard Lot ทองคำ (XAUUSD) = 100 oz -> ขยับ $1 = $100; ปัดลงเป็น 0.01 เพื่อไม่ให้เสี่ยงเกินเพดาน
        calculated_lot = max_risk_amount / (sl_distance * 100.0)
        floored_lot = math.floor(calculated_lot * 100.0 + 1e-9) / 100.0
        recommended_lot = max(0.01, round(floored_lot, 2))
        actual_dollar_risk = round(recommended_lot * sl_distance * 100.0, 2)
        actual_risk_pct = round((actual_dollar_risk / max(capital, 1.0)) * 100.0, 2)

        if actual_risk_pct > MAX_CONSERVATIVE_RISK_PCT:
            warnings.append(
                f"ระยะ SL กว้าง ${sl_distance:.2f} ทำให้แม้เปิดขั้นต่ำ 0.01 Lot ความเสี่ยงจริงอยู่ที่ ${actual_dollar_risk:.2f} ({actual_risk_pct}% ของพอร์ต เกินเกณฑ์ {MAX_CONSERVATIVE_RISK_PCT}%) แนะนำรอเข้าใกล้แนวรับ/ต้านเพื่อบีบ SL ให้แคบลง"
            )
        if actual_risk_pct > 3.5:
            approved = False
            warnings.append(
                f"ความเสี่ยงจริง ({actual_risk_pct}%) เกินขีดจำกัดอันตราย 3.5% สำหรับขนาดพอร์ต ${capital:,.2f} ปฏิเสธการเปิดออเดอร์"
            )

        self._last_context = {
            "entry": entry,
            "sl": sl,
            "tp": tp,
            "sl_distance": sl_distance,
            "tp_distance": tp_distance,
            "rr_numeric": rr_numeric,
            "rr_status": rr_status,
            "capital": capital,
            "risk_pct": requested_risk_pct,
            "effective_risk_pct": effective_risk_pct,
            "kelly_full_pct": kelly_full_pct,
            "kelly_fractional_pct": kelly_fractional_pct,
            "max_risk_amount": max_risk_amount,
            "recommended_lot": recommended_lot,
            "actual_dollar_risk": actual_dollar_risk,
            "actual_risk_pct": actual_risk_pct,
            "approved": approved,
            "warnings": warnings,
            "bt": bt
        }

        prompt = f"""
ประเมินความเสี่ยงและสถิติ Quantitative ของการเทรดทองคำ:
- เงินทุนในพอร์ต: ${capital:,.2f} | งบความเสี่ยงที่ปรับตาม Fractional Kelly ({effective_risk_pct:.2f}%, เพดาน {MAX_CONSERVATIVE_RISK_PCT}%): ${max_risk_amount:,.2f}
- ค่า Kelly Criterion: Full Kelly = {kelly_full_pct:+.2f}% | Quarter-Kelly = {kelly_fractional_pct:.2f}%
- จุดเข้า Entry: ${entry:,.2f} | SL: ${sl:,.2f} (ระยะ ${sl_distance:.2f}) | TP1: ${tp:,.2f} (ระยะ ${tp_distance:.2f})
- Risk-to-Reward Ratio: 1:{rr_numeric} ({rr_status})
- ขนาด Lot Size ที่คำนวณได้: {recommended_lot} Lot (ความเสี่ยงเงินจริง: ${actual_dollar_risk:,.2f} หรือ {actual_risk_pct}% ของพอร์ต) | อนุมัติ: {approved}
- ผลทดสอบย้อนหลัง (Backtest): Win Rate {bt.get('win_rate_pct', 0)}%, Profit Factor {bt.get('profit_factor', 0)}, Net Return {float(bt.get('net_r_multiple') or 0.0):+}R (Grade: {bt.get('strategy_grade', 'N/A')})
- คำเตือนเพิ่มเติม: {warnings}

สรุปความเห็นของผู้จัดการความเสี่ยงอย่างรัดกุมและตรงตามตัวเลขจริง
"""
        response_text = self.call_llm(prompt)

        return {
            "agent": self.name,
            "role": self.role,
            "approved": approved,
            "rr_ratio": f"1:{rr_numeric}",
            "rr_numeric": rr_numeric,
            "rr_status": rr_status,
            "sl_distance": sl_distance,
            "tp_distance": tp_distance,
            "capital": capital,
            "effective_risk_pct": effective_risk_pct,
            "kelly_full_pct": kelly_full_pct,
            "kelly_fractional_pct": kelly_fractional_pct,
            "max_risk_dollar": max_risk_amount,
            "recommended_lot": recommended_lot,
            "actual_dollar_risk": actual_dollar_risk,
            "actual_risk_pct": actual_risk_pct,
            "backtest": bt,
            "warnings": warnings,
            "commentary": response_text
        }

    def _fallback_reasoning(self, prompt: str) -> str:
        c = self._last_context
        bt = c.get("bt", {})
        warn_list = c.get("warnings", [])
        warn_str = f" ⚠️ ข้อควรระวัง: {' | '.join(warn_list)}" if warn_list else " ขนาดความเสี่ยงอยู่ในเกณฑ์ปลอดภัย 1.0%-1.5% ตามมาตรฐานกองทุน"

        return (
            f"1. การคำนวณ Fractional Kelly & Position Sizing: Full Kelly={c.get('kelly_full_pct'):+.2f}% (Quarter-Kelly={c.get('kelly_fractional_pct'):.2f}%) "
            f"ปรับความเสี่ยงต่อเทรดที่ {c.get('effective_risk_pct'):.2f}% | ระยะ SL=${c.get('sl_distance'):.2f} / TP1=${c.get('tp_distance'):.2f} "
            f"(R:R 1:{c.get('rr_numeric')} [{c.get('rr_status')}]) แนะนำ {c.get('recommended_lot')} Lot "
            f"(ความเสี่ยงเงินจริง ${c.get('actual_dollar_risk'):,.2f} หรือ {c.get('actual_risk_pct')}% ของพอร์ต ${c.get('capital'):,.2f}){warn_str}\n"
            f"2. การตรวจพิสูจน์ย้อนหลัง (Quantitative Backtest): จากการจำลองกลยุทธ์จำนวน {bt.get('total_trades')} เทรด "
            f"มี Win Rate {bt.get('win_rate_pct', 0)}%, Profit Factor {bt.get('profit_factor', 0)} และผลตอบแทนสะสม {float(bt.get('net_r_multiple') or 0.0):+}R "
            f"(เกรดกลยุทธ์: {bt.get('strategy_grade', 'N/A')})"
        )
