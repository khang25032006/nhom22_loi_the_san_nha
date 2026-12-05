
"""Nap du lieu CSV tran dau va cau lac bo, khong ghi tep."""

import csv
from pathlib import Path

import pandas as pd

from .cau_hinh import lay_cau_hinh_he_thong
from .lop_co_so import (
    BoNapDuLieu,
    LoiDuAnError,
    DuLieuRongError,
    ThieuCotError,
    DuLieuKhongHopLeError,
)


class NapTranDauCsv(BoNapDuLieu):
    """Nap cac cot uu tien va kiem tra ban thang am."""

    def __init__(self, duong_dan: str | Path,cau_hinh: dict | None = None) -> None:

        if cau_hinh is None:
            cau_hinh = lay_cau_hinh_he_thong()

        danh_sach_cot = cau_hinh["danh_sach_cot"]
        super().__init__(duong_dan,danh_sach_cot["tran_dau_bat_buoc"])
        self.cot_uu_tien = danh_sach_cot["tran_dau_uu_tien"]

    def nap(self) -> pd.DataFrame:
        self.kiem_tra_header_csv()

        df = pd.read_csv(self.duong_dan,encoding="utf-8-sig",
            usecols=lambda cot: cot.strip() in self.cot_uu_tien,
        )

        df.columns = df.columns.str.strip()

        self.kiem_tra_cot(df)

        ban_nha = pd.to_numeric(df["home_club_goals"], errors="coerce")
        ban_khach = pd.to_numeric(df["away_club_goals"], errors="coerce")

        if ((ban_nha < 0) | (ban_khach < 0)).any():
            raise DuLieuKhongHopLeError(
                f"Tep {self.duong_dan} co ban thang am."
            )

        return df


class NapCauLacBoCsv(BoNapDuLieu):
    """Nap du lieu CLB va kiem tra khoa chinh club_id."""

    def __init__(self, duong_dan: str | Path,cau_hinh: dict | None = None) -> None:

        if cau_hinh is None:
            cau_hinh = lay_cau_hinh_he_thong()

        super().__init__(duong_dan,cau_hinh["danh_sach_cot"]["clb_bat_buoc"])

    def nap(self) -> pd.DataFrame:

        self.kiem_tra_header_csv()

        df = pd.read_csv(self.duong_dan,encoding="utf-8-sig")

        df.columns = df.columns.str.strip()

        self.kiem_tra_cot(df)

        if df["club_id"].isna().any():
            raise DuLieuKhongHopLeError(
                f"Tep {self.duong_dan} co club_id bi thieu."
            )

        if not df["club_id"].is_unique:
            raise DuLieuKhongHopLeError(
                f"Tep {self.duong_dan} co club_id trung lap."
            )

        return df


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nhan dien loai CSV theo header va tra ve DataFrame tho."""

    duong_dan = Path(duong_dan)

    if not duong_dan.is_file():
        raise LoiDuAnError(
            f"Khong tim thay tep du lieu: {duong_dan}"
        )

    with duong_dan.open("r", encoding="utf-8-sig", newline="") as f:

        reader = csv.reader(f)
        header = next(reader, [])

        if not header or next(reader, None) is None:
            raise DuLieuRongError(
                f"Tep CSV rong: {duong_dan}"
            )

    header = [cot.strip() for cot in header]

    if "game_id" in header:
        bo_nap = NapTranDauCsv(duong_dan)

    elif "club_id" in header:
        bo_nap = NapCauLacBoCsv(duong_dan)

    else:
        raise ThieuCotError(
            f"Tep {duong_dan} thieu game_id hoac club_id."
        )

    return bo_nap.nap()
