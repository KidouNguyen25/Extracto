# Chương 3 — OneIE

**Phụ trách theo kế hoạch nhóm:** Thành Trung  
**Phạm vi:** Nửa đầu Chương 3; P2 — A Joint Neural Model for Information Extraction with Global Features (OneIE)

> Trạng thái: khung nội dung ban đầu. Phải đối chiếu paper và implementation chính thức trước khi ghi chi tiết kỹ thuật hoặc kết quả.

## 3.1. Bài toán và vị trí của OneIE
- Mục tiêu joint information extraction.
- Thành phần cấu trúc được trích xuất và phạm vi task.
- Phân biệt task sentence-level của OneIE với document-level EAE trong P3.

## 3.2. Phương pháp
- Kiến trúc tổng thể và các thành phần theo paper.
- Cách biểu diễn các cấu trúc dự đoán.
- Global features và cơ chế giải mã theo mô tả gốc.
- Giả định về trigger và argument.

## 3.3. Dữ liệu và đánh giá
- Dataset/split theo đúng paper và implementation.
- Điều kiện truy cập và license của dữ liệu.
- Scorer và định nghĩa metric chính xác.

## 3.4. Khả năng tái lập trong phạm vi đề tài
- Repository, commit, checkpoint và dependencies đã kiểm tra.
- Khả năng truy cập hợp pháp ACE05/ERE nếu được chọn.
- Khác biệt giữa training reproduction, inference check và partial replication.

## Nguồn gốc

- Paper: https://aclanthology.org/2020.acl-main.713/
- Software: https://blender.cs.illinois.edu/software/oneie/

**Lưu ý:** Không đặt F1 của OneIE cạnh F1 của P3 để kết luận hơn/kém nếu task, dataset, split và scorer không tương thích.
