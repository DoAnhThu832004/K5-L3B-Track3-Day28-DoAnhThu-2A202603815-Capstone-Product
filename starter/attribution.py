"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    chk = trace["checker"]
    if chk.get("read_from", "state") != "state" and chk.get("state_pass", chk["pass"]) != chk["pass"]:
        return "CHECKER"
    if chk["pass"]:
        return None
    gold, steps = trace["gold"], trace["steps"]
    slots = gold["slots"]
    voice, receipt, know, mem, decision = (steps.get(k) for k in
                                           ("voice", "receipt", "knowledge", "memory", "decision"))
    if not voice or not receipt or voice.get("order_id") != slots["voice_order_id"] \
            or receipt.get("order_id") != slots["receipt_order_id"] \
            or normalize_date(receipt.get("delivered_date")) != slots["delivered_date"]:
        return "SENSE"
    day = receipt.get("delivered_date")
    if day is not None and not re.match(DATE_PATTERN, day):
        return "CONTRACT"
    if not know or know.get("policy_id") != gold["policy_id"] or not mem \
            or (gold["outcome"] != "ASK_BACK" and mem.get("prior_comp") != gold["prior_comp"]):
        return "KNOW"
    if not decision or decision.get("outcome") != gold["outcome"] or decision.get("amount") != gold["amount"]:
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {label: counts[label] for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    live = [label for label, n in table.items() if n > 0]
    return min(live, key=lambda label: (-table[label] / fix_cost[label], label), default=None)


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, Counter] = {}
    for t in traces:
        label = tag_failure(t)
        if label:
            out.setdefault(t["kind"], Counter())[label] += 1
    return {kind: dict(c) for kind, c in out.items()}
