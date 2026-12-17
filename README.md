# Phân tích biến động lợi thế sân nhà tại 5 giải bóng đá hàng đầu châu Âu (2014/15–2025/26)

## CÂU HỎI PHÂN TÍCH 
Trong giai đoạn 2014/15-2025/26 tại 5 giải bóng đá hàng đầu Châu Âu: 
GB1: Premier League (Anh)
ES1: La Liga (Tây Ban Nha)
IT1: Serie A (Ý)
L1: Bundesliga (Đức)
FR1: Ligue 1 (Pháp)
Lợi thế sân nhà - Home Advantage(HA) (Điểm trung bình sân nhà - Điểm trung bình sân khách), kèm theo hiệu số bàn thắng biến động như thế nào trong các giai đoạn: 
Trước COVID
Trong COVID - Các sân vận động hạn chế (đóng cửa) đón khán giả
Sau COVID - Giai đoạn hồi phục

*Câu hỏi phụ:* 
Mức độ biến động của các giải đấu ?
Khán giả có thật sự ảnh hưởng đến kết quả trận đấu không ?
Những CLB nào phụ thuộc vào sân nhà nhất (Thắng ở Sân nhà nhiều hơn Thắng ở Sân khách) ? 

## NGUỒN DỮ LIỆU 
- **Nguồn 1 (`data/raw/games.csv`):** 88.958 trận đấu (23 cột), lọc 5 giải và 12 mùa `2014–2025` được **21.589 trận**.
- **Nguồn 2 (`data/raw/clubs.csv`):** 796 câu lạc bộ (17 cột), ghép hai lần (**Double Merge**) theo `home_club_id` và `away_club_id` để lấy tên CLB chuẩn, sức chứa sân (`home_stadium_seats`) và cân đối chuyển nhượng ròng - Chênh lệch thu chi chuyển nhượng (`home_net_transfer_record`).
- **Giấy phép:** Dataset `davidcariboo/player-scores` trên Kaggle được phát hành theo giấy phép **CC0 1.0 Public Domain**, cho phép sử dụng, chỉnh sửa và phân phối dữ liệu mà không yêu cầu ghi công tác giả. 

## CÁCH CHẠY
### 1. Tải mã nguồn
```bash
git clone https://github.com/khang25032006/nhom22_loi_the_san_nha.git
cd nhom22_loi_the_san_nha
```
### 2. Tải dữ liệu gốc
Tải hai tệp `games.csv` và `clubs.csv` từ Google Drive:
🔗 https://drive.google.com/drive/folders/1Msd0XeDc7ZkqqNhgYvlId7qMn8H1q1DG

Đặt hai tệp vào thư mục:
```text
data/raw/
├── clubs.csv
└── games.csv
```
### 3. Tạo môi trường ảo và cài đặt thư viện
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
### 4. Chạy kiểm thử
```powershell
pytest -q
```
### 5. Chạy toàn bộ pipeline
```powershell
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```
### 6. Chạy từng giai đoạn riêng lẻ (tùy chọn)
```powershell
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```
Kết quả được lưu trong thư mục `ket_qua/`.

