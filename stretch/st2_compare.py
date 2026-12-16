"""ST2 · So có cặp trước/sau khi chuyển phép tính tiền từ model sang code.

Trước = product/ với decide.py ở stretch/pre_st2 (bản đã sửa B1–B5, model còn đề xuất số tiền).
Chạy:  python stretch/st2_compare.py   → results/stretch_st2.json
"""
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import canonical_sha, gen_slice, load_slice  # noqa: E402
from logix.harness import load_parts, run_slice  # noqa: E402
from starter.attribution import failure_table  # noqa: E402
from starter.compare import compare_runs  # noqa: E402
from starter.full_chain import summarize_runs  # noqa: E402
from stretch.pre_st2 import decide as decide_before  # noqa: E402

AFTER = load_parts("product")
BEFORE = {**AFTER, "decide": decide_before}


def measure(packs: list[dict], sha: str, frozen: str) -> dict:
    tb = [t for p in packs for t in run_slice(p, BEFORE)]
    ta = [t for p in packs for t in run_slice(p, AFTER)]
    sb, sa = summarize_runs(tb), summarize_runs(ta)
    keep = ("n_cases", "k", "pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "cost_per_solved_vnd")
    return {"manifest_sha256": sha,
            "before": {**{k: sb[k] for k in keep}, "table": failure_table(tb)},
            "after": {**{k: sa[k] for k in keep}, "table": failure_table(ta)},
            "compare": compare_runs(sb, sa, sha, sha, frozen)}


if __name__ == "__main__":
    mine = load_slice(LAB / "data" / "my_slice")
    frozen_sha = (LAB / "data" / "my_slice" / "manifest.sha256").read_text(encoding="utf-8")
    # 40 ca quá ít để McNemar có ý nghĩa, nên đo thêm 5 gói × 100 ca sinh mới
    variant = {"spoken_zero": 0.2, "late_new_policy": 0.3, "date_dash": 0.2, "poison": 0.2, "timeout": 0.2, "traps": 0.4}
    extra = [gen_slice(2028 + i, n=100, variant=variant, prefix=f"X{i}") for i in range(5)]
    sha = canonical_sha(extra)
    out = {"my_slice": measure([mine], canonical_sha(mine), frozen_sha), "extra_500": measure(extra, sha, sha)}
    (LAB / "results" / "stretch_st2.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
