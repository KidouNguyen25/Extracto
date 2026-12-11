# Chương 4 — Dữ liệu và đánh giá

**Phụ trách theo kế hoạch nhóm:** Quang Duy  
**Phạm vi:** Nửa đầu Chương 4; dữ liệu và độ đo

> Trạng thái: khung nội dung ban đầu. Mọi thông tin license, split và metric cần kiểm chứng từ nguồn chính thức.

## 4.1. Khảo sát nguồn dữ liệu
- **ACE 2005 (LDC2006T06):** bộ dữ liệu gốc của OneIE (hạn chế bản quyền LDC, không truy cập mở).
- **WikiEvents (`raspberryice/gen-arg`):** phương án thay thế mở hợp pháp cho bài toán sự kiện; cách chiếu từ cấp tài liệu sang cấp câu cho OneIE (kèm thống kê tỷ lệ argument xuyên câu bị loại và `relation_mentions: []`).
- Paper/repository gốc, revision và ngày truy cập.
- Điều kiện truy cập, license và giới hạn tái phân phối.

## 4.2. Cấu trúc và chuẩn hóa dữ liệu
- Document ID, text gốc, event ID và event type.
- Trigger text/span và argument text/span/role.
- Quy ước offset: Unicode code-point, byte hay token.
- Kiểm tra Unicode, whitespace, duplicate, overlap và leakage.
- Không thay đổi văn bản gốc sau khi annotation nếu chưa có bước chuyển đổi offset được ghi nhận.

## 4.3. Chia tập dữ liệu
- Train/dev/test theo đúng nguồn.
- Ghi split ID và số lượng thực tế sau khi kiểm tra.
- Không tự suy đoán kích thước hoặc thời điểm thu thập.

## 4.4. Metric và scorer
- Định nghĩa metric theo paper và task được chọn.
- Quy tắc matching trigger/argument.
- Phiên bản scorer và fixture kiểm tra thủ công.
- Nêu rõ sự khác biệt giữa metric của OneIE và document-level EAE.

## 4.5. Data manifest

Mỗi dataset/revision cần có manifest riêng, tối thiểu gồm source, commit/version, license, splits, schema, offset convention, preprocessing, quality checks và quyền lưu trữ/công bố.

Tham chiếu: [data manifest contract](../docs/data_manifest.md).
