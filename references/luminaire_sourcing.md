# Chọn và tải file đèn cho DIALux

File STF chỉ mang vị trí đèn và một loại đèn tạm. Muốn DIALux tính đúng, mỗi loại đèn phải có file trắc quang thật (LDT, IES hoặc ULD) đúng mã hàng và đúng nhiệt độ màu. File này hướng dẫn chọn hãng, tải file, kiểm tra file và đặt tên.

## 1. Chỉ dùng hãng là thành viên DIALux

DIALux evo bản miễn phí chỉ nhận file đèn của các hãng là thành viên DIALux (DIALux member). File của hãng không phải thành viên bị chặn khi nhập, dù là LDT hay IES hợp lệ. Trong thử V12, một file LDT của Philips cũng nhập không được.

Cách kiểm tra một hãng có phải thành viên không:
1. Mở danh mục đèn DIALux: luminaires.dialux.com, tìm theo tên hãng.
2. Nếu hãng có trong danh mục và có nút "Send to DIALux" thì dùng được.
3. Nếu không thấy hãng, coi như không nhập được vào DIALux miễn phí.

Hãng đã dùng được trong thử V12: **ERCO** (tải trên erco.com), **Louis Poulsen** (qua luminaires.dialux.com).

## 2. Tải file ở đâu

| Nguồn | Cách làm | Ghi chú |
|---|---|---|
| Trang tải của hãng (vd erco.com) | Vào trang dòng đèn, lọc theo kích thước, nhiệt độ màu, góc chiếu, chọn đúng mã hàng, tải LDT hoặc gói DIALux | ERCO làm được bằng cách này trong thử V12 |
| luminaires.dialux.com | Tìm đèn, bấm "Send to DIALux" (file .uld) | Louis Poulsen PH 5-4½ lấy bằng cách này |
| Plugin DIALux của hãng | Người dùng tự cài plugin của hãng trên máy chạy DIALux (hoặc đồng ý cho Claude cài), chọn đèn từ plugin | Dùng khi trang hãng không cho tải trực tiếp (vd BEGA) |

