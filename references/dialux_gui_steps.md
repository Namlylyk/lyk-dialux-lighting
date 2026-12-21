# Quy trình làm trong DIALux evo trên máy PC

Dùng cho người làm tay hoặc cho agent trên máy PC (Claude Code qua remote-control, có dialux-agent-toolkit). DIALux không có API công khai: agent điều khiển giao diện, mỗi lần một dự án, một thao tác. Khởi động nguội có thể mất vài phút.

Tên menu ghi theo DIALux evo bản tiếng Anh. Chỗ nào ghi "(tên menu có thể khác tùy phiên bản)" là chưa chắc tên chính xác; tìm mục có ý nghĩa tương tự.

## 0. Chuẩn bị

1. Có file STF của dự án (tạo bằng `scripts/build_stf.py` từ `project.json`). Nếu file tải về có đuôi `.stf.txt`, đổi lại thành `.stf`.
2. Có đủ file đèn thật trong `E:\Dialux\IES\<ma-du-an>\` (xem `luminaire_sourcing.md`).
3. Kiểm tra dịch vụ Windows **DIAL Communication Service** đang chạy (Services, trạng thái Running, Startup type Automatic). Không chạy thì không nhập được đèn. Dịch vụ có thể tự về Disabled giữa chừng; khi đó người dùng đặt lại bằng quyền admin.
4. Đặt tên file đầu ra trước: vd `E:\Dialux\<ma-du-an>\<ten>_ban1.evo` và `.pdf` cùng tên. Không ghi đè file .evo nguồn.

## 1. Mở DIALux và nhập STF

Bằng tay:
1. Mở DIALux evo, tạo dự án mới (New project / Start new project) (tên menu có thể khác tùy phiên bản).
2. File > Import > chọn file STF (mục nhập STF có thể nằm trong Import hoặc trong màn hình bắt đầu) (tên menu có thể khác tùy phiên bản).
3. Lưu ngay thành .evo với tên mới (File > Save as).

Bằng toolkit (chạy trong thư mục toolkit trên PC):

```powershell
.\.venv\Scripts\python.exe -m src.dialux_agent desktop-launch
.\.venv\Scripts\python.exe -m src.dialux_agent desktop-status
.\.venv\Scripts\python.exe -m src.dialux_agent stf-inspect <duong-dan-file.stf>
```

- `desktop-launch`: mở DIALux.
- `desktop-status`: xem DIALux đang mở dự án nào, đã sẵn sàng chưa.
- `stf-inspect`: đọc file STF, liệt kê phòng, số đèn, loại đèn để đối chiếu trước khi nhập.
- `room-create`: tạo phòng khi không đi qua STF.

Các lệnh làm việc trên dự án đang mở nhận `--expected-project <duong-dan-file.evo>` để chắc chắn agent đang thao tác đúng dự án. Cú pháp đầy đủ của từng lệnh: chạy lệnh với `--help`.

## 2. Kiểm tra phòng và nội thất

1. Đếm số phòng và so với `project.json`. Kiểm tra kích thước, cao trần.
2. Tìm khe hở giữa các phòng (vùng không thuộc phòng nào). Nếu có, vẽ thêm phòng hoặc chỉnh tường cho kín.
3. Kiểm tra hộp nội thất (giường, tủ, sofa, tủ bếp) đúng chỗ, không xuyên tường.
4. Toolkit: `desktop-read-furniture --expected-project <file.evo>` đọc danh sách nội thất trong dự án đang mở để so với `project.json`.

## 3. Nhập file đèn và thay đèn tạm

STF chỉ tạo đèn tạm, mỗi đèn thành một loại riêng. Làm cho từng mã loại (vd `DL723`):

1. Nhập file đèn thật (LDT/IES/ULD) vào dự án: tab Luminaires, Add luminaire / Import luminaire file; với .uld từ luminaires.dialux.com thì dùng nút "Send to DIALux" (tên menu có thể khác tùy phiên bản).
2. Mở file vừa nhập, ghi lại lm, W, nhiệt độ màu, CRI (V12: Skim 65362 vào dự án thành 6000 K / CRI 84, phải sửa lại). So với `luminaire_types` trong `project.json`. Lệch thì sửa `project.json` trước.
3. Chọn tất cả đèn có cùng tên loại (vd mọi đèn `DL723`).
4. Chuột phải hoặc trong thanh thuộc tính: **Replace selected luminaires**, chọn file thật. Vị trí, cao độ thường giữ nguyên, nhưng phải kiểm tra lại cao độ đèn thả (V12 bản 2: PH5 về 1,65 m thay vì 1,9 m).
5. Lặp lại cho mọi mã loại. Cuối cùng danh sách đèn không còn đèn tạm nào.

## 4. Chỉnh đèn thả, đèn tường, spot

- **Đèn thả** (vd `PEND_PH5`): đặt cao độ đáy chao. Bàn ăn 0,75 m + khoảng cách treo 0,7 m = khoảng 1,45 m. Sau khi thay đèn thật, đọc lại cao độ trong thuộc tính đèn, vì DIALux có thể đổi cao độ khi nhập.
- **Đèn tường**: sát tường (cách mặt tường vài cm, không nằm trong tường), quay mặt phát sáng ra phòng; chỉnh góc xoay quanh trục đứng.
- **Spot chỉnh hướng**: chỉnh góc nghiêng về phía tường, tranh hoặc lavabo theo bản vẽ.
- Không để hai đèn chồng vị trí, không để đèn ra ngoài phòng.

## 5. Mặt tính và cao mặt tính

STF không mang mặt tính. Với từng phòng:

1. Kiểm tra phòng có mặt làm việc (workplane) chưa. Phòng nào không có (bếp V12 không có) thì thêm: Calculation objects > Calculation surface, vẽ theo phòng (tên menu có thể khác tùy phiên bản). Toolkit chưa thêm được mặt tính, phải làm tay.
2. Đặt cao mặt tính:
   - 0 m (sàn): WC, phòng tắm, sân phơi, lô-gia, hành lang.
   - 0,75 m: phòng khách, phòng ngủ, văn phòng.
   - 0,85 m: bếp (mặt bếp).
3. Đặt dải sát tường (wall zone) giống nhau cho mọi phòng để so sánh cùng cơ sở, thường 0,5 m; ghi lại giá trị đã dùng. **Không để 0**: DIALux sẽ âm thầm bỏ mặt tính đó khỏi phép tính (bếp V12). Tối thiểu 0,01 m.
4. Khoét vùng nội thất cao hơn mặt tính (tủ bếp, quầy, tủ lạnh, tủ áo, máy giặt) ra khỏi mặt tính, nếu không U0 sẽ gần 0. Ở 14.1, tọa độ đỉnh vùng khoét nhập bằng cách nhấp đúp vào ô rồi gõ.

## 6. Hệ số duy trì và phản xạ

1. Hệ số duy trì MF: 0,8 cho phòng trong nhà, 0,7 cho sân phơi, lô-gia, ngoài trời. Đặt trong thuộc tính dự án hoặc thuộc tính phòng (Maintenance factor) (tên menu có thể khác tùy phiên bản).
2. Phản xạ trần / tường / sàn: 0,7 / 0,5 / 0,2, trừ khi `project.json` ghi khác.

## 7. LED hắt (đèn dây)

LED hắt trần (vd H1-H3 ở V12) không có trong STF. Vẽ tay:
1. Nhập file đèn dây (vd LEDVANCE LS PFM-1000/COB/930/5, khoảng 1010 lm/m) nếu hãng có file; nếu không, dùng đèn dây của hãng thành viên có lm/m tương đương.
2. Thêm dạng đèn dây (Luminaire line / Line arrangement) dọc hốc trần, cao độ hốc (V12: 2,52 m), hướng sáng lên trần (tên menu có thể khác tùy phiên bản).
3. Tính LED hắt là đèn nhấn, không dùng để đạt mức lux chung.

## 8. Tính toán và kiểm tra kết quả

1. Bấm Start calculation (Calculate) (tên menu có thể khác tùy phiên bản). Toolkit: `desktop-calculate --expected-project <file.evo>`.
2. Với từng phòng đọc Em, Emin, Emax, U0. So với `lux_targets.md`:
   - Em từ 90% mục tiêu: đạt. Dưới 90%: thiếu. Trên 150%: dư.
   - U0 từ 0,4 (trong nhà), từ 0,25 (lô-gia, sân phơi).
3. Phòng nào không có số: thiếu mặt tính hoặc vùng sát tường bằng 0, quay lại bước 5. Mặt làm việc có trong cây dự án mà không có số (bếp V12 bản 2) thì trước hết đặt vùng sát tường khác 0 (bản 3 sửa được bằng cách này). Vẫn không có số thì mới vẽ mặt tính độc lập trên vùng đó.
   - U0 gần 0 ở phòng có tủ, giường lớn thường do nội thất che mặt tính, không phải do đèn.
4. Xem bản đồ màu giả: góc tối ở mặt bếp, gương WC, đầu giường, bàn ăn.
5. Ở DIALux 14.1, mở bảng Results overview: mặt tính nào hiện "-" là chưa được tính.
6. So với số ước tính trong bảng tính (`lux_estimate`). Lệch quá khoảng 30% thì kiểm tra lại hình học, cao độ đèn, MF, cao mặt tính.

## 9. Lưu .evo và xuất PDF

1. Lưu .evo với tên mới (File > Save as), không ghi đè file nguồn. Toolkit: `desktop-save --expected-project <file.evo>`.
2. Nếu DIALux báo "Results are not current", tính lại trước. Rồi xuất báo cáo PDF: Documentation > chọn nội dung báo cáo (danh mục đèn, kết quả từng phòng, bản đồ màu giả) > Export / Save as PDF (tên menu có thể khác tùy phiên bản). Toolkit: `desktop-export-pdf --expected-project <file.evo>`.
3. PDF và .evo cùng tên, cùng thư mục: vd `can_ho_V12_ban2.evo` và `can_ho_V12_ban2.pdf`. DIALux có thể lưu PDF dưới tên mặc định: đổi tên ngay.
4. Báo cáo DIALux in mức yêu cầu mặc định (vd phòng khách ≥ 500 lx). Sửa yêu cầu theo `lux_targets.md` trước khi xuất, hoặc gửi kèm báo cáo QC của mình.

## 10. Ảnh render 3D

1. Mở khung 3D.
2. Nếu đèn 3000K mà ảnh vẫn trắng: cân bằng trắng (White balance) của khung 3D đang "Standard" (tự động). Đổi sang **Manual, 5000K** thì ánh sáng 3000K hiện màu vàng ấm (tên menu có thể khác tùy phiên bản).
3. Chọn góc nhìn từng phòng, xuất ảnh (Save image / Export image) vào cùng thư mục dự án (tên menu có thể khác tùy phiên bản).
4. Lưu .evo lần cuối sau khi chỉnh góc nhìn.

## Danh sách kiểm tra trước khi gửi

- [ ] Không còn đèn tạm; số đèn khớp bản vẽ.
- [ ] Lm, W, CCT, IP của từng loại khớp file trắc quang.
- [ ] Mọi phòng có mặt tính và có số (vùng sát tường khác 0), đúng cao mặt tính, đúng MF.
- [ ] Đã ghi kết quả Em, U0 từng phòng và kết luận đạt / thiếu / dư.
- [ ] Có .evo và .pdf cùng tên; file nguồn không bị ghi đè.
- [ ] Ảnh 3D đã chỉnh cân bằng trắng.
- [ ] Nếu dùng đèn thay thế cho hãng không phải thành viên DIALux, đã ghi rõ trong báo cáo.
