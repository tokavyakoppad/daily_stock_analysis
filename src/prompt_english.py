"""English rendering of technical-engine text for the LLM prompt.

StockTrendAnalyzer emits Chinese labels that other code matches on, so they are
translated only here, at the prompt boundary.
"""
import re
from typing import Any, Dict

from src.report_language import localize_volume_status

_EXACT = {
    "强势多头": "Strong uptrend", "多头排列": "Uptrend", "弱势多头": "Weak uptrend",
    "盘整": "Consolidating", "弱势空头": "Weak downtrend", "空头排列": "Downtrend",
    "强势空头": "Strong downtrend",
    "放量上涨": "Rising on heavy volume", "放量下跌": "Falling on heavy volume",
    "放量平盘": "Flat on heavy volume", "显著放量": "Volume surge",
    "缩量上涨": "Rising on light volume", "缩量回调": "Pullback on light volume",
    "缩量平盘": "Flat on light volume", "显著缩量": "Volume dried up",
    "量能正常": "Normal volume", "盘中量能无法判断": "Intraday volume cannot be judged",
    "强烈买入": "Strong buy", "买入": "Buy", "持有": "Hold", "观望": "Watch",
    "卖出": "Sell", "强烈卖出": "Strong sell",
    "超买": "Overbought", "强势买入": "Strong", "中性": "Neutral", "弱势": "Weak", "超卖": "Oversold",
    "零轴上金叉": "Golden cross above zero", "金叉": "Golden cross", "多头": "Bullish",
    "上穿零轴": "Crossed above zero", "下穿零轴": "Crossed below zero",
    "空头": "Bearish", "死叉": "Death cross",
    "强势多头排列，均线发散上行": "Strong uptrend: moving averages fanning upward",
    "多头排列 MA5>MA10>MA20": "Uptrend: MA5>MA10>MA20",
    "弱势多头，MA5>MA10 但 MA10≤MA20": "Weak uptrend: MA5>MA10 but MA10<=MA20",
    "强势空头排列，均线发散下行": "Strong downtrend: moving averages fanning downward",
    "空头排列 MA5<MA10<MA20": "Downtrend: MA5<MA10<MA20",
    "弱势空头，MA5<MA10 但 MA10≥MA20": "Weak downtrend: MA5<MA10 but MA10>=MA20",
    "均线缠绕，趋势不明": "Moving averages tangled, no clear trend",
    "数据不足": "Insufficient data", "数据不足，无法完成分析": "Insufficient data for analysis",
    "成交量数据无法核实": "Volume data cannot be verified", "量比暂无数据": "Volume ratio unavailable",
    "显著放量，前收盘价未核实": "Volume surge; previous close not verified",
    "显著缩量，前收盘价未核实": "Volume dried up; previous close not verified",
    "放量上涨，多头力量强劲": "Rising on heavy volume, strong buying",
    "放量下跌，注意风险": "Falling on heavy volume, watch the risk",
    "放量平盘，多空分歧明显": "Flat on heavy volume, buyers and sellers disagree",
    "缩量上涨，上攻动能不足": "Rising on light volume, weak momentum",
    "缩量回调，洗盘特征明显（好）": "Pullback on light volume, consistent with a shakeout",
    "缩量平盘，市场观望为主": "Flat on light volume, market waiting",
    "⭐ 零轴上金叉，强烈买入信号！": "MACD golden cross above zero (bullish)",
    "⚡ DIF上穿零轴，趋势转强": "DIF crossed above zero, trend strengthening",
    "✅ 金叉，趋势向上": "MACD golden cross, trend up",
    "❌ 死叉，趋势向下": "MACD death cross, trend down",
    "⚠️ DIF下穿零轴，趋势转弱": "DIF crossed below zero, trend weakening",
    "✓ 多头排列，持续上涨": "MACD bullish, DIF and DEA above zero",
    "⚠ 空头排列，持续下跌": "MACD bearish, DIF and DEA below zero",
    "MACD 中性区域": "MACD neutral",
    "✅ 缩量回调，主力洗盘": "Pullback on light volume",
    "⚠️ 放量下跌，注意风险": "Falling on heavy volume, watch the risk",
    "✅ MA5支撑有效": "MA5 support holding", "✅ MA10支撑有效": "MA10 support holding",
    "盘中量能无法判断（当前为未完成日线且缺少可对齐的历史同期分钟数据）":
        "Today's bar is incomplete and no same-time intraday baseline is available",
    # quote rows built by the pipeline
    "多头排列 📈": "Uptrend alignment 📈", "空头排列 📉": "Downtrend alignment 📉",
    "短期向好 🔼": "Short-term improving 🔼", "短期走弱 🔽": "Short-term weakening 🔽",
    "震荡整理 ↔️": "Range-bound ↔️",
    "极度萎缩": "Very thin", "明显萎缩": "Thin", "正常": "Normal",
    "温和放量": "Moderately heavy", "明显放量": "Heavy", "巨量": "Extreme",
}

