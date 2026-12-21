# Ví dụ đã làm: căn hộ V12 (thử nghiệm 19-20/12/2026)

Dự án thử đầu tiên của quy trình. Dùng làm ví dụ mẫu; dữ liệu đầy đủ ở `examples/can-ho-V12/`.

## Đầu vào

- Căn hộ khoảng 88 m², 8 phòng: R1 sân phơi, R2 bếp + lối vào, R3 WC1, R4 khách + bàn ăn, R5 WC2, R6 ngủ 2, R7 ngủ chính, R8 lô-gia. Trần 2,65 m.
- Không có bản vẽ ghi kích thước: kích thước đọc từ ảnh mặt bằng theo tỉ lệ 95,4 px/m (phủ bì 9,61 x 10,12 m), sai số khoảng ±5 cm.
- 31 vị trí đèn theo bản vẽ (23 đèn chung, 8 đèn nhấn: spot lavabo, spot chỉnh hướng, đèn thả, đèn tường lô-gia), cộng 3 dải LED hắt vẽ tay.
- Nội thất dựng thành hộp theo ảnh render mặt bằng.
- Máy chạy: PC Windows, DIALux evo 13.2 (bản miễn phí) cho cả vòng 1 và vòng 2, dialux-agent-toolkit, Python 3.12. Ngày 20/12/2026 máy đã nâng lên DIALux evo 14.1 (bản toolkit đã thử); vòng 3 chạy trên 14.1.

## Vòng 1: một loại đèn cho mọi vị trí

Mục đích: kiểm tra đường đi STF sang DIALux. Cả 31 vị trí dùng ERCO Skim 65362.000 (723 lm, 3000K).

Kết quả DIALux:

| Phòng | Mục tiêu (lx) | Kết quả | Nhận xét |
|---|---|---|---|
| R1 Sân phơi | 75 | 87 lx | Tính ở 0,85 m; ở sàn sẽ thấp hơn khoảng 20% |
| R2 Bếp | 200 | không có số | Không có mặt tính (STF không mang) |
| R3 WC1 | 200 | khoảng 184 lx | Thiếu nhẹ |
| R4 Khách + ăn | 150 | 172 lx, U0 0,16 | Đủ lux nhưng rất không đều: đèn dồn về một phía |
| R5 WC2 | 200 | khoảng 191 lx | Thiếu nhẹ |
| R6 Ngủ 2 | 100 | khoảng 160 lx | Dư |
| R7 Ngủ chính | 100 | khoảng 160 lx | Dư |
| R8 Lô-gia | 75 | 113 lx | Đạt |

Bài học vòng 1: bếp cần mặt tính thêm tay; phải đặt cao mặt tính từng phòng; phòng khách phải dàn đèn đều; render 3D trắng do cân bằng trắng để tự động; phòng ngủ dư sáng.

## Vòng 2: đèn thật theo từng loại

Chọn 9 loại đèn theo công năng, tất cả 3000K vàng ấm (người dùng chốt), đèn thả 2700K.

- Thay đổi khi tải file thật: bản 3000K cho ít lm hơn số 4000K đã dùng khi chọn. Skim size 3 ở 3000K chỉ tới khoảng 996 lm, nên bếp đổi sang Skim size 5 (65383.000, 1623 lm, 18,1 W).
- WC và sân phơi dùng ERCO Iku IP65; bản nháp từng để 2 đèn WC là IP20, đã sửa.
- BEGA ở lô-gia không lấy được file trắc quang. Người dùng chọn chạy bằng ERCO Iku IP65 thay cho BEGA.
- 7/9 file tải được vào `E:\Dialux\IES\ban2` (danh sách ở `luminaire_sourcing.md`, mục 6).
- Có thêm phương án phòng khách dàn đều (lưới 2x2, thêm 1 đèn) để sửa U0.

Lux dự kiến (ước tính bằng hệ số thực tế của vòng 1, chưa phải số DIALux):

