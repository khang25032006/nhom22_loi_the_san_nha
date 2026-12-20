# Phân tích biến động lợi thế sân nhà tại 5 giải bóng đá hàng đầu châu Âu (2014/15–2025/26)

> **Nhóm 22 (MTH10605 – Lớp 24TTH2):** Lý Gia Khang (`24110116`), Võ Minh Đạt (`24110142`), Bùi Mai Thủy Tiên (`24110105`).

## CÂU HỎI PHÂN TÍCH
Trong giai đoạn 2014/15–2025/26 tại **Top 5 giải bóng đá hàng đầu châu Âu**:
- `GB1`: Premier League (Anh)
- `ES1`: La Liga (Tây Ban Nha)
- `IT1`: Serie A (Ý)
- `L1`: Bundesliga (Đức)
- `FR1`: Ligue 1 (Pháp)

Lợi thế sân nhà (**Home Advantage — `HA`**) kèm theo hiệu số bàn thắng biến động như thế nào qua các giai đoạn:
- **Trước COVID (`2014–2018`)**
- **Trong COVID (`2019` chuyển tiếp & `2020` đóng cửa / hạn chế khán giả)**
- **Sau COVID (`2021–2025`) — giai đoạn hồi phục**

*Câu hỏi phụ:*
- Mức độ biến động giữa 5 giải đấu khác nhau ra sao?
- Khán giả có thật sự ảnh hưởng đến kết quả trận đấu không?
- Những CLB nào phụ thuộc vào sân nhà nhất (kiếm điểm khi làm chủ nhà cao hơn nhiều so với khi làm khách)?

*Giải thích chỉ số `HA`:*
- **Công thức:** `HA = Điểm trung bình đội chủ nhà mỗi trận − Điểm trung bình đội khách mỗi trận` (áp dụng luật 3 điểm thắng, 1 điểm hòa, 0 điểm thua; đây là công thức để so sánh giữa các giai đoạn với các giai đoạn và các giải với các giải, với từng CLB riêng lẻ là `Điểm TB khi làm chủ nhà − Điểm TB khi làm khách`).
- **Thang giá trị (scale):** từ **`-3` đến `+3`** (`HA > 0`: có lợi thế sân nhà; `HA = 0`: làm chủ nhà hay làm khách ngang nhau; `HA < 0`: đội chủ nhà kiếm điểm ít hơn đội khách).
- **Ví dụ:** `HA = +0.488` nghĩa là trung bình mỗi trận đấu, đội làm chủ nhà kiếm nhiều hơn đội làm khách `0.488` điểm.

## NGUỒN DỮ LIỆU 
- **Nguồn 1 (`data/raw/games.csv`):** 88.958 trận đấu (23 cột), lọc 5 giải và 12 mùa `2014–2025` được **21.589 trận**.
- **Nguồn 2 (`data/raw/clubs.csv`):** 796 câu lạc bộ (17 cột), ghép hai lần (**Double Merge**) theo `home_club_id` và `away_club_id` để lấy tên CLB chuẩn, sức chứa sân (`home_stadium_seats`) và cân đối chuyển nhượng ròng - Chênh lệch thu chi chuyển nhượng (`home_net_transfer_record`).
- **Giấy phép:** Dataset `davidcariboo/player-scores` trên Kaggle được phát hành theo giấy phép **CC0 1.0 Public Domain**, cho phép sử dụng, chỉnh sửa và phân phối dữ liệu mà không yêu cầu ghi công tác giả. 

## CÁCH CHẠY

> Dữ liệu gốc (`data/raw/games.csv` và `data/raw/clubs.csv`) đã có sẵn trong kho mã nguồn, có thể chạy trực tiếp sau khi `git clone`.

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

## CẤU TRÚC THƯ MỤC
```
nhom22_loi_the_san_nha/
├── cau_hinh.yaml
├── chay.py
├── requirements.txt
├── data/               # raw/, interim/, processed/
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
├── tests/              # __init__.py (chay pytest -q o goc), du_lieu_mau/ va 5 tep test (31 tests)
├── notebooks/          # 1.0-khao-sat-ban-dau.ipynb, 2.0-kiem-dinh.ipynb
├── ket_qua/            # hinh/ (5 PNG), bang/ (8 CSV), tom_tat.json, nhat_ky.log
└── tai_lieu/           # DATA_CONTRACT.md, tu_dien_du_lieu.md, BAO_CAO.pdf, SLIDE.pdf
```