_PREFIX = r"^[✅⚠️❌⚡⭐✓\s]+"
# Engine reasons may carry an extra marker, so also match without any.
_EXACT.update({re.sub(_PREFIX, "", key): value for key, value in list(_EXACT.items())})

_N = r"(-?[\d.]+)"
_PATTERNS = [(re.compile(p), r) for p, r in [
    (rf"RSI超买\({_N}>70\)，短期回调风险高", r"RSI overbought (\1>70), high pullback risk"),
    (rf"RSI强势\({_N}\)，多头力量充足", r"RSI strong (\1)"),
    (rf"RSI中性\({_N}\)，震荡整理中", r"RSI neutral (\1)"),
    (rf"RSI弱势\({_N}\)，关注反弹", r"RSI weak (\1), watch for a rebound"),
    (rf"RSI超卖\({_N}<30\)，反弹机会大", r"RSI oversold (\1<30)"),
    (rf"价格略低于MA5\({_N}%\)，回踩买点", r"Price slightly below MA5 (\1%), pullback entry"),
    (rf"价格回踩MA5\({_N}%\)，观察支撑", r"Price pulled back to MA5 (\1%), watch support"),
    (rf"乖离率过大\({_N}%\)，可能破位", r"Far below MA5 (\1%), possible breakdown"),
    (rf"价格贴近MA5\({_N}%\)，介入好时机", r"Price close to MA5 (\1%), favourable entry"),
    (rf"价格略高于MA5\({_N}%\)，可小仓介入", r"Price slightly above MA5 (\1%), small position only"),
    (rf"乖离率过高\({_N}%>{_N}%\)，严禁追高！", r"Too far above MA5 (\1%>\2%), do not chase"),
    (rf"强势趋势中乖离率偏高\({_N}%\)，可轻仓追踪", r"Extended within a strong trend (\1%), light position only"),
]]


def to_english(text: Any) -> Any:
    """Translate one engine string; unrecognised text is returned unchanged."""
    if not isinstance(text, str):
        return text
    raw = text.strip()
    if raw in _EXACT:
        return _EXACT[raw]
    body = re.sub(_PREFIX, "", raw)
    if body in _EXACT:
        return _EXACT[body]
    for pattern, repl in _PATTERNS:
        if pattern.fullmatch(body):
            return pattern.sub(repl, body)
    # "<trend status>，顺势做多 / 不宜做多"
    for suffix, meaning in (("，顺势做多", "trade with the trend"), ("，不宜做多", "avoid long entries")):
        if body.endswith(suffix):
            return f"{to_english(body[:-len(suffix)])}: {meaning}"
    # "盘中同期量比(window)，<volume status>"
    match = re.fullmatch(r"盘中同期量比(?:\((.*)\))?，(.+)", body)
    if match:
        window = f" ({match[1]})" if match[1] else ""
        return f"Same-time intraday volume ratio{window}: {to_english(match[2])}"
    # stale or unverified quote notes wrapping another description
    match = re.fullmatch(r"历史回退报价\((.+?)，非当前交易日 (.+?)\)，(.*)", body)
    if match:
        return f"Fallback quote from {match[1]}, not the current session {match[2]}: {to_english(match[3])}"
    match = re.fullmatch(r"报价日期未核实（原始行情源口径），(.*)", body)
    if match:
        return f"Quote date unverified (as reported by the source): {to_english(match[1])}"
    # "盘中同期<volume sentence>（window note）"
    if body.startswith("盘中同期"):
        sentence = body[4:].split("（盘中同期")[0]
        english = to_english(sentence)
        if english != sentence:
            return f"{english} (same-time intraday basis)"
    return text


def translate_trend_for_prompt(trend: Dict[str, Any]) -> Dict[str, Any]:
    """Return a copy of the prompt trend mapping with engine text in English."""
    out = dict(trend)
    for key in ("trend_status", "ma_alignment", "volume_trend",
                "buy_signal", "rsi_status", "macd_status"):
        if key in out:
            out[key] = to_english(out[key])
    if out.get("volume_status"):
        # reuse the report's existing English volume labels
        out["volume_status"] = localize_volume_status(out["volume_status"], "en")
    for key in ("signal_reasons", "risk_factors"):
        if out.get(key):
            out[key] = [to_english(item) for item in out[key]]
    return out
