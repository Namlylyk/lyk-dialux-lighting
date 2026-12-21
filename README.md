# Skill DIALux cho sales LYK (bản thử)

Sales đưa bản vẽ chiếu sáng (DWG, PDF hoặc ảnh mặt bằng đèn trần) và ảnh 3D nội thất của dự án. Claude đọc bản vẽ, dựng phòng và nội thất, chọn đèn của hãng thành viên DIALux, ước tính lux, tạo file STF; sau đó Claude Code trên máy PC mở DIALux evo, thay đèn thật, tính toán, xuất PDF và lưu file `.evo`.

Bản này đóng gói từ lần chạy thử căn hộ V12 (tháng 12/2026). Vẫn là bản thử: các bước trong DIALux phụ thuộc giao diện và phiên bản DIALux trên từng máy.

## Cách dùng nhanh
1. Cài máy PC theo `setup/INSTALL.md` (DIALux evo, Python 3.12, dialux-agent-toolkit, Claude Code remote-control).
2. Thêm skill này vào Claude (chép cả thư mục vào thư mục skills của Claude Code trên PC, hoặc tải lên dạng skill trong Claude).
3. Nói với Claude: "Chạy DIALux cho dự án này", gửi kèm bản vẽ và ảnh 3D.
4. Claude sẽ dừng một lần để bạn xác nhận kích thước phòng và vị trí đèn trước khi tính.
5. Nhận PDF, `.evo`, ảnh render và báo cáo QC.

## Cấu trúc
| Thư mục/file | Nội dung |
|---|---|
| `SKILL.md` | Quy trình Claude làm theo |
| `scripts/` | Script Python: kiểm tra, dựng STF, ước tính lux, vẽ ảnh kiểm tra, đổi tọa độ, so kết quả. Xem `scripts/README.md` |
| `references/` | Định dạng dữ liệu, mức lux, chọn đèn, các bước DIALux, lỗi đã gặp, tóm tắt V12 |
| `templates/project_template.json` | Mẫu dữ liệu dự án trống |
| `examples/can-ho-V12/project.json` | Ví dụ thật: 8 phòng, 31 đèn, 35 món nội thất |
| `setup/INSTALL.md` | Cài máy PC mới |

## Giới hạn đã biết
- DIALux evo bản miễn phí chỉ nhận file đèn của hãng thành viên DIALux.
- STF không mang file quang học, nhiệt độ màu và mặt tính: phải thay đèn và thêm mặt tính trong DIALux.
- Toolkit chưa tự thêm được mặt tính (vd bếp); làm tay và đặt vùng sát tường khác 0, nếu không DIALux bỏ mặt đó khỏi phép tính.
- DIALux không có API công khai, agent điều khiển giao diện nên chậm và chỉ chạy một dự án một lúc.
- Mức lux nhà ở là thực hành thiết kế, không phải số bắt buộc.

## Về trang "hub" sau này (chưa làm)
Ý định: một trang HTML chạy trên máy PC, sales dán đường dẫn thư mục dự án (vd `E:\Du-an\ABC\`) và bấm Run.
Cách nối với skill này:
- Thư mục dự án theo quy ước: `ban-ve\` (DWG/PDF/ảnh), `3d\` (ảnh nội thất), `project.json` (Claude tạo), `ket-qua\` (STF, PDF, `.evo`, render, QC.md).
- Nút Run gọi Claude Code trên máy (vd `claude -p "Chạy skill lyk-dialux-lighting cho thư mục <duong-dan>"`) và hiện tiến độ.
- Bước xác nhận kích thước (Bước 2 trong `SKILL.md`) hiện thành một màn hình có ảnh kiểm tra và nút Đúng/Sửa.
- Các script đã nhận mọi đường dẫn qua tham số, nên trang hub chỉ cần truyền đường dẫn.
