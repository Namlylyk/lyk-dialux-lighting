# Mức chiếu sáng mục tiêu theo loại phòng

File này cho giá trị điền vào `rooms[].target_lx`, `rooms[].workplane_m` và để kiểm tra độ đều U0 sau khi chạy DIALux. Khóa ở cột đầu là giá trị của trường `use` trong `project.json` (xem `project_spec.md`).

## Đọc cột "Nguồn" thế nào

- **EN 12464-1:2021**: đã thấy giá trị trên một trang đáng tin trong lúc soạn (trang tổng hợp tiêu chuẩn của hãng đèn có cột "Em modified", là cột chỉ có ở bản 2021).
- **EN 12464-1:2011**: đã thấy trong Sổ tay chiếu sáng Zumtobel (ghi rõ bản 6/2011). Bản 2021 phần lớn giữ các mức này, một trang tổng hợp thứ cấp cũng ghi như vậy, nhưng chưa đối chiếu với bản tiêu chuẩn gốc. Khi cần dẫn tiêu chuẩn cho khách, hãy kiểm tra bản 2021.
- **Thực hành thiết kế**: mức hay dùng trong thiết kế, không phải quy định. Dùng được để chào hàng, không được nói với khách là "theo tiêu chuẩn".
- **Thực hành thiết kế, cần kiểm tra**: mức tham khảo, chưa có nguồn xác nhận trong lúc soạn.

Lưu ý quan trọng: EN 12464-1 và TCVN 7114-1 là tiêu chuẩn cho **nơi làm việc trong nhà**. Chúng không quy định mức lux cho nhà ở. Các dòng nhà ở bên dưới là thực hành thiết kế, đã dùng trong dự án thử căn hộ V12.

## Bảng mục tiêu

Em là độ rọi trung bình duy trì (đã nhân hệ số duy trì MF). U0 = Emin / Em trên mặt tính.

### Nhà ở (căn hộ, nhà phố, biệt thự)

| `use` | Loại phòng | Em mục tiêu (lx) | Mặt tính (m) | U0 tối thiểu | CCT hay dùng | Nguồn |
|---|---|---|---|---|---|---|
| `bedroom` | Phòng ngủ | 100 | 0,75 | 0,4 | 2700-3000K | Thực hành thiết kế (dùng trong thử V12) |
| `living_dining` | Phòng khách, bàn ăn | 150 | 0,75 | 0,4 | 2700-3000K | Thực hành thiết kế (dùng trong thử V12) |
| `kitchen` | Bếp | 200 chung; mặt bếp 300 bằng LED gầm tủ | 0,85 | 0,4 | 3000K (có khi 4000K) | Thực hành thiết kế (dùng trong thử V12) |
| `bathroom` | WC, phòng tắm | 200 (150 vẫn đủ cho nhà ở nếu khách muốn ít đèn) | 0 (sàn) | 0,4 | 3000K | Thực hành thiết kế (dùng trong thử V12) |
| `corridor` | Hành lang, lối đi trong nhà | 100 | 0 (sàn) | 0,4 | 2700-3000K | Thực hành thiết kế. Tham chiếu: EN 12464-1:2011 ghi hành lang nơi làm việc 100 lx, U0 0,4, Ra 40 |
| `loggia` | Lô-gia, ban công | 75 | 0 (sàn) | 0,25 | 3000K | Thực hành thiết kế (dùng trong thử V12) |
| `outdoor_service` | Sân phơi, sân kỹ thuật | 75 | 0 (sàn) | 0,25 | 3000K | Thực hành thiết kế (dùng trong thử V12) |

### Thương mại (khách sạn, nhà hàng, văn phòng, cửa hàng)

