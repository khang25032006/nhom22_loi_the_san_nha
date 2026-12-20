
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
        """ Khoi tao bo nap du lieu tran dau
        
            Tham so:
                duong_dan : Duong dan den tep CSV tran dau.
                cau_hinh : Dictionary chua cau hinh he thong.
                    Neu la None thi su dung cau hinh mac dinh.
            Tra ve:
                None.
            Ngoai le:
                CauHinhKhongHopLeError : Khi cau hinh he thong khong hop le
                KeyError : Khi dictionary cau hinh thieu khoa
        """

        if cau_hinh is None:
            cau_hinh = lay_cau_hinh_he_thong()

        danh_sach_cot = cau_hinh["danh_sach_cot"]
        super().__init__(duong_dan,danh_sach_cot["tran_dau_bat_buoc"])
        self.cot_uu_tien = danh_sach_cot["tran_dau_uu_tien"]

    def nap(self) -> pd.DataFrame:

        """Nap du lieu tran dau va kiem tra ban thang am
            Tham so:
                Khong co tham so bo sung
            Tra ve:
                DataFrame du lieu tran dau tho voi cac cot uu tien
            Ngoai le:
                LoiDuAnError : Khi khong tim thay tep CSV
                DuLieuRongError : Khi du lieu rong
                ThieuCotError : Khi thieu cot bat buoc
                DuLieuKhongHopLeError : Khi co ban thang am
            
        """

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

        """Khoi tao bo nap du lieu cau lac bo 
            Tham so: 
                duong_dan : duong den tep CSV CLB.
                cau_hinh : Dictionary chua cau hinh he thong. 
            Tra ve:
                None
            Ngoai le:
                CauHinhKhongHopLeError : Khi cau hinh khong hop le.
                KeyError : Khi dictionary cau hinh thieu khoa.
        """

        if cau_hinh is None:
            cau_hinh = lay_cau_hinh_he_thong()

        super().__init__(duong_dan,cau_hinh["danh_sach_cot"]["clb_bat_buoc"])

    def nap(self) -> pd.DataFrame:

        """Nap du lieu CLB va kiem tra khoa chinh
        Tham so: 
            Khong co tham so bo sung
        Tra ve:
            DataFrame chua du lieu tho cua cac CLB
        Ngoai le:
            LoiDuAnError: Khi khong tim thay tep CSV.
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            DuLieuKhongHopLeError: Khi club_id bi thieu hoac trung lap.
        """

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

def _chon_bo_nap(duong_dan: str | Path) -> BoNapDuLieu:
    """Chon bo nap phu hop dua tren tieu de CSV.

    Tham so:
        duong_dan: Duong dan den tep CSV.
    Tra ve:
        Doi tuong bo nap du lieu phu hop.
    Ngoai le:
        LoiDuAnError: Khi khong tim thay file CSV.
        DuLieuRongError: Khi tep CSV rong.
        ThieuCotError: Khi thieu game_id va club_id.
    """
    tep = Path(duong_dan)
    if not tep.is_file():
        raise LoiDuAnError(f"Khong tim thay tep du lieu: {tep}")

    with tep.open("r", encoding="utf-8-sig", newline="") as f:
        rder = csv.reader(f)
        try:
            tieu_de = next(rder)
        except StopIteration as loi:
            raise DuLieuRongError(f"Tep CSV rong khong co header: {tep}") from loi

    header = [cot.strip() for cot in tieu_de]

    if "game_id" in header:
        return NapTranDauCsv(duong_dan)
    if "club_id" in header:
        return NapCauLacBoCsv(duong_dan)

    raise ThieuCotError(f"Tep {duong_dan} thieu game_id hoac club_id")


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nhan dien loai CSV theo header va tra ve DataFrame tho.
    Tham so:
        duong_dan: duong dan toi tep CSV can nap.

    Tra ve:
        DataFrame pandas tho tuong ung voi loai tep.

    Ngoai le:
        LoiDuAnError: khi tep khong ton tai hoac vi pham rang buoc.
        DuLieuRongError: khi tep CSV rong.
        ThieuCotError: khi thieu cot nhan dien hoac cot bat buoc.
    """
    return _chon_bo_nap(duong_dan).nap()