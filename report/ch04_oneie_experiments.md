# Chương 4 — Thực nghiệm OneIE và phân tích lỗi

**Phụ trách theo kế hoạch nhóm:** Đức Cường  
**Phạm vi:** Nửa sau Chương 4; thực nghiệm thực tế mô hình OneIE trên dữ liệu WikiEvents và phân tích lỗi dự đoán  

> **Lưu ý minh bạch học thuật:** Mọi chỉ số, bảng biểu và ví dụ lỗi trong chương này đều là **kết quả do nhóm tự chạy** trên hệ thống tái lập của đề tài (tách biệt hoàn toàn với kết quả công bố trên ACE 2005 của bài báo OneIE gốc). Nguồn đối chứng lưu tại [configs/oneie_wikievents_r2_r3.json](../configs/oneie_wikievents_r2_r3.json), [experiments/error_analysis/oneie_r2_metrics.json](../experiments/error_analysis/oneie_r2_metrics.json), [experiments/error_analysis/oneie_r2_error_slices.csv](../experiments/error_analysis/oneie_r2_error_slices.csv) và [experiments/error_analysis/oneie_r2_error_cases.md](../experiments/error_analysis/oneie_r2_error_cases.md).

---

## 4.6. Môi trường và khả năng chạy

### 4.6.1. Mã nguồn, môi trường phần mềm và phần cứng
- **Repository nhóm:** `Extracto` (`main`, cấu hình chạy chính thức ở commit `e29530c`; lưu kết quả kiểm chứng ở commit `98cfaa0`). Toàn bộ bộ kiểm thử tự động trên máy cục bộ (Python `3.12.10`) và trên Colab đạt **14/14 unit tests pass** (`python -m unittest discover -s tests -v`).
- **Mã nguồn mô hình gốc:** Gói phát hành **OneIE v0.4.8** (`oneie_v0.4.8`) tải từ liên kết phân phối chính thức của UIUC BLENDER Lab (`1wDzg_NR1RND40oFAE1xlhlierpJcfVvt`). Các liên kết Google Drive chứa checkpoint huấn luyện sẵn trên ACE 2005 tại trang chủ dự án đều trả về lỗi HTTP `404`, nên nhóm tiến hành huấn luyện trực tiếp từ trọng số pretrained encoder.
- **Môi trường chạy cô lập (`oneie` conda env trên Linux Colab):**
  - Python `3.8.20` (cài qua `conda-forge` để tránh xung đột phiên bản với Python mặc định của Colab),
  - PyTorch `1.13.1+cu117` (`torch.cuda.is_available() == True`),
  - `transformers==3.0.2`, `tqdm`, `lxml`, `nltk` (đã tải cả `punkt` và `punkt_tab`), `six`.
- **Backbone encoder:** `bert-large-cased` tải trực tiếp `config.json`, `vocab.txt`, `tokenizer_config.json` và `pytorch_model.bin` từ `huggingface.co/google-bert/bert-large-cased`, ánh xạ qua symlink vào thư mục `oneie_v0.4.8/bert-large-cased` để khắc phục lỗi URL S3 cũ trong `transformers==3.0.2` đồng thời thỏa mãn kiểm tra tiền tố `bert-` trong `config.py`.
- **Phần cứng & thời gian thực thi:**
  - **Đợt chạy kiểm chứng R1 (Smoke test):** Google Colab **Tesla T4** (`15.360 MiB` VRAM), tốc độ ~10 phút/epoch.
  - **Đợt chạy chính thức R2 & R3 (`r2_r3_oneie_wikievents_20261213T110208Z`):** Google Colab Pro **NVIDIA A100-SXM4-40GB** (`40.960 MiB` VRAM, Driver `580.82.07`, CUDA `13.0`), tốc độ ~5,4 phút/epoch cho R2.

