"""Doc va kiem tra tinh hop le cua tep cau hinh YAML cho he thong.

Cung cap ham `tai_cau_hinh`, `kiem_tra_cau_hinh` va nguon cau hinh mac dinh
duy nhat `lay_cau_hinh_he_thong` cho toan bo cac mo-dun trong du an.
"""
from datetime import date
from copy import deepcopy
from pathlib import Path
from typing import Any
import yaml

from .lop_co_so import CauHinhKhongHopLeError


_KHOA_CHINH = {
    "duong_dan",
    "pham_vi",
    "danh_sach_cot",
    "chuan_hoa_danh_muc",
    "moc_thoi_gian",
    "phan_tich_nang_cao",
    "bieu_do",
    "ngau_nhien",
}
_KHOA_DUONG_DAN = {
    "tran_dau",
    "clb",
    "interim_tran_dau",
    "interim_clb",
    "processed",
    "thu_muc_bang",
    "thu_muc_hinh",
    "tom_tat",
    "nhat_ky",
}

_CAU_HINH_DU_PHONG: dict[str, Any] = {
    "duong_dan": {
        "tran_dau": "data/raw/games.csv",
        "clb": "data/raw/clubs.csv",
        "interim_tran_dau": "data/interim/tran_dau_tho.csv",
        "interim_clb": "data/interim/clb_tho.csv",
        "processed": "data/processed/du_lieu_sach.csv",
        "thu_muc_bang": "ket_qua/bang",
        "thu_muc_hinh": "ket_qua/hinh",
        "tom_tat": "ket_qua/tom_tat.json",
        "nhat_ky": "ket_qua/nhat_ky.log",
    },
    "pham_vi": {
        "giai_dau": ["GB1", "ES1", "IT1", "L1", "FR1"],
        "mua_dau": 2014,
        "mua_cuoi": 2025,
        "toi_thieu_tran": 100,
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
        "nguong_lap_day_vang": 50.0,
        "nguong_lap_day_dong": 80.0,
    },
    "bieu_do": {"dpi": 150, "so_clb_hien_thi": 10, "top_noi_bat": 3, "top_moi_giai": 5},
    "ngau_nhien": {"seed": 2026},
}


def lay_cau_hinh_he_thong(duong_dan: str | Path = "cau_hinh.yaml") -> dict[str, Any]:
    """Doc cau_hinh.yaml neu co, neu khong dung ban du phong duy nhat tai day.

    Tham so:
        duong_dan: duong dan toi tep YAML cau hinh mac dinh.

    Tra ve:
        Tu dien cau hinh hop le gom du 8 nhom khoa chinh.

    Ngoai le:
        CauHinhKhongHopLeError: khi tep ton tai nhung cau hinh bi loi.
    """
    tep = Path(duong_dan)
    if tep.is_file():
        return tai_cau_hinh(tep)
    return deepcopy(_CAU_HINH_DU_PHONG)


