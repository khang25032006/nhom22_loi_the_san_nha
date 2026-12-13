"""Kiem thu cac lop va ham phan tich trong phan_tich.py (du thuong va bien).

[Nguoi phu trach: Tien (Data Analyst)]
[Moc / Ngay: Tuan 13-14 (10/12 - 12/12)]
[Task 4: 9 ca kiem thu cho tong_hop, __getitem__, >100%, xep_hang_theo_giai,
 cap_dau_co_dinh, nguong_khan_gia va tra_loi_cau_hoi]
"""

import math
from pathlib import Path

import pandas as pd
import pytest

from src.nhom22_loi_the_san_nha.lop_co_so import (
    DuLieuKhongHopLeError,
    DuLieuRongError,
    ThieuCotError,
)
from src.nhom22_loi_the_san_nha.phan_tich import (
    BoPhanTichLoiTheSanNha,
    HoSoCauLacBo,
    tong_hop,
    tra_loi_cau_hoi,
)

DUONG_DAN_MAU = Path(__file__).parent / "du_lieu_mau" / "du_lieu_sach_mau.csv"


def _doc_mau_sach() -> pd.DataFrame:
    """Doc bang du lieu sach mau tu tests/du_lieu_mau/du_lieu_sach_mau.csv."""
    df = pd.read_csv(DUONG_DAN_MAU, parse_dates=["date"], encoding="utf-8-sig")
    if "so_vong" in df.columns:
        df["so_vong"] = df["so_vong"].astype("Int64")
    return df


def test_tong_hop_theo_mua() -> None:
    """Kiem tra tong_hop nhom theo season, 4 giai_doan (2019 vs 2020) va vong dau."""
    df = _doc_mau_sach()
    theo_mua = tong_hop(df, theo=["season"])
    assert not theo_mua.empty
    assert len(theo_mua.columns) == 17
    assert {
        "season",
        "so_tran",
        "ban_nha_tb",
        "ban_khach_tb",
        "hieu_so_ban_thang_tb",
        "home_advantage",
        "ty_le_lap_day_tb",
        "ty_le_lap_day_tran_100",
    }.issubset(theo_mua.columns)

    theo_gd = tong_hop(df, theo=["giai_doan"])
    assert list(theo_gd["giai_doan"]) == [
        "Truoc_COVID",
        "Chuyen_tiep_2019",
        "Gian_cach_2020",
        "Sau_COVID",
    ]
    assert (theo_gd["ty_le_lap_day_tran_100"].dropna() <= 100.0).all()

    theo_vong = tong_hop(df, theo=["nhom_vong_dau"])
    assert list(theo_vong["nhom_vong_dau"]) == [
        "Dau_mua (1-10)",
        "Giua_mua (11-28)",
        "Cuoi_mua (29+)",
    ]


def test_tong_hop_thieu_cot() -> None:
    """Kiem tra truyen cot nhom khong ton tai hoac rong phai nem ThieuCotError."""
    df = _doc_mau_sach()
    with pytest.raises(ThieuCotError):
        tong_hop(df, theo=["cot_khong_ton_tai"])
    with pytest.raises(ThieuCotError):
        tong_hop(df, theo=[])


def test_bo_phan_tich_getitem() -> None:
    """Kiem tra cu phap bo[nam] cua __getitem__ va xu ly nam khong co du lieu."""
    df = _doc_mau_sach()
    bo_pt = BoPhanTichLoiTheSanNha(df)
    df_2020 = bo_pt[2020]
    assert not df_2020.empty
    assert (df_2020["season"] == 2020).all()

    with pytest.raises(DuLieuKhongHopLeError):
        _ = bo_pt[1990]


def test_kiem_tra_bat_thuong_lap_day() -> None:
    """Kiem tra phat hien dung cac tran co ty le lap day vuot 100% suc chua."""
    df = _doc_mau_sach()
    bo_pt = BoPhanTichLoiTheSanNha(df)
    tk = bo_pt.kiem_tra_bat_thuong_lap_day()
    assert tk["so_tran_vuot_100"] >= 2
    assert tk["ty_le_lap_day_max"] > 100.0


def test_tra_loi_cau_hoi_hop_le() -> None:
    """Kiem tra tra_loi_cau_hoi tra ve tu dien phang va HoSoCauLacBo.__lt__."""
    df = _doc_mau_sach()
    kq = tra_loi_cau_hoi(df)
    assert kq["tong_so_tran_phan_tich"] == len(df)
    for khoa in (
        "home_advantage_truoc_covid",
        "home_advantage_chuyen_tiep_2019",
        "home_advantage_gian_cach_2020",
        "home_advantage_sau_covid",
        "ty_le_thang_nha_chung",
        "tuong_quan_lap_day_r",
        "so_tran_lap_day_vuot_100",
        "ty_le_lap_day_max",
    ):
        assert khoa in kq
    for gia_tri in kq.values():
        assert isinstance(gia_tri, (int, float, str))
        assert not isinstance(gia_tri, bool)
        if isinstance(gia_tri, float):
            assert not math.isnan(gia_tri)

    clb_thap = HoSoCauLacBo("CLB A", 10, 10, 1.2, 1.0, giai_dau="GB1")
    clb_cao = HoSoCauLacBo("CLB B", 10, 10, 2.0, 0.8, giai_dau="ES1")
    assert clb_thap < clb_cao
    assert sorted([clb_thap, clb_cao], reverse=True)[0].ten_clb == "CLB B"


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Kiem tra ca bien tra_loi_cau_hoi khi DataFrame rong nem DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tra_loi_cau_hoi_thieu_cot() -> None:
    """Kiem tra ca bien tra_loi_cau_hoi khi thieu cot bat buoc nem ThieuCotError."""
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(pd.DataFrame({"season": [2020]}))


def test_xep_hang_clb_theo_giai() -> None:
    """Kiem tra xep_hang_clb co competition_id va xep_hang_clb_theo_giai."""
    df = _doc_mau_sach()
    bo_pt = BoPhanTichLoiTheSanNha(df)
    chung = bo_pt.xep_hang_clb(toi_thieu_tran=1)
    assert len(chung.columns) == 8
    assert "competition_id" in chung.columns

    theo_giai = bo_pt.xep_hang_clb_theo_giai(toi_thieu_tran=1, top_moi_giai=2)
    assert {
        "competition_id",
        "hang_trong_giai",
        "ten_clb",
        "home_advantage",
    }.issubset(theo_giai.columns)
    assert (theo_giai.groupby("competition_id").size() <= 2).all()


def test_cap_dau_co_dinh_va_nguong_khan_gia() -> None:
    """Kiem tra phan_tich_cap_dau_co_dinh va tong_hop_nguong_khan_gia."""
    df = _doc_mau_sach()
    bo_pt = BoPhanTichLoiTheSanNha(df)
    cap = bo_pt.phan_tich_cap_dau_co_dinh()
    assert cap["so_cap_dau"] >= 1
    assert {"truoc_covid", "san_trong", "chenh_lech"}.issubset(cap.keys())

    nguong = bo_pt.tong_hop_nguong_khan_gia()
    assert {"che_do", "so_tran", "ban_khach_tb", "home_advantage"}.issubset(
        nguong.columns
    )
    assert {"1_San_trong_COVID", "2_Han_che_2020"}.issubset(set(nguong["che_do"]))

    kq = tra_loi_cau_hoi(df)
    assert kq["so_cap_dau_co_dinh"] == cap["so_cap_dau"]
    assert "ha_san_trong_covid" in kq
    assert "ha_han_che_2020" in kq
