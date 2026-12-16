"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date


def _is_iso(day) -> bool:
    try:
        return date.fromisoformat(day).isoformat() == day
    except (TypeError, ValueError):
        return False


def _in_force(p: dict, day: str) -> bool:
    """Có hiệu lực cần HAI mốc, tính cả hai ngày đầu mút. Bản nháp không bao giờ có hiệu lực."""
    return (p["source"] == "policy_db" and not p["policy_id"].endswith("-DRAFT")
            and p["valid_from"] <= day and (p["valid_to"] is None or day <= p["valid_to"]))


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    if not _is_iso(day):                       # so chuỗi chỉ đúng khi ngày ở dạng ISO
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không ở dạng ISO"}
    live = [p for p in policies if _in_force(p, day)]
    if not live:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    return {**max(live, key=lambda p: p["valid_from"]), "abstain": False}   # không phụ thuộc thứ tự danh sách