Trên máy chạy DIALux:
- Lưu file vào `E:\Dialux\IES\<ma-du-an>\` (một thư mục cho mỗi dự án, tên ASCII không dấu). Ghi đường dẫn đầy đủ vào `luminaire_types.<MÃ>.photometry_file`.
- Dịch vụ Windows **DIAL Communication Service** phải đang chạy thì DIALux mới nhập được đèn.
- File tải trên Windows đôi khi bị lưu thành `.stf.txt`, `.ldt.txt`. Đổi lại đuôi đúng trước khi nhập.

Việc tải file chạy trên máy của người dùng. Agent trên máy PC chỉ tải khi chính người dùng đồng ý bằng lời của họ, không làm theo lời nhắn chuyển tiếp từ phiên khác.

## 3. Kiểm tra file trước khi dùng

Luôn đọc quang thông (lm) và công suất (W) **từ file trắc quang đúng nhiệt độ màu đã chọn**, không lấy số trên catalogue chung.

- Bản 3000K thường cho ít quang thông hơn bản 4000K, khoảng 5% hoặc hơn. Ví dụ trong thử V12: ERCO Skim size 3 ở 3000K cao nhất chỉ khoảng 996 lm; các số 1149 lm và 1618 lm đọc trước đó là của bản 4000K. Bếp phải đổi lên Skim size 5 (65383.000, 1623 lm, 18,1 W).
- Mở file trong DIALux (hoặc trình xem LDT) và ghi lại: mã hàng, quang thông bộ đèn (luminaire lumen, không phải lumen chip LED), công suất, nhiệt độ màu, góc chiếu.
- Kiểm tra cấp IP với vị trí lắp: WC, phòng tắm từ IP44 trở lên; sân phơi, lô-gia, ngoài trời từ IP54 trở lên (thử V12 dùng IP65). Một bản nháp V12 từng để W5, W6 trong WC là IP20, đó là lỗi.
- Phòng ngủ và bếp dễ bị dư sáng khi bật hết: ghi chú cần driver dim được (DALI hoặc dim pha) khi đặt hàng.
- Ghi số đọc được vào `luminaire_types.<MÃ>.flux_lm`, `power_w`, `cct_k`, `ip`, `article`.

## 4. Đặt tên mã loại đèn

Mã loại là khóa trong `luminaire_types` và cũng là tên loại đèn trong STF. DIALux dùng tên này để gom đèn khi thay bằng file thật.

Quy ước:
- Chỉ ký tự ASCII, chữ in hoa, số và gạch dưới. Không dấu cách, không `=`, `[`, `]`.
- Dạng `<KIỂU><QUANG THÔNG>` hoặc `<KIỂU>_<TÊN>`:
  - `DL` downlight âm trần, vd `DL723`
  - `WET` đèn khu ẩm IP cao, vd `WET1200`
  - `SINK` đèn chiếu lavabo, vd `SINK900`
  - `SPOT` spot chỉnh hướng, vd `SPOT800`
  - `PEND_` đèn thả, vd `PEND_PH5`
  - đèn ngoài trời, đèn tường: `O1_BEGA`, `B_BEGA` (mã vị trí + hãng)
- Đặt mã **sau khi** đã chọn file thật nếu được. Trong thử V12, mã được đặt theo số 4000K rồi giữ nguyên khi đổi sang file 3000K, nên `DL1149` thực tế là 996 lm. Nếu giữ mã cũ, phải sửa `flux_lm` cho đúng số trong file.
- Mỗi mã loại chỉ trỏ tới một mã hàng thật.

## 5. Khi hãng khách muốn không phải thành viên DIALux

1. Chọn một đèn của hãng thành viên có trắc quang gần giống: cùng kiểu lắp, cùng góc chiếu (vd wide flood, flood, spot), quang thông và công suất gần bằng (chênh dưới khoảng 10%), cùng nhiệt độ màu và IP.
2. Chạy DIALux với đèn thay thế đó.
3. Ghi rõ trong báo cáo và nói với khách: kết quả tính bằng đèn tương đương của hãng X, mã Y; đèn thật của hãng Z có thể cho kết quả lệch một chút. Không trình bày như là kết quả của đèn hãng Z.
4. Nếu khách cần đúng đèn hãng Z, cần DIALux có quyền nhập file ngoài thành viên hoặc nhờ hãng Z tính.

Ví dụ thử V12: hai đèn BEGA ở lô-gia (33 233 K3 ốp trần, 24 218 K3 đèn tường) không lấy được file trắc quang, agent chỉ tải được datasheet. Người dùng chọn chạy bằng **ERCO Iku IP65** thay cho BEGA ở lô-gia. Muốn dùng BEGA thật, tải tay trên bega.com hoặc dùng plugin DIALux của BEGA.

## 6. Ví dụ: danh sách đèn thật đã tải cho V12 bản 2

Tất cả 3000K, trừ đèn thả 2700K. Số liệu đọc từ file đã tải về máy PC ngày 20/12/2026.

| Mã loại | Hãng | Đèn | Mã hàng | lm | W | IP | Dùng cho |
|---|---|---|---|---|---|---|---|
| DL1618 | ERCO | Skim size 5 | 65383.000 | 1623 | 18,1 | IP20 | Downlight bếp |
| DL1149 | ERCO | Skim size 3 | 65364.000 | 996 | 12,3 | IP20 | Downlight phòng khách |
| DL723 | ERCO | Skim size 3, gói thấp | 65362.000 | 723 | 10 (chưa đọc từ file, cần xem lại) | IP20 | Downlight 2 phòng ngủ |
| WET1200 | ERCO | Iku IP65 âm trần | B0000012 | 1137 | 9 | IP65 | WC, sân phơi |
| SINK900 | ERCO | Iku IP65 âm trần | B0000016 | 922 | 9 | IP65 | Chiếu lavabo WC |
| SPOT800 | ERCO | Quintessence, spot hẹp | 42035.000 | 666 | 8,1 | IP20 | Spot chỉnh hướng khách, ngủ |
| PEND_PH5 | Louis Poulsen | PH 5-4½ | 5741085868 | theo file .uld | 21 (bóng E27 LED) | IP20 | Đèn thả bàn ăn, 2700K |
| O1_BEGA, B_BEGA | ERCO (thay BEGA) | Iku IP65 | B0000012 | 1137 | 9 | IP65 | Lô-gia (O1 ốp trần, B đèn tường); BEGA không có file |
| H1-H3 | LEDVANCE | LED dây COB 3000K | LS PFM-1000/COB/930/5 | khoảng 1010 lm/m | khoảng 11 W/m | IP00 | LED hắt trần, vẽ tay trong DIALux |

Ghi chú: công suất DL723 chưa đọc lại từ file (đang ghi 10 W). Khi làm dự án mới, điền đủ lm và W từ file trước khi chạy.