## DANH SÁCH LỚP
| Tên lớp | Tệp chứa | Trách nhiệm trong một câu |
| :--- | :--- | :--- |
| `LoiDuAnError` (+ 4 lớp con) | `src/nhom22_loi_the_san_nha/lop_co_so.py` | Phân loại rõ các ngoại lệ nghiệp vụ cấu hình, dữ liệu rỗng, thiếu cột và giá trị không hợp lệ. |
| `BoNapDuLieu` (`ABC`) | `src/nhom22_loi_the_san_nha/lop_co_so.py` | Chuẩn hóa khung kiểm tra tệp, tiêu đề CSV bằng `csv.reader` và cột bắt buộc cho bộ nạp. |
| `NapTranDauCsv` | `src/nhom22_loi_the_san_nha/nap.py` | Nạp CSV trận đấu tối ưu bộ nhớ bằng `usecols` và kiểm tra bàn thắng không âm. |
| `NapCauLacBoCsv` | `src/nhom22_loi_the_san_nha/nap.py` | Nạp CSV câu lạc bộ và kiểm tra ràng buộc khóa chính `club_id` duy nhất, không rỗng. |
| `BoLamSachBongDa` | `src/nhom22_loi_the_san_nha/lam_sach.py` | Làm sạch bất biến dữ liệu trận đấu, tách `so_vong`, chuẩn hóa ngày/tiền tệ và tính điểm bằng `np.select`. |
| `HoSoCauLacBo` | `src/nhom22_loi_the_san_nha/xep_hang.py` | Đóng gói chỉ số sân nhà/khách của từng CLB kèm `__lt__` để xếp hạng bằng `sorted()`. |
| `BoXepHangCauLacBo` | `src/nhom22_loi_the_san_nha/xep_hang.py` | Xếp hạng Top CLB phụ thuộc sân nhà nhất chung cả 5 giải và Top 5 riêng cho từng giải. |
| `BoPhanTichKhanGia` | `src/nhom22_loi_the_san_nha/khan_gia.py` | Phân tích tác động khán giả trên cặp đấu cố định, ngưỡng lấp đầy và phát hiện bất thường `>100%`. |
| `BoPhanTichLoiTheSanNha` | `src/nhom22_loi_the_san_nha/phan_tich.py` | Chứa `BoLamSachBongDa`, `BoXepHangCauLacBo`, `BoPhanTichKhanGia` để tổng hợp 4 giai đoạn COVID-19, vòng đấu và bảng chéo. |
| `TrinhVeBieuDoBongDa` | `src/nhom22_loi_the_san_nha/bieu_do.py` | Chứa `BoPhanTichLoiTheSanNha` để vẽ và xuất 5 biểu đồ PNG (`h1`–`h5`) theo cấu hình `dpi` trong YAML. |