| Phòng | Mục tiêu (lx) | Dự kiến, chỉ đèn chung (lx) | Dự kiến, bật hết (lx) |
|---|---|---|---|
| R1 Sân phơi | 75 | 138 | 138 |
| R2 Bếp | 200 | 293 | 293 |
| R3 WC1 | 200 | 267 | 267 |
| R4 Khách + ăn | 150 | 148 (khoảng 186 nếu dàn đều) | 259 |
| R5 WC2 | 200 | 277 | 277 |
| R6 Ngủ 2 | 100 | 130 | 164 |
| R7 Ngủ chính | 100 | 133 | 161 |
| R8 Lô-gia | 75 | 154 | 154 |

Số dự kiến tính với lm của bảng đèn trước khi có file 3000K thật, nên kết quả DIALux có thể khác.

Kết quả DIALux vòng 2 (20/12/2026, file `can_ho_V12_ban2.evo` và `.pdf`, 102 trang). Mọi phòng tính ở 0,85 m, bật hết 31 đèn: tổng 30.233 lm, 396,7 W (khoảng 4,5 W/m²).

| Phòng | Mục tiêu (lx) | Em DIALux (lx) | U0 | Nhận xét |
|---|---|---|---|---|
| R1 Sân phơi | 75 | 201 | 0,16 | Dư nhiều (268%); đèn 1137 lm là quá lớn cho 3,7 m² |
| R2 Bếp + lối vào | 200 | không có số | | Mặt làm việc có trong cây dự án nhưng DIALux bỏ ra khỏi phép tính và báo cáo (nguyên nhân: vùng sát tường bằng 0, sửa ở vòng 3) |
| R3 WC1 | 200 | 341 | 0,26 | Dư (170%) |
| R4 Khách + ăn | 150 | 220 | 0,11 | Đủ lux, độ đều rất thấp (chưa dùng phương án dàn đều) |
| R5 WC2 | 200 | 368 | 0,34 | Dư (184%) |
| R6 Ngủ 2 | 100 | 164 | khoảng 0,001 | Dư; U0 gần 0 vì tủ áo che mặt tính |
| R7 Ngủ chính | 100 | 148 | khoảng 0,001 | Đạt, dư nhẹ; U0 gần 0 vì tủ áo che mặt tính |
| R8 Lô-gia | 75 | 233 | 0,08 | Dư nhiều (311%) |

Đọc kết quả:
- Mọi phòng có số đều đủ lux; phần lớn dư. Phương án nên giảm quang thông ở sân phơi, lô-gia và WC (gói nhỏ hơn hoặc dim), dàn đều đèn phòng khách.
- Tính ở 0,85 m cho cả WC, sân, lô-gia nên số cao hơn tính ở sàn. Lần sau đặt đúng cao mặt tính từng phòng.
- U0 thấp ở sân phơi, lô-gia, phòng khách là thật (đèn ít, phòng hẹp hoặc đèn dồn một phía). U0 phòng ngủ gần 0 là do nội thất che mặt tính, không phải do đèn.
- `lux_estimate.py` cho số thấp hơn DIALux rất nhiều ở phòng nhỏ (WC: khoảng 150 lx so với 341-368 lx; sân phơi 78 so với 201 lx; lô-gia 88 so với 233 lx), một phần vì script tính ở sàn còn DIALux tính ở 0,85 m. Phòng khách, phòng ngủ lệch 33-51%. Chỉ dùng script để chọn đèn sơ bộ.
- Kết quả mẫu dạng CSV: `examples/can-ho-V12/ket_qua_dialux_ban2.csv` (dùng thử với `qc_compare.py`; Emin trong file tính lại bằng Em × U0 vì báo cáo chỉ chuyển Em và U0).

Bài học mới ở vòng 2:
- Dịch vụ "DIAL Communication Service" bị đổi về Disabled giữa chừng (DIALux tự khởi động lại). Người dùng phải đặt lại Automatic và Start bằng quyền admin.
- Trước khi xuất PDF, DIALux báo "Results are not current": phải tính lại rồi mới xuất.
- PDF in yêu cầu mặc định của DIALux (vd phòng khách ≥ 500 lx), không phải mục tiêu của mình. Khi gửi khách, kèm bảng mục tiêu riêng hoặc sửa yêu cầu trong DIALux.
- Đèn thả PH5 nhập vào ở cao 1,65 m thay vì 1,9 m đã đặt cho lần chạy (cao độ nên dùng khoảng 1,45 m): kiểm tra cao độ đèn thả sau khi thay đèn.
- PDF xuất ra lưu dưới tên mặc định, phải đổi tên cho trùng với file .evo.

