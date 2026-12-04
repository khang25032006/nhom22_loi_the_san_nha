# HỢP ĐỒNG DỮ LIỆU (DATA CONTRACT) — NHÓM 22

## 1. Bảng sạch đầu ra từ `lam_sach()` (`data/processed/du_lieu_sach.csv`)
| Tên cột | Kiểu dữ liệu | Nguồn | Ý nghĩa & Quy ước |
| :--- | :--- | :--- | :--- |
| `game_id` | `int64` | `games.csv` | Mã trận đấu duy nhất |
| `competition_id` | `str` | `games.csv` | Mã giải (`GB1`, `ES1`, `IT1`, `L1`, `FR1`) |
| `season` | `int64` | `games.csv` | Mùa giải (`2014`–`2025`) |
|`round`|`str`|`games.csv`| Chuỗi vòng đấu nguyên bản (`1. Matchday`) |
| `so_vong` | `Int64` | `games.csv` | Số vòng đấu tách bằng Regex từ `round` |
| `date` | `datetime64[ns]` | `games.csv` | Ngày thi đấu đã chuẩn hóa |
| `home_club_id` | `int64` | `games.csv` | Mã CLB chủ nhà |
| `home_club_name` | `str` | `clubs.csv` | Tên CLB chủ nhà (từ Double Merge) |
| `home_club_goals` | `int64` | `games.csv` | Số bàn thắng đội nhà |
| `away_club_id` | `int64` | `games.csv` | Mã CLB đội khách |
| `away_club_name` | `str` | `clubs.csv` | Tên CLB đội khách (từ Double Merge) |
| `away_club_goals` | `int64` | `games.csv` | Số bàn thắng đội khách |
| `attendance` | `float64` | `games.csv` | Số khán giả (`NaN` nếu thiếu, cấm điền `0`) |
| `home_stadium_seats` | `float64` | `clubs.csv` | Sức chứa sân nhà (`NaN` nếu test rời thiếu Nguồn 2) |
|`home_net_transfer_trieu_eur` |`float64` | `clubs.csv`| Cân đối chuyển nhượng ròng triệu EUR (Chuẩn hóa từ chuỗi `€`) |
| `home_points` | `int64` | Tự tính | Điểm đội nhà (`3`, `1`, `0`) |
| `away_points` | `int64` | Tự tính | Điểm đội khách (`3`, `1`, `0`) |
| `ket_qua_nha` | `str` | Tự tính | `"Thang"`, `"Hoa"`, `"Thua"` |
| `trang_thai_khan_gia` | `str` | Tự tính | `"Co_so_lieu"` hoặc `"Thieu_so_lieu"` |

## 2. Quy tắc không phạm
- Không tự ý đổi tên cột khi chưa thống nhất cả 3 người.
- `data/raw/` chỉ đọc, không ghi đè.