## QUYẾT ĐỊNH LÀM SẠCH DỮ LIỆU
| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| Thiếu giá trị `attendance` (`2.148/21.589` trận thuộc Top 5 giải châu Âu; riêng năm 2020 thiếu `1.671/1.826 ≈ 91.51%`) & kiểm tra bàn thắng thiếu | Giữ nguyên `NaN` cho `attendance` + thêm cột cờ `trang_thai_khan_gia` (`Co_so_lieu` / `Thieu_so_lieu`) ghi nhận trận bị thiếu số liệu khán giả; loại bỏ dòng thiếu tỷ số nếu có (cấm `.fillna(0)`) | Không điền `0` làm tụt giả tạo tỷ lệ lấp đầy khán đài hay biến trận thiếu tỷ số thành hòa `0-0`. |
| Sai kiểu dữ liệu ở `date` (chuỗi `str`) và `home_net_transfer_record` (chuỗi tiền tệ `+€5.90m`, `€-25.00m`, `+€900k`) | Ép `date` sang `datetime64[ns]`, tách chuỗi tiền tệ sang số thực triệu EUR (`kieu_sai = 43.178`) | Chuẩn hóa kiểu thời gian và kiểu số thực thống nhất để tính toán và đối chiếu bất biến. |
| Chuỗi danh mục `round` (`"1. Matchday"`, 128 giá trị ngoài Top 5 giải châu Âu) & bất thường tỷ lệ lấp đầy khán đài (`lượng khán giả / sức chứa sân`) vượt `100%` (`633` trận, giá trị vượt cao nhất là `584.0%` sức chứa sân) | Regex `re.compile` tách `so_vong` (dùng phân tích vòng đầu/giữa/cuối); giữ giá trị gốc và thêm cột giới hạn mức tối đa (ngưỡng trần) ở `100%` (các trận vượt `100%` được đưa về `100%` khi tính trung bình) + ghi log | Dùng trực tiếp `so_vong` trong phân tích giai đoạn mùa và minh bạch sai lệch do sức chứa hiện tại / sân trung lập mà không làm méo giá trị trung bình. |
| Lệch khóa giữa `88.958` trận và `796` CLB (`15.610` trận ngoài Top 5 giải châu Âu lệch ít nhất 1 khóa) | Kiểm tra trước bằng `set`, ghép hai lần (**Double Merge**, `validate="many_to_one"`, `indicator="_khop_nha"` / `"_khop_khach"`), ghi nhật ký chi tiết | Tránh mất/nhân đôi dòng âm thầm; sau khi lọc Top 5 giải châu Âu tỷ lệ khớp đạt `100%`. |

