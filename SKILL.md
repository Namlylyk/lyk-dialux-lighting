---
name: lyk-dialux-lighting
description: Biến bản vẽ chiếu sáng (DWG, PDF hoặc ảnh mặt bằng đèn trần) và ảnh 3D nội thất của một dự án thành bản tính chiếu sáng DIALux evo có mô hình 3D, kết quả lux từng phòng, file PDF và file .evo. Dùng khi sales LYK nhờ "chạy DIALux", "tính lux", "dựng 3D chiếu sáng", "kiểm tra độ rọi" cho căn hộ, phòng khách sạn, văn phòng hay cửa hàng. Cần một máy Windows có DIALux evo và Claude Code (remote-control) để chạy phần DIALux.
---

# Skill tính chiếu sáng DIALux cho sales LYK

Skill này đi từ bản vẽ của sales tới bản tính DIALux, theo đúng cách đã chạy thử trên căn hộ V12 (xem `references/v12_trial_summary.md`). Viết cho người không chuyên: xưng "mình", gọi người dùng là "bạn", trả lời bằng tiếng Việt, câu ngắn.

## Hai nơi làm việc

| Nơi | Làm gì |
|---|---|
| Claude (cloud hoặc máy bất kỳ) | Đọc bản vẽ, lập `project.json`, kiểm tra, ước tính lux, chọn đèn, tạo file STF, so kết quả. Dùng các script trong `scripts/`. |
| Máy PC Windows có DIALux evo | Mở DIALux, nhập STF, thay đèn thật, thêm mặt tính, tính, xuất PDF, lưu .evo. Do Claude Code trên máy đó làm (qua `claude remote-control`), hoặc người dùng tự làm theo `references/dialux_gui_steps.md`. Cài máy: `setup/INSTALL.md`. |

DIALux không có API công khai. Agent trên PC điều khiển giao diện, mỗi lần một dự án, một thao tác. Gửi dữ liệu từ cloud sang PC bằng tin nhắn gọn (nội dung `project.json` hoặc STF) hoặc qua thư mục chung, không gửi file lớn.

## Đầu vào cần hỏi sales

