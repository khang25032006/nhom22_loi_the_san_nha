import json
from pathlib import Path
import pytest
import yaml

import chay
from src.nhom22_loi_the_san_nha.cau_hinh import tai_cau_hinh
from src.nhom22_loi_the_san_nha.lop_co_so import CauHinhKhongHopLeError, ThieuCotError
from src.nhom22_loi_the_san_nha.nap import NapTranDauCsv


def test_tai_cau_hinh_hop_le() -> None:
    """Kiem tra doc tep cau_hinh.yaml mac dinh tra ve du cac nhom khoa."""
    ch = tai_cau_hinh("cau_hinh.yaml")
    assert {"duong_dan", "pham_vi", "moc_thoi_gian", "bieu_do", "ngau_nhien"}.issubset(ch.keys())
    assert ch["pham_vi"]["toi_thieu_tran"] > 0


def test_tai_cau_hinh_thieu_khoa(tmp_path: Path) -> None:
    """Kiem tra cau hinh thieu khoa phai nem CauHinhKhongHopLeError."""
    tep_loi = tmp_path / "cau_hinh_loi.yaml"
    tep_loi.write_text("duong_dan:\n  tran_dau: data/raw/games.csv\n", encoding="utf-8")
    with pytest.raises(CauHinhKhongHopLeError):
        tai_cau_hinh(tep_loi)


def test_kiem_tra_header_csv_thieu_cot(tmp_path: Path) -> None:
    """Kiem tra lop cha BoNapDuLieu phat hien thieu cot ngay tu header CSV."""
    tep_csv = tmp_path / "thieu_cot.csv"
    tep_csv.write_text("game_id,season\n12345,2020\n", encoding="utf-8")
    bo_nap = NapTranDauCsv(tep_csv)
    with pytest.raises(ThieuCotError):
        bo_nap.kiem_tra_header_csv()
