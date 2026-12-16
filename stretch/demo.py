"""Chạy live một ca của slice trên bản v0 và bản hiện tại. Dùng: python stretch/demo.py C-029 [seed]"""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_case  # noqa: E402

pack = load_slice(LAB / "data" / "my_slice")
case = next(c for c in pack["cases"] if c["case_id"] == sys.argv[1])
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11
print("Khách nói :", case["voice"]["transcript"])
print("Ảnh phiếu :", " | ".join(b["text"] for b in case["receipt"]["blocks"]))
for name, package in (("BẢN v0", "baseline.product_v0"), ("BẢN HIỆN TẠI", "product")):
    t = run_case(case, pack["world"], seed, load_parts(package))
    s = t["steps"]
    print(f"\n{name}")
    print("  nghe      :", s["voice"]["order_id"], "| bằng chứng:", s["voice"]["evidence"])
    print("  ảnh       :", s["receipt"]["order_id"], s["receipt"]["delivered_date"])
    print("  điều khoản:", s["knowledge"]["policy_id"])
    for n in s["memory"]["notes"]:
        print("  ghi chú   :", n["text"])
    print("  quyết định:", s["decision"]["outcome"], s["decision"]["amount"], s["decision"]["reason"])
    print("  máy chủ   :", [(k["ticket_id"], k["amount"], k["status"]) for k in t["final_state"]["tickets"]] or "không có phiếu")
    print("  checker   :", "ĐẠT" if t["checker"]["pass"] else "TRƯỢT " + "; ".join(t["checker"]["reasons"]))
