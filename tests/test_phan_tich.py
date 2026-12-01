"""Kiem thu cho mo-dun phan_tich.py."""

import numpy as np
import pandas as pd


def tao_bang_sach_gia_lap() -> pd.DataFrame:
    """Tao bang du lieu sach mau (6 dong) dung theo DATA_CONTRACT.md."""
    return pd.DataFrame({
        "game_id": [1, 2, 3, 4, 5, 6],
        "competition_id": ["GB1", "GB1", "ES1", "ES1", "L1", "FR1"],
        "season": [2018, 2018, 2020, 2020, 2022, 2022],
        "so_vong": pd.Series([1, 2, 1, 2, 1, 2], dtype="Int64"),
        "date": pd.to_datetime([
            "2018-09-01", "2018-09-15", "2020-10-01",
            "2020-10-15", "2022-08-20", "2022-09-10",
        ]),
        "home_club_id": [10, 20, 10, 20, 10, 20],
        "home_club_name": [
            "SC Bastia", "Liverpool FC", "SC Bastia",
            "Liverpool FC", "SC Bastia", "Liverpool FC",
        ],
        "home_club_goals": [2, 1, 0, 1, 3, 2],
        "away_club_id": [20, 10, 20, 10, 20, 10],
        "away_club_name": [
            "Liverpool FC", "SC Bastia", "Liverpool FC",
            "SC Bastia", "Liverpool FC", "SC Bastia",
        ],
        "away_club_goals": [0, 1, 1, 1, 1, 0],
        "attendance": [15000.0, 52000.0, np.nan, np.nan, 16000.0, 54000.0],
        "home_stadium_seats": [16000.0, 60000.0, 16000.0, 60000.0, 16000.0, 60000.0],
        "home_points": [3, 1, 0, 1, 3, 3],
        "away_points": [0, 1, 3, 1, 0, 0],
        "ket_qua_nha": ["Thang", "Hoa", "Thua", "Hoa", "Thang", "Thang"],
        "trang_thai_khan_gia": [
            "Co_so_lieu", "Co_so_lieu", "Thieu_so_lieu",
            "Thieu_so_lieu", "Co_so_lieu", "Co_so_lieu",
        ],
    })
