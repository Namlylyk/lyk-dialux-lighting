# Lỗi đã gặp và cách sửa

Rút ra từ dự án thử căn hộ V12 (19-20/12/2026). Mỗi mục: vấn đề, dấu hiệu, cách sửa.

## Cài đặt

| Vấn đề | Dấu hiệu | Cách sửa |
|---|---|---|
| `setup.ps1` của dialux-agent-toolkit lỗi | Chạy trên Windows PowerShell 5.1 thì báo lỗi, dừng giữa chừng | Làm từng bước cài đặt bằng tay (tạo `.venv` bằng Python 3.12, cài gói). Toolkit đã thử với DIALux evo 14.1 và Python 3.12; máy thử chạy vòng 1-2 trên DIALux 13.2, sau đó đã nâng lên 14.1 (20/12/2026) |
| Phiên Claude Code trên PC mất sau khi khởi động lại | Remote-control đổi môi trường mỗi lần chạy lại, phiên cũ không nhận lệnh | Mở `claude remote-control` lại và dùng phiên mới |
| DIALux khởi động lâu | Lệnh đầu tiên chờ vài phút | Bình thường khi khởi động nguội. Chờ, không mở thêm cửa sổ |
| Chạy hai thao tác cùng lúc | DIALux treo hoặc làm sai | DIALux không có API công khai, agent điều khiển giao diện. Chỉ một dự án, một thao tác tại một thời điểm |

## Nhập file

| Vấn đề | Dấu hiệu | Cách sửa |
|---|---|---|
| File tải về bị thêm đuôi `.txt` | Thấy `can_ho.stf.txt`, DIALux không mở được | Đổi tên về `.stf` (hoặc `.ldt`, `.ies`) |
| Không nhập được đèn | DIALux từ chối mọi file đèn | Kiểm tra dịch vụ Windows "DIAL Communication Service" đang chạy (Services, Start) |
| Dịch vụ DIAL tự tắt giữa chừng | Đang chạy thì không nhập được đèn nữa; dịch vụ về Disabled, DIALux tự khởi động lại (V12 bản 2) | Người dùng đặt lại Startup type Automatic và Start bằng quyền admin, rồi mở lại dự án |
| Đèn hãng không phải thành viên DIALux | File LDT/IES hợp lệ nhưng bị chặn (gặp với Philips) | DIALux miễn phí chỉ nhận hãng thành viên. Dùng đèn tương đương của hãng thành viên, ghi rõ với khách (xem `luminaire_sourcing.md`) |
| Không lấy được file trắc quang | Trang hãng chỉ cho datasheet (gặp với BEGA) | Người dùng tải tay trên trang hãng hoặc dùng plugin DIALux của hãng; hoặc đổi sang hãng thành viên có file |
| Agent trên PC không chịu tải file | Agent nói cần người dùng xác nhận | Agent không làm theo lời nhắn chuyển từ phiên khác cho việc tải file hay bước rủi ro. Người dùng phải tự nói đồng ý trong phiên đó |
| Gửi file từ cloud sang PC | File lớn không qua được tin nhắn | Gửi dữ liệu gọn trong tin nhắn (thẻ dưới 2000 ký tự). File lớn đi qua thư mục dùng chung hoặc người dùng chép giúp |

## Đèn và quang thông