### 4.6.2. Dữ liệu, phép chiếu cấp câu và bộ chấm điểm
Do bộ dữ liệu chuẩn **ACE 2005 (LDC2006T06)** của bài báo gốc bị giới hạn bản quyền LDC, nhóm sử dụng bộ dữ liệu mở **WikiEvents** (`raspberryice/gen-arg`) và chuyển đổi sang định dạng JSONL cấp câu của OneIE thông qua script [convert_wikievents_to_oneie.py](../scripts/convert_wikievents_to_oneie.py) với tokenizer `bert-large-cased`.

| Tập dữ liệu | Tài liệu gốc | Câu sau tách | Câu nạp vào `train.py` | Câu bị lọc quá độ dài | Entity mentions | Event mentions | Argument giữ lại | Argument xuyên câu bị loại |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Train** | 206 | 5.262 | 5.173 | 89 | 28.296 | 3.241 | 4.520 | 22 |
| **Dev** | 20 | 378 | 377 | 1 | 2.256 | 345 | 426 | 2 |
| **Test** | 20 | 492 | 488 | 4 | 2.673 | 365 | 563 | 3 |

Các quy ước kiểm soát chất lượng dữ liệu được áp dụng:
- **Không có nhãn quan hệ:** Kiểm tra trực tiếp trên toàn bộ tập `train.jsonl` của WikiEvents cho thấy `relation_mentions = 0`, do đó mọi bản ghi chuyển đổi đều đặt `relation_mentions: []` và `symmetric_relations: []`.
- **Chống rò rỉ dữ liệu ở `valid_patterns`:** Ba tệp ràng buộc cấu trúc (`event_role.json`, `role_entity.json`, `relation_entity.json = {}`) cho **17** loại thực thể, **49** loại sự kiện và **57** vai trò argument của WikiEvents được sinh **duy nhất từ tập `train.oneie.json`**, không chạm vào `dev` hay `test`.
- **Scorer:** Sử dụng hàm `score_graphs` tích hợp sẵn trong `oneie_v0.4.8/scorer.py` để tính Precision, Recall, F1 cho từng tác vụ (`entity`, `mention`, `trigger_id`, `trigger`, `relation`, `role_id`, `role`). Điểm `best_epoch` được chọn theo chỉ số **Dev Role F1** (khớp logic `best_score_by_task(log_file, 'role')` của `train.py`).

### 4.6.3. Lệnh chạy và siêu tham số chính
Cả hai thí nghiệm chính dùng chung siêu tham số (`configs/oneie_wikievents_r2_r3.json`): `batch_size = 8`, `eval_batch_size = 8`, `beam_size = 20`, `learning_rate = 1e-3`, `bert_learning_rate = 1e-5`, `warmup_epoch = 1`, `max_epoch = 5`, `use_extra_bert = true` (`extra_bert = -3`).

```bash
PYTHONPATH=/content/oneie_release/oneie_v0.4.8 PYTHONUNBUFFERED=1 \
  /usr/local/miniconda/envs/oneie/bin/python -u train.py -c <config_path>
```

*(Lưu ý: `train.py` gốc của OneIE v0.4.8 không thiết lập seed ngẫu nhiên cố định trong mã nguồn).*

---

## 4.7. Quy trình thực nghiệm

Quy trình được thực hiện tuần tự qua 3 bước kiểm soát chặt chẽ theo [experiment_protocol.md](../docs/experiment_protocol.md):

1. **R1 — Smoke test & kiểm chứng pipeline (trên T4 GPU):**
   - Chạy thử `train.py` với `max_epoch = 1` trên tập WikiEvents để xác nhận khả năng nạp toàn bộ dữ liệu, sinh checkpoint `best.role.mdl` (~1,36 GB), `log.txt`, `result.dev.json` và `result.test.json` (`Return code: 0`).
   - Chạy thử suy luận `predict.py` ở chế độ văn bản thuần (`--format txt --gpu`) trên tệp mẫu [synthetic_event.txt](../experiments/sample_inputs/synthetic_event.txt). Bước này phát hiện hai chi tiết kỹ thuật quan trọng: cần tải thêm tài nguyên `punkt_tab` cho NLTK và không truyền cờ xuất ColdStart (`-c`) khi đầu vào là văn bản `--format txt` (vì `convert.py` đòi hỏi offset ký tự kiểu LTF).
