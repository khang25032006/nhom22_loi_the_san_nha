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

def _tao_cau_hinh_tam(tmp_path: Path, processed_override: str | None = None) -> Path:
    """Tao tep cau hinh YAML tam tro toi du lieu mau cho test CLI."""
    ch = {
        "duong_dan": {
            "tran_dau": "tests/du_lieu_mau/games_mau.csv",
            "clb": "tests/du_lieu_mau/clubs_mau.csv",
            "interim_tran_dau": (tmp_path / "interim_games.csv").as_posix(),
            "interim_clb": (tmp_path / "interim_clubs.csv").as_posix(),
            "processed": processed_override or (tmp_path / "du_lieu_sach.csv").as_posix(),
            "thu_muc_bang": (tmp_path / "bang").as_posix(),
            "thu_muc_hinh": (tmp_path / "hinh").as_posix(),
            "tom_tat": (tmp_path / "tom_tat.json").as_posix(),
            "nhat_ky": (tmp_path / "nhat_ky.log").as_posix(),
        },
        "pham_vi": {
            "giai_dau": ["GB1", "ES1", "IT1", "L1", "FR1"],
            "mua_dau": 2014,
            "mua_cuoi": 2025,
            "toi_thieu_tran": 1,
        },
        "danh_sach_cot": {
            "tran_dau_bat_buoc": [
                "game_id",
                "competition_id",
                "season",
                "round",
                "date",
                "home_club_id",
                "away_club_id",
                "home_club_goals",
                "away_club_goals",
                "attendance",
            ],
            "tran_dau_uu_tien": [
                "game_id",
                "competition_id",
                "season",
                "round",
                "date",
                "home_club_id",
                "away_club_id",
                "home_club_goals",
                "away_club_goals",
                "attendance",
                "stadium",
                "home_club_name",
                "away_club_name",
            ],
            "clb_bat_buoc": ["club_id", "name", "stadium_seats"],
        },
        "chuan_hoa_danh_muc": {
            "mau_regex_vong_dau": r"(\d+)\.\s*Matchday",
            "mau_regex_tien_te": r"^([+-])?€([+-]?[\d.]+)([mk])?$",
        },
        "moc_thoi_gian": {
            "truoc_covid_den": 2018,
            "nam_chuyen_tiep": 2019,
            "nam_dong_cua": 2020,
            "sau_covid_tu": 2021,
        },
        "phan_tich_nang_cao": {
            "vong_dau_het": 10,
            "vong_giua_het": 28,
            "gioi_han_lap_day_phan_tram": 100.0,
            "ngay_bat_dau_dong_cua_2019": "2020-03-10",
        },
        "bieu_do": {"dpi": 150, "so_clb_hien_thi": 10, "top_noi_bat": 3, "top_moi_giai": 5},
        "ngau_nhien": {"seed": 2026},
    }
    tep_ch = tmp_path / "cau_hinh_test.yaml"
    tep_ch.write_text(yaml.safe_dump(ch, allow_unicode=True), encoding="utf-8")
    return tep_ch


def test_cli_chay_du_lieu_mau(tmp_path: Path) -> None:
    """Kiem tra chay CLI tat-ca tren du lieu mau (<100KB) khong can data/raw."""
    tep_ch = _tao_cau_hinh_tam(tmp_path)
    ma_thoat = chay.main(["--giai-doan", "tat-ca", "--cau-hinh", tep_ch.as_posix()])
    assert ma_thoat == 0
    tep_json = tmp_path / "tom_tat.json"
    assert tep_json.is_file()
    du_lieu_json = json.loads(tep_json.read_text(encoding="utf-8"))
    assert du_lieu_json["so_dong_sach"] > 0
    assert len(du_lieu_json["bang"]) == 8
    assert len(du_lieu_json["hinh"]) == 5
    assert "so_tran_ngoai_pham_vi_da_loai" in du_lieu_json["ket_qua"]
    assert "so_cap_dau_co_dinh" in du_lieu_json["ket_qua"]
    assert all(
        isinstance(v, (int, float, str)) and not isinstance(v, bool)
        for v in du_lieu_json["ket_qua"].values()
    )


def test_cli_bieu_do_tep_sach_rong(tmp_path: Path) -> None:
    """Kiem tra chay --giai-doan bieu-do khi CSV rong tra ve ma thoat 1, khong traceback."""
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("", encoding="utf-8")
    tep_ch = _tao_cau_hinh_tam(tmp_path, processed_override=tep_rong.as_posix())
    ma_thoat = chay.main(["--giai-doan", "bieu-do", "--cau-hinh", tep_ch.as_posix()])
    assert ma_thoat == 1


def test_quan_he_chua_3_tang_va_import_sach() -> None:
    """Kiem tra quan he chua 3 tang OOP va import bieu_do khong nap pyplot som."""
    import subprocess
    import sys

    from src.nhom22_loi_the_san_nha.bieu_do import TrinhVeBieuDoBongDa
    from src.nhom22_loi_the_san_nha.khan_gia import BoPhanTichKhanGia
    from src.nhom22_loi_the_san_nha.lam_sach import BoLamSachBongDa
    from src.nhom22_loi_the_san_nha.nap import nap_du_lieu
    from src.nhom22_loi_the_san_nha.phan_tich import BoPhanTichLoiTheSanNha
    from src.nhom22_loi_the_san_nha.xep_hang import BoXepHangCauLacBo

    df_mau = nap_du_lieu("tests/du_lieu_mau/games_mau.csv")
    bo_ls = BoLamSachBongDa(df_mau)
    bo_ls.lam_sach()
    bo_pt = BoPhanTichLoiTheSanNha(bo_ls)
    trinh_ve = TrinhVeBieuDoBongDa(bo_pt)
    assert bo_pt.bo_lam_sach is bo_ls
    assert isinstance(bo_pt.bo_xep_hang, BoXepHangCauLacBo)
    assert isinstance(bo_pt.bo_khan_gia, BoPhanTichKhanGia)
    assert trinh_ve.bo_phan_tich is bo_pt
    assert trinh_ve.bo_phan_tich.bo_lam_sach is bo_ls

    kq = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys, src.nhom22_loi_the_san_nha.bieu_do; "
            "assert 'matplotlib.pyplot' not in sys.modules",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert kq.returncode == 0, kq.stderr


def test_cli_cau_hinh_tuy_bien_truyen_xuong_nap(tmp_path: Path) -> None:
    """Kiem tra --cau-hinh truyen dung danh sach cot tuy bien xuong NapTranDauCsv."""
    import pandas as pd

    tep_ch = _tao_cau_hinh_tam(tmp_path)
    ch = yaml.safe_load(tep_ch.read_text(encoding="utf-8"))
    ch["danh_sach_cot"]["tran_dau_uu_tien"] = [
        cot for cot in ch["danh_sach_cot"]["tran_dau_uu_tien"] if cot != "stadium"
    ]
    ch["pham_vi"]["giai_dau"] = ["GB1"]
    tep_ch.write_text(yaml.safe_dump(ch, allow_unicode=True), encoding="utf-8")

    assert chay.main(["--giai-doan", "nap", "--cau-hinh", tep_ch.as_posix()]) == 0
    df_interim = pd.read_csv(tmp_path / "interim_games.csv", encoding="utf-8")
    assert "stadium" not in df_interim.columns

    assert chay.main(["--giai-doan", "lam-sach", "--cau-hinh", tep_ch.as_posix()]) == 0
    df_sach = pd.read_csv(tmp_path / "du_lieu_sach.csv", encoding="utf-8")
    assert set(df_sach["competition_id"]).issubset({"GB1"})
