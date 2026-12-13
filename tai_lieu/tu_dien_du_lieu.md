# TỪ ĐIỂN DỮ LIỆU - Nhóm 22

## Mô tả 19 cột dữ liệu đầu ra sau khi làm sạch

| STT | Tên cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|---|
| 1 | `game_id` | `int64` | Mã định danh trận đấu | — | Số nguyên dương, duy nhất |
| 2 | `competition_id` | `string` | Mã giải đấu | — | `GB1`, `ES1`, `IT1`, `L1`, `FR1` |
| 3 | `season` | `int64` | Năm bắt đầu mùa giải | Năm | 2014 đến 2025 |
| 4 | `round` | `string` | Tên vòng đấu ban đầu | — | Chuỗi ký tự |
| 5 | `so_vong` | `Int64` | Số vòng đấu sau chuẩn hóa | Vòng | Số nguyên dương hoặc `NA` |
| 6 | `date` | `datetime64[ns]` | Ngày diễn ra trận đấu | Ngày | Ngày hợp lệ |
| 7 | `home_club_id` | `int64` | Mã câu lạc bộ đội nhà | — | Số nguyên dương |
| 8 | `home_club_name` | `string` | Tên câu lạc bộ đội nhà | — | Chuỗi ký tự hoặc `NaN` |
| 9 | `home_club_goals` | `int64/float64` | Số bàn thắng đội nhà | Bàn thắng | Số nguyên không âm |
| 10 | `away_club_id` | `int64` | Mã câu lạc bộ đội khách | — | Số nguyên dương |
| 11 | `away_club_name` | `string` | Tên câu lạc bộ đội khách | — | Chuỗi ký tự hoặc `NaN` |
| 12 | `away_club_goals` | `int64/float64` | Số bàn thắng đội khách | Bàn thắng | Số nguyên không âm |
| 13 | `attendance` | `int64/float64` | Số khán giả tham dự trận đấu | Người | Số nguyên không âm hoặc NaN |
| 14 | `home_stadium_seats` | `int64/float64` | Sức chứa sân vận động đội nhà | Chỗ ngồi | Số nguyên dương hoặc `NaN` |
| 15 | `home_net_transfer_trieu_eur` | `float64` | Giá trị chuyển nhượng ròng của đội nhà | Triệu EUR | Số thực âm, dương, 0 hoặc `NaN` |
| 16 | `home_points` | `int64` | Điểm số đội nhà trong trận đấu | Điểm | 0, 1, 3 |
| 17 | `away_points` | `int64` | Điểm số đội khách trong trận đấu | Điểm | 0, 1, 3 |
| 18 | `ket_qua_nha` | `string` | Kết quả thi đấu của đội nhà | — | Thang, Hoa, Thua |
| 19 | `trang_thai_khan_gia` | `string` | Trạng thái dữ liệu khán giả | — | Co_so_lieu, Thieu_so_lieu |

## Ghi chú

- Mỗi dòng dữ liệu đại diện cho một trận đấu.
- season = 2025 tương ứng mùa giải 2025/26.
- Các trận đấu thiếu bàn thắng bị loại bỏ.
- Không điền 0 vào dữ liệu bàn thắng bị thiếu.
- Dữ liệu attendance bị thiếu được giữ nguyên NaN.
- attendance = 0 khác với attendance = NaN.
- Khi thiếu nguồn dữ liệu câu lạc bộ, home_stadium_seats
  và home_net_transfer_trieu_eur được giữ ở dạng NaN.
- Giá trị chuyển nhượng ròng được chuẩn hóa về triệu EUR.
- Đội thắng nhận 3 điểm, hòa nhận 1 điểm, thua nhận 0 điểm.
- Kiểu và miền giá trị trong bảng là quy ước dữ liệu kỳ vọng,
  không phải tất cả đều đã được chương trình kiểm tra và ép kiểu.