2. **R2 — Chạy Baseline OneIE đầy đủ (`r2_baseline_global_on`, trên A100 GPU):**
   - Huấn luyện OneIE trong 5 epoch với cấu hình chuẩn `use_global_features = true`, lưu toàn bộ log tại `r2_baseline_global_on/20261213_110423/log.txt` và dự đoán tập test tại `result.test.json`.
3. **R3 — Thí nghiệm Ablation kiểm chứng Global Features (`r3_ablation_global_off`, trên A100 GPU):**
   - Giữ cố định toàn bộ dữ liệu, chia tập, backbone `bert-large-cased`, `valid_patterns`, `batch_size`, `beam_size`, lịch học và scorer; **chỉ đổi `use_global_features = false`** để đo mức suy giảm hoặc biến động F1 khi loại bỏ đặc trưng ràng buộc toàn cục.
4. **Tổng hợp và trích xuất lỗi tự động:**
   - Sử dụng [analyze_oneie_run.py](../scripts/analyze_oneie_run.py) với cờ `--gold` đối chiếu theo `sent_id` với `test.oneie.json` (do hàm `save_result()` của OneIE v0.4.8 ghi trường `"gold"` rỗng trong `result.test.json`), tạo ra `metrics.json`, `error_slices.csv` và `error_cases.md`.

---

## 4.8. Kết quả thực nghiệm

### 4.8.1. So sánh hiệu năng R2 (Global ON) và R3 (Global OFF) tại Best Epoch
Theo tiêu chí chọn mô hình theo **Dev Role F1**, cả hai lượt chạy **R2** và **R3** đều đạt `best_epoch = 2` trên tập `dev`:

| Tác vụ | R2 (`global=True`) Dev (P / R / F1) | R3 (`global=False`) Dev (P / R / F1) | Δ Dev F1 (`R3 - R2`) | R2 (`global=True`) Test (P / R / F1) | R3 (`global=False`) Test (P / R / F1) | Δ Test F1 (`R3 - R2`) |
|---|---|---|---|---|---|---|
| **Entity** | 84.00 / 83.62 / **83.81** | 83.36 / 85.65 / **84.49** | +0.68 | 88.09 / 86.73 / **87.40** | 87.29 / 87.69 / **87.49** | +0.09 |
| **Mention** | 87.62 / 87.23 / **87.43** | 87.18 / 89.58 / **88.36** | +0.93 | 91.38 / 89.97 / **90.67** | 90.59 / 91.01 / **90.80** | +0.13 |
| **Trigger ID** | 77.33 / 34.02 / **47.25** | 76.54 / 40.18 / **52.69** | +5.44 | 60.08 / 44.16 / **50.90** | 55.19 / 48.43 / **51.59** | +0.69 |
| **Trigger** | 74.00 / 32.55 / **45.21** | 72.07 / 37.83 / **49.62** | +4.40 | 57.36 / 42.17 / **48.60** | 52.60 / 46.15 / **49.17** | +0.56 |
| **Role ID** | 44.55 / 24.14 / **31.31** | 44.95 / 21.92 / **29.47** | **-1.84** | 42.45 / 30.70 / **35.63** | 40.54 / 25.42 / **31.25** | **-4.38** |
| **Role** | 42.73 / 23.15 / **30.03** | 44.44 / 21.67 / **29.14** | **-0.89** | 38.28 / 27.68 / **32.13** | 36.94 / 23.16 / **28.47** | **-3.66** |
| **Relation** | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 |