## Vòng 3: làm xong bếp và rà soát trên DIALux 14.1

Máy đã nâng lên DIALux evo 14.1. Mở `can_ho_V12_ban2.evo`, lưu thành `can_ho_V12_ban3.evo` (bản 2 giữ nguyên), không đổi đèn (vẫn 31 đèn, 30.233 lm, 396,7 W).

- **Bếp có kết quả:** nguyên nhân bếp không được tính là vùng sát tường (wall zone) của mặt làm việc bằng 0; DIALux âm thầm bỏ mặt đó khỏi phép tính, cả ở 13.2 lẫn 14.1. Đặt 0,01 m thì bếp được tính: **209 lx** ở 0,85 m (mục tiêu 200), Emin 0, Emax 435 lx, U0 0 vì mặt tính cắt qua tủ bếp, quầy bar, tủ lạnh.
- **Kết quả bản 3** (`can_ho_V12_ban3.pdf`, 107 trang): 8/8 phòng đủ lux; Em và U0 của 7 phòng kia giống bản 2 (Emin trong CSV bản 2 là số tính lại, nên lệch vài phần mười lx). Không phòng nào đạt U0. File mẫu: `examples/can-ho-V12/ket_qua_dialux_ban3.csv`.
- **Rà soát đèn:** 31 đèn đều là file quang học thật, tọa độ X/Y khớp STF. Đèn PH5 ở 1,65 m. Skim 65362 hiện 6000 K / CRI 84 trong dự án dù file gốc là 3000 K / Ra 97 (chỉ sai phần in báo cáo, không ảnh hưởng độ rọi).
- **Bước sửa thêm (người dùng chọn, làm dở):** đặt vùng sát tường 0,5 m cho cả 8 phòng (bếp vẫn được tính, khoảng 302 lx), bắt đầu bỏ nội thất khỏi mặt tính bếp (xong quầy bar, tủ lạnh). Máy dừng vì hết hạn mức sử dụng 5 giờ trước khi xong phần nội thất, tính lại và xuất PDF; chưa thấy xác nhận đã sửa màu đèn 65362.
- **Để người dùng quyết riêng (đổi đèn/bố trí):** spot Quintessence 42035 chùm hẹp tạo điểm chói khoảng 7.000 lx (có thể đổi 42020.000 chùm rộng 996 lm); lô-gia chỉ 2 đèn, Emin 19 lx ở đầu xa; cao độ đèn thả PH5.

DIALux 14.1 khác 13.2:
- Mở file 13.2 thì 14.1 bỏ kết quả cũ (file từ 17 MB còn 0,8 MB), phải tính lại.
- Có bảng "Results overview" cho từng mặt tính; mặt không được tính hiện "-". 13.2 không báo.
- Có cảnh báo "wall zone too wide".
- Xuất PDF giữ đúng tên file.
- Hộp nhắc lưu mỗi 5 phút chặn thao tác tự động.
- Ô nhập số: có ô chỉ nhận gán giá trị trực tiếp, có ô (tọa độ đỉnh vùng khoét) chỉ nhận nhấp đúp rồi gõ.

## Khuyến nghị gửi kèm cho khách (từ thử nghiệm)

- Phòng ngủ và bếp dư khi bật hết: dùng driver dim được, cảnh sáng thường khoảng 60-70%.
- Mặt bếp cần LED gầm tủ để đạt khoảng 300 lx.
- Đèn khu ẩm từ IP44 trở lên (đã dùng IP65).
- Nói rõ đèn nào là đèn thay thế (Iku thay BEGA ở lô-gia).

## Thời gian và cách làm

- Chuẩn bị dữ liệu (đọc bản vẽ, dựng phòng, nội thất, chọn đèn, QC) làm trên cloud, song song nhiều agent, có một agent QC độc lập.
- Chạy DIALux làm trên PC, một thao tác một lúc. Người dùng phải tự xác nhận các bước tải file trên PC.
