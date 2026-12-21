# Định dạng project.json (lyk-dialux-project/1)

Mọi script trong `scripts/` đọc cùng một file `project.json`. File này là "bản dịch" bản vẽ sang số: phòng, đèn, nội thất. Ví dụ đầy đủ: `examples/can-ho-V12/project.json`. Mẫu trống: `templates/project_template.json`.

Đơn vị: mét. Gốc tọa độ: góc dưới bên trái tường ngoài trên mặt bằng, X sang phải, Y lên trên (ghi lại trong trường `origin` nếu khác).

## Cấp cao nhất

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `schema` | có | Luôn là `lyk-dialux-project/1` |
| `project` | có | `name` (ASCII, dùng trong STF), `name_vn`, `date` (YYYY-MM-DD), `planner`, `description` (ASCII), `cct_k` (nhiệt độ màu chung, vd 3000) |
| `source` | có | `drawings` (danh sách file bản vẽ), `renders` (ảnh 3D), `scale_note` (đọc tỉ lệ thế nào), `confirmed_by_sales` (true khi sales đã xác nhận kích thước) |
| `origin` | có | Mô tả gốc tọa độ bằng chữ |
| `defaults` | có | `height` (cao trần, m), `reflectance` {`ceiling`,`wall`,`floor`}, `mf` (hệ số duy trì) |
| `luminaire_types` | có | Từ điển loại đèn, khóa là mã loại (ASCII, không dấu cách, vd `DL723`) |
| `rooms` | có | Danh sách phòng |
| `linear` | không | Đèn dây/LED hắt chỉ ghi chú, vẽ tay trong DIALux |
| `notes` | không | Ghi chú tự do |

## `luminaire_types.<MÃ>`

| Trường | Ý nghĩa |
|---|---|
| `brand`, `name`, `article` | Hãng, tên, mã hàng thật (để trống nếu chưa chốt) |
| `flux_lm`, `power_w` | Quang thông bộ đèn (lm) và công suất (W) theo file quang học đúng nhiệt độ màu |
| `cct_k`, `ip` | Nhiệt độ màu, cấp IP |
| `mounting` | `recessed`, `surface`, `pendant`, `wall`, `track` |
| `general` | `true` nếu tính vào chiếu sáng chung; `false` cho spot nhấn, đèn thả trang trí, đèn tường |
| `box_m` | Kích thước hộp [dài, rộng, cao] dùng cho STF |
| `shape` | 0 = hộp vuông, 1 = tròn (ghi vào STF) |
| `photometry_file` | Đường dẫn LDT/IES trên máy chạy DIALux (vd `E:\Dialux\IES\du-an\abc.ldt`) |
| `note` | Ghi chú |

## `rooms[]`

| Trường | Ý nghĩa |
|---|---|
| `id` | `R1`, `R2`… (duy nhất) |
| `name` | Tên ASCII không dấu (STF chỉ nhận ASCII) |
| `name_vn` | Tên tiếng Việt để in bảng |
| `use` | Loại phòng, tra mức lux trong `lux_targets.md` (vd `bedroom`, `kitchen`, `bathroom`, `living_dining`, `loggia`, `outdoor_service`, `corridor`, `hotel_room`, `hotel_corridor`, `lobby`, `restaurant`, `office`, `meeting_room`, `retail`) |
| `polygon` | Danh sách đỉnh [[x,y],…] theo chiều ngược kim đồng hồ, không lặp điểm đầu |
| `height` | Cao trần (m) |
| `reflectance` | Ghi đè `defaults.reflectance` nếu cần |
| `workplane_m` | Cao mặt tính (0 cho WC, sân, lô-gia; 0,75-0,85 cho phòng ở, bếp) |
| `target_lx` | Mức lux mục tiêu (Em) |
| `mf` | Ghi đè hệ số duy trì (vd 0,7 ngoài trời) |
| `luminaires[]` | `code` (mã trên bản vẽ, vd `E1`), `type` (khóa trong `luminaire_types`), `x`, `y`, `z` (z = cao độ mặt dưới đèn; đèn âm trần = cao trần), `rot` [rx, ry, rz] độ (không bắt buộc, thiếu thì 0 0 0) |
| `furniture[]` | Không bắt buộc. Hộp nội thất: `name` (ASCII), `x0`,`y0`,`x1`,`y1` (góc), `h` (cao). Chỉ hộp đặt trên sàn, thẳng trục, không chồng nhau |

## Quy tắc kiểm tra (scripts/check_spec.py)
- Mọi đèn nằm trong đa giác phòng của nó; đèn âm trần có `z` bằng `height` của phòng.
- Mọi hộp nội thất nằm trong phòng, không chồng nhau, cao không quá trần.
- Mã đèn không trùng; mọi `type` có trong `luminaire_types`.
- Tên dùng trong STF chỉ có ký tự ASCII in được, không có `=`, `[`, `]`.
- Các phòng không chồng lên nhau (cho phép chung cạnh).
- `source.confirmed_by_sales` phải là `true` trước khi chạy DIALux (script chỉ cảnh báo).