### 4.8.2. Diễn biến F1 trên tập Test qua 5 Epoch (Epoch 0 → Epoch 4)

| Epoch | R2 Entity F1 | R3 Entity F1 | R2 Trigger F1 | R3 Trigger F1 | R2 Role F1 | R3 Role F1 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 85.25 | 84.86 | 42.09 | 45.77 | 14.04 | 12.21 |
| 1 | 87.79 | 87.24 | 47.88 | 48.34 | 31.87 | 27.77 |
| 2 *(Best Dev Role)* | 87.40 | 87.49 | 48.60 | 49.17 | **32.13** | **28.47** |
| 3 | 88.09 | 88.32 | 47.85 | 51.25 | 33.33 | 31.26 |
| 4 | 88.23 | 88.67 | 50.68 | 51.47 | **34.96** | **33.94** |

### 4.8.3. Nhận xét chính và khác biệt so với protocol gốc
1. **Tác động của Global Features tập trung ở liên kết Role (Event Argument):** Khi tắt `use_global_features` (R3), chỉ số **Test Role F1 giảm `3,66` điểm (`32,13% → 28,47%`)** và **Test Role ID F1 giảm `4,38` điểm (`35,63% → 31,25%`)** tại `best_epoch = 2`; trong toàn bộ cả 5 epoch (0 → 4), Test Role F1 của R2 đều cao hơn R3 (`14,04 > 12,21`; `31,87 > 27,77`; `32,13 > 28,47`; `33,33 > 31,26`; `34,96 > 33,94`).
2. **Đánh đổi giữa tầng cục bộ và ràng buộc toàn cục ở giai đoạn đầu:** Ngược lại, ở 5 epoch đầu tiên, bản tắt global features (R3) lại đạt Recall và F1 của Trigger cao hơn nhẹ (Test Trigger `+0,56` điểm tại Epoch 2, Dev Trigger `+4,40` điểm). Điều này cho thấy ràng buộc toàn cục giúp sàng lọc và liên kết nhất quán các cặp Trigger–Entity thành Role hợp lệ, nhưng cũng có xu hướng khắt khe hơn đối với các trigger đơn lẻ khi mô hình chưa hội tụ hoàn toàn ở epoch thấp.
3. **Khác biệt so với bài báo gốc:** Thực nghiệm này là **partial replication 5 epoch trên WikiEvents** (không có nhãn quan hệ, `49` loại sự kiện và `57` vai trò với nhiều chuỗi con phức tạp như `ArtifactExistence.DamageDestroyDisableDismantle.*`), khác với thiết lập **60 epoch trên ACE 2005** của bài báo gốc (`33` loại sự kiện, có đầy đủ nhãn quan hệ). Vì vậy không so sánh trực tiếp giá trị F1 tuyệt đối giữa hai bộ dữ liệu.

---

## 4.9. Phân tích 10 trường hợp dự đoán sai

### 4.9.1. Thống kê tổng hợp lát cắt lỗi trên tập Test (R2, `best_epoch = 2`)
Từ [oneie_r2_error_slices.csv](../experiments/error_analysis/oneie_r2_error_slices.csv), trên tổng số **`488` câu** của tập `test`, có **`231` câu** chứa ít nhất một lỗi dự đoán:

| Nhóm lỗi | Số lượng trên 488 câu Test | Ghi chú |
|---|---:|---|
| `entity_miss` / `entity_mismatch` / `entity_spurious` | 260 / 84 / 220 | Lỗi nhận diện và phân loại biên thực thể |
| `trigger_miss` / `trigger_mismatch` / `trigger_spurious` | 196 / 7 / 103 | Phần lớn lỗi trigger là bỏ sót (`miss`) hoặc sinh dư (`spurious`) |
| `argument_miss` / `role_classification` / `argument_spurious` | 373 / 17 / 253 | Bỏ sót argument (`373`) áp đảo lỗi nhầm tên vai (`17`) |