| `use` | Loại phòng | Em mục tiêu (lx) | Mặt tính (m) | U0 tối thiểu | CCT hay dùng | Nguồn |
|---|---|---|---|---|---|---|
| `hotel_room` | Phòng ngủ khách sạn | 100-150 chung; bàn làm việc, gương khoảng 300 tại chỗ | 0,75 | 0,4 | 2700-3000K | Thực hành thiết kế, cần kiểm tra. Bảng khách sạn của EN 12464-1 không có dòng phòng ngủ |
| `hotel_corridor` | Hành lang khách sạn | 100 | 0 (sàn) | 0,4 | 2700-3000K | EN 12464-1:2011 (khách sạn, hành lang: 100 lx, UGR 25, U0 0,4, Ra 80). Ban đêm được phép thấp hơn |
| `lobby` | Sảnh, sảnh đón | 100 tối thiểu; quầy lễ tân 300 | 0 (sàn); quầy 0,85-1,1 | 0,4 (quầy 0,6) | 3000K | EN 12464-1:2011 (sảnh vào 100 lx, U0 0,4, Ra 80; quầy lễ tân, thu ngân 300 lx, U0 0,6). Thực tế khách sạn thường làm sảnh 150-300 lx, đó là thực hành thiết kế |
| `restaurant` | Nhà hàng, phòng ăn | 100-200 tùy không khí | 0,75 | 0,4 | 2700-3000K | Thực hành thiết kế, cần kiểm tra. EN 12464-1:2011 không cho số với phòng ăn (để người thiết kế tạo không khí); nhà hàng tự phục vụ 200 lx, quầy buffet 300 lx, bếp 500 lx |
| `office` | Văn phòng (viết, đọc, máy tính) | 500 | 0,75 (vùng làm việc) | 0,6 | 3000-4000K | EN 12464-1:2021 (500 lx, Em modified 1000, U0 0,60, Ra 80, UGR 19) |
| `meeting_room` | Phòng họp | 500 | 0,75 | 0,6 | 3000-4000K | EN 12464-1:2021 (500 lx, Em modified 1000, U0 0,60, Ra 80, UGR 19). Nên dim được |
| `retail` | Khu bán hàng | 300 | 0,85 hoặc 0 tùy trưng bày | 0,4 | 3000-4000K | EN 12464-1:2011 (khu bán hàng 300 lx, UGR 22, U0 0,4, Ra 80; quầy thu ngân 500 lx, U0 0,6). Hàng trưng bày thường có spot nhấn riêng |

Ghi chú về "Em modified" của bản 2021: tiêu chuẩn cho phép tăng mức lux khi việc nhìn khó, lỗi tốn kém hoặc chi tiết nhỏ. Mặc định dùng cột Em mục tiêu ở trên. Chỉ dùng mức tăng khi khách yêu cầu.

## Ngưỡng đánh giá kết quả DIALux (dùng trong thử V12)

- **Đạt**: Em từ 90% mục tiêu trở lên.
- **Thiếu**: Em dưới 90% mục tiêu.
- **Dư**: Em trên 150% mục tiêu. Dư không phải lỗi an toàn, nhưng gây chói và tốn điện. Cách xử lý: chọn driver dim được và đặt cảnh sáng khoảng 60-70%, hoặc chọn gói quang thông nhỏ hơn.
- **U0**: từ 0,4 trở lên cho phòng trong nhà; từ 0,25 trở lên cho lô-gia, sân phơi. U0 thấp thường do đèn dồn về một phía (V12 vòng 1: phòng khách U0 0,16).
- Đèn nhấn (spot chỉnh hướng, đèn thả trang trí, đèn tường, LED hắt) không nên tính vào chiếu sáng chung khi kiểm tra Em. Kiểm tra hai trường hợp: chỉ đèn chung, và bật hết.

## Thông số mặc định đi kèm

| Thông số | Giá trị | Ghi chú |
|---|---|---|
| Hệ số duy trì MF | 0,8 trong nhà; 0,7 ngoài trời hoặc nửa ngoài trời (sân phơi, lô-gia) | Thực hành thiết kế cho LED, môi trường sạch |
| Phản xạ trần / tường / sàn | 0,7 / 0,5 / 0,2 | Mặc định. WC ốp gạch sáng có thể cao hơn; sàn gỗ tối thấp hơn |
| Cao mặt tính | Xem cột "Mặt tính" | WC, sân phơi, lô-gia, hành lang tính ở sàn (0 m). Phòng ở, bếp, văn phòng 0,75-0,85 m |

## Nguồn đã xem khi soạn (20/12/2026)

- Signify, trang tra cứu EN 12464-1 (performanceinlighting.com/ww/en/en-12464-1): văn phòng, phòng họp, quầy lễ tân, có cột Em modified.
- Zumtobel, The Lighting Handbook (resources.zumtobel.com, bản tiếng Anh), dựa trên EN 12464-1 tháng 6/2011: lối đi, sảnh, nhà hàng khách sạn, văn phòng, cửa hàng.
- Trang tổng hợp thứ cấp (techlumen.gr) ghi các mức tương tự cho bản 2021, nhưng ghi 200 lx cho phòng ăn nhà hàng. Chưa đủ tin để ghi là của tiêu chuẩn.
