# Script của skill DIALux

Mọi script đọc cùng một file `project.json` (định dạng ở `references/project_spec.md`). Trên máy chạy DIALux dùng **Python 3.12** (`python` hoặc `py -3.12`). Chạy từ thư mục gốc của skill. Đường dẫn ví dụ dưới đây theo kiểu Windows.

Thư viện: chỉ thư viện chuẩn, trừ `openpyxl` (xuất xlsx) và `Pillow` (vẽ ảnh kiểm tra). Cài một lần (trên máy người dùng thì chỉ cài khi họ đồng ý):

```
python -m pip install openpyxl pillow
```

File quang học `.ldt` (EULUMDAT) và `.ies` được đọc bằng bộ đọc có sẵn trong `dlx_common.py`, không cần `pyldt`.

| Script | Làm gì | Lệnh |
|---|---|---|
| `check_spec.py` | Kiểm tra project.json: đèn trong phòng, z đèn âm trần = cao trần, nội thất không chồng nhau và không vượt trần, mã đèn không trùng, loại đèn có khai báo, tên ASCII, phòng không chồng nhau. Cảnh báo nếu sales chưa xác nhận kích thước. | `python scripts\check_spec.py PROJECT_JSON [--json]` |
| `build_stf.py` | Tạo file STF (phòng, đèn, nội thất) để mở trong DIALux evo. Kiểm tra trước, có lỗi thì không ghi (trừ khi `--force`). | `python scripts\build_stf.py PROJECT_JSON OUT_STF [--no-furniture] [--no-luminaires] [--force]` |
| `lux_estimate.py` | Ước tính lux từng phòng bằng phương pháp quang thông (đèn chung và bật hết), số lm mỗi đèn cần để đạt. Có file LDT/IES thì tính thêm lưới điểm (Em, Emin, U0). Xuất xlsx (sheet Phong, Den, Gia dinh) và bảng md. | `python scripts\lux_estimate.py PROJECT_JSON OUT_XLSX [--ldt LOAI=file.ldt ...] [--md OUT_MD] [--no-photometry-files] [--force]` |
| `plan_overlay.py` | Vẽ phòng (đỏ), đèn (xanh, cam nếu nằm ngoài phòng), nội thất (xám) lên ảnh bản vẽ để sales soát số đã đọc. Có chú thích và thước 1 m. | `python scripts\plan_overlay.py PROJECT_JSON ANH_BAN_VE OUT_PNG --px-per-m S --origin-px X0 Y0 [--no-furniture] [--no-luminaires]` |
| `px_to_m.py` | Tính tỉ lệ px/m từ 2 điểm có khoảng cách thật, hoặc từ kích thước phủ bì; đổi CSV tọa độ pixel sang mét. CSV vào có cột `name,px,py` (điểm, vd đèn) hoặc `name,px0,py0,px1,py1` (hộp nội thất). | `python scripts\px_to_m.py scale --p1 PX PY --p2 PX PY --dist M` hoặc `scale --extent-x TRAI PHAI --width-m M [--extent-y TREN DUOI --height-m M]` / `python scripts\px_to_m.py convert IN.csv --px-per-m S --origin-px X0 Y0 [--out OUT.csv] [--json]` |
| `qc_compare.py` | So kết quả DIALux (nhập từ PDF vào CSV) với mục tiêu: Đạt/Thiếu/Dư, U0, lệch so với ước tính, phòng chưa có kết quả. Xuất báo cáo md. | `python scripts\qc_compare.py PROJECT_JSON --template OUT_CSV` rồi `python scripts\qc_compare.py PROJECT_JSON KET_QUA.csv OUT_MD [--strict] [--force]` |

`dlx_common.py` là phần dùng chung (hình học đa giác, đổi chữ sang ASCII, đọc LDT/IES), không chạy trực tiếp.

## Ví dụ với căn hộ V12

```
python scripts\check_spec.py examples\can-ho-V12\project.json
python scripts\build_stf.py examples\can-ho-V12\project.json E:\Dialux\can-ho-V12\can_ho_V12.stf
python scripts\lux_estimate.py examples\can-ho-V12\project.json E:\Dialux\can-ho-V12\uoc_tinh_lux.xlsx --md E:\Dialux\can-ho-V12\uoc_tinh_lux.md
python scripts\lux_estimate.py examples\can-ho-V12\project.json E:\Dialux\can-ho-V12\uoc_tinh_lux.xlsx --ldt DL723=E:\Dialux\IES\ban2\DL723.ldt
python scripts\px_to_m.py scale --extent-x 183 1100 --width-m 9.61 --extent-y 372 1338 --height-m 10.12
python scripts\px_to_m.py convert E:\Dialux\can-ho-V12\den_px.csv --px-per-m 95.4 --origin-px 183 1338 --json
python scripts\plan_overlay.py examples\can-ho-V12\project.json E:\Dialux\can-ho-V12\mat_bang.png E:\Dialux\can-ho-V12\kiem_tra.png --px-per-m 95.4 --origin-px 183 1338
python scripts\qc_compare.py examples\can-ho-V12\project.json --template E:\Dialux\can-ho-V12\ket_qua_dialux.csv
python scripts\qc_compare.py examples\can-ho-V12\project.json E:\Dialux\can-ho-V12\ket_qua_dialux.csv E:\Dialux\can-ho-V12\QC.md
```

(Tên file `.ldt`, `den_px.csv`, `mat_bang.png` chỉ là ví dụ: thay bằng file thật của dự án.)

## Lưu ý

- Mã thoát khác 0 khi project.json có lỗi; đọc dòng `LỖI` để sửa.
- Số của `lux_estimate.py` là ước tính, không thay kết quả DIALux. Mức lux nhà ở là thực hành thiết kế, không phải số bắt buộc của tiêu chuẩn.
- STF không mang mặt tính và nhiệt độ màu: sau khi mở STF trong DIALux, thay đèn bằng file quang học thật ("Replace selected luminaires"), thêm mặt tính cho phòng cần (ví dụ bếp), đặt cao mặt tính, rồi lưu `.evo`.