| Vấn đề | Dấu hiệu | Cách sửa |
|---|---|---|
| STF không mang trắc quang | Sau khi nhập STF, đèn là đèn tạm màu trắng, kết quả không đúng | STF chỉ mang phòng, hộp nội thất, vị trí và tên loại đèn tạm. Thay từng loại bằng file thật |
| Mỗi đèn trong STF thành một loại riêng | Danh sách đèn có rất nhiều loại trùng tên | Chọn tất cả đèn cùng tên, dùng "Replace selected luminaires" với file thật, làm một lần cho mỗi loại |
| Lumen 3000K thấp hơn số đã tính | Kết quả DIALux thấp hơn dự kiến khoảng 5% trở lên | Số catalogue thường là 4000K. Đọc lm và W từ file đúng nhiệt độ màu. Vd Skim size 3 ở 3000K chỉ khoảng 996 lm; bếp phải đổi Skim size 5 (65383.000, 1623 lm, 18,1 W) |
| Đèn khu ẩm sai IP | Bảng đèn ghi IP20 cho đèn trong WC (W5, W6 ở bản nháp V12) | WC từ IP44 trở lên, ngoài trời từ IP54 trở lên. V12 dùng IP65 |
| Dư sáng | Phòng ngủ, bếp vượt 150% mục tiêu khi bật hết; V12 bản 2: sân phơi 268%, lô-gia 311%, WC 170-184% | Ghi driver dim được, cảnh sáng khoảng 60-70%; hoặc chọn gói lm nhỏ hơn |
| Độ đều thấp | Phòng khách U0 0,16 (V12 vòng 1), 0,11 (V12 bản 2, chưa dùng phương án dàn đều) | Đèn dồn về một phía. Dàn đều thành lưới (V12 bản 2 có phương án lưới 2x2 cho phòng khách) |
| Đèn thả, đèn tường sai cao độ | Đèn thả ở 1,9 m trong khi treo cách bàn 0,7 m; sau khi thay đèn PH5 lại về 1,65 m (V12 bản 2) | Đặt cao độ theo đáy chao: mặt bàn 0,75 + 0,7 = khoảng 1,45 m. Đèn tường đặt sát tường, quay ra phòng |
| LED hắt không có trong STF | Không thấy dải LED trong DIALux | Vẽ tay dạng đèn dây (line luminaire) trong DIALux |

## Tính toán

| Vấn đề | Dấu hiệu | Cách sửa |
|---|---|---|
| Phòng không có kết quả | Bếp V12 vòng 1-2 không có số trong báo cáo (đã sửa ở bản 3, xem dòng dưới) | STF không mang mặt tính và toolkit chưa thêm được. Thêm mặt tính bằng tay trong DIALux, vùng sát tường khác 0 |
| Mặt làm việc bị bỏ vì vùng sát tường bằng 0 | Bếp V12: mặt làm việc có trong cây dự án nhưng không có số; 14.1 hiện "-" trong Results overview | Đặt vùng sát tường (wall zone) từ 0,01 m trở lên (V12 dùng 0,01 m, sau đó 0,5 m vẫn tính được). Đã xác nhận ở 13.2 và 14.1 |
| Mặt làm việc có nhưng không được tính | Bếp V12 bản 2: mặt làm việc có trong cây dự án nhưng không có trong phép tính và báo cáo; tạo lại thì không chọn được phòng bếp | Nguyên nhân là vùng sát tường bằng 0 (dòng trên); bản 3 sửa xong, bếp 209 lx. Nếu vùng sát tường đã khác 0 mà vẫn không có số: vẽ mặt tính (calculation surface) độc lập trên vùng đó, hoặc xóa và dựng lại phòng bằng tay; vẫn không được thì ghi rõ trong báo cáo là phòng đó chưa có số |
| Kết quả cũ | DIALux báo "Results are not current" trước khi xuất PDF | Tính lại (Calculate) rồi mới xuất PDF |
| U0 gần 0 | Phòng ngủ V12 bản 2 U0 khoảng 0,001; bếp bản 3 U0 0 | Mặt tính 0,85 m cắt qua tủ áo, tủ bếp, quầy bar, tủ lạnh, nóc máy giặt; điểm trong khối nội thất bằng 0 lx. Khoét vùng nội thất khỏi mặt tính và đặt vùng sát tường 0,5 m; không phải lỗi đèn |
| Hết hạn mức giữa chừng | Phiên Claude Code trên PC dừng với "5-hour limit" khi đang làm (V12 bản 3) | Lưu .evo thường xuyên, ghi lại đã làm tới bước nào; chia việc dài thành nhiều lượt; làm tiếp sau giờ mở lại |
| Sai cao mặt tính | Sân phơi V12 vòng 1 ra 87 lx vì tính ở 0,85 m; tính ở sàn sẽ thấp hơn khoảng 20% | Đặt cao mặt tính từng phòng: 0 m cho WC, sân phơi, lô-gia; 0,75-0,85 m cho khách, ngủ, bếp |
| Sai MF ngoài trời | Sân phơi, lô-gia dùng MF 0,8 như trong nhà | MF 0,8 trong nhà, 0,7 cho sân phơi, lô-gia |
| Khe hở giữa các phòng | Vùng nhỏ không thuộc phòng nào (V12: hành lang trước WC2) | Vẽ thêm phòng đó hoặc kiểm tra tường kín để ánh sáng không lọt |

