# Cài máy PC Windows để chạy skill DIALux

Làm một lần cho mỗi máy. Cần quyền cài phần mềm trên máy. Người dùng tự làm các bước cài đặt, tải về và đăng nhập. Nếu nhờ Claude Code trên máy làm giúp, Claude chỉ chạy lệnh cài hoặc tải sau khi chính người dùng đồng ý bằng lời của họ trong phiên đó. Máy thử đầu tiên chạy DIALux evo 13.2 rồi nâng lên 14.1; dialux-agent-toolkit được tác giả thử với DIALux evo 14.1 và Python 3.12.

## 1. DIALux evo
1. Tải DIALux evo bản mới nhất từ trang chính thức của DIAL (dialux.com) và cài đặt. Nên dùng bản 14.1 trở lên (toolkit thử trên 14.1).
2. Mở DIALux một lần, đăng nhập/đồng ý điều khoản nếu được hỏi (người dùng tự làm bước này).
3. Mở Services của Windows, kiểm tra **DIAL Communication Service** đang Running và Startup type là Automatic. Không chạy thì DIALux không nhập được đèn.
4. Tạo thư mục làm việc: `E:\Dialux\` (hoặc ổ khác) và `E:\Dialux\IES\` để chứa file đèn.

## 2. Python 3.12
1. Tải Python 3.12 cho Windows từ python.org. Khi cài, đánh dấu "Add python.exe to PATH".
2. Kiểm tra trong PowerShell: `py -3.12 --version`.
3. Cài thư viện cho script của skill: `py -3.12 -m pip install openpyxl pillow`.

## 3. dialux-agent-toolkit (để agent điều khiển DIALux)
Toolkit mã nguồn mở: github.com/LYUml/dialux-agent-toolkit. Kiểm tra giấy phép trước khi dùng trong công ty (lúc thử chưa thấy ghi giấy phép).

Script `scripts/setup.ps1` của toolkit **bị lỗi trên Windows PowerShell 5.1** (bản có sẵn trong Windows). Làm tay các bước sau trong PowerShell:

```powershell
cd E:\Dialux
git clone https://github.com/LYUml/dialux-agent-toolkit.git
cd dialux-agent-toolkit
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.dialux_agent --help
```

(Nếu repo dùng tên file phụ thuộc khác `requirements.txt`, xem trong `scripts/setup.ps1` để biết file nào và cài theo đó.)

Thử:

```powershell
.\.venv\Scripts\python.exe -m src.dialux_agent desktop-launch
.\.venv\Scripts\python.exe -m src.dialux_agent desktop-status
```

Khởi động nguội có thể mất vài phút. Chờ `desktop-status` báo `ready` rồi mới chạy lệnh khác.

## 4. Claude Code và remote-control
1. Cài Claude Code trên PC và đăng nhập bằng tài khoản Claude của người dùng.
2. Mở PowerShell trong `E:\Dialux`, chạy `claude remote-control` và để cửa sổ chạy.
3. Mỗi lần khởi động lại `claude remote-control`, môi trường đổi, nên phải mở phiên làm việc mới từ Claude.
4. Chép thư mục skill này vào máy (vd `E:\Dialux\dialux-skill\`) để agent trên PC đọc được `SKILL.md` và `references/`.

## 5. Kiểm tra cuối
- [ ] DIALux mở được, DIAL Communication Service đang chạy.
- [ ] `py -3.12 scripts\check_spec.py examples\can-ho-V12\project.json` chạy trong thư mục skill, báo 0 lỗi.
- [ ] `py -3.12 scripts\build_stf.py examples\can-ho-V12\project.json E:\Dialux\thu.stf` tạo file; mở trong DIALux thấy 8 phòng có nội thất.
- [ ] Nhập thử một file đèn ERCO (tải từ erco.com) thành công.
- [ ] Toolkit `desktop-status` trả về trạng thái.