### 4.9.2. Phân tích chi tiết 10 ca lỗi điển hình
Tất cả 10 trường hợp dưới đây đều trích nguyên văn từ [oneie_r2_error_cases.md](../experiments/error_analysis/oneie_r2_error_cases.md) (run `r2_r3_oneie_wikievents_20261213T110208Z`, `best_epoch = 2`, đối chiếu với `test.oneie.json`):

1. **Case 1 (`wiki_mass_car_bombings_1_news_8-0`):**
   - *Câu:* `"The Taliban killed more than 100 members of the Afghan security forces inside a military compound in central Maidan Wardak province on Monday , a senior defense official said ."`
   - *Kỳ vọng vs. Dự đoán:* Kỳ vọng `killed -> The Taliban (Killer)`; Dự đoán thiếu (`entity_not_predicted`), đồng thời sinh dư `killed -> Taliban (Killer)` và `killed -> Maidan Wardak province (Place)`.
   - *Loại lỗi & Nguyên nhân:* **Boundary/offset mismatch (Entity → Argument).** Mô hình nhận diện đúng thực thể cốt lõi nhưng cắt bỏ mạo từ `The` (`Taliban` thay vì `The Taliban`), nên khi khớp chính xác span, tham số chuẩn bị tính là thiếu (`miss`) còn dự đoán bị tính là dư (`spurious`).
2. **Case 2 (`wiki_mass_car_bombings_1_news_8-1`):**
   - *Câu:* `"... killed in the explosion inside the military training center ..."`
   - *Kỳ vọng vs. Dự đoán:* Kỳ vọng `explosion (Conflict.Attack.DetonateExplode)` và `explosion -> training center (Place)`; Dự đoán `<missing>`.
   - *Loại lỗi & Nguyên nhân:* **Trigger miss → Argument miss (`trigger_not_predicted`).** Khi trigger danh từ `explosion` bị bỏ sót, toàn bộ cấu trúc vai trò phụ thuộc (`training center`) cũng mất theo — biểu hiện điển hình của phụ thuộc dây chuyền từ trigger sang argument.
3. **Case 3 (`wiki_mass_car_bombings_1_news_8-2`):**
   - *Câu:* `"... the assault began on Monday morning when the attackers rammed a car full explosives through a military checkpoint and detonated the vehicle inside the campus ..."`
   - *Kỳ vọng vs. Dự đoán:* Bỏ sót trigger `the assault`; với trigger `detonated`, thiếu `detonated -> campus (Target)` (`link_missed`), nhưng lại gán dư `attackers (Attacker)` và `checkpoint (Target)`.
   - *Loại lỗi & Nguyên nhân:* **Trigger miss + Argument link error.** Câu dài nhiều mệnh đề (tổng 50+ token) khiến mô hình bắt nhầm thực thể gần động từ (`checkpoint`) thay vì thực thể đích gắn với `detonated` (`campus`), đồng thời bỏ sót trigger đa từ `the assault`.
4. **Case 4 (`wiki_mass_car_bombings_1_news_8-3`):**
   - *Câu:* `"Two gunmen entered the campus right after the explosion and shot at many Afghan soldiers before being gunned down during the clashes ."`
   - *Kỳ vọng vs. Dự đoán:* `shot` kỳ vọng `Conflict.Attack.DetonateExplode` nhưng dự đoán thành `Conflict.Attack.Unspecified`; thiếu `shot -> campus (Place)`; sinh dư sự kiện `gunned (Life.Die.Unspecified)` kèm các vai `gunmen (Killer)`, `campus (Place)`, `soldiers (Victim)`.
   - *Loại lỗi & Nguyên nhân:* **Trigger mismatch + Spurious event.** Nhầm subtype giữa `DetonateExplode` (quy ước gộp toàn bộ vụ đánh bom trong tài liệu) và `Unspecified` (nhìn thuần túy theo ngữ nghĩa động từ `shot`), đồng thời dự đoán thêm sự kiện `gunned` hợp lý về ngữ nghĩa nhưng không được gán nhãn trong gold của câu này.
