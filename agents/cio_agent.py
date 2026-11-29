"""
Chief Investment Officer (CIO) Agent - Confluence-Gated Weighted Consensus & Final Executive Decision
"""
from agents.base_agent import BaseAgent

CIO_DIRECTIONAL_THRESHOLD = 22.0


class CIOAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Arthur Pendelton",
            role="Chief Investment Officer (CIO) & Chairman of the Trading Committee",
            persona="คุณคือประธานคณะกรรมการการลงทุนและผู้นำสูงสุดของกองทุน คุณรับฟังการถกเถียงของทุกฝ่าย รวมคะแนนโหวตเชิงปริมาณแบบคัดกรอง Confluence และฟันธงแผนการเทรดทั้งแผนหลัก (Primary Plan พร้อมเงื่อนไขยืนยัน) และแผนสำรอง (Alternative Plan พร้อมจุดยกเลิกแผน) อย่างเด็ดขาด"
        )
        self._last_context = {}

    def _compute_confluence_consensus(
        self,
        ta_score: int,
        macro_score: int,
        debate_net: int,
        d1_trend: str,
        h1_trend: str,
        bt: dict,
        rr_numeric: float,
        risk_approved: bool
    ) -> tuple[float, bool, int, str]:
        """Compute confluence-weighted consensus score (-100..+100) and verify directional alignment."""
        base_score = (ta_score * 0.50) + (macro_score * 0.25) + (debate_net * 0.25)
        sign = 1 if base_score >= 0 else -1

        ta_aligned = (ta_score * sign) >= 18
        macro_aligned = (macro_score * sign) >= 10
        debate_aligned = (debate_net * sign) >= 8
        aligned_pillars = int(ta_aligned) + int(macro_aligned) + int(debate_aligned)

        ta_macro_conflict = (ta_score * macro_score < 0) and abs(ta_score) >= 20 and abs(macro_score) >= 20
        mtf_conflict = d1_trend in ("BULLISH", "BEARISH") and h1_trend in ("BULLISH", "BEARISH") and d1_trend != h1_trend
        d1_opposes = (sign > 0 and d1_trend == "BEARISH") or (sign < 0 and d1_trend == "BULLISH")

        conf_mult = 1.0
        if aligned_pillars == 3 and not mtf_conflict and not d1_opposes:
            conf_mult = 1.08
        if ta_macro_conflict:
            conf_mult *= 0.78
        if mtf_conflict or d1_opposes:
            conf_mult *= 0.85
        if float(bt.get("profit_factor", 1.5)) < 1.15:
            conf_mult *= 0.85
        if rr_numeric < 1.5:
            conf_mult *= 0.88

        weighted_score = round(max(-100.0, min(100.0, base_score * conf_mult)), 1)

        confluence_passed = (
            risk_approved
            and abs(weighted_score) > CIO_DIRECTIONAL_THRESHOLD
            and aligned_pillars >= 2
            and ta_aligned
            and (not d1_opposes or (abs(weighted_score) >= 35.0 and aligned_pillars == 3))
        )

        notes = [f"Aligned Pillars {aligned_pillars}/3 (TA={ta_score:+d}, Macro={macro_score:+d}, Debate={debate_net:+d})"]
        if ta_macro_conflict:
            notes.append("TA/Macro Conflict Damping")
        if mtf_conflict or d1_opposes:
            notes.append(f"MTF Friction (D1={d1_trend}/H1={h1_trend})")
        if rr_numeric < 1.5:
            notes.append(f"Marginal R:R (1:{rr_numeric})")
        confluence_summary = " | ".join(notes)

        return weighted_score, confluence_passed, aligned_pillars, confluence_summary

    def _build_primary_plan(
        self,
        action: str,
        order_type: str,
        is_long: bool,
        entry: float,
        sl: float,
        tp1: float,
        tp2: float,
        lot: float,
        rr_ratio: str,
        ema20: float,
        d1_trend: str,
        weighted_score: float,
        confluence_summary: str
    ) -> tuple[str, list[str]]:
        """Build Primary Plan with explicit execution & confirmation requirements."""
        if order_type == "WAIT_NO_TRADE":
            reqs = [
                "ห้ามเปิดออเดอร์ใหม่จนกว่า Risk-to-Reward จะปรับตัว >= 1:1.5 และความเสี่ยงต่อพอร์ตไม่เกิน 1.5%",
                f"รอโครงสร้างราคาสรุปทิศทางชัดเจนรอบ D1 ({d1_trend}) และ H1 EMA20 (${ema20:,.2f})"
            ]
            plan = f"งดเข้าเทรดชั่วคราว ({action}) — เงื่อนไขยืนยัน: {'; '.join(reqs)}"
            return plan, reqs

        dir_thai = "ฝั่งซื้อ (Long)" if is_long else "ฝั่งขาย (Short)"
        close_verb = "ปิดยืนเหนือ" if is_long else "ปิดต่ำกว่า"
        if order_type == "MARKET":
            reqs = [
                f"แท่งเทียน H1 {close_verb} H1 EMA20 (${ema20:,.2f}) ยืนยันโมเมนตัม {dir_thai} ร่วมกับ D1 ({d1_trend})",
                f"MACD Histogram ขยายตัวในทิศทางเดียวกับแผน และ R:R ผ่านเกณฑ์ ({rr_ratio})",
                f"แบ่งทำกำไร TP1 ที่ ${tp1:,.2f} แล้วเลื่อน SL บังหน้าทุน (${entry:,.2f}) ก่อนถือลุ้น TP2 ที่ ${tp2:,.2f}"
            ]
            plan = (
                f"เข้าเทรด {action} ขนาด {lot} Lot @ ${entry:,.2f} (SL ${sl:,.2f} | TP1 ${tp1:,.2f} | TP2 ${tp2:,.2f}) "
                f"— เงื่อนไขยืนยัน: {'; '.join(reqs)}"
            )
            return plan, reqs

        # PENDING_LIMIT disciplined plan (score within [-22, +22] or insufficient confluence)
        reject_candle = "แท่งเทียน H1 ปฏิเสธแนวรับ (Bullish Pin Bar / Engulfing)" if is_long else "แท่งเทียน H1 ปฏิเสธแนวต้าน (Bearish Pin Bar / Engulfing)"
        reqs = [
            f"คะแนนรวม ({weighted_score:+.1f}) ยังไม่ผ่านเกณฑ์ตลาดกระทิง/หมีสมบูรณ์ (|Score| > {int(CIO_DIRECTIONAL_THRESHOLD)} + Confluence) ห้ามเข้า Market Order ทันที",
            f"ตั้งคำสั่ง Pending Limit {dir_thai} รอรับที่ ${entry:,.2f} พร้อมยืนยันด้วย {reject_candle} และราคาไม่หลุด SL ${sl:,.2f}",
            f"ยกเลิก Pending Order อัตโนมัติหากราคาวิ่งแตะเป้าหมาย TP1 (${tp1:,.2f}) ก่อนกลับมาเกี่ยวออเดอร์ ({confluence_summary})"
        ]
        plan = (
            f"วางแผน {action} ขนาด {lot} Lot รอเกี่ยวที่ ${entry:,.2f} (SL ${sl:,.2f} | TP1 ${tp1:,.2f} | TP2 ${tp2:,.2f}) "
            f"— เงื่อนไขยืนยัน: {'; '.join(reqs)}"
        )
        return plan, reqs

    def _build_alternative_plan(
        self,
        is_long: bool,
        sl: float,
        support: float,
        resistance: float,
        trap_low: float,
        trap_high: float,
        risk_pct: float
    ) -> tuple[str, str]:
        """Build Alternative Plan with explicit price & structural Invalidation criteria."""
        struct_level = support if is_long else resistance
        trap_level = trap_low if is_long else trap_high
        break_dir = "หลุดต่ำกว่า" if is_long else "ทะลุยืนเหนือ"
        opp_dir = "ฝั่งขาย (Short)" if is_long else "ฝั่งซื้อ (Long)"

        invalidation_criteria = (
            f"แผนหลักถูกยกเลิกทันที (Invalidation) เมื่อแท่งเทียน H1 ปิดเต็มแท่ง{break_dir} Stop Loss ${sl:,.2f} "
            f"และทำลายแนวโครงสร้างสำคัญ ${struct_level:,.2f} (ระวังโซนกวาดสภาพคล่อง Stop Hunt บริเวณ ${trap_level:,.2f})"
        )
        alt_plan = (
            f"{invalidation_criteria} — แผนสำรอง: ปิดตัดขาดทุน/ยกเลิก Pending Order ทันทีเพื่อจำกัดความเสี่ยง <= {risk_pct:.2f}% "
            f"หยุดรอดู 1-2 แท่ง H1 และพิจารณาพลิกหน้าเล่นตามน้ำ{opp_dir} เมื่อราคาย่อ/ดีดกลับทดสอบแนว ${sl:,.2f} แล้วไม่ผ่าน"
        )
        return alt_plan, invalidation_criteria

    def formulate_verdict(
        self,
        ta_result: dict,
        macro_result: dict,
        debate_result: dict,
        risk_result: dict,
        market_data: dict
    ) -> dict:
        cur = float(market_data.get('current_price', 2685.0))
        ta_score = int(ta_result.get('score', 0))
        macro_score = int(macro_result.get('score', 0))
        bull_power = int(debate_result.get('bull_power', 50))
        bear_power = int(debate_result.get('bear_power', 50))
        debate_net = bull_power - bear_power
        bt = risk_result.get('backtest', {})
        rr_numeric = float(risk_result.get('rr_numeric', 1.8))
        risk_approved = bool(risk_result.get('approved', True))

        d1_trend = str(market_data.get('d1_trend', 'SIDEWAY')).upper()
        h1_trend = str(market_data.get('trend', 'SIDEWAY')).upper()
        ema20 = float(market_data.get('ema20', cur))
        support = float(market_data.get('support', cur - 20.0))
        resistance = float(market_data.get('resistance', cur + 20.0))
        atr_val = max(min(float(market_data.get('atr14', 10.0)), cur * 0.012), 4.0)
        fib = market_data.get('fib_levels') or {}

        weighted_score, confluence_passed, aligned_pillars, confluence_summary = self._compute_confluence_consensus(
            ta_score=ta_score,
            macro_score=macro_score,
            debate_net=debate_net,
            d1_trend=d1_trend,
            h1_trend=h1_trend,
            bt=bt,
            rr_numeric=rr_numeric,
            risk_approved=risk_approved
        )
        conviction_pct = int(min(95, max(50, round(50 + abs(weighted_score) * 0.42 + (aligned_pillars * 3)))))

        entry = round(float(ta_result.get('suggested_entry', cur)), 2)
        sl = round(float(ta_result.get('suggested_sl', entry - 15.0)), 2)
        tp1 = round(float(ta_result.get('suggested_tp', entry + 27.0)), 2)
        sl_dist = max(0.01, round(abs(entry - sl), 2))
        tp1_dist = max(0.01, round(abs(tp1 - entry), 2))

        is_long = (tp1 >= entry) if abs(weighted_score) < 5.0 else (weighted_score > 0)
        # Keep SL/TP orientation aligned with net CIO direction
        if is_long and tp1 < entry:
            sl = round(entry - sl_dist, 2)
            tp1 = round(entry + tp1_dist, 2)
        elif not is_long and tp1 > entry:
            sl = round(entry + sl_dist, 2)
            tp1 = round(entry - tp1_dist, 2)

        if not risk_approved:
            action = "WAIT / NO TRADE (Risk Parameters Unfavorable)"
            order_type = "WAIT_NO_TRADE"
        elif weighted_score > CIO_DIRECTIONAL_THRESHOLD and confluence_passed:
            action = "BUY (LONG)"
            order_type = "MARKET"
        elif weighted_score < -CIO_DIRECTIONAL_THRESHOLD and confluence_passed:
            action = "SELL (SHORT)"
            order_type = "MARKET"
        else:
            order_type = "PENDING_LIMIT"
            if is_long:
                action = "WAIT / PENDING LIMIT (LONG ON DIP)"
                if abs(entry - cur) < 0.05:
                    fib_500 = float(fib.get('fib_500') if fib.get('fib_500') is not None else cur)
                    dip_anchor = max(support + (0.35 * atr_val), min(cur - (0.35 * atr_val), ema20, fib_500))
                    entry = round(min(cur - (0.20 * atr_val), max(cur - (1.0 * atr_val), dip_anchor)), 2)
                    sl = round(entry - sl_dist, 2)
                    tp1 = round(entry + tp1_dist, 2)
            else:
                action = "WAIT / PENDING LIMIT (SHORT ON RALLY)"
                if abs(entry - cur) < 0.05:
                    fib_382 = float(fib.get('fib_382') if fib.get('fib_382') is not None else cur)
                    rally_anchor = min(resistance - (0.35 * atr_val), max(cur + (0.35 * atr_val), ema20, fib_382))
                    entry = round(max(cur + (0.20 * atr_val), min(cur + (1.0 * atr_val), rally_anchor)), 2)
                    sl = round(entry + sl_dist, 2)
                    tp1 = round(entry - tp1_dist, 2)

        tp2 = round(entry + (sl_dist * 2.8), 2) if is_long else round(entry - (sl_dist * 2.8), 2)
        lot = risk_result.get('recommended_lot', 0.01)
        rr_ratio = risk_result.get('rr_ratio', '1:1.8')
        eff_risk_pct = float(risk_result.get('effective_risk_pct', 1.5))

        primary_plan, confirmation_requirements = self._build_primary_plan(
            action=action,
            order_type=order_type,
            is_long=is_long,
            entry=entry,
            sl=sl,
            tp1=tp1,
            tp2=tp2,
            lot=lot,
            rr_ratio=rr_ratio,
            ema20=ema20,
            d1_trend=d1_trend,
            weighted_score=weighted_score,
            confluence_summary=confluence_summary
        )

        trap_low = float(
            debate_result.get('trap_zone_low')
            if debate_result.get('trap_zone_low') is not None
            else round(support - atr_val * 0.35, 2)
        )
        trap_high = float(
            debate_result.get('trap_zone_high')
            if debate_result.get('trap_zone_high') is not None
            else round(resistance + atr_val * 0.35, 2)
        )
        alt_plan, invalidation_criteria = self._build_alternative_plan(
            is_long=is_long,
            sl=sl,
            support=support,
            resistance=resistance,
            trap_low=trap_low,
            trap_high=trap_high,
            risk_pct=eff_risk_pct
        )

        self._last_context = {
            "cur": cur,
            "action": action,
            "order_type": order_type,
            "weighted_score": weighted_score,
            "conviction_pct": conviction_pct,
            "confluence_passed": confluence_passed,
            "confluence_summary": confluence_summary,
            "bull_power": bull_power,
            "bear_power": bear_power,
            "debate_winner": debate_result.get('debate_winner', ''),
            "entry": entry,
            "sl": sl,
            "tp1": tp1,
            "tp2": tp2,
            "lot": lot,
            "risk_dollar": risk_result.get('actual_dollar_risk', 15.0),
            "rr_ratio": rr_ratio,
            "bt": bt,
            "primary_plan": primary_plan,
            "confirmation_requirements": confirmation_requirements,
            "invalidation_criteria": invalidation_criteria,
            "alt_plan": alt_plan
        }

        prompt = f"""
คุณในฐานะ Chief Investment Officer (CIO) ได้รับฟังการประชุมคณะกรรมการ AI Investment Firm ครบทุกฝ่ายแล้ว:
- ราคาทองคำปัจจุบัน: ${cur:,.2f} (D1 Trend: {d1_trend}, H1 Trend: {h1_trend})
- คะแนนเทคนิค (TA Score): {ta_score:+d}/100 | คะแนนมหภาค (Macro Score): {macro_score:+d}/100
- ผลการดีเบต Bull vs Bear: Bull {bull_power}% vs Bear {bear_power}% ({debate_result.get('debate_winner')})
- การตรวจสอบ Confluence: {confluence_summary} (Confluence Gate Passed: {confluence_passed})
- ผล Backtest ย้อนหลัง: Win Rate {bt.get('win_rate_pct')}%, Profit Factor {bt.get('profit_factor')} ({bt.get('strategy_grade')})
- มติเอกฉันท์ถ่วงน้ำหนัก (Weighted Score): {weighted_score:+.1f} (ความเชื่อมั่น {conviction_pct}%) -> คำสั่ง: {action} [{order_type}]
- แผนเทรดหลัก (Primary Plan): {primary_plan}
- แผนสำรองและจุดยกเลิกแผน (Invalidation Plan): {alt_plan}

สรุปมติผู้บริหาร (Executive Summary) อย่างชัดเจน เด็ดขาด โดยระบุทั้งเงื่อนไขยืนยันในแผนหลักและจุดยกเลิกแผนในแผนสำรอง
"""
        verdict_commentary = self.call_llm(prompt)

        return {
            "cio_name": self.name,
            "action": action,
            "order_type": order_type,
            "weighted_score": weighted_score,
            "conviction_pct": conviction_pct,
            "confluence_passed": confluence_passed,
            "confluence_summary": confluence_summary,
            "bull_power": bull_power,
            "bear_power": bear_power,
            "final_entry": entry,
            "final_sl": sl,
            "final_tp1": tp1,
            "final_tp2": tp2,
            "recommended_lot": lot,
            "risk_dollar": risk_result.get('actual_dollar_risk', 15.0),
            "rr_ratio": rr_ratio,
            "primary_plan": primary_plan,
            "confirmation_requirements": confirmation_requirements,
            "invalidation_criteria": invalidation_criteria,
            "alternative_plan": alt_plan,
            "executive_summary": verdict_commentary
        }

    def _fallback_reasoning(self, prompt: str) -> str:
        c = self._last_context
        bt = c.get("bt", {})
        return (
            f"1. มติคณะกรรมการ (Weighted Score {c.get('weighted_score'):+.1f} | ความเชื่อมั่น {c.get('conviction_pct')}% | {c.get('confluence_summary')}): "
            f"ผลดีเบต Bull ({c.get('bull_power')}%) vs Bear ({c.get('bear_power')}%) มีมติชี้ขาดให้ดำเนินการ '{c.get('action')}'\n"
            f"2. แผนปฏิบัติการหลัก & เงื่อนไขยืนยัน (Primary Plan & Confirmation): {c.get('primary_plan')} "
            f"(Backtest Win Rate {bt.get('win_rate_pct')}%, Profit Factor {bt.get('profit_factor')})\n"
            f"3. แผนสำรอง & จุดยกเลิกแผน (Alternative Plan & Invalidation): {c.get('alt_plan')}"
        )
