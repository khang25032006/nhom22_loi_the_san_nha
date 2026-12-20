# Phân tích biến động lợi thế sân nhà tại 5 giải bóng đá hàng đầu châu Âu (2014/15–2025/26)

> **Nhóm 22 (MTH10605 – Lớp 24TTH2):** Lý Gia Khang (`24110116`), Võ Minh Đạt (`24110142`), Bùi Mai Thủy Tiên (`24110105`).

## Cau hoi phan tich
Trong giai đoạn 2014/15–2025/26 tại **5 giải bóng đá vô địch quốc gia hàng đầu châu Âu**:
- `GB1`: Premier League (Anh)
- `ES1`: La Liga (Tây Ban Nha)
- `IT1`: Serie A (Ý)
- `L1`: Bundesliga (Đức)
- `FR1`: Ligue 1 (Pháp)

Lợi thế sân nhà (**Home Advantage — `HA`**) kèm theo tỷ lệ đội chủ nhà thắng và hiệu số bàn thắng biến động như thế nào qua 4 giai đoạn:
- **Trước COVID (`2014–2018`)**
- **Trong COVID (`2019` chuyển tiếp & `2020` đóng cửa / hạn chế khán giả)**
- **Sau COVID (`2021–2025`) — giai đoạn hồi phục**
Từ đó ta có thể làm rõ sự đóng góp và ảnh hưởng của khán giả đến trận đấu ?

*Câu hỏi phụ:*
- Mức độ biến động giữa 5 giải đấu và theo giai đoạn vòng đấu trong mùa khác nhau ra sao?
- Khán giả có thật sự ảnh hưởng đến kết quả trận đấu không (khi khóa cố định cùng cặp đấu và khi chia theo 5 chế độ mật độ khán giả)?
- Những CLB nào phụ thuộc vào sân nhà nhất (kiếm điểm khi làm chủ nhà cao hơn nhiều so với khi làm khách)?

*Giải thích chỉ số `HA`:*
- **Công thức:** `HA = Điểm trung bình đội chủ nhà mỗi trận − Điểm trung bình đội khách mỗi trận` (áp dụng luật 3 điểm thắng, 1 điểm hòa, 0 điểm thua; đây là công thức để so sánh giữa các giai đoạn và các giải đấu, còn với từng CLB riêng lẻ là `Điểm TB khi làm chủ nhà − Điểm TB khi làm khách`).
- **Thang giá trị (scale):** từ **`-3.0` đến `+3.0`** (`HA > 0`: có lợi thế sân nhà; `HA = 0`: làm chủ nhà hay làm khách ngang nhau; `HA < 0`: đội chủ nhà kiếm điểm ít hơn đội khách).
- **Ví dụ:** `HA = +0.488` nghĩa là trung bình mỗi trận đấu, đội làm chủ nhà kiếm nhiều hơn đội làm khách `0.488` điểm.

## Nguon du lieu
- **Nguồn 1 (`data/raw/games.csv`):** 88.958 trận đấu (23 cột), lọc 5 giải hàng đầu châu Âu và 12 mùa `2014–2025` được **21.589 trận**.
- **Nguồn 2 (`data/raw/clubs.csv`):** 796 câu lạc bộ (17 cột), ghép hai lần (**Double Merge**) theo `home_club_id` và `away_club_id` để lấy tên CLB chuẩn, sức chứa sân (`home_stadium_seats`) và chênh lệch thu – chi chuyển nhượng (`home_net_transfer_record`).
- **Giấy phép:** Bộ dữ liệu `davidcariboo/player-scores` trên Kaggle (tổng hợp từ Transfermarkt) được phát hành theo giấy phép mở **CC0 1.0 Public Domain**, không chứa dữ liệu cá nhân nhạy cảm và cho phép tự do sử dụng, chỉnh sửa, phân phối phục vụ nghiên cứu học tập.

## Cach chay

