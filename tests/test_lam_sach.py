import pandas as pd
import numpy as np
import pytest
from pathlib import Path

from src.nhom22_loi_the_san_nha.lam_sach import(
    lam_sach,
    thong_ke_lam_sach,
    hop_nhat_cau_lac_bo
)
from src.nhom22_loi_the_san_nha.lop_co_so import(
    DuLieuRongError,
    ThieuCotError,
    DuLieuKhongHopLeError
)


# Tao fixture de doc du lieu
THU_MUC_MAU = Path(__file__).parent/ "du_lieu_mau"

@pytest.fixture
def games():
    return pd.read_csv(THU_MUC_MAU/"games_mau.csv",encoding="utf-8-sig")

@pytest.fixture
def clubs():
    return pd.read_csv(THU_MUC_MAU / "clubs_mau.csv",encoding = "utf-8-sig")

# Test 1 : Kiem tra truong hop thong thuong
def test_lam_sach_binh_thuong(games,clubs):
    df,_ = hop_nhat_cau_lac_bo(games,clubs)

    ket_qua = lam_sach(df)

    assert not ket_qua.empty
    assert ket_qua.shape[1] == 19
    assert ket_qua["game_id"].is_unique

    assert ket_qua["home_club_goals"].notna().all()
    assert ket_qua["away_club_goals"].notna().all()


# Test 2 : Chay don le khi thieu nguon 2
def test_lam_sach_don_le(games):
    ket_qua = lam_sach(games)

    assert not ket_qua.empty
    assert ket_qua.shape[1] == 19

    assert "home_stadium_seats" in ket_qua.columns
    assert "home_net_transfer_trieu_eur" in ket_qua.columns


# Test 3 : Khong dien 0 vao ban thang bi thieu
def test_lam_sach_khong_dien_ban_thang_thieu(games):
    df = games.copy()

    game_id = df.iloc[0]["game_id"]

    df.loc[df.index[0], "home_club_goals"] = np.nan

    ket_qua = lam_sach(df)

    assert game_id not in ket_qua["game_id"].values


# Test 4: Kiem tra DataFrame rong
def test_lam_sach_du_lieu_rong():
    df = pd.DataFrame()

    with pytest.raises(DuLieuRongError):
        lam_sach(df)

# Test 5: Kiem tra thieu cot bat buoc
def test_lam_sach_thieu_cot(games):
    df = games.copy()

    df = df.drop(columns=["game_id"])

    with pytest.raises(ThieuCotError):
        lam_sach(df)


# Test 6: Kiem tra cot quan trong toan NaN
def test_lam_sach_cot_toan_nan(games):
    cot_quan_trong = [
        "home_club_goals",
        "away_club_goals",
        "attendance"
    ]

    for cot in cot_quan_trong:
        df = games.copy()
        df[cot] = np.nan

        with pytest.raises(DuLieuKhongHopLeError):
            lam_sach(df)