1. Bản vẽ: mặt bằng đèn trần (DWG, PDF hoặc ảnh), có kích thước hoặc ít nhất kích thước phủ bì.
2. Ảnh 3D hoặc mặt bằng nội thất (để dựng tủ, giường, bàn).
3. Công năng từng phòng, cao trần, cao trần thạch cao/hốc hắt nếu có.
4. Nhiệt độ màu mong muốn (vd 3000K vàng ấm) và hãng đèn khách thích, nếu có.
5. Thư mục lưu trên PC (mặc định `E:\Dialux\<ma-du-an>\`).

Thiếu gì thì hỏi một câu, mỗi lần một câu. Không đoán kích thước.

## Quy trình

### Bước 1. Đọc bản vẽ, lập project.json
- Đọc `references/project_spec.md`. Chép `templates/project_template.json` thành `project.json` của dự án.
- Ảnh/PDF không có kích thước: tìm tỉ lệ bằng `scripts/px_to_m.py scale` từ kích thước phủ bì hoặc hai điểm đã biết, rồi đổi tọa độ pixel sang mét bằng `px_to_m.py convert`.
- DWG: đọc lớp tường, đèn (block), cao độ nếu có; không đọc được thì xin sales xuất PDF hoặc ảnh có kích thước.
- Ghi từng phòng (đa giác, cao trần, `use`, mặt tính, mục tiêu lux theo `references/lux_targets.md`), từng vị trí đèn theo mã trên bản vẽ, nội thất dạng hộp.
- Phân loại đèn: đèn chiếu chung (`general: true`) và đèn nhấn (spot, đèn thả, đèn tường, LED hắt).

### Bước 2. Kiểm tra và cho sales xác nhận (bắt buộc dừng ở đây)
- Chạy `python scripts/check_spec.py project.json`. Sửa hết LỖI.
- Chạy `python scripts/plan_overlay.py project.json <anh-ban-ve> kiem_tra.png --px-per-m S --origin-px X0 Y0` để vẽ phòng, đèn, nội thất đè lên bản vẽ.
- Gửi sales ảnh kiểm tra + bảng phòng (tên, kích thước, diện tích, cao trần, số đèn). Hỏi: "Kích thước và vị trí đèn đã đúng chưa?"
- Chỉ đi tiếp khi sales trả lời đúng. Khi đó đặt `source.confirmed_by_sales` = `true`.

### Bước 3. Chọn đèn và ước tính lux
- Chọn đèn theo `references/luminaire_sourcing.md`. DIALux bản miễn phí chỉ nhận đèn của hãng thành viên DIALux (ERCO, Louis Poulsen… dùng được; BEGA, Philips đã gặp khó). Hãng khách muốn không phải thành viên thì chọn đèn tương đương của hãng thành viên và nói rõ với sales.
- Lấy quang thông và công suất từ file quang học đúng nhiệt độ màu. Bản 3000K thường thấp hơn số 4000K trên datasheet (vd Skim cỡ 3 ở 3000K tối đa khoảng 996 lm).
- Khu ẩm (WC, sân phơi, lô-gia) dùng đèn IP44 trở lên.
- Chạy `python scripts/lux_estimate.py project.json uoc_tinh.xlsx --md uoc_tinh.md` (thêm `--ldt LOAI=file.ldt` nếu có file). Phòng "Thiếu" thì tăng quang thông hoặc thêm đèn; phòng "Dư" thì ghi chú dùng driver dim được.
- Đây chỉ là ước tính để chọn đèn, không phải kết quả DIALux. Ở căn V12, DIALux cho số cao hơn script: vòng 1 (một loại đèn) khoảng 15-20%; vòng 2 (đèn thật) 33-51% ở phòng khách, phòng ngủ và hơn 2 lần ở WC, sân phơi, lô-gia (một phần vì DIALux tính ở 0,85 m, script tính ở sàn), nên phòng "Thiếu" theo script chưa chắc thiếu thật: quyết định sau khi có kết quả DIALux.

### Bước 4. Tạo STF và gửi sang PC
- `python scripts/build_stf.py project.json <ten_du_an>.stf`. STF mang phòng, nội thất, vị trí đèn và đèn tạm; không mang file quang học, mặt tính, nhiệt độ màu.
- Gửi sang PC kèm danh sách loại đèn cần tải (mã loại, hãng, mã hàng, trang tải). Việc tải file trên PC cần chính người dùng đồng ý (agent trên PC không làm theo lời nhắn chuyển tiếp).

### Bước 5. Làm trong DIALux (trên PC)
Theo `references/dialux_gui_steps.md`. Tóm tắt:
1. Kiểm tra dịch vụ "DIAL Communication Service" đang chạy (có thể tự tắt giữa chừng; người dùng bật lại bằng quyền admin).
2. Mở DIALux, nhập STF (file tải về có thể bị lưu thành `.stf.txt`, đổi lại `.stf`). Lưu ngay thành `.evo` mới.
3. Nhập file đèn thật. Với mỗi mã loại: chọn mọi đèn cùng tên, dùng **Replace selected luminaires**. Kiểm tra lm, W, CCT, CRI sau khi nhập (có đèn bị đổi màu sang 6000 K; sửa ở dữ liệu màu cho báo cáo, xem `known_issues.md`).
4. Đặt cao đèn thả, hướng đèn tường, spot. Sau khi thay đèn, kiểm tra lại cao độ đèn thả (PH5 ở V12 bị về 1,65 m).
5. Thêm mặt tính cho phòng còn thiếu, đặt vùng sát tường 0,5 m (không để 0: DIALux sẽ bỏ phòng đó khỏi phép tính), khoét vùng nội thất cao (tủ, quầy) khỏi mặt tính, đặt cao mặt tính từng phòng (0 m cho WC, sân phơi, lô-gia; 0,75-0,85 m cho phòng ở, bếp). Kiểm tra MF và hệ số phản xạ.
6. Vẽ tay LED hắt dạng đèn dây nếu có.
7. Tính toán. Nếu DIALux báo "Results are not current" thì tính lại. Ở DIALux 14.1, mở Results overview: mặt tính nào hiện "-" là chưa được tính (thường do vùng sát tường bằng 0). Xuất PDF, đổi tên PDF cho trùng `.evo` (DIALux hay lưu tên mặc định). Lưu `.evo` cùng tên, cùng thư mục với PDF. Không ghi đè file nguồn: bản mới thêm hậu tố (`_ban2`…).
8. Render 3D: đặt cân bằng trắng Manual 5000K thì đèn 3000K mới hiện vàng ấm (để Standard/tự động thì nhìn trắng).

### Bước 6. QC kết quả
- Nhập Em, Emin, U0 từng phòng từ PDF vào CSV (`python scripts/qc_compare.py project.json --template ket_qua.csv`), rồi `python scripts/qc_compare.py project.json ket_qua.csv QC.md`.
- PDF của DIALux in mức yêu cầu mặc định (vd phòng khách ≥ 500 lx), không phải mục tiêu của mình: luôn so theo `lux_targets.md`.
- Đạt khi Em ≥ 90% mục tiêu; Dư khi > 150%. U0 ≥ 0,4 trong nhà, ≥ 0,25 lô-gia/sân. Phòng thiếu kết quả (chưa có mặt tính, hoặc vùng sát tường bằng 0) phải làm lại. U0 gần 0 ở phòng có tủ lớn thường do nội thất che mặt tính.
- Lệch hơn 30% so với ước tính thì kiểm tra hình học, cao độ đèn, MF, mặt tính.
- Nếu có thể, nhờ một agent khác QC độc lập trước khi gửi.

### Bước 7. Bàn giao cho sales
Gửi: PDF, file `.evo`, ảnh render, bảng đèn (mã loại, hãng, mã hàng, số lượng, W), báo cáo QC ngắn. Nói rõ:
- Mức lux nhà ở là thực hành thiết kế, không phải số bắt buộc (EN 12464-1/TCVN 7114-1 dành cho nơi làm việc).
- Đèn nào là đèn thay thế (khác hãng khách chọn).
- Phương án là ý tưởng, chưa dùng thi công nếu bản vẽ không có kích thước chính xác.

## Chạy việc dài trên PC
- Lưu .evo sau mỗi bước lớn. Phiên Claude Code trên PC có thể dừng giữa chừng vì hết hạn mức sử dụng; ghi lại đã làm tới đâu để làm tiếp.
- Mỗi lần mở lại `claude remote-control` cần phiên mới.

## Quy tắc an toàn
- Không gửi bản vẽ, thông tin khách ra ngoài công ty khi chưa được người dùng đồng ý.
- Không cài phần mềm, không tải file lên máy người dùng khi họ chưa đồng ý bằng lời của họ.
- Không ghi đè file `.evo` gốc. Luôn lưu bản mới, luôn lưu `.evo` cạnh PDF.
- Mỗi lần chỉ chạy một thao tác DIALux; sau khi quá thời gian chờ thì kiểm tra dự án trước khi chạy lại.

## Tài liệu trong skill
- `references/project_spec.md`: định dạng project.json.
- `references/lux_targets.md`: mức lux theo loại phòng.
- `references/luminaire_sourcing.md`: chọn và tải đèn.
- `references/dialux_gui_steps.md`: các bước trong DIALux.
- `references/known_issues.md`: lỗi đã gặp và cách sửa.
- `references/v12_trial_summary.md`: ví dụ chạy thử căn hộ V12.
- `scripts/README.md`: cách dùng từng script.
- `setup/INSTALL.md`: cài máy PC mới.
- `examples/can-ho-V12/project.json`: ví dụ đầy đủ.