def kiem_tra_cau_hinh(cau_hinh: dict[str, Any]) -> None:
    """Kiem tra cau truc va mien gia tri hop le cua tu dien cau hinh.

    Tham so:
        cau_hinh: tu dien cau hinh doc duoc tu cau_hinh.yaml.

    Tra ve:
        None.

    Ngoai le:
        CauHinhKhongHopLeError: khi thieu khoa bat buoc hoac gia tri sai mien.
    """
    if not isinstance(cau_hinh, dict):
        raise CauHinhKhongHopLeError("Cau hinh phai la mot tu dien YAML hop le.")

    khoa_thieu = sorted(_KHOA_CHINH - set(cau_hinh.keys()))
    if khoa_thieu:
        raise CauHinhKhongHopLeError(f"Thieu nhom khoa chinh trong YAML: {khoa_thieu}")

    duong_dan = cau_hinh["duong_dan"]
    if not isinstance(duong_dan, dict):
        raise CauHinhKhongHopLeError("Khoa 'duong_dan' phai la tu dien.")
    dd_thieu = sorted(_KHOA_DUONG_DAN - set(duong_dan.keys()))
    if dd_thieu:
        raise CauHinhKhongHopLeError(f"Thieu khoa trong 'duong_dan': {dd_thieu}")
    for ten_khoa, gia_tri in duong_dan.items():
        if not isinstance(gia_tri, str) or not gia_tri.strip():
            raise CauHinhKhongHopLeError(
                f"Duong dan '{ten_khoa}' phai la chuoi khong rong."
            )

    pham_vi = cau_hinh["pham_vi"]
    if not isinstance(pham_vi, dict):
        raise CauHinhKhongHopLeError("Khoa 'pham_vi' phai la tu dien.")
    if not isinstance(pham_vi.get("giai_dau"), list) or not pham_vi.get("giai_dau"):
        raise CauHinhKhongHopLeError("'pham_vi.giai_dau' phai la danh sach khac rong.")

    mua_dau = pham_vi.get("mua_dau")
    mua_cuoi = pham_vi.get("mua_cuoi")
    if not isinstance(mua_dau, int) or not isinstance(mua_cuoi, int):
        raise CauHinhKhongHopLeError("'mua_dau' va 'mua_cuoi' phai la so nguyen.")
    if mua_dau > mua_cuoi:
        raise CauHinhKhongHopLeError("'mua_dau' khong duoc lon hon 'mua_cuoi'.")

    toi_thieu_tran = pham_vi.get("toi_thieu_tran")
    if not isinstance(toi_thieu_tran, int) or toi_thieu_tran <= 0:
        raise CauHinhKhongHopLeError("'pham_vi.toi_thieu_tran' phai > 0.")

    cot_cfg = cau_hinh["danh_sach_cot"]
    if not isinstance(cot_cfg, dict) or not {
        "tran_dau_bat_buoc",
        "tran_dau_uu_tien",
        "clb_bat_buoc",
    }.issubset(cot_cfg.keys()):
        raise CauHinhKhongHopLeError("Thieu khoa trong 'danh_sach_cot'.")

    chuan_hoa = cau_hinh["chuan_hoa_danh_muc"]
    if not isinstance(chuan_hoa, dict) or not {
        "mau_regex_vong_dau",
        "mau_regex_tien_te",
    }.issubset(chuan_hoa.keys()):
        raise CauHinhKhongHopLeError("Thieu quy tac regex trong 'chuan_hoa_danh_muc'.")

    moc = cau_hinh["moc_thoi_gian"]
    if not isinstance(moc, dict) or not {
        "truoc_covid_den",
        "nam_chuyen_tiep",
        "nam_dong_cua",
        "sau_covid_tu",
    }.issubset(moc.keys()):
        raise CauHinhKhongHopLeError("Thieu khoa trong 'moc_thoi_gian'.")

    nang_cao = cau_hinh["phan_tich_nang_cao"]
    if not isinstance(nang_cao, dict) or not {
        "vong_dau_het",
        "vong_giua_het",
        "gioi_han_lap_day_phan_tram",
    }.issubset(nang_cao.keys()):
        raise CauHinhKhongHopLeError("Thieu khoa trong 'phan_tich_nang_cao'.")

    vong_dau_het = nang_cao.get("vong_dau_het")
    vong_giua_het = nang_cao.get("vong_giua_het")
    if (
        isinstance(vong_dau_het, bool)
        or isinstance(vong_giua_het, bool)
        or not isinstance(vong_dau_het, int)
        or not isinstance(vong_giua_het, int)
        or vong_dau_het <= 0
        or vong_dau_het >= vong_giua_het
    ):
        raise CauHinhKhongHopLeError(
            "'vong_dau_het' va 'vong_giua_het' phai la so nguyen duong tang dan."
        )

    gioi_han_lap_day = nang_cao.get("gioi_han_lap_day_phan_tram")
    if (
        isinstance(gioi_han_lap_day, bool)
        or not isinstance(gioi_han_lap_day, (int, float))
        or gioi_han_lap_day <= 0
    ):
        raise CauHinhKhongHopLeError("'gioi_han_lap_day_phan_tram' phai la so duong.")

    if "ngay_bat_dau_dong_cua_2019" in nang_cao:
        ngay_dc = nang_cao.get("ngay_bat_dau_dong_cua_2019")
        if not isinstance(ngay_dc, str) or not ngay_dc.strip():
            raise CauHinhKhongHopLeError(
                "'ngay_bat_dau_dong_cua_2019' phai la chuoi YYYY-MM-DD."
            )
        try:
            date.fromisoformat(ngay_dc.strip())
        except ValueError as err:
            raise CauHinhKhongHopLeError(
                "'ngay_bat_dau_dong_cua_2019' khong dung dinh dang YYYY-MM-DD."
            ) from err

    bieu_do = cau_hinh["bieu_do"]
    if not isinstance(bieu_do, dict) or int(bieu_do.get("dpi", 0)) < 72:
        raise CauHinhKhongHopLeError("'bieu_do.dpi' phai la so nguyen >= 72.")
    if "top_moi_giai" in bieu_do:
        top_mg = bieu_do.get("top_moi_giai")
        if isinstance(top_mg, bool) or not isinstance(top_mg, int) or top_mg <= 0:
            raise CauHinhKhongHopLeError("'bieu_do.top_moi_giai' phai la so nguyen > 0.")

    ngau_nhien = cau_hinh["ngau_nhien"]
    if not isinstance(ngau_nhien, dict) or not isinstance(ngau_nhien.get("seed"), int):
        raise CauHinhKhongHopLeError("'ngau_nhien.seed' phai la so nguyen.")


def tai_cau_hinh(duong_dan: str | Path = "cau_hinh.yaml") -> dict[str, Any]:
    """Doc tep cau_hinh.yaml va kiem tra tinh hop le truoc khi tra ve.

    Tham so:
        duong_dan: duong dan toi tep cau hinh YAML.

    Tra ve:
        Tu dien Python chua toan bo tham so cua chuong trinh.

    Ngoai le:
        CauHinhKhongHopLeError: khi khong thay tep, loi cu phap YAML hoac sai khoa.
    """
    tep = Path(duong_dan)
    if not tep.is_file():
        raise CauHinhKhongHopLeError(f"Khong tim thay tep cau hinh: {tep}")

    try:
        with tep.open("r", encoding="utf-8") as f:
            du_lieu = yaml.safe_load(f)
    except yaml.YAMLError as loi:
        raise CauHinhKhongHopLeError(f"Loi cu phap trong tep YAML {tep}: {loi}") from loi

    if du_lieu is None:
        raise CauHinhKhongHopLeError(f"Tep cau hinh {tep} dang rong.")

    kiem_tra_cau_hinh(du_lieu)
    return du_lieu