## CẤU TRÚC THƯ MỤC
```
nhom22_loi_the_san_nha/
├── cau_hinh.yaml
├── chay.py
├── requirements.txt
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
| Thiếu giá trị `attendance` (`2.148/21.589` trận Top 5; riêng 2020 thiếu `1.671/1.826 ≈ 91.51%`) & kiểm tra bàn thắng thiếu | Giữ `NaN` cho `attendance` + thêm cột cờ; loại bỏ dòng thiếu tỷ số nếu có (cấm `.fillna(0)`) | Không điền `0` làm tụt giả tạo tỷ lệ lấp đầy sân hay biến trận thiếu tỷ số thành hòa `0-0`. |
| Sai kiểu dữ liệu ở `date` (chuỗi `str`) và `home_net_transfer_record` (chuỗi tiền tệ `+€5.90m`, `€-25.00m`, `+€900k`) | Ép `date` sang `datetime64[ns]`, tách chuỗi tiền tệ sang số thực triệu EUR (`kieu_sai = 43.178`) | Chuẩn hóa kiểu thời gian và kiểu số thực thống nhất để tính toán và đối chiếu bất biến. |
| Chuỗi danh mục `round` (`"1. Matchday"`, 128 giá trị ngoài Top 5) & bất thường lấp đầy `> 100%` (`633` trận, tối đa `584%`) | Regex `re.compile` tách `so_vong` (dùng phân tích vòng đầu/giữa/cuối); giữ giá trị gốc và thêm cột cắt ngưỡng trần `100%` + ghi log | Dùng trực tiếp `so_vong` trong phân tích giai đoạn mùa và minh bạch sai lệch do sức chứa hiện tại / sân trung lập. |
| Lệch khóa giữa `88.958` trận và `796` CLB (`15.610` trận ngoài Top 5 lệch ít nhất 1 khóa) | Kiểm tra trước bằng `set`, Double Merge (`validate="many_to_one"`, `indicator=True`), ghi nhật ký chi tiết | Tránh mất/nhân đôi dòng âm thầm; sau khi lọc Top 5 tỷ lệ khớp đạt `100%`. |

## KẾT QUẢ CHÍNH
- **Tổng số trận phân tích:** `21.589` trận (`2014/15–2025/26`), tỷ lệ thắng sân nhà chung **`44.15%`**.
- **Biến động qua 4 mốc (tách rõ 2019 & 2020):**
  - Trước COVID (`2014–2018`, `n=9.130`): Home Advantage **`0.488`** (hiệu số bàn `+0.367`: nhà `1.542` vs khách `1.175`), lấp đầy **`76.93%`**.
  - Chuyển tiếp `2019` (`n=1.725`, có khán giả `1.309`): Home Advantage **`0.377`** (hiệu số bàn `+0.296`: nhà `1.544` vs khách `1.248`), lấp đầy **`80.72%`**.
  - Đóng cửa `2020` (`n=1.826`, có khán giả chỉ **`155`** — thiếu `91.51%`): Home Advantage sụt xuống **`0.158`** (hiệu số bàn `+0.154`: nhà `1.478` vs khách `1.324`), lấp đầy **`12.67%`**.
  - Sau COVID (`2021–2025`, `n=8.908`): Home Advantage phục hồi **`0.373`** (hiệu số bàn `+0.283`), lấp đầy **`81.07%`**.
  ![h1_bien_dong_loi_the_san_nha](https://github.com/user-attachments/assets/92fa1a9a-e800-4563-a90e-959e2b0c1da2)
- **Theo vòng đấu (`b5_theo_vong_dau.csv`):** Home Advantage tăng dần từ đầu mùa (`0.385`, vòng 1–10) → giữa mùa (`0.410`, vòng 11–28) → cuối mùa (`0.414`, vòng 29+).
- **Theo từng giải (`b4_bang_cheo_5_giai_covid.csv`):** So sánh giữa Trước COVID và năm 2020, Premier League (`GB1`) giảm sâu nhất (`-0.535`).
- **Phát hiện bất thường (Anomalies):** trên `19.441` trận có khán giả hợp lệ, phát hiện `633` trận tỷ lệ lấp đầy `> 100%` (tối đa `584.0%`).
- **Top CLB chung cả 5 giải (`>= 100` trận, `b3_top_clb.csv`):** Top 3 nổi bật gồm `SC Bastia` (`FR1`, `+0.877`, 114 trận), `RCD Mallorca` (`ES1`, `+0.860`, 228 trận), `Dijon FCO` (`FR1`, `+0.733`, 180 trận).
- **CLB dẫn đầu từng giải (`b6_top5_clb_moi_giai.csv` & `h4`):** `FR1` (`SC Bastia +0.877`), `ES1` (`RCD Mallorca +0.860`), `L1` (`Borussia Mönchengladbach +0.672`), `IT1` (`FC Crotone +0.596`), `GB1` (`Newcastle United +0.579`).
- **Bằng chứng sức ép khán giả lên cầu thủ (`b7_nguong_khan_gia.csv`, `b8_cap_dau_co_dinh.csv` & `h5`):**
  - *Khóa `1.477` cặp đấu y hệt (A tiếp B tại sân A):* Sân trống COVID làm điểm đội nhà giảm (`1.626 → 1.425`), trong khi **đội khách tăng cả bàn thắng (`1.200 → 1.359`) lẫn điểm số (`1.128 → 1.321`)**, đẩy Home Advantage sụt **78.9%** (`0.498 → 0.105`).
  - *Hiệu ứng có vs không khán giả:* Sân trống `2.081` trận (`HA = 0.134`, khách `1.335` bàn) vs `155` trận mở cửa hạn chế TB `3.856` người năm `2020` (`HA` bật lại **`0.561`**, khách `1.232` bàn). Ngoài COVID sân kín `>95%` thường đón đội khách mạnh (thứ hạng TB `9.46`), lý giải vì sao ở mùa bình thường `HA` giảm nhẹ khi sân đông hơn (`0.521 → 0.433 → 0.418`).
- **Kiểm chứng chuyên sâu (`notebooks/2.0-kiem-dinh.ipynb`):**
  - *Thí nghiệm trong cùng mùa `2019`:* Trước 10/03/2020 (`n=1.315`, `HA=0.436`) vs sau 10/03/2020 (`n=410`, `HA=0.190`, bàn khách `1.346`).
  - *Phân nhóm cân sức & tầng sân:* Nhóm trận cân sức (`|hạng nhà - hạng khách| <= 5`) sụt `-0.413` (`0.575 → 0.161`); nhóm sân vừa (`+0.390 → -0.024`) và sân nhỏ (`-0.013 → -0.323`) mất sạch lợi thế sân nhà khi vắng khán giả.

## Môi trường
- **Hệ điều hành:** Windows 11
- **Python:** `3.12.16`
- **Thư viện chính:** `pandas==3.1.1`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.4`, `pytest==9.2.0`