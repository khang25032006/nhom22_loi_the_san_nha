import argparse
import json
import logging
from pathlib import Path
import random
import sys
import time
from typing import Any
import numpy as np
import pandas as pd

from src.nhom22_loi_the_san_nha.cau_hinh import tai_cau_hinh
from src.nhom22_loi_the_san_nha.lop_co_so import DuLieuRongError, LoiDuAnError
from src.nhom22_loi_the_san_nha.nap import NapCauLacBoCsv, NapTranDauCsv
from src.nhom22_loi_the_san_nha import thong_ke_lam_sach
from src.nhom22_loi_the_san_nha.lam_sach import BoLamSachBongDa, hop_nhat_cau_lac_bo
from src.nhom22_loi_the_san_nha.bieu_do import TrinhVeBieuDoBongDa
from src.nhom22_loi_the_san_nha.phan_tich import BoPhanTichLoiTheSanNha


def phan_tich_tham_so(args: list[str] | None = None) -> argparse.Namespace:
    """Phan tich tham so dong lenh cho --giai-doan va --cau-hinh.

    Tham so:
        args: danh sach chuoi tham so (None de lay tu sys.argv).

    Tra ve:
        Doi tuong Namespace chua giai_doan va cau_hinh.

    Ngoai le:
        SystemExit: khi nguoi dung truyen gia tri --giai-doan khong hop le.
    """
    bo_pt = argparse.ArgumentParser(
        description="Chay quy trinh phan tich loi the san nha Nhom 22."
    )
    bo_pt.add_argument(
        "--giai-doan",
        required=True,
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        help="Chon giai doan chay hoac 'tat-ca'.",
    )
    bo_pt.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return bo_pt.parse_args(args)


def thiet_lap_logging(duong_dan_log: Path) -> logging.Logger:
    """Cau hinh logger ghi nhat ky UTF-8 vao tep nhat_ky.log.

    Tham so:
        duong_dan_log: duong dan toi tep nhat_ky.log.

    Tra ve:
        Doi tuong logging.Logger da gan FileHandler (mode='w').

    Ngoai le:
        Khong phat ra ngoai le.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("nhom22_loi_the_san_nha")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    handler = logging.FileHandler(duong_dan_log, mode="w", encoding="utf-8")
    dinh_dang = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler.setFormatter(dinh_dang)
    logger.addHandler(handler)
    return logger

def _doc_bang_sach_tu_dia(duong_dan: str | Path) -> pd.DataFrame:
    """Doc tep du_lieu_sach.csv an toan, chuyen loi rong thanh DuLieuRongError.

    Tham so:
        duong_dan: Duong dan toi tep du_lieu_sach.csv.

    Tra ve:
        DataFrame du lieu sach da ep kieu cot date.

    Ngoai le:
        DuLieuRongError: Khi tep khong ton tai, rong hoac thieu cot date.
    """
    tep = Path(duong_dan)
    if not tep.is_file():
        raise DuLieuRongError(f"Khong tim thay tep du lieu sach: {tep}")
    try:
        df = pd.read_csv(tep, parse_dates=["date"], encoding="utf-8")
    except pd.errors.EmptyDataError as loi:
        raise DuLieuRongError(f"Tep du lieu sach bi rong: {tep}") from loi
    except ValueError as loi:
        raise DuLieuRongError(f"Tep du lieu sach thieu cot chuan ({loi}): {tep}") from loi
    if df.empty:
        raise DuLieuRongError(f"Bang du lieu sach khong co dong nao: {tep}")
    return df


def chay_giai_doan_nap(
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Nap 2 tep nguon tho va luu ban trung gian vao data/interim/.

    Tham so:
        cau_hinh: tu dien cau hinh he thong.
        logger: doi tuong ghi nhat ky.

    Tra ve:
        Cap (df_games_tho, df_clubs_tho).

    Ngoai le:
        LoiDuAnError: khi tep loi, rong hoac thieu cot.
    """
    dd = cau_hinh["duong_dan"]
    df_games = NapTranDauCsv(dd["tran_dau"], cau_hinh=cau_hinh).nap()
    df_clubs = NapCauLacBoCsv(dd["clb"], cau_hinh=cau_hinh).nap()

    tep_games = Path(dd["interim_tran_dau"])
    tep_clubs = Path(dd["interim_clb"])
    tep_games.parent.mkdir(parents=True, exist_ok=True)
    df_games.to_csv(tep_games, index=False, encoding="utf-8")
    df_clubs.to_csv(tep_clubs, index=False, encoding="utf-8")

    logger.info(
        "[nap] Doc %s: vao=%d, ra=%d, loai=0.",
        dd["tran_dau"],
        len(df_games),
        len(df_games),
    )
    logger.info(
        "[nap] Doc %s: vao=%d, ra=%d, loai=0.",
        dd["clb"],
        len(df_clubs),
        len(df_clubs),
    )
    print("[xong] nap")
    return df_games, df_clubs

