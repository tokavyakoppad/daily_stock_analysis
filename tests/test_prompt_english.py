import pytest

from src.prompt_english import to_english, translate_trend_for_prompt


@pytest.mark.parametrize("text", [
    "✅ 多头排列，顺势做多",
    "⚠️ 强势空头，不宜做多",
    "❌ 乖离率过高(7.2%>5.0%)，严禁追高！",
    " RSI中性(57.2)，震荡整理中",
    "盘中同期放量上涨，多头力量强劲（盘中同期口径，相对过去5日同期均量 1.80 倍）",
])
def test_engine_text_is_translated(text):
    assert not any("\u4e00" <= ch <= "\u9fff" for ch in to_english(text))


def test_unknown_text_and_input_are_preserved():
    source = {"trend_status": "盘整", "signal_reasons": ["custom note"]}
    out = translate_trend_for_prompt(source)
    assert out == {"trend_status": "Consolidating", "signal_reasons": ["custom note"]}
    assert source["trend_status"] == "盘整"
