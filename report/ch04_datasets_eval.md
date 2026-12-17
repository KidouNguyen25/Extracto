# Chương 4 — Dữ liệu và đánh giá

**Phụ trách theo kế hoạch nhóm:** Quang Duy  
**Phạm vi:** Mục 4.1–4.5, từ lựa chọn dữ liệu đến cách chấm điểm OneIE.

Một sự kiện có thể được mô tả trong nhiều câu, trong khi OneIE xây dựng một đồ thị thông tin cho từng câu. Vì vậy, trước khi so sánh hai cấu hình bật và tắt đặc trưng toàn cục (R2 và R3), cần xác định **những liên kết nào còn có thể dự đoán sau khi tách câu** và **thế nào là một dự đoán đúng**. Chẳng hạn, tập test của WikiEvents có 566 liên kết đối số ban đầu. Sau các bước chuyển đổi, lọc và gộp, bộ chấm điểm OneIE sử dụng 531 đối số chuẩn. Các mục dưới đây giải thích từng bước dẫn đến chênh lệch này.

## 4.1. Khảo sát nguồn dữ liệu

### 4.1.1. Từ ACE 2005 đến WikiEvents

[ACE 2005 Multilingual Training Corpus](https://catalog.ldc.upenn.edu/LDC2006T06) do Linguistic Data Consortium (LDC) phát hành năm 2006 với mã **LDC2006T06**. Kho dữ liệu gồm khoảng 1.800 tệp tiếng Anh, tiếng Trung và tiếng Ả Rập, thuộc nhiều thể loại như bản tin, hội thoại và diễn đàn. Cần phân biệt toàn bộ kho với các tập con mà [Lin và cộng sự (2020), mục 4.1 và Bảng 2](https://aclanthology.org/2020.acl-main.713.pdf#page=5) xây dựng để đánh giá OneIE. Trong đó, ACE05-E có chú thích thực thể, quan hệ và sự kiện. ACE05-E+ khôi phục thêm thứ tự hai đầu quan hệ, đại từ và trigger nhiều token.

Nhóm chưa có quyền truy cập ACE 2005 theo thỏa thuận của LDC trong đợt thực nghiệm. Nhóm chọn **WikiEvents** vì tác giả cung cấp các tập có sẵn chú thích sự kiện, thực thể và liên kết đối số cho mục đích nghiên cứu. Dữ liệu này cho phép huấn luyện OneIE với một thay đổi quan trọng về phạm vi đánh giá. Mỗi đồ thị chỉ biểu diễn những liên kết nằm trọn trong câu.

**Bảng 4.1. So sánh hai nguồn theo thiết lập dùng trong nghiên cứu**

| Tiêu chí | ACE 2005, xét cấu hình ACE05-E của OneIE | WikiEvents trong Extracto |
|---|---|---|
| Đơn vị đầu vào | Câu theo quy trình tiền xử lý của Lin và cộng sự | Tài liệu tiếng Anh được chiếu thành từng câu |
| Train / dev / test | 17.172 / 923 / 832 câu theo Bảng 2 của OneIE | 5.262 / 378 / 492 câu trước lọc độ dài |
| Không gian nhãn | Thiết lập của bài OneIE giữ 7 loại thực thể, 6 loại quan hệ mức khái quát, 33 loại sự kiện và 22 vai trò | Riêng train trước lọc có 17 loại thực thể, 49 loại sự kiện và 57 vai trò quan sát được |
| Liên kết có thể đánh giá | Quan hệ giữa thực thể và vai trò của thực thể trong sự kiện | Chỉ có liên kết vai trò sự kiện. Cả ba tệp nguồn đều có 0 mục trong `relation_mentions` |
| Tiếp cận | LDC quy định điều kiện cấp phép theo đối tượng sử dụng | Tác giả công bố tệp JSONL cho nghiên cứu. Quyền phân phối lại toàn văn tin tức chưa được xác lập |

*Nguồn của bảng* gồm [danh mục LDC](https://catalog.ldc.upenn.edu/LDC2006T06), [Bảng 2 của Lin và cộng sự, tr. 8004](https://aclanthology.org/2020.acl-main.713.pdf#page=6), [Bảng 2 của Li, Ji và Han, tr. 898](https://aclanthology.org/2021.naacl-main.69.pdf#page=5) và [kết quả kiểm đếm của nhóm](../docs/wikievents/data_manifest.json). Các con số ở hai cột mô tả hai thiết lập khác nhau, không phải hai kết quả đo trên cùng tập kiểm thử.

### 4.1.2. WikiEvents được xây dựng như thế nào?

[Li, Ji và Han (2021), mục 3.2–3.3](https://aclanthology.org/2021.naacl-main.69.pdf#page=5) lần theo các liên kết tham khảo trong bài Wikipedia về sự kiện có thật để thu thập những bài báo tiếng Anh liên quan. Người gán nhãn xác định trigger, loại sự kiện và các đối số, sau đó hiệu chỉnh các cụm đồng tham chiếu. Theo [phụ lục về thu thập và gán nhãn, tr. 906](https://aclanthology.org/2021.naacl-main.69.pdf#page=13), OneIE từng được dùng để gợi ý biên thực thể cho người gán nhãn. Họ có thể sửa, bổ sung và kiểm tra chéo các đề cập. Chi tiết này cần được lưu ý khi diễn giải Entity F1 trên dữ liệu có sự hỗ trợ của cùng họ mô hình.

Hệ phân loại KAIROS được bài báo mô tả có 67 loại sự kiện theo ba cấp. Phụ lục nêu 51 loại được tìm thấy và mô tả việc gộp một số nhánh hiếm. Khi đếm **các chuỗi nhãn khác nhau** trong ba tệp phát hành được kiểm tra ngày 17/12/2026, nhóm thu được **50 nhãn sự kiện và 59 vai trò**. Riêng train có 49 nhãn sự kiện và 57 vai trò. Số loại trong hệ phân loại, số loại trong quá trình chú thích và số nhãn xuất hiện trong một tệp có thể khác nhau. Mọi thống kê tiếp theo dùng nhãn thực tế trong tệp, giữ nguyên cách viết và phân biệt chữ hoa, chữ thường.

Tác giả công bố [đường dẫn tải ba tập và dữ liệu đồng tham chiếu riêng](https://github.com/raspberryice/gen-arg#datasets) cho [mục đích nghiên cứu, chú thích 1, tr. 894](https://aclanthology.org/2021.naacl-main.69.pdf#page=1). Nhóm chỉ dùng ba tệp dữ liệu chính. [Giấy phép MIT trong kho phần mềm](https://github.com/raspberryice/gen-arg/blob/main/LICENSE) chưa đủ để xác nhận quyền phát hành lại toàn văn các bài báo bên ngoài kho. Hồ sơ kèm chương này chỉ lưu siêu dữ liệu, nhãn, số đếm và mã băm. Ví dụ ở mục 4.2 và 4.4 do nhóm tự tạo.

## 4.2. Cấu trúc và chuẩn hóa dữ liệu

### 4.2.1. Từ bản ghi tài liệu đến đồ thị câu

Trong định dạng **JSON Lines (JSONL)**, mỗi dòng là một đối tượng JSON độc lập. Ở đầu vào, một dòng biểu diễn một tài liệu. Ở đầu ra, một dòng biểu diễn một câu, kể cả câu không chứa sự kiện. Giữ các câu này cho phép bộ chấm ghi nhận dự đoán dư khi mô hình phát hiện sự kiện ở nơi không có nhãn chuẩn.

**Bảng 4.2. Ánh xạ các trường chính**

| Trường | Ý nghĩa trong WikiEvents | Cách xử lý để đưa vào OneIE |
|---|---|---|
| `doc_id`, `text` | Mã tài liệu và nội dung gốc | Giữ `doc_id` để truy vết. Lưu nội dung từng câu ở `sentence` và tạo `sent_id` dạng `doc_id-i`, với `i` bắt đầu từ 0 |
| `tokens`, `sentences` | Token theo thứ tự tài liệu và ranh giới câu do nguồn cung cấp | Dùng ranh giới có sẵn và kiểm tra các token của câu khớp với đoạn tương ứng trong tài liệu |
| `entity_mentions` | Mỗi đề cập có ID, biên, nội dung, loại thực thể và dạng đề cập | Giữ ID, chuyển biên về câu. `entity_type` mô tả loại thực thể, `mention_type` mô tả dạng đề cập |
| `event_mentions` | Mỗi lần nhắc sự kiện có ID, `event_type`, `trigger` và `arguments` | Câu chứa toàn bộ trigger nhận sự kiện đó. Trigger là từ hoặc cụm từ gợi sự kiện |
| `arguments` | Mỗi đối số trỏ đến một đề cập bằng `entity_id` và có nhãn `role` | Tra ID để lấy biên thực thể. Chỉ giữ liên kết có hai đầu cùng câu |
| `relation_mentions` | Quan hệ giữa hai đề cập thực thể | Xuất danh sách rỗng. Vai trò nối trigger với thực thể vẫn được lưu trong `arguments` |
| `pieces`, `token_lens` | Hai trường bổ sung khi chuyển đổi | Các mảnh WordPiece và số mảnh ứng với từng token ban đầu |

Việc định vị trigger và nối đối số theo ID phù hợp với [mã xử lý WikiEvents của tác giả](https://github.com/raspberryice/gen-arg/blob/253e0889b2377e0f7084cb406cf5d4142ee8a365/src/genie/KAIROS_data_module.py#L89-L139). Quy tắc chuyển đổi cụ thể của nhóm nằm trong [`wikievents_to_oneie.py`](../src/extracto/data/wikievents_to_oneie.py#L136-L271).

### 4.2.2. Quy ước vị trí và kiểm soát liên kết

Biên của thực thể và trigger là khoảng token nửa mở `[s, e)`. Token đầu tiên có chỉ số 0, lấy token tại `s` và dừng trước `e`. Nếu một câu chiếm khoảng `[b, c)` trong tài liệu thì một đề cập thuộc trọn câu khi $b \leq s < e \leq c$. Sau khi trừ vị trí bắt đầu câu, biên mới là

$$
[s_{\text{câu}}, e_{\text{câu}}) = [s-b, e-b).
$$

Chỉ số này khác chỉ số byte, vị trí ký tự Unicode trong [`schemas/spans.py`](../src/extracto/schemas/spans.py) và chỉ số mảnh WordPiece. Bộ chuyển đổi không dùng độ dài chuỗi ký tự để dịch biên token. Nếu chỉ nối các token bằng một khoảng trắng, dấu câu có thể dịch vị trí so với văn bản gốc.

```mermaid
flowchart TD
    A["WikiEvents · một tài liệu mỗi dòng"] --> B["Đối chiếu token và ranh giới câu"]
    B --> C["Đổi biên thực thể và trigger về cấp câu"]
    C --> D{"Thực thể của đối số ở cùng câu với trigger?"}
    D -->|Có| E["Giữ liên kết và nhãn vai trò"]
    D -->|Không| F["Ghi số liên kết bị loại"]
    E --> G["Xuất từng câu kèm WordPiece và nhãn còn lại"]
    F --> G
    G --> H["OneIE giữ câu có tối đa 126 mảnh"]
    H --> I["Dựng đồ thị chuẩn và chấm theo từng tác vụ"]
```

*Hình 4.1. Quy trình chiếu dữ liệu và lọc câu do nhóm tổng hợp từ [bộ chuyển đổi](../scripts/convert_wikievents_to_oneie.py) và [OneIE v0.4.8](https://blender.cs.illinois.edu/software/oneie/). Loại một liên kết khác câu vẫn giữ thực thể ở câu của nó.*

Có ba trường hợp cần xử lý riêng. Thực thể không nằm trọn trong một câu khiến bộ chuyển đổi báo lỗi. Sự kiện có trigger hợp lệ về kiểu và thứ tự chỉ số nhưng không thuộc trọn câu nào sẽ bị bỏ qua và được đếm riêng. Với một sự kiện đã định vị được, đối số thiếu ID đích và đối số khác câu được ghi vào hai bộ đếm khác nhau. Bộ chuyển đổi không tự thay thế một đối số ở câu khác bằng đại từ hoặc đề cập đồng tham chiếu gần hơn.

### 4.2.3. Ví dụ chuyển đổi và căn chỉnh WordPiece

Xét hai câu giả lập “An watched. Lan attacked Nam in Hue.”. Các nhãn `Attack` và `Witness` dưới đây chỉ dùng để minh họa phép biến đổi. Ví dụ đầu vào sử dụng dạng khoảng token rút gọn mà bộ chuyển đổi hỗ trợ. Trong tệp do tác giả phát hành, mỗi câu gồm danh sách thông tin token và chuỗi văn bản câu. Các khối JSON được xuống dòng cho dễ đọc.

```json
{
  "doc_id": "demo",
  "tokens": ["An", "watched", ".", "Lan", "attacked", "Nam", "in", "Hue", "."],
  "sentences": [[0, 3], [3, 9]],
  "entity_mentions": [
    {"id": "E0", "text": "An",  "start": 0, "end": 1, "entity_type": "PER", "mention_type": "NAM"},
    {"id": "E1", "text": "Lan", "start": 3, "end": 4, "entity_type": "PER", "mention_type": "NAM"},
    {"id": "E2", "text": "Nam", "start": 5, "end": 6, "entity_type": "PER", "mention_type": "NAM"},
    {"id": "E3", "text": "Hue", "start": 7, "end": 8, "entity_type": "GPE", "mention_type": "NAM"}
  ],
  "event_mentions": [{
    "id": "V1", "event_type": "Attack",
    "trigger": {"text": "attacked", "start": 4, "end": 5},
    "arguments": [
      {"entity_id": "E0", "role": "Witness"},
      {"entity_id": "E1", "role": "Attacker"},
      {"entity_id": "E2", "role": "Target"},
      {"entity_id": "E3", "role": "Place"}
    ]
  }]
}
```

Đầu ra có hai bản ghi. `demo-0` giữ thực thể An và không có sự kiện. Ở `demo-1`, trigger chuyển từ `[4, 5)` về `[1, 2)`. Đối số `E0` thuộc câu đầu nên liên kết `Witness` bị loại. Ba đối số còn lại được giữ nguyên vai trò.

```json
{
  "doc_id": "demo", "sent_id": "demo-1",
  "tokens": ["Lan", "attacked", "Nam", "in", "Hue", "."],
  "pieces": ["La", "##n", "attacked", "Nam", "in", "Hu", "##e", "."],
  "token_lens": [2, 1, 1, 1, 2, 1],
  "sentence": "Lan attacked Nam in Hue .",
  "entity_mentions": [
    {"id": "E1", "text": "Lan", "entity_type": "PER", "entity_subtype": "PER", "mention_type": "NAM", "start": 0, "end": 1},
    {"id": "E2", "text": "Nam", "entity_type": "PER", "entity_subtype": "PER", "mention_type": "NAM", "start": 2, "end": 3},
    {"id": "E3", "text": "Hue", "entity_type": "GPE", "entity_subtype": "GPE", "mention_type": "NAM", "start": 4, "end": 5}
  ],
  "relation_mentions": [],
  "event_mentions": [{
    "id": "V1", "event_type": "Attack",
    "trigger": {"text": "attacked", "start": 1, "end": 2},
    "arguments": [
      {"entity_id": "E1", "text": "Lan", "role": "Attacker"},
      {"entity_id": "E2", "text": "Nam", "role": "Target"},
      {"entity_id": "E3", "text": "Hue", "role": "Place"}
    ]
  }]
}
```

Với [bộ tách từ BERT trong Transformers 3.0.2](https://huggingface.co/transformers/v3.0.2/_modules/transformers/tokenization_bert.html) và [từ vựng `bert-large-cased`](https://huggingface.co/google-bert/bert-large-cased/blob/main/vocab.txt), 6 token sinh 8 mảnh. Mỗi token phải có ít nhất một mảnh, `len(token_lens) = len(tokens)` và `sum(token_lens) = len(pieces)`. Đầu vào “Lan” tách thành hai mảnh nhưng trigger kế tiếp vẫn bắt đầu ở **token 1**. Khi một token không sinh mảnh nào, [mã căn chỉnh](../src/extracto/data/wikievents_to_oneie.py#L48-L71) thay bằng `[UNK]`. Chế độ `identity` của công cụ dòng lệnh chỉ căn chỉnh 1–1 cho kiểm thử, nên không dùng để tính số câu bị lọc trong thí nghiệm này.

## 4.3. Chia tập dữ liệu và kiểm soát chất lượng

### 4.3.1. Đơn vị chia tập và nguồn số liệu

Nhóm giữ nguyên ba tệp `train.jsonl`, `dev.jsonl` và `test.jsonl` do tác giả cung cấp. Tất cả câu thuộc một `doc_id` đi cùng tập với tài liệu gốc. Train dùng để cập nhật tham số mô hình, dev dùng để chọn epoch theo Role F1, còn test dùng để báo cáo kết quả tại epoch đã chọn. Không trộn rồi chia ngẫu nhiên các câu sau khi chuyển đổi.

**Bảng 4.3. Dữ liệu nguồn trước khi chiếu về cấp câu**

| Đại lượng | Train | Dev | Test | Toàn bộ |
|---|---:|---:|---:|---:|
| Tài liệu | 206 | 20 | 20 | 246 |
| Câu | 5.262 | 378 | 492 | 6.132 |
| Đề cập thực thể | 28.296 | 2.256 | 2.673 | 33.225 |
| Đề cập sự kiện | 3.241 | 345 | 365 | 3.951 |
| Liên kết đối số | 4.542 | 428 | 566 | 5.536 |
| Loại sự kiện phân biệt | 49 | 35 | 34 | 50 |
| Vai trò phân biệt | 57 | 32 | 44 | 59 |

*Số tài liệu, câu, sự kiện và số loại theo từng tập khớp [Bảng 2 của Li, Ji và Han (2021)](https://aclanthology.org/2021.naacl-main.69.pdf#page=5). Số thực thể, liên kết và số nhãn phân biệt toàn bộ được tính lại từ ba tệp ngày 17/12/2026. Hai hàng cuối lấy hợp các tập nhãn nên không cộng ba cột.*

Để đối chiếu với [cấu hình R2/R3](../configs/oneie_wikievents_r2_r3.json), nhóm chạy lại bộ chuyển đổi, căn chỉnh WordPiece và áp dụng quy tắc lọc của OneIE trên bản dữ liệu tải ngày 17/12/2026. Các số đếm ở bước chiếu khớp [mục 4.6.2](ch04_oneie_experiments.md), còn số câu nạp và số câu loại khớp cấu hình ở cả ba tập. Kho hiện không lưu mã băm đầu vào của lượt Colab. Sự trùng khớp về số lượng chưa chứng minh hai bản dữ liệu giống nhau từng byte.

### 4.3.2. Lượng dữ liệu còn lại sau mỗi bước

**Bước 1. Giữ liên kết cùng câu.** Trên bản kiểm tra, mọi ID đối số đều nối được đến thực thể và mọi trigger đều nằm trọn trong một câu. Trong 5.536 liên kết gốc, 27 liên kết có hai đầu khác câu. Như vậy phép chiếu loại $27/5\,536 \approx 0{,}49\%$ và giữ 5.509 liên kết. Đây là tỷ lệ trên **liên kết được chú thích**. Một đại từ có thể ở ngay cạnh trigger trong khi tên đầy đủ của người được nhắc đến nằm ở câu trước. Vì vậy, tỷ lệ này không đo được toàn bộ nhu cầu sử dụng ngữ cảnh tài liệu. [Li, Ji và Han, mục 3.1–3.3](https://aclanthology.org/2021.naacl-main.69.pdf#page=5) cũng tách nhiệm vụ tìm đề cập gần với nhiệm vụ tìm đề cập giàu thông tin nhất.

**Bước 2. Lọc theo độ dài.** Trong [OneIE v0.4.8](https://blender.cs.illinois.edu/software/oneie/), `train.py` dòng 49–61 khởi tạo `IEDataset` mà không ghi đè `max_length`. Theo `data.py` dòng 259 và 322–338, giá trị mặc định là 128, dành hai vị trí cho `[CLS]` và `[SEP]`. Bộ nạp **loại cả câu nếu số mảnh WordPiece lớn hơn 126**. Đây là ngưỡng của bộ nạp OneIE trong thiết lập này. Câu có đúng 126 mảnh vẫn được giữ.

**Bảng 4.4. Từ kết quả chiếu đến đầu vào tạo đồ thị**

| Đại lượng | Train | Dev | Test | Tổng |
|---|---:|---:|---:|---:|
| Đối số khác câu bị loại | 22 | 2 | 3 | 27 |
| Tỷ lệ loại trên số đối số nguồn của từng tập | 0,48% | 0,47% | 0,53% | 0,49% |
| Đối số cùng câu trước lọc độ dài | 4.520 | 426 | 563 | 5.509 |
| Câu vượt 126 mảnh | 89 | 1 | 4 | 94 |
| Câu được nạp | 5.173 | 377 | 488 | 6.038 |
| Tài liệu còn ít nhất một câu | 205 | 20 | 20 | 245 |
| Đề cập thực thể còn lại | 25.563 | 2.216 | 2.592 | 30.371 |
| Đề cập sự kiện còn lại | 2.988 | 341 | 351 | 3.680 |
| Đối số trong các câu được nạp | 4.173 | 415 | 534 | 5.122 |

*Nguồn là [hồ sơ kiểm đếm](../docs/wikievents/data_manifest.json), các trường `projection` và `after_length_filter`. Số liệu sau lọc được tính trước khi OneIE xử lý các liên kết trùng.*

Chỉ **1,53% số câu** bị loại do độ dài (94/6.132), nhưng các câu đó chứa **7,02% số đối số cùng câu** (387/5.509) và **6,86% số sự kiện** (271/3.951). Một tài liệu train chỉ có một câu và câu đó bị loại. Riêng train còn 56 vai trò sau lọc vì toàn bộ ví dụ mang vai `Disease` nằm trong phần bị loại. Như vậy, dùng số câu bị loại để mô tả mức mất thông tin sẽ đánh giá thấp tác động của ngưỡng độ dài.

**Bước 3. Tạo đồ thị chuẩn và gộp đối số.** Sau lọc, `data.py` dòng 48–66 và 186–198 của OneIE lập ánh xạ ID cho thực thể có phần chồng lấn rồi giữ vai trò đầu tiên cho mỗi cặp sự kiện và thực thể đã ánh xạ. Khi chấm, `scorer.py` dòng 16–22 gộp những đối số có cùng biên, loại sự kiện và vai trò trong một câu. Áp dụng trực tiếp các hàm này lên nhãn chuẩn cho kết quả sau.

**Bảng 4.5. Phân biệt số liên kết với mẫu số recall của Role**

| Đơn vị đếm | Train | Dev | Test | Tổng |
|---|---:|---:|---:|---:|
| Liên kết trong các câu được nạp | 4.173 | 415 | 534 | 5.122 |
| Cạnh vai trò trong đồ thị chuẩn | 4.165 | 415 | 533 | 5.113 |
| Đối số chuẩn sau `convert_arguments` | 4.145 | 406 | **531** | 5.082 |

Trên test, 566 liên kết ban đầu mất 3 do khác câu và 29 do lọc độ dài. Từ 534 liên kết còn lại, bước dựng đồ thị giảm một cạnh và bước gộp của bộ chấm giảm thêm hai mục. Vì vậy, dùng 563 hoặc 534 làm mẫu số recall của Role sẽ cho kết quả sai. Hàng cuối chỉ mô tả số mục chuẩn nếu chấm từng tập, không phải số ví dụ dùng để cập nhật trọng số.

### 4.3.3. Kiểm tra ID, biên và trùng lặp giữa các tập

**Biên và nội dung.** Các token theo từng câu khớp dãy token tài liệu. Không phát hiện ID thực thể hoặc sự kiện lặp trong cùng tài liệu. Khi so sánh từng cặp khoảng token cùng loại trong một tài liệu, train có 62 cặp thực thể và 3 cặp trigger giao nhau. Dev và test không có các cặp này. Số cặp giao nhau khác số thực thể bị ảnh hưởng vì một đề cập có thể giao nhiều đề cập khác.

Không có token nào thay đổi khi kiểm tra chuẩn Unicode NFC. Tuy nhiên, khi ghép token bằng một dấu cách, 869 chuỗi thực thể và 6 chuỗi trigger khác trường `text` tương ứng. Khi tạm bỏ khoảng trắng ở cả hai vế để chẩn đoán, chỉ còn một thực thể train khác nhau. Nhóm giữ nguyên token và chú thích của nguồn, không dùng chuỗi đã bỏ khoảng trắng để chấm. Kết quả này cho thấy lý do cần tách kiểm tra vị trí token khỏi so sánh chuỗi hiển thị.

**Trùng lặp nội dung.** Kiểm tra `doc_id` chưa đủ để xác nhận tính độc lập. Nhóm so sánh thêm toàn bộ trường `text`, dãy token tài liệu và dãy token câu sau lọc, giữ nguyên kiểu chữ, dấu câu và thứ tự. Mỗi ô dưới đây là kích thước giao của hai tập giá trị phân biệt.

**Bảng 4.6. Số giá trị giống hệt nhau giữa các tập**

| Đối tượng so sánh | Train–dev | Train–test | Dev–test |
|---|---:|---:|---:|
| ID tài liệu | 0 | 0 | 0 |
| Toàn văn tài liệu | 1 | 1 | 0 |
| Dãy token toàn tài liệu | 1 | 1 | 0 |
| Dãy token câu sau lọc | 40 | 38 | 4 |

Trong 246 ID tài liệu có **240 nội dung toàn văn phân biệt**. Cặp trùng giữa train và dev có lần lượt 0 và 23 đề cập sự kiện. Cặp trùng giữa train và test đều có 0 đề cập sự kiện. Việc gặp lại nội dung có thể ảnh hưởng đến đánh giá, kể cả nhận diện thực thể. Chưa thể suy ra chiều hoặc mức ảnh hưởng lên F1 từ số cặp trùng. Để đối chiếu với R2/R3, nhóm giữ nguyên các tập công bố. Một phép kiểm tra độ nhạy về sau có thể đánh giá riêng trên các tài liệu test không trùng train và công bố cả hai mẫu số.

**Sử dụng thông tin nhãn.** [Notebook R2/R3, ô 8](../experiments/notebooks/oneie_r2_r3_experiments.ipynb) chỉ đọc train đã chiếu, trước lọc độ dài, để tạo các bảng ràng buộc sự kiện–vai trò và vai trò–loại thực thể. Tuy vậy, `train.py` dòng 62 gọi `generate_vocabs([train_set, dev_set, test_set])`. Hàm trong `util.py` dòng 16–24 lấy hợp nhãn của cả ba tập sau lọc. Ví dụ, vai `Position` có trong test sau lọc nhưng không có trong train sau lọc. Cần phân biệt việc biết trước danh mục nhãn với việc cập nhật trọng số bằng các mẫu test. Quy trình này chưa đáp ứng một thiết lập mà mọi nhãn đều phải được suy ra riêng từ train.

## 4.4. Độ đo và bộ chấm điểm

### 4.4.1. Precision, Recall và F1

Theo cách phân chia tác vụ trong [Qian Li và cộng sự, mục 7](https://doi.org/10.1109/TNNLS.2022.3213168), cần tách **nhận diện** một đơn vị khỏi **phân loại** đơn vị đó. Chẳng hạn, mô hình có thể tìm đúng người tham gia sự kiện nhưng gán nhầm vai trò. Để đo từng tác vụ, OneIE ghép đồ thị dự đoán với đồ thị chuẩn theo từng câu, sau đó cộng dồn số mục dự đoán, số mục chuẩn và số mục khớp trên cả tập.

Ký hiệu $TP$ là số dự đoán đúng theo quy tắc đang xét, $FP$ là số dự đoán dư hoặc sai và $FN$ là số mục chuẩn chưa được nhận ra đúng. Precision ($P$) cho biết tỷ lệ đúng trong các dự đoán. Recall ($R$) cho biết tỷ lệ mục chuẩn được tìm thấy. F1 là trung bình điều hòa của hai đại lượng này.

$$
P = \frac{TP}{TP+FP}, \qquad
R = \frac{TP}{TP+FN}, \qquad
F_1 = \frac{2PR}{P+R} = \frac{2TP}{2TP+FP+FN}.
$$

Đây là cách tính **micro-F1 riêng cho từng tác vụ**. Câu có nhiều đối số đóng góp nhiều mục hơn câu có một đối số. Bộ chấm không lấy trung bình F1 của từng câu. Hàm `safe_div` trả 0 nếu mẫu số bằng 0. Các tệp JSON lưu giá trị từ 0 đến 1, còn bảng kết quả biểu diễn trên thang 0–100. Chênh lệch hai giá trị trên thang này được gọi là điểm F1.

### 4.4.2. Quy tắc khớp của OneIE v0.4.8

Bảng dưới đây đối chiếu [Lin và cộng sự, mục 4.2, tr. 8004](https://aclanthology.org/2020.acl-main.713.pdf#page=6) với hai hàm `score_graphs` và `convert_arguments` trong [bản phát hành OneIE v0.4.8 của BLENDER Lab](https://blender.cs.illinois.edu/software/oneie/). Hai biên được coi là trùng khi **cả điểm bắt đầu và điểm kết thúc** bằng nhau trong cùng câu. Chỉ giao nhau một phần không được tính là đúng.

**Bảng 4.7. Điều kiện để ghi nhận một dự đoán đúng**

| Chỉ số trong log | Điều kiện khớp | Vị trí trong `scorer.py` |
|---|---|---|
| Entity (`entity`) | Đúng biên và loại thực thể, chẳng hạn `PER` hoặc `ORG` | 34–40 |
| Mention (`mention`) | Đúng biên và dạng đề cập, chẳng hạn tên riêng `NAM`, danh từ chung `NOM`, đại từ `PRO` hoặc chưa xác định `UNK` | 42–48 |
| Relation (`relation`) | Đúng loại quan hệ và biên hai thực thể. Khi `relation_directional=true`, thứ tự hai đầu cũng phải đúng. Không đòi hỏi nhãn loại thực thể khớp | 50–80 |
| Trigger ID (`trigger_id`, Trig-I) | Đúng biên trigger | 82–93 |
| Trigger (`trigger`, Trig-C) | Đúng biên trigger và đúng loại sự kiện | 82–93 |
| Role ID (`role_id`, Arg-I) | Đúng biên đối số và đúng loại sự kiện mà đối số tham gia | 16–22, 95–111 |
| Role (`role`, Arg-C) | Đủ điều kiện Role ID và đúng nhãn vai trò | 16–22, 95–111 |

Ba đặc điểm của dữ liệu và bộ chấm ảnh hưởng trực tiếp đến cách đọc bảng kết quả ở mục 4.8.

1. **Mention.** Cả 33.225 đề cập thực thể trong ba tệp kiểm tra đều có `mention_type = "UNK"`. Vì thế, Mention F1 cao chủ yếu phản ánh khả năng tìm đúng biên khi dự đoán dạng `UNK`. Không dùng kết quả này để kết luận mô hình phân biệt tốt tên riêng, danh từ chung và đại từ.
2. **Relation.** Không có quan hệ chuẩn. Giá trị 0 trong log là kết quả của quy ước chia cho 0 ở recall và F1. Khi kết luận về năng lực mô hình, nên ghi **chưa đánh giá được** và không đưa cột này vào một trung bình giữa các tác vụ.
3. **Role.** Trong từng câu, `convert_arguments` tạo một tập các bộ `(đầu đối số, cuối đối số, loại sự kiện, vai trò)`. Hai liên kết có cùng cả bốn trường được tính một lần dù nối với hai trigger khác vị trí. Role ID dùng ba trường đầu để xét khớp, Role dùng cả bốn. Cả hai đều không yêu cầu khớp trực tiếp biên trigger hay loại thực thể. Hai vai khác nhau trên cùng đối số và loại sự kiện vẫn là hai mục trong tập trước khi xét khớp.

### 4.4.3. Kiểm chứng bằng ví dụ chấm tay

Dùng câu `demo-1` ở mục 4.2, lấy đồ thị sau phép chiếu làm nhãn chuẩn. Giả sử mô hình dự đoán đúng trigger `attacked` với loại `Attack`, tìm thấy Lan và Nam nhưng bỏ sót Hue. Cả hai đề cập dự đoán đều được nhận diện là tên riêng. Nhãn `NAM` trong ví dụ được chọn có chủ đích để minh họa sự khác biệt giữa Mention và Entity.

| Đề cập | Nhãn chuẩn | Dự đoán | Kết quả |
|---|---|---|---|
| Lan `[0, 1)` | `PER`, `NAM`, `Attacker` | `PER`, `NAM`, `Attacker` | Đúng thực thể và vai trò |
| Nam `[2, 3)` | `PER`, `NAM`, `Target` | `ORG`, `NAM`, `Victim` | Đúng Mention và Role ID, sai Entity và Role |
| Hue `[4, 5)` | `GPE`, `NAM`, `Place` | Bỏ sót | Thiếu một thực thể và một đối số |

Đối với **Role**, trong hai dự đoán chỉ có `Attacker` đúng. `Victim` là một dự đoán sai. Hai vai chuẩn `Target` và `Place` chưa được tìm thấy đúng. Do đó $TP=1$, $FP=1$, $FN=2$, suy ra $P=1/2$, $R=1/3$ và $F_1=2/5=40\%$. Với **Role ID**, Nam vẫn được tính đúng vì đúng biên và loại sự kiện. Số mục đúng tăng lên hai và F1 đạt 80%.

**Bảng 4.8. Kết quả chạy ví dụ giả lập bằng bộ chấm chính thức, thang 0–100**

| Chỉ số | TP | FP | FN | P | R | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Entity | 1 | 1 | 2 | 50,00 | 33,33 | 40,00 |
| Mention | 2 | 0 | 1 | 100,00 | 66,67 | 80,00 |
| Trigger ID | 1 | 0 | 0 | 100,00 | 100,00 | 100,00 |
| Trigger | 1 | 0 | 0 | 100,00 | 100,00 | 100,00 |
| Role ID | 2 | 0 | 1 | 100,00 | 66,67 | 80,00 |
| Role | 1 | 1 | 2 | 50,00 | 33,33 | 40,00 |
| Relation | 0 | 0 | 0 | 0,00 | 0,00 | 0,00 |

[Chương trình kiểm tra](../scripts/verify_ch04.py) đã đối chiếu cả bảy bộ P/R/F1 với `scorer.py` nguyên bản. Khi **chỉ đổi loại sự kiện** thành `Injure`, Trigger ID F1 vẫn là 100, còn Trigger, Role ID và Role F1 đều bằng 0. Khi **chỉ đổi biên trigger** từ `[1, 2)` thành `[1, 3)` và giữ `Attack`, hai điểm trigger đều bằng 0 nhưng Role ID và Role F1 vẫn lần lượt là 80 và 40. Đây là phép kiểm tra định nghĩa chỉ số trên dữ liệu giả lập. Kết quả học máy của nhóm được báo cáo riêng ở mục 4.8.

### 4.4.4. Lựa chọn mô hình và cách diễn giải kết quả

Theo `train.py` dòng 161–207, OneIE chấm cả dev và test sau mỗi epoch. Mốc lưu mô hình là khi **Role F1 trên dev tăng nghiêm ngặt**. [Hàm `parse_oneie_log`](../src/extracto/evaluation/oneie_analysis.py#L13-L47) cũng chọn bản ghi có `dev.role.f` cao nhất và giữ bản đầu nếu hòa. Hai cấu hình đều chọn epoch 2, tức lượt thứ ba khi đánh số từ 0. Các điểm test ở những epoch còn lại chỉ dùng để mô tả diễn biến.

Có thể kiểm tra tính nhất quán của [điểm test R2](../experiments/error_analysis/oneie_r2_metrics.json) bằng số đối số chuẩn ở Bảng 4.5. Với 531 mục chuẩn, recall 0,276836 tương ứng 147 mục đúng. Precision 0,3828125 tương ứng 384 mục dự đoán. Từ đó $F_1=2\times147/(531+384)\approx 32{,}13\%$. Đây là phép suy ngược từ tỷ lệ đã lưu và số đếm chuẩn trên bản dữ liệu kiểm tra, chưa thay thế việc chấm lại dự đoán gốc.

[`extract_error_cases`](../src/extracto/evaluation/oneie_analysis.py#L148-L291) phục vụ phân tích lỗi theo **cặp biên trigger và thực thể**, còn bộ chấm chính thức dùng biên đối số và loại sự kiện. Công cụ nội bộ chỉ tăng `sentences_with_errors` khi phát hiện sai lệch trigger hoặc đối số. Vì vậy, [231/488 bản ghi, tương đương 47,34%](../experiments/error_analysis/oneie_r2_error_slices.csv), là tỷ lệ câu có sai lệch ở hai nhóm đó. Câu chỉ sai thực thể có thể nằm ngoài 231 câu này. Không dùng số liên kết thiếu và dư trong CSV để tính lại Role F1.

### 4.4.5. Giới hạn so sánh với các nghiên cứu khác

Chẳng hạn, nếu một vai trò xuất hiện 100 lần còn một vai trò khác chỉ xuất hiện một lần, mỗi lần xuất hiện đều tham gia vào các số đếm khi tính micro-F1. Nếu tính F1 cho từng vai trò rồi lấy trung bình, hai vai trò có trọng số ngang nhau. Đây là một lý do khiến hai nghiên cứu cùng báo cáo Role F1 nhưng trả lời các câu hỏi khác nhau.

| Nghiên cứu | Đơn vị hoặc cách tổng hợp | Hệ quả khi đối chiếu |
|---|---|---|
| Extracto theo OneIE (P2) | Dự đoán đồng thời các thành phần đồ thị trong câu, chấm micro-F1 riêng từng tác vụ | Có thể đối chiếu R2 và R3 trên cùng cách chiếu, cùng tập và cùng bộ chấm |
| [WikiEvents gốc, mục 3.1](https://aclanthology.org/2021.naacl-main.69.pdf#page=5) | Head F1 xét biên đề cập chuẩn theo quy ước từ trung tâm. Coref F1 có thể công nhận đề cập đồng tham chiếu | Extracto không dùng cụm đồng tham chiếu để công nhận một biên thay thế |
| [Shaar và cộng sự (P3), mục 6, tr. 1566–1567](https://aclanthology.org/2025.tacl-1.71.pdf#page=8) | Căn chỉnh các mẫu sự kiện ở cấp tài liệu rồi tính micro-F1 kết hợp loại sự kiện và vai trò. Bản chấm của nghiên cứu này bỏ điều kiện chấm theo biên | Dù cùng dùng WikiEvents, đại lượng này khác Role F1 cấp câu |
| [Gatto và cộng sự (P4), mục 4.5, tr. 25114](https://aclanthology.org/2025.acl-long.1221.pdf#page=6) | Role-F1 là trung bình không trọng số của F1 tính riêng cho từng vai trò | Mỗi loại vai trò có trọng số bằng nhau, trong khi micro-F1 của OneIE chịu ảnh hưởng nhiều hơn từ vai trò phổ biến |

Những khác biệt này giới hạn kết luận của nhóm ở **tái lập một phần**. P3 và P4 giúp đặt câu hỏi về ngữ cảnh và vai trò hiếm. Xếp hạng các mô hình bằng các cột cùng tên F1 sẽ bỏ qua khác biệt về đầu vào, điều kiện trigger, phạm vi nhãn và quy tắc khớp.

## 4.5. Hồ sơ dữ liệu và khả năng tái lập

### 4.5.1. Định danh bản dữ liệu

Nhóm lập [`docs/wikievents/data_manifest.json`](../docs/wikievents/data_manifest.json) theo [quy ước hồ sơ dữ liệu của Extracto](../docs/data_manifest.md). Hồ sơ tách **bản kiểm tra độc lập ngày 17/12/2026** khỏi **lượt thực nghiệm Colab** có mã `r2_r3_oneie_wikievents_20261213T110208Z`. Ngày kiểm tra là ngày lấy các tệp để đối chiếu chương này. Ngày tải ban đầu của lượt Colab và thời kỳ thu thập toàn bộ tin bài chưa được xác định.

| Thành phần | Giá trị hoặc cách truy vết |
|---|---|
| Nguồn dữ liệu | [Kho `raspberryice/gen-arg` tại bản đã kiểm tra](https://github.com/raspberryice/gen-arg/tree/253e0889b2377e0f7084cb406cf5d4142ee8a365). Mã Git định danh tài liệu hướng dẫn tải, còn từng tệp S3 được định danh bằng SHA-256 |
| Mã tập và nội dung | `train`, `dev`, `test`. Hồ sơ lưu URL, mã băm tệp gốc, mã băm dãy `doc_id` và dãy `sent_id` được giữ. Để tái tạo mã băm ID, nối các ID theo đúng thứ tự nguồn, thêm LF sau **mỗi** ID, mã hóa UTF-8 rồi tính SHA-256 |
| Cấu trúc nhãn | `entity_types`, `event_types`, `argument_roles` liệt kê các nhãn quan sát được. `trigger_schema` và `offset_convention` ghi quy ước đầu vào và biên |
| Mã xử lý | Lượt Colab được báo cáo ở `e29530c`. Bản tóm tắt kết quả được lưu ở `98cfaa0`. Bản đối chiếu dùng bộ chuyển đổi ở `f00d5bc` |
| Tiền xử lý | Giữ nguyên kiểu chữ. Trong lần kiểm tra, chạy riêng `BasicTokenizer` và `WordpieceTokenizer` từ mã Transformers 3.0.2 trên Python 3.12.14 với từ vựng `bert-large-cased`. Mã băm từ vựng và tệp tokenizer nằm trong `preprocessing` |
| Phiên bản OneIE | [Gói phần mềm v0.4.8](https://drive.google.com/file/d/1wDzg_NR1RND40oFAE1xlhlierpJcfVvt/view) được liên kết từ [trang phát hành](https://blender.cs.illinois.edu/software/oneie/). Hồ sơ lưu SHA-256 của gói vừa kiểm tra và tệp `scorer.py` |
| Chất lượng và quyền chia sẻ | `source_quality` và `quality_checks` ghi kết quả kiểm tra biên, nội dung và trùng lặp. `license`, `restrictions` và `redistribution` ghi phạm vi sử dụng đã xác minh |

Các mã băm rút gọn dưới đây dùng để tra cứu nhanh. [Hồ sơ JSON](../docs/wikievents/data_manifest.json) giữ đủ 64 ký tự để kiểm tra.

| Tập | SHA-256 tệp nguồn, 12 ký tự đầu | Dãy ID tài liệu | Dãy ID câu sau lọc |
|---|---|---|---|
| Train | `c422502da583` | `921d2b1a037a` | `a5b080e7d89b` |
| Dev | `74a6cbef44c4` | `dda6f46e8416` | `953d198a3176` |
| Test | `9885c0d94e40` | `43319e6411de` | `eeb868c50765` |

### 4.5.2. Đối chiếu quy trình thực nghiệm

Ba mức cấu hình cần được tách biệt khi mô tả mức tái lập. [Lin và cộng sự, mục 4.2, tr. 8003–8004](https://aclanthology.org/2020.acl-main.713.pdf#page=5) ghi **80 epoch**, độ rộng tìm kiếm chùm 10 và báo cáo điểm trung bình qua nhiều lượt. Tệp `config/example.json` trong OneIE v0.4.8 đặt **60 epoch** và độ rộng 20. [Cấu hình nhóm](../configs/oneie_wikievents_r2_r3.json) giữ độ rộng 20 nhưng chỉ chạy **5 epoch** cho mỗi lượt trên WikiEvents. Vì vậy, mốc 60 thuộc cấu hình ví dụ của phần mềm.

Trong bản phát hành đã kiểm tra, `global_features=[]` chọn toàn bộ nhóm đặc trưng mặc định khi `use_global_features=true`. Có thể đối chiếu `model.py` dòng 581–588 và `global_feature.py` dòng 294–316. Cờ bật/tắt chi phối cả thành phần huấn luyện và tính điểm khi giải mã. Cả hai lượt vẫn nhận cùng các bảng ràng buộc từ train. Do mỗi cấu hình chỉ có một lượt và chưa có seed cố định được ghi nhận, chênh lệch R2/R3 ở phần sau là kết quả quan sát của cặp chạy này.

### 4.5.3. Cách kiểm tra lại

Từ thư mục gốc Extracto, có thể kiểm tra ví dụ ở Bảng 4.8 chỉ bằng Python và tệp `scorer.py` gốc. Lệnh thứ hai dùng thêm thư mục chứa ba tệp JSONL nguồn và thư mục `wikievents_oneie` do [notebook](../experiments/notebooks/oneie_r2_r3_experiments.ipynb) tạo trước lọc. Các biến môi trường dưới đây lần lượt chỉ tới tệp bộ chấm, thư mục dữ liệu gốc và thư mục đã chuyển đổi.

```powershell
python -B scripts/verify_ch04.py --scorer "$env:ONEIE_SCORER"
python -B scripts/verify_ch04.py --raw-dir "$env:WIKIEVENTS_RAW" --projected-dir "$env:WIKIEVENTS_ONEIE"
```

[`verify_ch04.py`](../scripts/verify_ch04.py) không tải dữ liệu, không cập nhật mô hình và không ghi đè kết quả. Lệnh đầu kiểm tra mã băm bộ chấm trước khi chạy ví dụ. Lệnh sau đối chiếu mã băm, ánh xạ nhãn, độ dài mảnh, số lượng trước và sau lọc cùng mức trùng lặp giữa các tập. Các phép kiểm tra bổ sung về chuỗi ký tự và số đối số chuẩn sau khi gộp được lưu riêng trong `source_quality` và `oneie_gold`.

Kết quả kiểm tra xác nhận quy trình chuẩn bị dữ liệu và cách diễn giải chỉ số. Để tái chấm độc lập lượt R2/R3, cần có thêm dự đoán gốc theo `sent_id`, cấu hình thực thi, log chọn epoch và bản nhãn chuẩn tương ứng của lần chạy. Phần [4.6–4.10](ch04_oneie_experiments.md) trình bày môi trường, các điểm nhóm đã lưu và những trường hợp dự đoán sai.

### Tài liệu tham khảo cho mục 4.1–4.5

- **P1.** Qian Li và cộng sự (2024). [A Survey on Deep Learning Event Extraction: Approaches and Applications](https://doi.org/10.1109/TNNLS.2022.3213168). *IEEE Transactions on Neural Networks and Learning Systems*, 35(5), 6301–6321. Mục 7 về các độ đo.
- **P2.** Ying Lin, Heng Ji, Fei Huang và Lingfei Wu (2020). [A Joint Neural Model for Information Extraction with Global Features](https://aclanthology.org/2020.acl-main.713/). *ACL*, 7999–8009. Mục 4.1–4.2 và Bảng 2.
- **P3.** Shaden Shaar, Wayne Chen, Maitreyi Chatterjee, Barry Wang, Wenting Zhao và Claire Cardie (2025). [Are Triggers Needed for Document-Level Event Extraction?](https://aclanthology.org/2025.tacl-1.71/). *Transactions of the Association for Computational Linguistics*, 13, 1560–1577. Mục 6 và chú thích 6.
- **P4.** Joseph Gatto, Omar Sharif, Parker Seegmiller và Sarah M. Preum (2025). [Document-Level Event-Argument Data Augmentation for Challenging Role Types](https://aclanthology.org/2025.acl-long.1221/). *ACL*, 25109–25131. Mục 4.5.
- **WikiEvents.** Sha Li, Heng Ji và Jiawei Han (2021). [Document-Level Event Argument Extraction by Conditional Generation](https://aclanthology.org/2021.naacl-main.69/). *NAACL-HLT*, 894–908. Mục 3, Bảng 2 và phụ lục về gán nhãn.
- **ACE 2005.** Christopher Walker, Stephanie Strassel, Julie Medero và Kazuaki Maeda (2006). [ACE 2005 Multilingual Training Corpus, LDC2006T06](https://doi.org/10.35111/mwxc-vh88). Linguistic Data Consortium.
