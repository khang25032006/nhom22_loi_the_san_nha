
from pathlib import Path
import pandas as pd
import pytest

from src.nhom22_loi_the_san_nha.nap import nap_du_lieu

from src.nhom22_loi_the_san_nha.lop_co_so import (
    DuLieuRongError,
    ThieuCotError
)

from src.nhom22_loi_the_san_nha.cau_hinh import lay_cau_hinh_he_thong

THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau"


# Test 1: Nap du lieu tran dau hop le
def test_nap_du_lieu_tran_dau_hop_le():
    tep = THU_MUC_MAU / "games_mau.csv"

    df = nap_du_lieu(tep)
    df_goc = pd.read_csv(tep, encoding="utf-8-sig")

    cot = lay_cau_hinh_he_thong()["danh_sach_cot"]

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert len(df) == len(df_goc)

    assert set(cot["tran_dau_bat_buoc"]).issubset(df.columns)

    assert set(df.columns) == (set(cot["tran_dau_uu_tien"]) & set(df_goc.columns))

    assert not (pd.to_numeric(df["home_club_goals"], errors="coerce") < 0).any()

    assert not (pd.to_numeric(df["away_club_goals"], errors="coerce") < 0).any()


# Test 2: Nap du lieu cau lac bo hop le
def test_nap_du_lieu_clb_hop_le():
    tep = THU_MUC_MAU / "clubs_mau.csv"

    df = nap_du_lieu(tep)
    df_goc = pd.read_csv(tep, encoding="utf-8-sig")

    cot = lay_cau_hinh_he_thong()["danh_sach_cot"]["clb_bat_buoc"]

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert len(df) == len(df_goc)
    assert set(cot).issubset(df.columns)
    assert set(df.columns) == set(df_goc.columns)
    assert df["club_id"].is_unique
    assert df["club_id"].notna().all()


# Test 3: Kiem tra bang rong
def test_nap_du_lieu_bang_rong(tmp_path):
    tep = tmp_path / "games_rong.csv"

    cot = lay_cau_hinh_he_thong()["danh_sach_cot"]["tran_dau_bat_buoc"]

    pd.DataFrame(columns=cot).to_csv(tep, index=False)

    with pytest.raises(DuLieuRongError):
        nap_du_lieu(tep)


# Test 4: Kiem tra bang thieu cot
def test_nap_du_lieu_thieu_cot(tmp_path):
    tep = tmp_path / "games_thieu_cot.csv"

    pd.DataFrame({
        "game_id": [1, 2, 3]
    }).to_csv(tep, index=False)

    with pytest.raises(ThieuCotError):
        nap_du_lieu(tep)
