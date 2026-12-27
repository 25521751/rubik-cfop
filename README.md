# Rubik CFOP

**[English](README.en.md)** · Tải bản cài đặt ở mục [Releases](https://github.com/25521751/rubik-cfop/releases/latest).

Đây là chương trình giải và hướng dẫn Rubik 3x3x3 theo phương pháp **CFOP**.
Phần lõi viết bằng Python thuần, giao diện dùng PySide6 (Qt). Nếu cài thêm `kociemba` thì có chế độ giải nhanh và scramble chuẩn WCA.

## Cài đặt và chạy thử

Cài thư viện (`kociemba` là tùy chọn nhưng nên cài):

```
pip install kociemba pytest
```

Chạy bộ kiểm thử (107 bài, gồm cả giao diện và bản tiếng Anh):

```
python -m pytest
```

Các lệnh thử nhanh:

| Lệnh | Tác dụng |
|---|---|
| `python -m rubik_cfop scramble -n 5` | Tạo 5 scramble ngẫu nhiên |
| `python -m rubik_cfop solve "R U F' D2 L B' R2 U' F L2 D B"` | Giải CFOP 2-look, có giải thích |
| `python -m rubik_cfop solve "R U F' D2 L B' R2 U' F L2 D B" --level full` | Giải CFOP đầy đủ |
| `python -m rubik_cfop solve "R U F' D2 L B' R2 U' F L2 D B" --fast` | Giải nhanh bằng Kociemba (~20 bước) |
| `python -m rubik_cfop validate WWWWWWWWWRRRRRRRRRGGGGGGGGGYYYYYYYYYOOOOOOOOOBBBBBBBBB` | Kiểm tra 54 ô màu (ví dụ: khối đã giải) |
| `python -m rubik_cfop solve --colors <chuỗi 54 ký tự>` | Giải từ màu nhập vào |
| `python -m rubik_cfop practice pll` | Liệt kê các tình huống PLL |
| `python -m rubik_cfop practice pll T` | Scramble ra đúng tình huống T-perm |
| `python -m rubik_cfop practice ll` | Scramble chỉ còn tầng cuối (F2L đã xong) |
| `python -m rubik_cfop bench -n 200 --level full` | Giải thử 200 lần, đo số bước và thời gian |

Nếu `pip install kociemba` báo lỗi trên Windows (cần trình biên dịch C), có thể bỏ qua:
chương trình vẫn chạy, chỉ thiếu chế độ `--fast` và scramble sẽ dài khoảng 55–60 bước thay vì ~20.

**Nhập màu:** 54 ký tự theo thứ tự mặt **U R F D L B**. Mỗi mặt đọc 9 ô từ trái sang phải, từ trên xuống
(mặt U nhìn từ trên xuống với mặt B ở phía trên; mặt D nhìn từ dưới lên với mặt F ở phía trên).
Màu mặc định: `W` trắng, `Y` vàng, `R` đỏ, `O` cam, `G` xanh lá, `B` xanh dương.
Có thể dùng 6 ký tự khác, vì màu của mỗi mặt được lấy từ ô tâm.

## Giao diện

Cài và chạy:

```
pip install PySide6 kociemba
python run_gui.py
```

Khối Rubik Bluetooth (tùy chọn): `pip install bleak cryptography`. Giao diện tiếng Anh: ô chọn ngôn ngữ ở cuối thanh bên trái,
hoặc chạy `python run_gui.py --en`.

| Tab | Chức năng |
|---|---|
| Tự giải | Có thể kết nối **khối Rubik Bluetooth** (GAN Gen2/Gen3/Gen4, MoYu AI 2023): chương trình hướng dẫn xoay khối thật theo scramble, tự bắt đầu inspection khi khớp, tự bấm giờ và dừng khi giải xong. Sau mỗi lần giải: **phân tích** tách Cross / F2L 1–4 / OLL / PLL với số bước, thời gian, TPS, tình huống OLL/PLL gặp phải và nhận xét. Khối 3D. Xoay bằng phím (R L U D F B, Shift = ngược chiều; hoặc bố trí kiểu csTimer) hoặc kéo chuột trên ô màu. Kéo chỗ trống để xoay góc nhìn, nháy đúp để đặt lại. Enter = scramble mới, tự bấm giờ khi xoay bước đầu, tự dừng khi giải xong. Ctrl+H gợi ý bước CFOP tiếp theo (lần giải được đánh dấu). Chế độ luyện: không tính giờ, Ctrl+Z hoàn tác. Có xem lại lần giải và tính TPS |
| Timer | Khối thật: giữ Space đến khi số chuyển xanh, thả để bắt đầu, bấm phím bất kỳ để dừng, Esc để hủy. Inspection 15 giây (+2 / DNF tự động). Mỗi lần giải có scramble mới kèm hình trải phẳng. Thống kê best, mean, ao5, ao12, ao100, biểu đồ tiến bộ. Chuột phải vào một lần giải để đổi OK / +2 / DNF, ghi chú, xóa. Có nhiều phiên, xuất CSV |
| Nhập màu | Tô 54 ô theo khối thật (chuột trái tô, chuột phải xóa). Nhập nhanh bằng bàn phím: gõ W Y R O G B để tô ô đang chọn và tự nhảy sang ô kế tiếp, ← → di chuyển, Backspace xóa. Nút "Tự điền" điền những ô chỉ có thể là một màu. Bộ đếm mỗi màu. "Kiểm tra" báo lỗi tiếng Việt và viền đỏ các ô sai. "Giải và hướng dẫn" chuyển sang tab Hướng dẫn |
| Hướng dẫn | Chọn **Người mới: từng tầng** (dấu cộng trắng → góc tầng 1 → tầng 2 → dấu cộng vàng → lật góc → đổi chỗ góc → đổi chỗ cạnh, chỉ 5 công thức), CFOP 2-look, CFOP đầy đủ hoặc Kociemba; chọn màu cross (trắng, vàng, hoặc tự chọn màu ngắn nhất); F2L không xoay khối (mặc định) hoặc xoay khối y. Cross được chia theo từng cạnh và camera tự nhìn từ dưới lên. Bước OLL/PLL có hình minh họa tầng trên (PLL có mũi tên). Danh sách giai đoạn tô màu theo Cross / F2L / OLL / PLL, bấm để nhảy tới. Đi tới/lùi từng bước xoay (← →), chạy tự động (Space), chạy hết một giai đoạn, chỉnh tốc độ. Mảnh liên quan được viền hồng ở đầu mỗi giai đoạn |

| Luyện công thức | Chọn bộ OLL/PLL (2-look hoặc đầy đủ). Chương trình hiện hình tình huống, bạn chọn tên (phím 1–4), xem công thức, tự chấm "đã thuộc / chưa thuộc". Mức thuộc 0–5 sao kiểu Leitner: tình huống chưa thuộc xuất hiện nhiều hơn. Có thể bấm giờ thực hiện trên khối thật (Space) |

Chuyển trang bằng thanh bên trái hoặc **Ctrl+1 … Ctrl+5**; **F1** mở phần ký hiệu. Cửa sổ hẹp thì thanh bên tự thu lại còn biểu tượng.
Nút **Chữ trên ô màu** (thanh bên trái): hỗ trợ người mù màu (W Y R O G B trên mỗi ô).

Mọi tùy chọn (bố trí phím, tốc độ, màu cross, chế độ F2L, inspection, âm báo, bộ công thức đang luyện, kích thước cửa sổ…)
được lưu lại giữa các lần mở. Inspection có âm báo ở giây thứ 8 và 12 như giám khảo WCA.

### Về khối Bluetooth

Phần giao thức được chuyển thể từ thư viện mã nguồn mở [gan-web-bluetooth](https://github.com/afedotov/gan-web-bluetooth)
(giấy phép MIT) và được kiểm thử bằng gói tin mô phỏng và khối giả lập, **chưa thử với khối thật**.
Dữ liệu của khối GAN được mã hóa theo địa chỉ MAC: trên Windows thường tự điền; nếu trống, xem MAC trong ứng dụng GAN.
Chưa hỗ trợ: khôi phục bước xoay bị lỡ khi sóng yếu (chương trình tự đồng bộ lại khi khối gửi trạng thái đầy đủ),
con quay hồi chuyển, và các hãng khác (Giiker, GoCube, QiYi).

Dữ liệu timer lưu ở `%APPDATA%\RubikCFOP\RubikCFOP\rubik_cfop.db`.

## Đóng gói .exe

Trên Windows, chạy:

```
build.bat
```

Script sẽ cài thư viện, chạy kiểm thử, rồi tạo `dist\RubikCFOP\RubikCFOP.exe` (dạng thư mục, mở gần như tức thì).
Nếu máy có [Inno Setup 6](https://jrsoftware.org/isinfo.php), script tạo thêm bộ cài `dist\RubikCFOP-Setup-0.4.0.exe`
(có shortcut Start menu / Desktop, gỡ cài đặt được).
Muốn một file duy nhất (mở chậm hơn vài giây vì phải giải nén): `build.bat onefile` → `dist\RubikCFOP.exe`.
Kiểm tra bản đóng gói: `RubikCFOP.exe --selftest`.

Hoặc đẩy mã nguồn lên GitHub: workflow `.github/workflows/build.yml` tự build `.exe` trên máy Windows của GitHub
và cho tải về ở mục Actions → Artifacts.

## Cấu trúc

```
rubik_cfop/
├── core/
│   ├── rings.py       Mô hình 9 vòng: 54 giao điểm = 54 ô; SINH mọi phép xoay từ các vòng
│   ├── cube.py        Lớp Cube (54 ô màu), áp chuỗi bước, kiểm tra đã giải
│   ├── notation.py    Đọc/ghi ký hiệu: R U' F2, M E S, x y z, r/Rw, đảo ngược, rút gọn
│   ├── cubie.py       Chuyển 54 ô ↔ 8 góc + 12 cạnh (vị trí, hướng)
│   ├── validate.py    Kiểm tra hợp lệ 8 bước, thông báo lỗi tiếng Việt + ô cần tô sáng
│   └── deduce.py      Tự suy ra các ô còn thiếu khi nhập màu
├── scramble/
│   ├── generator.py   random-state (chuẩn WCA) và random-move
│   └── practice.py    Scramble luyện một tình huống OLL/PLL, hoặc chỉ còn tầng cuối
├── solver/
│   ├── beginner.py    Phương pháp người mới: giải từng tầng
│   ├── tables.py      Bảng tra tối ưu cho Cross (190 080 trạng thái, tạo trong ~2 giây, lưu lại)
│   ├── kociemba_adapter.py   Chế độ giải nhanh
│   └── cfop/
│       ├── solver.py      Bộ giải CFOP theo quy tắc: mỗi bước có tên tình huống + giải thích
│       └── build_f2l.py   Sinh bảng F2L bằng tìm kiếm (đã chạy sẵn → data/f2l.json)
├── analysis/
│   └── reconstruct.py Tách lần giải thành các giai đoạn CFOP, thời gian/bước/TPS, nhận xét
├── smartcube/
│   ├── gan.py         Giao thức GAN: mã hóa AES theo MAC, đọc gói tin bước xoay / trạng thái / pin
│   └── link.py        Kết nối Bluetooth LE (bleak) chạy nền + khối giả lập để kiểm thử
├── i18n.py, i18n_en.py  Giao diện tiếng Anh
├── trainer/
│   └── trainer.py     Luyện OLL/PLL: chọn tình huống theo mức thuộc (Leitner), phương án nhận diện
├── timer/
│   ├── timer.py       Đồng hồ kiểu WCA: inspection 15 s, giữ để sẵn sàng, phạt +2 / DNF
│   ├── stats.py       best, worst, mean, ao5/ao12/ao100 theo luật WCA, best aoN
│   └── storage.py     Lưu phiên và kết quả vào SQLite, xuất CSV
├── play/
│   ├── session.py     Tự giải trên khối ảo: tự bấm giờ khi xoay bước đầu, tự dừng khi xong,
│   │                  gợi ý bước CFOP tiếp theo, hoàn tác (chế độ luyện), xem lại + TPS
│   └── keymap.py      Bố trí phím: kiểu đơn giản và kiểu csTimer
├── ui/
│   ├── cube3d.py      Khối 3D vẽ bằng QPainter (không cần OpenGL), hoạt hình, kéo chuột để xoay
│   ├── net2d.py       Hình trải phẳng: nhập màu và xem trước scramble
│   ├── play_tab.py  timer_tab.py  input_tab.py  tutor_tab.py  trainer_tab.py
│   ├── ll_diagram.py  Hình minh họa tầng trên cho OLL/PLL (PLL có mũi tên)
│   ├── widgets.py     Thẻ, nút, công tắc, đồng hồ lớn, biểu đồ kết quả
│   ├── icons.py       Biểu tượng SVG nhúng trong mã
│   └── main_window.py, app.py, theme.py
└── data/              f2l.json (149 tình huống), oll.json, pll.json, cross.bin, icon
```

## Bộ giải CFOP hoạt động thế nào

| Giai đoạn | Cách làm |
|---|---|
| Cầm khối | Xoay cả khối để tâm trắng xuống dưới |
| Cross | Tra bảng khoảng cách tối ưu (cross luôn ≤ 8 bước) |
| F2L | Mỗi lượt chọn cặp góc–cạnh tốn ít bước nhất. Nếu mảnh kẹt ở khe khác thì lấy ra trước, rồi tra bảng 149 tình huống: 144 tình huống dùng công thức F2L quen thuộc (`data/f2l_human.txt`, tự kiểm tra từng dòng), 5 tình huống còn lại dùng công thức do máy tìm. Các khe trái/sau dùng công thức soi gương nên không phải xoay khối. Lời giải thích mô tả vị trí góc/cạnh và hướng làm (đã thành cặp, cần tách, màu cross hướng lên…) |
| OLL | 2-look: 3 + 7 công thức. Full: 57 công thức (đã kiểm tra phủ đủ 216 trạng thái) |
| PLL | 2-look: 2 + 4 công thức. Full: 21 công thức (đã kiểm tra phủ đủ 288 trạng thái) |

Đo trên 200 lần giải: **2-look khoảng 74 bước (3 ms/lần), full khoảng 59 bước (12 ms/lần)**.

Công thức OLL/PLL nằm trong `data/oll.json` và `data/pll.json`. Bạn sửa hoặc thay công thức yêu thích ở đó mà không cần đụng vào code.
Chương trình nhận diện tình huống bằng cách thử công thức (kèm 4 cách chỉnh U),
nên một công thức đúng luôn được nhận ra. Các bài kiểm thử sẽ báo ngay nếu thiếu tình huống nào.

Số thứ tự OLL 1–57 đã được đối chiếu tự động với bảng chuẩn: 54 tình huống khớp trực tiếp với công thức tham chiếu,
3 tình huống còn lại (20, 34, 52) kiểm tra theo hình mẫu.

## Dùng lõi từ code khác

```python
from rubik_cfop.core.cube import Cube
from rubik_cfop.core.validate import validate
from rubik_cfop.solver.cfop.solver import CFOPSolver

res = validate(colors)              # colors: chuỗi 54 ký tự từ màn tô màu
if not res.ok:
    for issue in res.issues:        # issue.message (tiếng Việt), issue.facelets (ô cần tô đỏ)
        ...
sol = CFOPSolver("2-look").solve(Cube(colors))
for step in sol.steps:              # step.stage, step.case, step.moves, step.explanation, step.highlight
    ...
```

## Giấy phép

MIT — xem [LICENSE](LICENSE). Phần giao thức khối GAN chuyển thể từ gan-web-bluetooth (MIT), xem [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).