5. **Case 5 (`wiki_mass_car_bombings_1_news_8-4`):**
   - *Câu:* `"... used U . S . - made armored Humvee vehicles captured from Afghan forces as a car bomb in order to breach the military fortifications ."`
   - *Kỳ vọng vs. Dự đoán:* Không có sự kiện gold trong câu; mô hình dự đoán `breach (ArtifactExistence.DamageDestroyDisableDismantle.Unspecified)` với 4 argument `Humvee`, `vehicles`, `car`, `bomb` cùng vai `Instrument`.
   - *Loại lỗi & Nguyên nhân:* **Trigger spurious & Argument spurious (lặp đồng tham chiếu cục bộ).** Mô hình nhận diện các từ chỉ phương tiện/vũ khí đồng quy chiếu (`Humvee`, `vehicles`, `car`, `bomb`) thành 4 argument `Instrument` riêng biệt cho cùng một trigger dự đoán dư.
6. **Case 6 (`wiki_mass_car_bombings_1_news_8-5`):**
   - *Câu:* `"... more than 100 members of National Directorate of Security ( NDS ) were killed in the complex attack ."`
   - *Kỳ vọng vs. Dự đoán:* Bỏ sót trigger `attack (Conflict.Attack.DetonateExplode)` cùng 2 argument (`complex (Place)`, `members (Target)`), và thiếu liên kết `killed -> complex (Place)`.
   - *Loại lỗi & Nguyên nhân:* **Trigger miss + Co-occurring event interference.** Câu chứa hai trigger gần nhau (`killed` và `attack`); mô hình chỉ giữ lại một phần cấu trúc quanh `killed` và bỏ sót `attack` cùng ngữ cảnh rút gọn `complex`.
7. **Case 7 (`wiki_mass_car_bombings_1_news_8-6`):**
   - *Câu:* `"\" I have been in touch with the NDS official in the province ... \""`
   - *Kỳ vọng vs. Dự đoán:* Bỏ sót trigger đa từ `been in touch (Contact.Contact.Correspondence)` và cả 2 vai `I (Participant)`, `official (Participant)`.
   - *Loại lỗi & Nguyên nhân:* **Trigger miss (cụm động từ đa từ / loại sự kiện ít phổ biến).** OneIE xử lý cụm đa từ (`been in touch`) kém ổn định hơn trigger đơn từ khi mới huấn luyện 5 epoch.
8. **Case 8 (`wiki_mass_car_bombings_1_news_8-7`):**
   - *Câu:* `"Sharif Hotak , a member of the provincial council in Maidan Wardak said he saw bodies of 35 Afghan forces in the hospital ."`
   - *Kỳ vọng vs. Dự đoán:* Bỏ sót `saw (Cognitive.IdentifyCategorize.Unspecified)` cùng `bodies (IdentifiedObject)` và `he (Identifier)`.
   - *Loại lỗi & Nguyên nhân:* **Trigger miss (động từ tri giác/nhận thức).** Động từ phổ thông như `saw` xuất hiện nhiều trong văn bản nhưng không phải lúc nào cũng là trigger sự kiện, dẫn đến Recall thấp ở pha đầu huấn luyện.
