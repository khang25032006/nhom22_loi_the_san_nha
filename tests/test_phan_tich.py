"""Kiem thu cho mo-dun phan_tich.py."""

from pathlib import Path

import pandas as pd

DUONG_DAN_MAU = Path(__file__).parent / "du_lieu_mau" / "du_lieu_sach_mau.csv"


def tai_du_lieu_sach_mau() -> pd.DataFrame:
    """Doc bang du lieu sach mau (30 dong that) tu tests/du_lieu_mau/."""
    df = pd.read_csv(DUONG_DAN_MAU, parse_dates=["date"], encoding="utf-8-sig")
    df["so_vong"] = df["so_vong"].astype("Int64")
    return df