def chay_giai_doan_lam_sach(
    df_games: pd.DataFrame,
    df_clubs: pd.DataFrame,
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
) -> tuple[BoLamSachBongDa, dict[str, int]]:
    """Double Merge hai nguon, lam sach va luu vao data/processed/.

    Tham so:
        df_games: DataFrame tran dau tho.
        df_clubs: DataFrame cau lac bo tho.
        cau_hinh: tu dien cau hinh he thong.
        logger: doi tuong ghi nhat ky.

    Tra ve:
        Cap (doi_tuong_bo_lam_sach, thong_ke_4_khoa).

    Ngoai le:
        LoiDuAnError: khi du lieu khong hop le hoac merge sai.
    """
    df_ghep, tk_ghep = hop_nhat_cau_lac_bo(df_games, df_clubs)
    logger.info(
        "[merge] Vao=%d tran (%d CLB), ra=%d, lech_khoa=%d (nha=%d, khach=%d, ma_le=%d).",
        len(df_games),
        len(df_clubs),
        len(df_ghep),
        tk_ghep["lech_bat_ky"],
        tk_ghep["lech_nha"],
        tk_ghep["lech_khach"],
        tk_ghep["so_ma_clb_le"],
    )

    bo_lam_sach = BoLamSachBongDa(df_ghep, cau_hinh=cau_hinh)
    df_sach = bo_lam_sach.lam_sach()
    thong_ke = thong_ke_lam_sach(df_ghep, df_sach)

    so_du_lieu_loi = (
        bo_lam_sach.so_dong_ngay_hong
        + bo_lam_sach.so_dong_thieu_ban_thang
        + bo_lam_sach.so_dong_trung
    )
    logger.info(
        "[lam-sach] %s | vao=%d, ra=%d, ngoai_pham_vi=%d, "
        "du_lieu_loi=%d (ngay_hong=%d, thieu_ty_so=%d, trung=%d) | Thong ke=%s",
        repr(bo_lam_sach),
        len(df_ghep),
        len(bo_lam_sach),
        bo_lam_sach.so_dong_ngoai_pham_vi,
        so_du_lieu_loi,
        bo_lam_sach.so_dong_ngay_hong,
        bo_lam_sach.so_dong_thieu_ban_thang,
        bo_lam_sach.so_dong_trung,
        thong_ke,
    )
    logger.info("So o kieu sai da chuan hoa: %d", bo_lam_sach.so_o_kieu_sai)

    tep_sach = Path(cau_hinh["duong_dan"]["processed"])
    tep_sach.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(tep_sach, index=False, encoding="utf-8")
    print("[xong] lam-sach")
    return bo_lam_sach, thong_ke

