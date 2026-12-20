"""Kiem thu cac lop va ham lam sach du lieu trong mo-dun lam_sach.py."""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.nhom22_loi_the_san_nha.lam_sach import (
    hop_nhat_cau_lac_bo,
    lam_sach,
    thong_ke_lam_sach,
)
from src.nhom22_loi_the_san_nha.lop_co_so import (
    DuLieuKhongHopLeError,
    DuLieuRongError,
    ThieuCotError,
)

THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau"


@pytest.fixture
def games() -> pd.DataFrame:
    """Doc bang du lieu tran dau mau tu tests/du_lieu_mau/games_mau.csv."""
    return pd.read_csv(THU_MUC_MAU / "games_mau.csv", encoding="utf-8-sig")


@pytest.fixture
def clubs() -> pd.DataFrame:
    """Doc bang du lieu cau lac bo mau tu tests/du_lieu_mau/clubs_mau.csv."""
    return pd.read_csv(THU_MUC_MAU / "clubs_mau.csv", encoding="utf-8-sig")


def test_lam_sach_binh_thuong(games: pd.DataFrame, clubs: pd.DataFrame) -> None:
    """Kiem tra lam_sach tren du lieu da ghep hai nguon tra ve du 19 cot."""
    df, _ = hop_nhat_cau_lac_bo(games, clubs)
    ket_qua = lam_sach(df)

    assert not ket_qua.empty
    assert ket_qua.shape[1] == 19
    assert ket_qua["game_id"].is_unique
    assert ket_qua["home_club_goals"].notna().all()
    assert ket_qua["away_club_goals"].notna().all()


def test_lam_sach_don_le(games: pd.DataFrame) -> None:
    """Kiem tra lam_sach chay doc lap khi thieu cot tu nguon cau lac bo."""
    ket_qua = lam_sach(games)

    assert not ket_qua.empty
    assert ket_qua.shape[1] == 19
    assert "home_stadium_seats" in ket_qua.columns
    assert "home_net_transfer_trieu_eur" in ket_qua.columns


def test_lam_sach_khong_dien_ban_thang_thieu(games: pd.DataFrame) -> None:
    """Kiem tra khong tu dien 0 vao ban thang bi thieu ma loai bo dong loi."""
    df = games.copy()
    game_id = df.iloc[0]["game_id"]
    df.loc[df.index[0], "home_club_goals"] = np.nan

    ket_qua = lam_sach(df)
    assert game_id not in ket_qua["game_id"].values


def test_lam_sach_du_lieu_rong() -> None:
    """Kiem tra ca bien DataFrame rong nem DuLieuRongError."""
    df = pd.DataFrame()
    with pytest.raises(DuLieuRongError):
        lam_sach(df)


def test_lam_sach_thieu_cot(games: pd.DataFrame) -> None:
    """Kiem tra ca bien thieu cot bat buoc nem ThieuCotError."""
    df = games.copy().drop(columns=["game_id"])
    with pytest.raises(ThieuCotError):
        lam_sach(df)


def test_lam_sach_cot_toan_nan(games: pd.DataFrame) -> None:
    """Kiem tra ca bien cot quan trong toan NaN nem DuLieuKhongHopLeError."""
    cot_quan_trong = [
        "home_club_goals",
        "away_club_goals",
        "attendance",
    ]
    for cot in cot_quan_trong:
        df = games.copy()
        df[cot] = np.nan
        with pytest.raises(DuLieuKhongHopLeError):
            lam_sach(df)


def test_thong_ke_lam_sach_binh_thuong(
    games: pd.DataFrame,
    clubs: pd.DataFrame,
) -> None:
    """Kiem tra thong_ke_lam_sach tra ve du 4 khoa so nguyen khong am."""
    truoc, _ = hop_nhat_cau_lac_bo(games, clubs)
    sau = lam_sach(truoc)
    ket_qua = thong_ke_lam_sach(truoc, sau)

    assert isinstance(ket_qua, dict)
    assert set(ket_qua.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    for gia_tri in ket_qua.values():
        assert isinstance(gia_tri, int)
        assert gia_tri >= 0


def test_thong_ke_lam_sach_rong(games: pd.DataFrame) -> None:
    """Kiem tra ca bien thong_ke_lam_sach khi bang dau vao hoac dau ra rong."""
    rong = pd.DataFrame()
    mong_doi = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }
    assert thong_ke_lam_sach(rong, rong) == mong_doi
    assert thong_ke_lam_sach(games, rong) == mong_doi
    assert thong_ke_lam_sach(rong, games) == mong_doi


def test_thong_ke_lam_sach_tinh_tay() -> None:
    """Kiem tra bat bien thong_ke_lam_sach voi bang 5 dong tinh tay va dao dong."""
    truoc = pd.DataFrame(
        {
            "game_id": [101, 102, 102, 103, 104],
            "attendance": [30000, np.nan, np.nan, 20000, np.nan],
            "date": [
                "2020-01-01",
                "2020-01-02",
                "2020-01-02",
                "2020-01-03",
                "2020-01-04",
            ],
            "home_net_transfer_record": ["€10m", "-€2m", "-€2m", np.nan, "€5m"],
        }
    )
    sau = pd.DataFrame(
        {
            "game_id": [101, 102, 103, 104],
            "attendance": [30000, np.nan, 20000, np.nan],
            "so_vong": [1, 2, 3, 4],
        }
    )

    ket_qua = thong_ke_lam_sach(truoc, sau)
    mong_doi = {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 7,
        "danh_muc_chuan_hoa": 4,
    }
    assert ket_qua == mong_doi

    truoc_dao = truoc.iloc[::-1].reset_index(drop=True)
    sau_dao = sau.iloc[::-1].reset_index(drop=True)
    assert thong_ke_lam_sach(truoc_dao, sau_dao) == mong_doi
