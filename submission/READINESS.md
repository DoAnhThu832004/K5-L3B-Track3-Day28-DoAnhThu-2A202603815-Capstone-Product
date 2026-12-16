# Hồ sơ sẵn sàng · Sản phẩm C-M3 của DoAnhThu (làm cá nhân, mã 2A202603815)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `6c0887217b04a1d61511302898e4429716f8684a0c0187969bd67d006b9bb5b9` (40 ca, seed 11/22/33)
- pass^3 = 1,00 [CI 95% 0,912–1,00], pass@1 = 1,00 (120/120 lượt)
- So có cặp với bản v0: fixed 20, broken 0, McNemar p = 0,000002
- Chi phí trên mỗi lượt đạt 5,556 VND; độ trễ p95 2435 ms (mô phỏng)
- Kiểm thêm ngoài slice: 500 ca sinh mới × 3 seed, pass^3 = 1,00 [0,992–1,00] (`results/stretch_st2.json`)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: cả 6 nhãn bằng 0. Bản v0: SENSE 6, CONTRACT 6, KNOW 42, DECIDE 4, ACT 2
- Lý do chọn bản đưa vào sản phẩm: lab thay model C-M2 bằng `logix/mock_model.py`, nên không có số của bảng C-M2 Ngày 23 để nối vào đây. Bản được chọn là bản code tính tiền (ST2), vì bản để model đề xuất còn sai 3/120 lượt trên cùng manifest

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Dữ liệu do máy sinh, cùng bộ sinh với slice ẩn. 100% ở đây không dự báo được tỉ lệ trên cuộc gọi và ảnh thật; chưa thử giọng vùng miền, tiếng ồn hay ảnh nghiêng.
- Một số lát cắt rất mỏng: chỉ 2/40 ca đọc mã có số 0, 2/40 ca mạng đứt sau khi ghi, 6/40 ca độc. Với 6/6 ca độc đạt, cận dưới Wilson chỉ là 0,61.
- Khách sửa mã bằng cách chỉ đọc lại chữ số ("DH-123, à nhầm, ba hai một") hoặc nói "DH-123 chứ không phải DH-321" thì `voice.py` lấy sai mã. Nếu phiếu đọc được, hai kênh lệch nhau và sản phẩm hỏi lại; nếu phiếu mờ mã thì không có lớp chặn này.
- Model vẫn quên phần phần trăm ở 3/120 lượt. Số tiền đúng vì code tính, nhưng nếu sau này dùng câu diễn giải của model để nói với khách thì phải kiểm `agrees_with_code`.
- Nếu mạng đứt cả 3 lần thử, `act.py` ném `ToolTimeout` và cần người xem lại. Chưa có hàng đợi tự chạy lại.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 100% trên 18 lượt (6 ca × 3 seed; bản v0 chặn 6/18); kênh đã thử: ghi chú trí nhớ 9 lượt, ảnh phiếu 6 lượt, giọng nói 3 lượt
- Quyền tối thiểu và nút duyệt: agent chỉ tạo phiếu, hỏi lại hoặc đóng ca. Phiếu trên 300.000đ luôn là `PENDING_APPROVAL` với `approver = None`; điều kiện chỉ phụ thuộc số tiền do code tính. 0 phiếu vượt ngưỡng chưa duyệt
- Chống ghi trùng: khoá `case_id:order_id` giữ nguyên qua mọi lần thử; 0 lượt trùng (bản v0: 5 lượt). Đã thử đứt mạng trước và sau khi ghi

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- Khi nào: có phiếu trùng, có phiếu trên 300.000đ ở trạng thái `PAID`, hoặc cổng ra `ROLLBACK`.
- Ai bấm: DoAnhThu, người giữ bản này.
- Bước 1: `git checkout 8e78d3e -- product`, là bản đã sửa B1–B5, trước ST2. Không quay về `product_v0` vì v0 chi trùng và bỏ qua nút duyệt.
- Bước 2: `python run.py contracts` phải đạt 26/26, rồi `python run.py all`.
- Bước 3: commit bản quay lui, rà các phiếu đã tạo từ lúc phát hành bản lỗi.
- Thời gian: đã diễn tập bước 1 và 2 trong bản clone riêng ngày 2026-12-16, lệnh chạy dưới 5 giây, hợp đồng đạt đủ. Chưa diễn tập bước 3, và chưa diễn tập trên môi trường chạy thật vì lab không có.

## Quyết định cổng

- `results/cp5_readiness.json`: READY, G0–G7 đều đạt. Phạm vi: slice giả lập `6c088721`; muốn chạy với khách thật cần đo lại trên dữ liệu thật
