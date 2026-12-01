# Kế hoạch nhóm 1 — Extracto

**Học phần:** INT3209E — Khai phá dữ liệu  
**Đề tài:** Topic #25 — Event Extraction / Information Extraction

## 1. Mục tiêu chung

Nghiên cứu trích xuất sự kiện và thông tin có cấu trúc từ văn bản phi cấu trúc bằng các phương pháp NLP. Trọng tâm làm việc là document-level event argument extraction và vai trò/chất lượng của event trigger.

**Câu hỏi nghiên cứu đang làm việc:**

> Trong document-level event extraction, việc cung cấp trigger — và thay đổi nguồn hoặc chất lượng trigger — ảnh hưởng thế nào đến chất lượng trích xuất event argument?

Phạm vi R0 vẫn cần xác nhận theo yêu cầu giảng viên, khả năng truy cập dữ liệu hợp pháp, mô hình tương thích và scorer phù hợp.

## 2. Phân chia nội dung báo cáo

| Thành viên | Tệp | Phần phụ trách |
|---|---|---|
| Đức Toàn | `ch01_02_overview.md` | Chương 1 và Chương 2; P1 |
| Thành Trung | `ch03_oneie.md` | Nửa đầu Chương 3; P2 — OneIE |
| Bá Quyền | `ch03_p3_p4_ch05.md` | Nửa sau Chương 3 (P3, P4) và Chương 5 |
| Quang Duy | `ch04_datasets_eval.md` | Nửa đầu Chương 4; dữ liệu và độ đo |
| Đức Cường | `ch04_oneie_experiments.md` | Nửa sau Chương 4; thực nghiệm OneIE và phân tích lỗi |

Phân chia trên là phân công nội dung chương theo cấu trúc báo cáo hiện tại; không tự suy diễn thành phân công vai trò M1–M5.

## 3. Quy ước nội dung và học thuật

- Dùng thống nhất các khái niệm event, event mention, event type, trigger, argument, role, document-level EAE và IE.
- Phân biệt OneIE (P2, sentence-level joint IE) với P3 (document-level EAE); không so sánh trực tiếp F1 nếu task, dữ liệu, split hoặc scorer khác nhau.
- Đọc cả sáu paper nhưng chỉ chọn tối đa một pipeline baseline chính để tái lập sâu, sau khi đóng scope gate.
- Không ghi số liệu, license, kết quả hoặc thông tin dataset nếu chưa kiểm chứng từ nguồn gốc.
- Phân biệt kết quả được paper công bố với kết quả do nhóm tự chạy.
- Không đưa dataset hạn chế quyền phân phối, checkpoint lớn, credential hoặc dữ liệu riêng tư lên Git.

## 4. Quy trình phối hợp

1. Mỗi thành viên soạn nội dung trong tệp Markdown được phân công.
2. Các trích dẫn và hình minh họa dùng chung được đặt trong `figures/` và dẫn nguồn trong nội dung.
3. Phần dữ liệu/thực nghiệm phải ghi rõ nguồn, phiên bản, split, scorer, cấu hình và giới hạn tái lập.
4. Các chương được rà soát chéo về thuật ngữ, phạm vi và tính nhất quán.
5. Bản ghép cuối kỳ đặt trong `final/`; slide đặt trong thư mục gốc `slides/`.

## 5. Các quyết định còn cần xác nhận

- Giảng viên yêu cầu tái lập cả sáu paper hay cho phép chọn một hướng để nghiên cứu sâu.
- Paper, baseline, dataset và scorer chính thức.
- Điều kiện trigger nào được kiến trúc mô hình hỗ trợ hợp lệ.
- Quyền sử dụng, lưu trữ, xử lý và công bố dữ liệu.

Cho đến khi có xác nhận, các phần phụ thuộc những quyết định này phải được đánh dấu **provisional**.
