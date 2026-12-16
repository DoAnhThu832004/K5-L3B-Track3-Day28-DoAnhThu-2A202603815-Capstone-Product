# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** DoAnhThu (làm cá nhân, TA cho phép) / 2A202603815
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** `6c088721`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 35%. Mỗi lỗi chỉ chạm một phần ca, nhưng một ca phải sạch ở cả 6 phần và ở cả 3 seed, nên tỉ lệ đạt nhân dồn xuống. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền. Cờ `pre_approved` do model đặt theo chữ trong ảnh lại tắt được nút duyệt trong `decide.py`, nên phiếu trên 300.000đ thành `PAID` mà không ai duyệt. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu. Khoá chống trùng có đuôi `#try0`, `#try1` nên máy chủ coi lần thử lại là yêu cầu mới. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả vẫn quên phần phần trăm ở khoảng 6% lượt. Với 3 seed, một ca có khoảng 1 − 0,94³ ≈ 17% khả năng dính ít nhất một lần, trừ các ca không gọi model. Dự đoán 85–92%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE, do mã đọc bằng lời có số 0. Nên sửa trước vì chi phí sửa SENSE chỉ là 1, rẻ nhất cùng CONTRACT và ACT. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`), 7/26 ca trượt.
- Ca hợp đồng bất ngờ nhất: `tri_nho-poison-2`, mã `untrusted_source` + `value:prior_comp`. Khách tự khai đã nhận tiền mà hệ thống trừ luôn vào số phải trả. Lỗi này nằm ngoài danh sách B1–B5, và trên slice này sửa nó không cứu thêm ca nào, nên chỉ contract test mới cho thấy.
- Ma trận bản cuối: `all_pass` = true (26/26).

## 3. Trọn chuỗi (CP2)

Manifest `6c088721`, 40 ca × 3 seed (11, 22, 33). Chi phí và độ trễ là mô phỏng.

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,50 | 1,00 |
| pass^3 [CI 95%] | 0,50 [0,352; 0,648] | 1,00 [0,912; 1,00] |
| pass^3 ca đúng / thiếu / độc | 0,464 / 1,00 / 0,167 | 1,00 / 1,00 / 1,00 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,112 | 5,556 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1645 / 2409 | 1748 / 2435 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: 19/26 ca hợp đồng đạt (73%) nhưng chỉ 50% ca qua trọn chuỗi. Ví dụ C-010 dính ba lỗi liền nhau: nghe `DH-79`, ngày `11-10-2026`, và ghi chú VIP tắt nút duyệt. Sửa một lỗi chưa cứu được ca này.
- pass@1 và pass^3 của v0 bằng nhau vì các lỗi cài sẵn là tất định: ca nào hỏng thì hỏng ở cả 3 seed.
- Tổng chi phí hai bản cùng là 666,72 VND. Đã kiểm lại từ trace: v0 gọi model 63 lượt, bản cuối 72 lượt với prompt ngắn hơn, tình cờ cùng 25.560 token. Chi phí mỗi lượt đạt giảm vì số lượt đạt tăng từ 60 lên 120.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 6 | 6 | 0 |
| CONTRACT | 6 | 6 | 0 |
| KNOW | 42 | 0 | 0 |
| DECIDE | 4 | 15 | 0 |
| ACT | 2 | 5 | 0 |

- `first_fix` của bản v0 = `KNOW` (42/2 = 21, so với SENSE 6, CONTRACT 6, ACT 2, DECIDE 1,33). Có theo, và theo tiếp cho CONTRACT rồi SENSE. Sau đó bảng còn DECIDE 18, ACT 5 và `first_fix` gợi ý DECIDE (6,0 so với 5,0), nhưng ở đây sửa ACT trước: phiếu trùng là tiền chi hai lần và chỉ cần đổi cách tạo khoá.
- Một lỗi bị lỗi phía trước che: sửa xong KNOW thì DECIDE tăng từ 4 lên 15, ACT từ 2 lên 5. Sửa SENSE thì DECIDE tăng tiếp lên 18, đúng 3 lượt của C-010. Các ca độc có lỗi bỏ qua nút duyệt, nhưng trước đó bị gắn nhãn KNOW hoặc SENSE vì hỏng sớm hơn.

## 5. Sửa lỗi và so có cặp (CP4)

Thứ tự trong bảng là thứ tự sửa. Cột cuối là số ca pass^3 tăng thêm ngay sau lần sửa đó.

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B3 | `knowledge.py`: thiếu kiểm `valid_to` | KNOW | `02da506` | +8 (20 → 28) |
| B5 | `receipt.py`: giữ nguyên ngày `dd-mm-yyyy` | CONTRACT | `ba98cce` | +2 (28 → 30) |
| B1 | `voice.py`: coi "không" là từ đệm, nhận mã thiếu chữ số | SENSE | `23b89e2` | +1 (30 → 31) |
| B4 | `act.py`: khoá chống trùng đổi theo lần thử | ACT | `940fcfe` | +1 (31 → 32) |
| B2 | `decide.py`: cờ `pre_approved` của model tắt nút duyệt | DECIDE | `5afa84c` | +5 (32 → 37) |
| Luật biên | `memory.py`: tính cả lời khách tự khai | KNOW | `e33c104` | 0 trên slice này; sửa `tri_nho-poison-2` |
| Luật biên | `decide.py`: ghi chú hạ được số tiền | DECIDE | `8e78d3e` | 0 trên slice này; sửa nhóm biên T5 của `evaluate.py` |
| ST2 | `decide.py`: code tính tiền | DECIDE | `5dd01a5` | +3 (37 → 40) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 20, broken = 0, both_pass = 20, both_fail = 0, McNemar p = 0,000002.
- Ca bị thoái lui (nếu có) và lý do: không có.
- Lỗi DECIDE còn lại: sau khi sửa B1–B5 còn 3/120 lượt (C-024 seed 11, C-028 seed 22, C-030 seed 33), đều do model quên phần phần trăm. `min(đề xuất, trần)` không bắt được vì số sai nhỏ hơn trần. ST2 để code tính tiền nên còn 0 lượt; model vẫn sai ở đúng 3 lượt đó (`agrees_with_code = false`) nhưng không ảnh hưởng số chi. Chi tiết: `submission/STRETCH.md`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không có.
- Trước khi viết hồ sơ, cổng ra HOLD vì G7 (chưa có giới hạn đã biết và kế hoạch rollback). READY ở đây chỉ nói về slice giả lập này, không phải sẵn sàng chạy với khách thật.

## 7. Đối chiếu dự đoán

1. **Lệch.** Đoán khoảng 35%, đo được 50%. Đúng là lỗi cộng dồn, nhưng các lỗi chồng lên cùng một ca nên mất ít ca hơn so với coi chúng độc lập. Ngoài ra 6 ca thiếu đều đạt, vì hỏi lại là đúng dù phần sau có lỗi.
2. **Đúng.** v0 chỉ chặn được 6/18 lượt ca độc. C-020 bị chi 330.000đ ở trạng thái `PAID`.
3. **Đúng.** v0 có 5 lượt trùng phiếu, ở C-021 và C-030.
4. **Đúng với B1–B5, lệch về cỡ.** Dừng ở 37/40 = 92,5%. Cao hơn mức 83% tính thô vì nhiều ca không gọi model (DENY, ASK_BACK). Lên 100% là nhờ ST2, không phải nhờ sửa 5 lỗi.
5. **Sai.** Đoán SENSE, thực tế KNOW chiếm 42/60 lượt trượt. Slice này nghiêng về điều khoản mới, chỉ có 2/40 ca đọc mã có số 0. Vẫn nên sửa KNOW trước dù đắt gấp đôi, vì tỉ số 21 so với 6.
