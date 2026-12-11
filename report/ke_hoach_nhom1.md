# Kế hoạch nhóm 1 — Extracto

**Học phần:** INT3209E — Khai phá dữ liệu  
**Đề tài:** Topic #25 — Event Extraction / Information Extraction

## 1. Mục tiêu chung

Nghiên cứu trích xuất sự kiện và thông tin có cấu trúc từ văn bản phi cấu trúc bằng các phương pháp NLP. Trọng tâm thực nghiệm của nhóm là **Sentence-level Joint Information Extraction** theo mô hình **OneIE (P2)** — trích xuất đồng thời thực thể, quan hệ, event trigger và event argument ở mức câu với ràng buộc toàn cục (*global features*). Các paper P3 và P4 được tổng hợp làm nền tảng lý thuyết và đối chiếu khi mở rộng từ mức câu lên mức tài liệu (*document-level EAE*).

**Câu hỏi nghiên cứu đang làm việc:**

> Trong trích xuất thông tin đồng thời ở mức câu (OneIE), cơ chế đồ thị thông tin hợp nhất kết hợp đặc trưng toàn cục (*global features*) đạt hiệu quả như thế nào trên 4 tác vụ (Entity, Relation, Trigger, Argument), và các dạng lỗi lan truyền/nhầm lẫn điển hình nào xảy ra?

Phạm vi R0 vẫn cần xác nhận theo yêu cầu giảng viên, khả năng truy cập dữ liệu hợp pháp (ACE 2005 hoặc phương án thay thế mở), môi trường/checkpoint OneIE tương thích và scorer chuẩn.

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

- Giảng viên xác nhận cho phép nhóm tập trung tái lập sâu **OneIE (P2)** (thay vì tái lập toàn bộ các paper).
- Nguồn dữ liệu hợp pháp: kiểm tra quyền truy cập **ACE 2005 (LDC2006T06)** qua trường/giảng viên hoặc chốt phương án dữ liệu thay thế mở / *inference check*.
- Môi trường chạy thực nghiệm (dự kiến: **Google Colab GPU** cho train/đánh giá đầy đủ, máy local cho lập trình và smoke test) và bộ scorer chuẩn của OneIE.
- Phạm vi thí nghiệm kiểm chứng/ablation (ví dụ: bật/tắt *global features* của OneIE và phân tích lỗi 5–10 trường hợp).

Cho đến khi có xác nhận, các phần phụ thuộc những quyết định này phải được đánh dấu **provisional**.