def chay_giai_doan_phan_tich(
    nguon_sach: BoLamSachBongDa | pd.DataFrame,
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
) -> tuple[BoPhanTichLoiTheSanNha, dict[str, object], list[str]]:
    """Phan tich tong hop va xuat 8 bang CSV vao ket_qua/bang/.

    Tham so:
        nguon_sach: doi tuong BoLamSachBongDa hoac DataFrame sach.
        cau_hinh: tu dien cau hinh he thong.
        logger: doi tuong ghi nhat ky.

    Tra ve:
        Bo ba (bo_phan_tich, ket_qua_tra_loi_cau_hoi, danh_sach_bang_csv).

    Ngoai le:
        LoiDuAnError: khi du lieu rong hoac thieu cot.
    """
    bo_pt = BoPhanTichLoiTheSanNha(nguon_sach, cau_hinh=cau_hinh)
    thu_muc_bang = Path(cau_hinh["duong_dan"]["thu_muc_bang"])
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    b1 = bo_pt.tong_hop_theo(["season"])
    b2 = bo_pt.tong_hop_theo(["giai_doan"])
    b3 = bo_pt.xep_hang_clb()
    b4 = bo_pt.bang_cheo_giai_dau_covid()
    b5 = bo_pt.tong_hop_theo(["nhom_vong_dau"])
    b6 = bo_pt.xep_hang_clb_theo_giai()
    b7 = bo_pt.tong_hop_nguong_khan_gia()
    cap_co_dinh = bo_pt.phan_tich_cap_dau_co_dinh()
    b8 = pd.DataFrame(
        [
            {"trang_thai": ten, "so_cap_dau": cap_co_dinh["so_cap_dau"], **cap_co_dinh[khoa]}
            for ten, khoa in [
                ("Truoc_COVID", "truoc_covid"),
                ("San_trong", "san_trong"),
                ("Chenh_lech", "chenh_lech"),
            ]
        ]
    )

    ds_tep = [
        ("b1_theo_mua.csv", b1),
        ("b2_theo_giai_doan_covid.csv", b2),
        ("b3_top_clb.csv", b3),
        ("b4_bang_cheo_5_giai_covid.csv", b4),
        ("b5_theo_vong_dau.csv", b5),
        ("b6_top5_clb_moi_giai.csv", b6),
        ("b7_nguong_khan_gia.csv", b7),
        ("b8_cap_dau_co_dinh.csv", b8),
    ]
    ds_duong_dan: list[str] = []
    for ten_tep, bang in ds_tep:
        tep = thu_muc_bang / ten_tep
        bang.to_csv(tep, index=False, encoding="utf-8")
        ds_duong_dan.append(tep.as_posix())

    nam_dong_cua = int(cau_hinh["moc_thoi_gian"]["nam_dong_cua"])
    if nam_dong_cua in set(bo_pt.df["season"]):
        df_dc = bo_pt[nam_dong_cua]
        logger.info("[phan-tich] Trich xuat bo_phan_tich[%d]: %d tran.", nam_dong_cua, len(df_dc))

    ket_qua = bo_pt.tom_tat_ket_qua()
    logger.info(
        "[phan-tich] vao=%d tran, ra=%d bang CSV, loai=0 | lap_day>100%%=%d tran (max=%.2f%%).",
        len(bo_pt.df),
        len(ds_duong_dan),
        ket_qua["so_tran_lap_day_vuot_100"],
        ket_qua["ty_le_lap_day_max"],
    )
    print("[xong] phan-tich")
    return bo_pt, ket_qua, ds_duong_dan

def chay_giai_doan_bieu_do(
    nguon_ve: BoPhanTichLoiTheSanNha | pd.DataFrame,
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
) -> list[str]:
    """Ve va luu 5 anh PNG vao ket_qua/hinh/ bang quan he chua 3 tang OOP.

    Tham so:
        nguon_ve: doi tuong BoPhanTichLoiTheSanNha hoac DataFrame sach.
        cau_hinh: tu dien cau hinh he thong.
        logger: doi tuong ghi nhat ky.

    Tra ve:
        Danh sach duong dan POSIX toi cac tep anh PNG vua sinh.

    Ngoai le:
        LoiDuAnError: khi du lieu rong hoac thieu cot.
    """
    bo_pt = (
        nguon_ve
        if isinstance(nguon_ve, BoPhanTichLoiTheSanNha)
        else BoPhanTichLoiTheSanNha(nguon_ve, cau_hinh=cau_hinh)
    )
    thu_muc_hinh = Path(cau_hinh["duong_dan"]["thu_muc_hinh"])
    ds_anh = TrinhVeBieuDoBongDa(bo_pt).ve_tat_ca(thu_muc_hinh)
    ds_duong_dan = [p.as_posix() for p in ds_anh]
    logger.info(
        "[bieu-do] vao=%d tran, ra=%d anh PNG, loai=0 tai %s.",
        len(bo_pt.df),
        len(ds_anh),
        thu_muc_hinh,
    )
    print("[xong] bieu-do")
    return ds_duong_dan