9. **Case 9 (`wiki_mass_car_bombings_1_news_8-8`):**
   - *Câu:* `"\" Many more were killed . Several bodies were transported to Kabul city and many injured were transferred to hospitals in Kabul , \" ..."`
   - *Kỳ vọng vs. Dự đoán:* Bỏ sót `transferred (Movement.Transportation.Unspecified)` cùng 2 vai (`hospitals`, `injured`), thiếu `transported -> Kabul city (Destination)` do `entity_not_predicted`, đồng thời dự đoán dư `killed (Life.Die.Unspecified)` và nối nhầm `transported -> hospitals (Destination)`, `transported -> forces (Transporter)`.
   - *Loại lỗi & Nguyên nhân:* **Multi-event cross-linking & Entity boundary miss.** Trong câu trích dẫn dài chứa tới 3 sự kiện song song (`killed`, `transported`, `transferred`), mô hình nối chéo argument của `transferred` (`hospitals`) sang `transported` và cắt thiếu ranh giới `Kabul city`.
10. **Case 10 (`wiki_mass_car_bombings_1_news_8-9`):**
    - *Câu:* `"\" The explosion was very powerful . The whole building has collapsed , \" he said ."`
    - *Kỳ vọng vs. Dự đoán:* Kỳ vọng không có sự kiện mới; mô hình dự đoán `collapsed (ArtifactExistence.DamageDestroyDisableDismantle.Destroy)` với `building (Artifact)`.
    - *Loại lỗi & Nguyên nhân:* **Spurious prediction / Annotation scope mismatch.** Dự đoán `collapsed -> building (Artifact)` hợp lý về mặt ngôn ngữ nhưng không nằm trong danh sách sự kiện trọng tâm được gán nhãn của tài liệu WikiEvents này.

---

## 4.10. Giới hạn

1. **Giới hạn về dữ liệu & phạm vi bài toán:**
   - Do không có quyền truy cập LDC ACE 2005, nhóm chuyển sang **WikiEvents** — bộ dữ liệu này **không có nhãn quan hệ** (`relation_mentions = 0`), nên chưa đánh giá được nhánh Relation Extraction và tương tác giữa Relation với Event trong cơ chế Global Features của OneIE.
   - Khi chiếu dữ liệu cấp tài liệu của WikiEvents xuống cấp câu, tổng cộng **`27` argument xuyên câu** (`22` train, `2` dev, `3` test) bị loại bỏ và `94` câu vượt độ dài tối đa của BERT (`89` train, `1` dev, `4` test) bị bộ nạp `IEDataset` bỏ qua. Đây là giới hạn cố hữu của kiến trúc mức câu so với các phương pháp cấp tài liệu (P3).
2. **Giới hạn về huấn luyện & tài nguyên:**
   - Do ràng buộc thời gian/tài nguyên Colab, cả R2 và R3 mới chạy **5 epoch** (so với `60` epoch trong cấu hình gốc). Biểu đồ điểm qua các epoch cho thấy mô hình vẫn đang tiếp tục tăng ở Epoch 4 (`34,96%` ở R2 và `33,94%` ở R3), chưa đạt điểm bão hòa cuối cùng.
   - Mã nguồn `train.py` gốc không cố định seed ngẫu nhiên nên thực nghiệm mới thực hiện trên một lần chạy đơn cho mỗi cấu hình (chưa có trung bình/độ lệch chuẩn qua nhiều seed).
3. **Giới hạn từ mã nguồn OneIE v0.4.8:**
   - Hàm `save_result()` lưu trường `"gold"` rỗng trong `result.test.json`, buộc phải đối chiếu bổ sung qua tham số `--gold` với `test.oneie.json`.
   - Tùy chọn `-c` (xuất ColdStart CS) trong `predict.py` không tương thích với đầu vào `--format txt` do sinh `token_ids` tuần tự thay vì offset ký tự kiểu LTF.
4. **Công việc tiếp theo (sau báo cáo):**
   - Chạy lại R2 và R3 đủ `30–60` epoch với cố định `torch.manual_seed` trên nhiều seed để xác nhận độ ổn định thống kê.
   - Kết nối trực tiếp kết quả này với Chương 5 để đối chiếu định lượng giữa mô hình **mức câu (OneIE)** và mô hình **mức tài liệu (P3)** trên cùng bộ WikiEvents.
