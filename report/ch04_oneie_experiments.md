# Chương 4 — Thực nghiệm OneIE và phân tích lỗi

**Phụ trách theo kế hoạch nhóm:** Đức Cường  
**Phạm vi:** Nửa sau Chương 4; thực nghiệm thực tế và lỗi OneIE

> Trạng thái: khung nội dung. Hiện repository chưa có baseline/model run được xác minh; không điền số liệu giả định.

## 4.6. Môi trường và khả năng chạy
- Commit của source code, Python/runtime và dependencies.
- Checkpoint/tokenizer revision và hash nếu được phép sử dụng.
- Phần cứng, lệnh chạy, seed và thời gian thực thi.
- Dataset/split/scorer chính xác.

## 4.7. Quy trình thực nghiệm
- Smoke test trên mẫu nhỏ.
- Inference check nếu chỉ dùng checkpoint phát hành.
- Training reproduction hoặc partial replication chỉ khi đáp ứng đủ điều kiện tương ứng.
- Lưu config, stdout/stderr, predictions và metrics cho từng run.

## 4.8. Kết quả
- Bảng kết quả có nguồn dẫn tới `experiments/runs/<run_id>/metrics.json`.
- Tách kết quả paper công bố và kết quả nhóm chạy.
- Nêu rõ các khác biệt so với protocol gốc.

## 4.9. Phân tích 5–10 trường hợp dự đoán sai
Với mỗi trường hợp, ghi:
- Document/event ID và trigger condition.
- Kết quả kỳ vọng và kết quả dự đoán.
- Loại lỗi: trigger miss, trigger mismatch, argument miss, role classification, boundary/offset hoặc lỗi khác.
- Bằng chứng từ prediction và annotation hợp lệ.
- Phân tích nguyên nhân; không kết luận vượt quá bằng chứng.

Mẫu ghi lỗi đặt tại [error_analysis/](../experiments/error_analysis/README.md).

## 4.10. Giới hạn
- Lỗi do dữ liệu, model, decoder, scorer hay điều kiện chạy.
- Các trường hợp chưa thể kết luận.
- Công việc tiếp theo cần thực hiện sau khi baseline ổn định.