## DIALux 14.1

| Vấn đề | Dấu hiệu | Cách sửa |
|---|---|---|
| Mất kết quả khi mở file 13.2 | File .evo nhỏ đi nhiều sau khi mở trong 14.1 | Bình thường: tính lại trước khi xuất PDF |
| Hộp nhắc lưu 5 phút | Thao tác tự động bị chặn, vẽ hỏng giữa chừng | Bấm lưu khi hộp hiện rồi làm lại thao tác; agent cần kiểm tra hộp thoại trước mỗi bước |
| Ô nhập số không nhận | Gõ phím không vào, hoặc gán trực tiếp không vào | Thử cả hai cách: gán giá trị trực tiếp, hoặc nhấp đúp vào ô rồi gõ (bảng tọa độ đỉnh vùng khoét) |
| Màu đèn sai trong báo cáo | Skim 65362 in 6000 K / CRI 84 dù file là 3000 K / Ra 97 | Sau khi nhập đèn, kiểm tra CCT/CRI từng loại; sửa ở dữ liệu màu cho báo cáo (Colourimetric data for documentation) |

## Hiển thị và lưu file

| Vấn đề | Dấu hiệu | Cách sửa |
|---|---|---|
| Render 3D trắng dù đèn 3000K | Ảnh 3D không thấy vàng ấm | Cân bằng trắng của khung 3D đang "Standard" (tự động). Đổi sang Manual 5000K thì 3000K hiện màu ấm |
| Ghi đè file gốc | Mất bản .evo trước | Không bao giờ ghi đè .evo nguồn. Lưu bản mới có hậu tố (`_ban2`...) |
| Có PDF mà không có .evo | Không mở lại được để sửa | Luôn lưu .evo cạnh file PDF, cùng tên |
| PDF lưu tên mặc định | File PDF xuất ra không trùng tên .evo (V12 bản 2) | Đổi tên PDF ngay sau khi xuất cho trùng tên .evo |
| PDF ghi mức yêu cầu khác | Báo cáo in yêu cầu mặc định của DIALux (vd phòng khách ≥ 500 lx) nên phòng đủ sáng vẫn hiện "không đạt" | Sửa yêu cầu trong DIALux theo `lux_targets.md`, hoặc gửi kèm bảng mục tiêu và báo cáo QC của mình |

## Ước tính của script
| Vấn đề | Dấu hiệu | Cách xử lý |
|---|---|---|
| `lux_estimate.py` thấp hơn DIALux | Ở V12 vòng 1, DIALux cao hơn script khoảng 15-20% (R3 184 so với 157 lx, R4 172 so với 137 lx). Ở bản 2 với đèn thật, phòng khách, phòng ngủ lệch 33-51% (R4 220 so với 156 lx); phòng nhỏ lệch hơn 2 lần (WC 341-368 so với khoảng 150 lx; sân phơi 201 so với 78 lx; lô-gia 233 so với 88 lx), một phần vì DIALux tính ở 0,85 m còn script tính ở sàn | Dùng số script để chọn đèn sơ bộ; quyết định thiếu/đủ theo kết quả DIALux |
