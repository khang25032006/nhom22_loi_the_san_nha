import argparse
import logging
from pathlib import Path
import random
import sys
from typing import Any
import numpy as np
import pandas as pd

from src.nhom22_loi_the_san_nha.cau_hinh import tai_cau_hinh
from src.nhom22_loi_the_san_nha.lop_co_so import LoiDuAnError
from src.nhom22_loi_the_san_nha.nap import NapCauLacBoCsv, NapTranDauCsv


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
    """Cau hinh logger ghi noi tiep nhat ky UTF-8 vao tep nhat_ky.log.

    Tham so:
        duong_dan_log: duong dan toi tep nhat_ky.log.

    Tra ve:
        Doi tuong logging.Logger da gan FileHandler (mode='a').

    Ngoai le:
        Khong phat ra ngoai le.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("nhom22_loi_the_san_nha")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    handler = logging.FileHandler(duong_dan_log, mode="a", encoding="utf-8")
    dinh_dang = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler.setFormatter(dinh_dang)
    logger.addHandler(handler)
    return logger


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

        if tham_so.giai_doan == "nap":
            chay_giai_doan_nap(cau_hinh, logger)
            return 0

        raise LoiDuAnError(
            f"Giai doan '{tham_so.giai_doan}' dang cho tich hop "
            "lam_sach.py (10/12) va phan_tich.py/bieu_do.py (12/12)."
        )
    except (LoiDuAnError, OSError, Exception) as loi:
        if logger is not None:
            logger.error("Loi khi chay '%s': %s", tham_so.giai_doan, loi)
        print(f"[loi] Khong the hoan tat '{tham_so.giai_doan}': {loi}")
        return 1


if __name__ == "__main__":
    sys.exit(main())