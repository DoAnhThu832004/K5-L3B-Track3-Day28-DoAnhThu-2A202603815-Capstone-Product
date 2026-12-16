# Phần mở rộng

## ST2 · Code tính tiền, model chỉ diễn giải

**Đổi gì.** Trước ST2, `decide.py` lấy `min(đề xuất của model, trần)`. Trần chặn số quá lớn, không chặn được số quá nhỏ khi model quên phần phần trăm. Sau ST2, số tiền là `entitlement(...) − đã bồi thường`, do code tính. Model vẫn được gọi; đề xuất của nó nằm trong trace kèm cờ `agrees_with_code`.

**So có cặp** (`python stretch/st2_compare.py` → `results/stretch_st2.json`; bản trước nằm ở `stretch/pre_st2/decide.py`):

| | Slice `6c088721`, 40 ca × 3 | 500 ca sinh mới × 3 |
|---|---|---|
| pass^3 trước [CI 95%] | 0,925 [0,801; 0,974] | 0,870 [0,838; 0,897] |
| pass^3 sau [CI 95%] | 1,00 [0,912; 1,00] | 1,00 [0,992; 1,00] |
| Lượt DECIDE trước → sau | 3 → 0 | 71 → 0 |
| fixed / broken | 3 / 0 | 65 / 0 |
| McNemar p | 0,25 | < 0,000001 |
| `cost_per_solved_vnd` | 5,699 → 5,556 | 6,217 → 5,922 |

Riêng 40 ca thì chưa đủ để kết luận (p = 0,25), nên mới đo thêm 500 ca. Chi phí mỗi lượt gọi không đổi; chi phí trên mỗi lượt đạt giảm vì nhiều lượt đạt hơn.

**Khi nào để model quyết số.** Không nên khi số đó tính được từ điều khoản và sổ cái như ở đây: code đúng mọi lượt và kiểm toán được. Model hợp với phần không viết được thành công thức, ví dụ ước lượng mức hư hỏng từ mô tả; khi đó vẫn cần trần, sàn và người duyệt.

## ST1

Chưa làm: cần sản phẩm capstone thật, trong repo này không có.