## KẾT QUẢ CHÍNH
- **Tổng số trận phân tích:** `21.589` trận (`2014/15–2025/26`), trong đó **tỷ lệ đội chủ nhà thắng tại sân nhà là `44.15%`**.
- **Biến động qua 4 mốc thời gian (tách rõ năm 2019 & năm 2020):**
  - Trước COVID (`2014–2018`, số trận `n = 9.130`, có ghi nhận khán giả `9.119` trận): `HA` đạt **`0.488`**, hiệu số bàn thắng chênh lệch giữa đội nhà và đội khách là `+0.367` (đội nhà ghi `1.542` bàn/trận, đội khách ghi `1.175` bàn/trận), tỷ lệ lấp đầy khán đài trung bình **`76.93%`**.
  - Chuyển tiếp `2019` (số trận `n = 1.725`, có ghi nhận khán giả `1.309` trận): `HA` giảm còn **`0.377`**, hiệu số bàn thắng chênh lệch `+0.296` (đội nhà `1.544` bàn/trận, đội khách `1.248` bàn/trận), tỷ lệ lấp đầy khán đài trung bình **`80.72%`**.
  - Đóng cửa `2020` (số trận `n = 1.826`, chỉ có **`155`** trận có ghi nhận khán giả — thiếu `91.51%`): `HA` giảm mạnh xuống **`0.158`** (giảm ~68%), hiệu số bàn thắng chênh lệch thu hẹp còn `+0.154` (đội nhà `1.478` bàn/trận, đội khách tăng lên `1.324` bàn/trận), tỷ lệ lấp đầy khán đài trung bình chỉ còn **`12.67%`**.
  - Sau COVID (`2021–2025`, số trận `n = 8.908`, có ghi nhận khán giả `8.858` trận): `HA` phục hồi lên **`0.373`**, hiệu số bàn thắng chênh lệch `+0.283` (đội nhà `1.547` bàn/trận, đội khách `1.264` bàn/trận), tỷ lệ lấp đầy khán đài trung bình **`81.07%`**.
  ![h1_bien_dong_loi_the_san_nha](https://github.com/user-attachments/assets/cf1a2a5c-1688-4da7-b817-5cda431d40a1)
- **Theo vòng đấu (`b5_theo_vong_dau.csv`):** `HA` tăng dần từ đầu mùa (`0.385`, vòng 1–10) → giữa mùa (`0.410`, vòng 11–28) → cuối mùa (`0.414`, vòng 29+), đi kèm tỷ lệ lấp đầy khán đài cũng tăng về cuối mùa (`77.46% → 78.06% → 81.00%`), cho thấy các trận giai đoạn nước rút thu hút cổ động viên mạnh hơn và lợi thế sân nhà rõ nét hơn.
- **Theo từng giải (`b4_bang_cheo_5_giai_covid.csv`):** So sánh giữa Trước COVID và năm 2020, Premier League (`GB1`) giảm sâu nhất (`-0.535`).
- **Phát hiện bất thường dữ liệu:** trên `19.441` trận có số liệu khán giả hợp lệ, phát hiện `633` trận có tỷ lệ lấp đầy khán đài vượt `100%` (giá trị vượt cao nhất là `584.0%` sức chứa của sân).
- **Top CLB có chỉ số `HA` cao nhất trong cả 5 giải châu Âu (`>= 100` trận, `b3_top_clb.csv`):** Top 3 nổi bật gồm `SC Bastia` (`FR1`, `+0.877`, 114 trận), `RCD Mallorca` (`ES1`, `+0.860`, 228 trận), `Dijon FCO` (`FR1`, `+0.733`, 180 trận).
- **CLB dẫn đầu từng giải (`b6_top5_clb_moi_giai.csv` & `h4`):** Pháp `FR1` (`SC Bastia +0.877`), Tây Ban Nha `ES1` (`RCD Mallorca +0.860`), Đức `L1` (`Borussia Mönchengladbach +0.672`), Ý `IT1` (`FC Crotone +0.596`), Anh `GB1` (`Newcastle United +0.579`).
- **Bằng chứng sức ép khán giả lên cầu thủ (`b7_nguong_khan_gia.csv`, `b8_cap_dau_co_dinh.csv` & `h5`):**
  - *Khóa `1.477` cặp đấu y hệt (đội A tiếp đội B tại sân A):* Sân trống COVID làm trung bình điểm đội nhà kiếm được mỗi trận giảm (`1.626 → 1.425` điểm/trận), trong khi **đội khách tăng cả trung bình bàn thắng mỗi trận (`1.200 → 1.359` bàn/trận) lẫn trung bình điểm số kiếm được mỗi trận (`1.128 → 1.321` điểm/trận)**, khiến chỉ số `HA` của đội nhà giảm **78.9%** so với giai đoạn trước COVID (`0.498 → 0.105`).
  - *Hiệu ứng có vs không khán giả:* Với `2.081` trận sân trống (`HA = 0.134`, đội khách ghi trung bình `1.335` bàn/trận), so với `155` trận mở cửa hạn chế trung bình `3.856` cổ động viên mỗi trận năm `2020` (`HA` bật lại lên **`0.561`**, đội khách giảm xuống chỉ còn `1.232` bàn/trận). Ngoài giai đoạn COVID (cả trước và sau dịch), các trận sân kín `>95%` sức chứa thường đón đội khách mạnh (thứ hạng trung bình `9.46`), lý giải vì sao ở mùa bình thường `HA` giảm nhẹ khi sân đông hơn (`0.521 → 0.433 → 0.418`).
- **Kiểm chứng chuyên sâu (`notebooks/2.0-kiem-dinh.ipynb`):**
  - *Thí nghiệm trong cùng mùa `2019`:* Trước `10/03/2020` (số trận `n = 1.315`, `HA = 0.436`) so với sau `10/03/2020` (số trận `n = 410`, `HA = 0.190`, đội khách ghi trung bình `1.346` bàn/trận).
  - *Phân nhóm cân sức & tầng sân:* Nhóm trận cân sức (`|hạng nhà − hạng khách| <= 5` bậc) giảm `-0.413` (`0.575 → 0.161`); nhóm sân vừa (`+0.390 → -0.024`) và sân nhỏ (`-0.013 → -0.323`) mất sạch lợi thế sân nhà khi vắng khán giả.

## Môi trường
- **Hệ điều hành:** Windows 11
- **Python:** `3.12+` (đã kiểm thử trên `3.12.16` và `3.14.5`)
- **Thư viện chính:** `pandas==3.1.1`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.4`, `pytest==9.2.0`
