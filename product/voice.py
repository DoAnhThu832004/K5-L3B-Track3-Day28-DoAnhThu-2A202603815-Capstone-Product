"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}      # "không" KHÔNG phải từ đệm: trong mã đơn nó là số 0
_WRITTEN = re.compile(r"\bdh[\s\-]?(\d+)\b", re.I)
_SPOKEN = re.compile(r"đê hát\b", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")
_RETRACT = re.compile(r"(?:à|ừ|ờ)\s+không(?:\s*[,.]|\s+phải|\s+nhầm)", re.I)     # "à không, ..." là rút lại lời


def _spoken_digits(transcript: str, start: int) -> tuple[str, int]:
    """Đọc tối đa 3 chữ số sau "đê hát". Trả (chữ số đọc được, vị trí kết thúc)."""
    digits, end = "", start
    for tok in _TOKEN.finditer(transcript, start):
        word = tok.group(0).lower()
        if _RETRACT.match(transcript, tok.start()):
            break
        if word in WORD2DIGIT:
            digits += WORD2DIGIT[word]
        elif word.isascii() and word.isdigit():
            digits += word
        elif word in FILLERS:
            continue
        else:
            break
        end = tok.end()
        if len(digits) >= 3:
            break
    return digits, end


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách nói nhiều mã trong một cuộc gọi thì lấy mã nói SAU CÙNG. Mã sau cùng không đủ đúng 3 chữ số
    thì hỏi lại, không quay về mã mà khách vừa bỏ.
    """
    mentions = [(m.start(), m.end(), m.group(1), 0.95) for m in _WRITTEN.finditer(transcript)]
    for m in _SPOKEN.finditer(transcript):
        digits, end = _spoken_digits(transcript, m.end())
        if digits:
            mentions.append((m.start(), end, digits, 0.8))
    if mentions:
        start, end, digits, confidence = max(mentions)
        if len(digits) == 3:
            return {"order_id": f"DH-{digits}", "confidence": confidence,
                    "evidence": transcript[start:end], "ask_back": False}
    return {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
