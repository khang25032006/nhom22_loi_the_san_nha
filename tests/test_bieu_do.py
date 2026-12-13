"""Kiem thu chuc nang ve va xuat 5 tep anh PNG cua bieu_do.py.

[Nguoi phu trach: Tien (Data Analyst)]
[Moc / Ngay: Tuan 13-14 (10/12 - 12/12)]
[Task 4: Kiem tra sinh du 5 anh PNG h1..h5 va ca bien DataFrame rong]
"""

from pathlib import Path

import pandas as pd
import pytest

from src.nhom22_loi_the_san_nha.bieu_do import ve_bieu_do
from src.nhom22_loi_the_san_nha.lop_co_so import DuLieuRongError

DUONG_DAN_MAU = Path(__file__).parent / "du_lieu_mau" / "du_lieu_sach_mau.csv"


def test_ve_bieu_do_tao_file_png(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do tao du 5 tep .png hop le trong thu_muc_ra."""
    df = pd.read_csv(DUONG_DAN_MAU, parse_dates=["date"], encoding="utf-8-sig")
    ds_anh = ve_bieu_do(df, tmp_path)
    ten_mong_doi = [
        "h1_bien_dong_loi_the_san_nha.png",
        "h2_top_clb_chenh_lech.png",
        "h3_lap_day_khan_dai_covid.png",
        "h4_top5_clb_moi_giai.png",
        "h5_ap_luc_khan_dai_len_cau_thu.png",
    ]
    assert len(ds_anh) == 5
    assert [p.name for p in ds_anh] == ten_mong_doi
    for duong_dan in ds_anh:
        assert duong_dan.is_file()
        assert duong_dan.suffix == ".png"
        assert duong_dan.stat().st_size > 1000
        assert duong_dan.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Kiem tra truyen DataFrame rong vao ve_bieu_do phai nem DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)
