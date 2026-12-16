"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    by: dict[str, list[bool]] = defaultdict(list)
    for t in traces:
        by[t["case_id"]].append(bool(t["checker"]["pass"]))
    return dict(by)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    runs = [ok for v in by_case.values() for ok in v]
    return sum(runs) / len(runs) if runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(all(v) for v in by_case.values()) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return 0.0, 1.0
    p, z2 = successes / n, z * z
    denom = 1 + z2 / n
    center = (p + z2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    rank = max(1, math.ceil(q * len(values) / 100))      # nhân trước, chia sau để tránh sai số q/100
    return float(sorted(values)[rank - 1])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by = runs_by_case(traces)
    solved_cases = sum(all(v) for v in by.values())
    total_cost = sum(t["cost_vnd"] for t in traces)
    latency = [t["latency_ms"] for t in traces]
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        sub = runs_by_case([t for t in traces if t["kind"] == kind])
        by_kind[kind] = {"cases": len(sub), "pass_hat_k": round(pass_hat_k(sub), 4)}
    return {
        "n_cases": len(by),
        "k": max((len(v) for v in by.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by), 4),
        "pass_hat_k": round(pass_hat_k(by), 4),
        # n là số CA: ba lượt của cùng một ca không độc lập
        "pass_hat_k_ci95": [round(x, 4) for x in wilson_interval(solved_cases, len(by))],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, sum(map(sum, by.values()))), 4),
        "latency_p50_ms": percentile(latency, 50),
        "latency_p95_ms": percentile(latency, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": {cid: all(by[cid]) for cid in sorted(by)},
    }
