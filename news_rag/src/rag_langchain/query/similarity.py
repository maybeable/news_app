import math
import re
import unicodedata
from collections.abc import Sequence


# 保守匹配新闻中常见的时间、数量、比较和排除条件。
# 顺序也参与比较，避免把两个不同月份或数值对调。
_TIME_UNIT = r"年[初底末]?|个?月[初底末]?|季度|日|天|周"
_QUANTITY_UNIT = r"个百分点|%|(?:万亿|万|亿)?(?:美元|欧元|元|吨|人|家|个)|万亿|万|亿"
_CONDITION = re.compile(
    r"[今去明]年[初底末]?|[本上下]月[初底末]?|[上下]半年|年[初底末]"
    r"|不超过|不少于|不低于|不高于|超过|低于|高于|至少|至多|以上|以下|[<>]=?|[≤≥]"
    r"|不包括|不包含|不含|不计|排除|除外|未达到|未达|没有|未曾|禁止"
    r"|(?:前|近|过去|第)?[零〇一二两三四五六七八九十百千万亿]{1,16}"
    rf"(?:{_TIME_UNIT}|{_QUANTITY_UNIT})"
    r"|(?:前|近|过去|第)?[+-]?\d+(?:,\d{3})*(?:\.\d+)?"
    rf"(?:{_TIME_UNIT}|{_QUANTITY_UNIT})?"
)


def has_consistent_conditions(query: str, hyde_text: str) -> bool:
    """对比规则覆盖的显式约束，忽略全半角和空白差异。"""

    def conditions(text: str) -> list[str]:
        normalized = unicodedata.normalize("NFKC", text)
        return _CONDITION.findall("".join(normalized.split()))

    return conditions(query) == conditions(hyde_text)


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    """计算余弦相似度，拒绝维度不匹配、零向量及非有限值。"""
    if len(left) != len(right):
        raise ValueError("向量维度不一致。")
    norm = math.hypot(*left) * math.hypot(*right)
    if not norm or not math.isfinite(norm):
        raise ValueError("向量长度无效。")
    return max(-1.0, min(1.0, math.sumprod(left, right) / norm))