def ghi_tom_tat_json(
    cau_hinh: dict[str, Any],
    so_dong_tho: int,
    so_dong_sach: int,
    thong_ke: dict[str, int],
    ket_qua: dict[str, object],
    ds_hinh: list[str],
    ds_bang: list[str],
    thoi_gian_giay: float,
) -> None:
    """Ghi tep ket_qua/tom_tat.json ma hoa UTF-8 dung khuon Muc 5.4.

    Tham so:
        cau_hinh: tu dien cau hinh he thong.
        so_dong_tho: so dong du lieu tho ban dau.
        so_dong_sach: so dong du lieu sach sau loc.
        thong_ke: tu dien 4 khoa tu thong_ke_lam_sach.
        ket_qua: tu dien ket qua tu tom_tat_ket_qua.
        ds_hinh: danh sach duong dan anh PNG.
        ds_bang: danh sach duong dan bang CSV.
        thoi_gian_giay: tong thoi gian chay tinh bang giay.

    Tra ve:
        None.

    Ngoai le:
        Khong phat ra ngoai le.
    """
    tep_json = Path(cau_hinh["duong_dan"]["tom_tat"])
    tep_json.parent.mkdir(parents=True, exist_ok=True)
    dd = cau_hinh["duong_dan"]
    noi_dung = {
        "nhom": "22",
        "thanh_vien": ["24110116", "24110142", "24110105"],
        "cau_hoi": (
            "Trong giai đoạn 2014/15–2025/26 tại 5 giải bóng đá vô địch quốc gia "
            "hàng đầu châu Âu (GB1, ES1, IT1, L1, FR1), lợi thế sân nhà (HA) và "
            "hiệu số bàn thắng biến động như thế nào khi khán đài vắng bóng khán "
            "giả qua 4 giai đoạn COVID-19, khán giả tác động ra sao đến kết quả "
            "trận đấu (trên cùng 1.477 cặp đấu cố định và 5 chế độ mật độ sân), "
            "liên hệ thế nào với vòng đấu và những CLB nào phụ thuộc sân nhà nhất?"
        ),
        "nguon_du_lieu": [
            {"ten": "ket qua tran dau", "loai": "csv", "duong_dan": dd["tran_dau"]},
            {"ten": "thong tin cau lac bo", "loai": "csv", "duong_dan": dd["clb"]},
        ],
        "so_dong_tho": so_dong_tho,
        "so_dong_sach": so_dong_sach,
        "thong_ke_lam_sach": thong_ke,
        "ket_qua": ket_qua,
        "hinh": ds_hinh,
        "bang": ds_bang,
        "seed": int(cau_hinh["ngau_nhien"]["seed"]),
        "phien_ban_python": (
            f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        ),
        "thoi_gian_chay_giay": round(thoi_gian_giay, 2),
    }
    tep_json.write_text(json.dumps(noi_dung, ensure_ascii=False, indent=2), encoding="utf-8")



def main(args: list[str] | None = None) -> int:
    """Ham dieu phoi chinh bat toan bo ngoai le va tra ma thoat chuan CLI.

    Tham so:
        args: danh sach tham so CLI (None de lay tu sys.argv).

    Tra ve:
        Ma thoat 0 neu thanh cong, 1 neu gap loi nghiep vu hoac he thong.

    Ngoai le:
        Khong de lot ngoai le ra man hinh (bat sach va ghi log).
    """
    tham_so = phan_tich_tham_so(args)
    logger: logging.Logger | None = None
    try:
        cau_hinh = tai_cau_hinh(tham_so.cau_hinh)
        logger = thiet_lap_logging(Path(cau_hinh["duong_dan"]["nhat_ky"]))
        seed = int(cau_hinh["ngau_nhien"]["seed"])
        random.seed(seed)
        np.random.seed(seed)
        logger.info("Bat dau chay giai doan '%s'.", tham_so.giai_doan)

        bat_dau = time.perf_counter()
        if tham_so.giai_doan == "nap":
            chay_giai_doan_nap(cau_hinh, logger)
        elif tham_so.giai_doan == "lam-sach":
            df_g, df_c = chay_giai_doan_nap(cau_hinh, logger)
            chay_giai_doan_lam_sach(df_g, df_c, cau_hinh, logger)
        elif tham_so.giai_doan == "phan-tich":
            df_sach = _doc_bang_sach_tu_dia(cau_hinh["duong_dan"]["processed"])
            chay_giai_doan_phan_tich(df_sach, cau_hinh, logger)
        elif tham_so.giai_doan == "bieu-do":
            df_sach = _doc_bang_sach_tu_dia(cau_hinh["duong_dan"]["processed"])
            chay_giai_doan_bieu_do(df_sach, cau_hinh, logger)
        else:
            df_g, df_c = chay_giai_doan_nap(cau_hinh, logger)
            bo_ls, thong_ke = chay_giai_doan_lam_sach(df_g, df_c, cau_hinh, logger)
            bo_pt, ket_qua, ds_bang = chay_giai_doan_phan_tich(
                bo_ls, cau_hinh, logger
            )
            ds_hinh = chay_giai_doan_bieu_do(bo_pt, cau_hinh, logger)
            thoi_gian = time.perf_counter() - bat_dau
            ghi_tom_tat_json(
                cau_hinh=cau_hinh,
                so_dong_tho=len(df_g),
                so_dong_sach=len(bo_ls),
                thong_ke=thong_ke,
                ket_qua=ket_qua,
                ds_hinh=ds_hinh,
                ds_bang=ds_bang,
                thoi_gian_giay=thoi_gian,
            )
            logger.info("Hoan tat toan bo pipeline trong %.2f giay.", thoi_gian)
        return 0   
    except (LoiDuAnError, OSError, Exception) as loi:
        if logger is not None:
            logger.error("Loi khi chay '%s': %s", tham_so.giai_doan, loi)
        print(f"[loi] Khong the hoan tat '{tham_so.giai_doan}': {loi}")
        return 1


if __name__ == "__main__":
    sys.exit(main())