> Hai tệp dữ liệu gốc (`data/raw/games.csv` và `data/raw/clubs.csv`) đã được đặt sẵn trong kho mã nguồn, có thể chạy trực tiếp ngay sau khi `git clone`.

### 1. Tải mã nguồn
```bash
git clone https://github.com/khang25032006/nhom22_loi_the_san_nha.git
cd nhom22_loi_the_san_nha
```

### 2. Tạo môi trường ảo và cài đặt thư viện
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
*(Nếu dùng macOS/Linux: thay dòng kích hoạt bằng `source .venv/bin/activate`. Nếu Windows PowerShell chặn `Activate.ps1`, chạy `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` trước, hoặc gọi thẳng `.\.venv\Scripts\python.exe` ở các bước bên dưới.)*

### 3. Chạy kiểm thử tự động (31 tests)
```powershell
pytest -q
```
*(Hoặc không cần kích hoạt `.venv`: `.\.venv\Scripts\python.exe -m pytest -q`)*

### 4. Chạy toàn bộ pipeline
```powershell
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

### 5. Chạy từng giai đoạn riêng lẻ (tùy chọn, chạy theo đúng thứ tự)
```powershell
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```
Kết quả đầu ra được lưu tại `ket_qua/` (8 bảng CSV trong `bang/`, 5 ảnh PNG trong `hinh/`, `tom_tat.json` và `nhat_ky.log`).

## Cau truc thu muc
```text
nhom22_loi_the_san_nha/
├── README.md
├── PHAN_CONG.md
├── .gitignore
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── data/               # raw/, external/, interim/, processed/
├── src/nhom22_loi_the_san_nha/
│   ├── __init__.py
│   ├── cau_hinh.py
│   ├── lop_co_so.py
│   ├── nap.py
│   ├── lam_sach.py
│   ├── xep_hang.py
│   ├── khan_gia.py
│   ├── phan_tich.py
│   └── bieu_do.py
├── tests/              # __init__.py, du_lieu_mau/ (<100KB) va 5 tep test (31 tests)
├── notebooks/          # 1.0-khao-sat-ban-dau.ipynb, 2.0-kiem-dinh.ipynb
├── ket_qua/            # hinh/ (5 PNG), bang/ (8 CSV), tom_tat.json, nhat_ky.log
└── tai_lieu/           # DATA_CONTRACT.md, tu_dien_du_lieu.md, BAO_CAO.pdf, SLIDE.pdf
```

## Danh sach lop
| Tên lớp | Tệp chứa | Trách nhiệm trong một câu |
| :--- | :--- | :--- |
| `LoiDuAnError` (+ 4 lớp con) | `src/nhom22_loi_the_san_nha/lop_co_so.py` | Phân loại rõ các ngoại lệ nghiệp vụ về cấu hình, dữ liệu rỗng, thiếu cột và giá trị không hợp lệ. |
| `BoNapDuLieu` (`ABC`) | `src/nhom22_loi_the_san_nha/lop_co_so.py` | Chuẩn hóa khung kiểm tra tệp tồn tại, đọc sớm tiêu đề CSV bằng `csv.reader` và kiểm tra cột bắt buộc. |
| `NapTranDauCsv` | `src/nhom22_loi_the_san_nha/nap.py` | Kế thừa `BoNapDuLieu`, nạp CSV trận đấu tối ưu bộ nhớ bằng `usecols` và kiểm tra bàn thắng không âm. |
| `NapCauLacBoCsv` | `src/nhom22_loi_the_san_nha/nap.py` | Kế thừa `BoNapDuLieu`, nạp CSV câu lạc bộ và kiểm tra ràng buộc khóa chính `club_id` duy nhất, không rỗng. |
| `BoLamSachBongDa` | `src/nhom22_loi_the_san_nha/lam_sach.py` | Làm sạch bất biến dữ liệu trận đấu ra 19 cột chuẩn, biên dịch `re.compile` tách vòng/tiền tệ và thống kê kiểm toán. |
| `HoSoCauLacBo` | `src/nhom22_loi_the_san_nha/xep_hang.py` | Đóng gói chỉ số sân nhà/khách của từng CLB kèm `@property` và `__lt__` để xếp hạng bằng `sorted()`. |
| `BoXepHangCauLacBo` | `src/nhom22_loi_the_san_nha/xep_hang.py` | Xếp hạng Top CLB phụ thuộc sân nhà nhất chung cả 5 giải (`b3`) và Top 5 riêng cho từng giải (`b6`). |
| `BoPhanTichKhanGia` | `src/nhom22_loi_the_san_nha/khan_gia.py` | Phân tích tác động khán giả trên 1.477 cặp đấu cố định (`b8`), 5 chế độ mật độ sân (`b7`) và bất thường `>100%`. |
| `BoPhanTichLoiTheSanNha` | `src/nhom22_loi_the_san_nha/phan_tich.py` | Chứa `BoLamSachBongDa`, `BoXepHangCauLacBo`, `BoPhanTichKhanGia` để tổng hợp 4 giai đoạn COVID-19, vòng đấu và bảng chéo. |
| `TrinhVeBieuDoBongDa` | `src/nhom22_loi_the_san_nha/bieu_do.py` | Chứa `BoPhanTichLoiTheSanNha`, nạp trì hoãn `matplotlib` để xuất 5 biểu đồ PNG (`h1`–`h5`) theo cấu hình YAML. |

## Quyet dinh lam sach du lieu
| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| Thiếu giá trị `attendance` (`2.148/21.589` trận thuộc 5 giải hàng đầu châu Âu; riêng năm 2020 thiếu `1.671/1.826 ≈ 91.51%`) & kiểm tra bàn thắng thiếu | Giữ nguyên `NaN` cho `attendance` + thêm cột cờ `trang_thai_khan_gia` (`Co_so_lieu` / `Thieu_so_lieu`) đánh dấu rõ trận bị thiếu số liệu khán giả; loại bỏ dòng thiếu tỷ số nếu có (cấm `.fillna(0)`) | Không tự ý điền `0` làm tụt sai lệch tỷ lệ lấp đầy khán đài ở các trận mở cửa nhưng thiếu biên bản, và không xóa dòng để giữ trọn nhóm trận đóng cửa mùa COVID-19. |
| Sai kiểu dữ liệu ở `date` (chuỗi `str`) và `home_net_transfer_record` (chuỗi tiền tệ `+€5.90m`, `€-25.00m`, `+€900k`, `+-0`) | Ép `date` sang `datetime64[ns]`, dùng biểu thức chính quy tách chuỗi tiền tệ sang số thực triệu EUR (`kieu_sai = 43.178`) | Chuẩn hóa kiểu thời gian và kiểu số thực `float64` thống nhất để so sánh mốc ngày đóng cửa `10/03/2020` và đảm bảo bất biến kiểu dữ liệu. |
| Chuỗi danh mục `round` (`"1. Matchday"`, 128 nhãn ngoài 5 giải châu Âu) & bất thường tỷ lệ lấp đầy khán đài (`lượng khán giả / sức chứa sân`) vượt `100%` (`633` trận, giá trị vượt cao nhất là `584.0%` sức chứa sân) | Biên dịch `re.compile` tách số nguyên `so_vong` (phân nhóm vòng đầu/giữa/cuối); giữ tỷ lệ gốc và thêm cột giới hạn mức tối đa (ngưỡng trần) ở `100%` (`ty_le_lap_day_cat_nguong`) + ghi log | Dùng trực tiếp `so_vong` để phân tích tiến trình mùa giải; kiểm soát sai lệch do `clubs.csv` chỉ lưu sức chứa sân hiện tại mà không xóa mất trận đấu thực tế. |
| Lệch khóa ngoại giữa `88.958` trận và `796` CLB (`15.610` trận ngoài 5 giải châu Âu lệch ít nhất 1 khóa CLB) | Kiểm tra trước bằng `set`, ghép trái hai lần (**Double Merge**, `validate="many_to_one"`, `indicator`), đối chiếu kiểm toán và ghi nhật ký chi tiết | Ngăn chặn mất dòng âm thầm hoặc nhân đôi dòng trận đấu; sau khi lọc đúng 5 giải châu Âu và 12 mùa, tỷ lệ khớp khóa đạt `100%`. |

## Ket qua chinh
- **Tổng số trận phân tích:** `21.589` trận (`2014/15–2025/26`), trong đó **tỷ lệ đội chủ nhà thắng tại sân nhà là `44.15%`** (hòa `25.21%`, đội khách thắng `30.64%`).
- **Biến động qua 4 mốc thời gian (tách rõ năm 2019 & năm 2020 — `b2_theo_giai_doan_covid.csv`, `h1`, `h3`):**
  - Trước COVID (`2014–2018`, số trận `n = 9.130`, có ghi nhận khán giả `9.119` trận): `HA` đạt **`0.488`**, hiệu số bàn thắng chênh lệch giữa đội nhà và đội khách là `+0.367` (đội nhà ghi `1.542` bàn/trận, đội khách ghi `1.175` bàn/trận), tỷ lệ lấp đầy khán đài trung bình **`76.93%`**.
  - Chuyển tiếp `2019` (số trận `n = 1.725`, có ghi nhận khán giả `1.309` trận): `HA` giảm còn **`0.377`**, hiệu số bàn thắng chênh lệch `+0.296` (đội nhà `1.544` bàn/trận, đội khách `1.248` bàn/trận), tỷ lệ lấp đầy khán đài trung bình **`80.72%`**.
  - Đóng cửa `2020` (số trận `n = 1.826`, chỉ có **`155`** trận có ghi nhận khán giả — thiếu `91.51%`): `HA` giảm mạnh **67.6%** xuống **`0.158`**, hiệu số bàn thắng chênh lệch thu hẹp còn `+0.154` (đội nhà `1.478` bàn/trận, đội khách tăng vọt lên `1.324` bàn/trận), tỷ lệ lấp đầy khán đài trung bình chỉ còn **`12.67%`**.
  - Sau COVID (`2021–2025`, số trận `n = 8.908`, có ghi nhận khán giả `8.858` trận): `HA` phục hồi lên **`0.373`**, hiệu số bàn thắng chênh lệch `+0.283` (đội nhà `1.547` bàn/trận, đội khách `1.264` bàn/trận), tỷ lệ lấp đầy khán đài trung bình **`81.07%`**.
  
  ![Biểu đồ H1 - Biến động lợi thế sân nhà qua 4 giai đoạn COVID](https://github.com/user-attachments/assets/f2540012-0e52-4c22-9b49-71e728448f1c)
  
- **Theo từng giải đấu (`b4_bang_cheo_5_giai_covid.csv`):** So sánh giữa Trước COVID và năm đóng cửa `2020`, Ngoại hạng Anh (`GB1`) giảm sâu nhất (`-0.535`, rơi xuống `-0.071`), kế đến là Pháp `FR1` (`-0.521`, xuống `-0.008`).
- **Theo vòng đấu (`b5_theo_vong_dau.csv`):** `HA` tăng dần từ đầu mùa (`0.385`, vòng 1–10) → giữa mùa (`0.410`, vòng 11–28) → cuối mùa (`0.414`, vòng 29+), đi kèm tỷ lệ lấp đầy khán đài tăng đều về cuối mùa (`77.46% → 78.06% → 81.00%`), cho thấy các vòng đấu quyết định cuối mùa thu hút cổ động viên đông hơn và lợi thế sân nhà rõ nét hơn.
- **Phát hiện bất thường dữ liệu:** Trên `19.441` trận có số liệu khán giả hợp lệ, phát hiện `633` trận có tỷ lệ lấp đầy khán đài vượt `100%` (giá trị vượt cao nhất là `584.0%` sức chứa hiện hành của sân).
- **Top CLB có chỉ số `HA` cao nhất trong cả 5 giải châu Âu (`>= 100` trận, `b3_top_clb.csv` & `h2`):** Top 3 nổi bật gồm `SC Bastia` (`FR1`, `+0.877`, 114 trận), `RCD Mallorca` (`ES1`, `+0.860`, 228 trận), `Dijon FCO` (`FR1`, `+0.733`, 180 trận).
- **CLB dẫn đầu từng giải (`b6_top5_clb_moi_giai.csv` & `h4`):** Pháp `FR1` (`SC Bastia +0.877`), Tây Ban Nha `ES1` (`RCD Mallorca +0.860`), Đức `L1` (`Borussia Mönchengladbach +0.672`), Ý `IT1` (`FC Crotone +0.596`), Anh `GB1` (`Newcastle United +0.579`).
- **Bằng chứng tác động của khán giả lên kết quả trận đấu (`b7_nguong_khan_gia.csv`, `b8_cap_dau_co_dinh.csv` & `h5`):**
  - *Khóa `1.477` cặp đấu y hệt (đội A tiếp đội B tại sân A):* Sân trống COVID làm trung bình điểm đội nhà kiếm được mỗi trận giảm (`1.626 → 1.425` điểm/trận), trong khi **đội khách tăng cả trung bình bàn thắng mỗi trận (`1.200 → 1.359` bàn/trận) lẫn trung bình điểm số kiếm được mỗi trận (`1.128 → 1.321` điểm/trận)**, khiến chỉ số `HA` giảm **78.9%** so với trước COVID (`0.498 → 0.105`).
  - *Đối chiếu 5 chế độ mật độ khán giả:* Với `2.081` trận sân trống (`HA = 0.134`, đội khách ghi trung bình `1.335` bàn/trận), so với `155` trận mở cửa hạn chế trung bình `3.855,7` khán giả/trận năm `2020` (`HA` bật lại lên **`0.561`**, đội khách giảm xuống còn `1.232` bàn/trận). Ngoài giai đoạn COVID (cả trước và sau dịch), các trận sân kín `>95%` sức chứa thường đón đội khách nhóm đầu bảng (thứ hạng trung bình `9.46`), lý giải vì sao ở mùa bình thường `HA` giảm nhẹ khi sân đông hơn (`0.521 → 0.433 → 0.418`).
- **Kiểm chứng chuyên sâu (`notebooks/2.0-kiem-dinh.ipynb`):**
  - *Kiểm định hoán vị 5.000 lần (`seed = 2026`):* `p = 0.0002`, xác nhận cú giảm mùa 2020 không do ngẫu nhiên; so sánh nội bộ trên chính `91` CLB có tới `68.1%` CLB tự suy giảm `HA` (trung bình `-0.351`).
  - *Thí nghiệm ngay trong cùng mùa `2019/20`:* Trước `10/03/2020` (số trận `n = 1.315`, `HA = 0.436`) so với sau `10/03/2020` (số trận `n = 410`, `HA = 0.190`, đội khách ghi trung bình `1.346` bàn/trận).
  - *Phân nhóm cân sức & 3 tầng sân:* Nhóm trận cân sức (`|hạng nhà − hạng khách| <= 5` bậc) giảm `-0.413` (`0.575 → 0.161`); nhóm sân vừa (`+0.390 → -0.024`) và sân nhỏ (`-0.013 → -0.323`) đánh mất lợi thế sân nhà khi vắng khán giả.

## Moi truong
- **Hệ điều hành:** Windows 11
- **Python:** `3.12+` (đã kiểm thử trên `3.12.16` và `3.14.7`)
- **Thư viện chính:** `pandas==3.1.1`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.4`, `pytest==9.2.0`
