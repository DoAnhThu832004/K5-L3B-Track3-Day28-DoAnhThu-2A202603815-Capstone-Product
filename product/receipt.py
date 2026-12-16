"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

# Neo ở đầu khối: chữ chèn giữa một ghi chú không được giả làm trường của phiếu.
_ID = re.compile(r"\s*Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"\s*Ngày giao:\s*(\S+)")
_DATE_FORMATS = ("%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y-%m-%d")


def _to_iso(raw: str) -> str | None:
    """Ngày ISO, hoặc None nếu không chắc. Không trả chuỗi gốc: phần sau so ngày theo thứ tự chữ."""
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md). """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [b["text"] for b in blocks], "ask_back": False}
    for b in blocks:
        m = _ID.match(b["text"])
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), list(b["bbox"])
        d = _DATE.match(b["text"])
        if d and out["delivered_date"] is None:
            value = _to_iso(d.group(1))
            if value is not None:
                out["delivered_date"], out["date_bbox"] = value, list(b["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out
