"""Dinh nghia he thong ngoai le va lop truu tuong nap du lieu cho du an.

Mo-dun nay cung cap cay ngoai le nghiep vu ke thua `LoiDuAnError` va lop
truu tuong `BoNapDuLieu` de cac lop nap cu the ke thua va kiem chung som.
"""

from abc import ABC, abstractmethod
import csv
from pathlib import Path
import pandas as pd


class LoiDuAnError(Exception):
    """Ngoai le goc cho tat ca loi nghiep vu trong du an."""


class CauHinhKhongHopLeError(LoiDuAnError):
    """Phat ra khi tep cau_hinh.yaml thieu khoa hoac gia tri khong hop le."""


class DuLieuRongError(LoiDuAnError):
    """Phat ra khi tep CSV hoac DataFrame dau vao khong co du lieu nao."""


class ThieuCotError(LoiDuAnError):
    """Phat ra khi thieu cot bat buoc theo DATA_CONTRACT."""


class DuLieuKhongHopLeError(LoiDuAnError):
    """Phat ra khi kieu du lieu, gia tri hoac khoa chinh khong hop le."""

class BoNapDuLieu(ABC):
    """Lop truu tuong chuan hoa quy trinh kiem tra va nap du lieu CSV.

    [Khang - 03-05/12]: Giu khung kiem tra chung (tep, header CSV, cot),
    con 2 lop con cua Dat cai de @abstractmethod nap().
    """

    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str]) -> None:
        """Khoi tao bo nap voi duong dan tep va danh sach cot bat buoc.

        Tham so:
            duong_dan: duong dan tuong doi toi tep CSV dau vao.
            cot_bat_buoc: danh sach ten cot toi thieu phai co trong tep.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le khi khoi tao.
        """
        self.duong_dan = Path(duong_dan)
        self.cot_bat_buoc = list(cot_bat_buoc)

    def kiem_tra_tep_ton_tai(self) -> Path:
        """Kiem tra tep CSV dau vao co ton tai tren dia hay khong.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            Doi tuong Path tro toi tep hop le.

        Ngoai le:
            LoiDuAnError: khi khong tim thay tep tai duong dan khai bao.
        """
        if not self.duong_dan.is_file():
            raise LoiDuAnError(f"Khong tim thay tep du lieu: {self.duong_dan}")
        return self.duong_dan

    @staticmethod
    def doc_tieu_de_csv(duong_dan: str | Path) -> list[str]:
        """Doc nhanh dong tieu de CSV bang module chuan `csv` va kiem tra khong rong.

        Tham so:
            duong_dan: duong dan toi tep CSV can doc tieu de.

        Tra ve:
            Danh sach ten cot da cat khoang trang o dong dau tien.

        Ngoai le:
            LoiDuAnError: khi khong tim thay tep.
            DuLieuRongError: khi tep rong hoac chi co dong tieu de.
        """
        tep = Path(duong_dan)
        if not tep.is_file():
            raise LoiDuAnError(f"Khong tim thay tep du lieu: {tep}")
        with tep.open("r", encoding="utf-8-sig", newline="") as f:
            bo_doc = csv.reader(f)
            try:
                tieu_de = next(bo_doc)
            except StopIteration as loi:
                raise DuLieuRongError(f"Tep CSV rong khong co header: {tep}") from loi
            try:
                next(bo_doc)
            except StopIteration as loi:
                raise DuLieuRongError(f"Tep CSV chi co header, khong co du lieu: {tep}") from loi
        return [cot.strip() for cot in tieu_de]

    def kiem_tra_header_csv(self) -> list[str]:
        """Doc dong tieu de CSV bang module chuan `csv` truoc khi nap vao RAM.

        [Khang - 03-05/12]: Ky thuat Python thuan tranh nap file 29 MB neu
        dong tieu de da thieu cot hoac tep rong hoan toan.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            Danh sach ten cot doc duoc tu dong dau tien cua tep CSV.

        Ngoai le:
            LoiDuAnError: khi khong tim thay tep.
            DuLieuRongError: khi tep CSV rong khong co dong tieu de.
            ThieuCotError: khi dong tieu de thieu it nhat mot cot bat buoc.
        """
        tep = self.kiem_tra_tep_ton_tai()
        tieu_de_sach = self.doc_tieu_de_csv(tep)
        cot_thieu = sorted(set(self.cot_bat_buoc) - set(tieu_de_sach))
        if cot_thieu:
            raise ThieuCotError(
                f"Tep {tep} thieu cot bat buoc trong header: {cot_thieu}"
            )
        return tieu_de_sach

    def kiem_tra_cot(self, df: pd.DataFrame) -> None:
        """Kiem tra DataFrame sau khi nap khong rong va du cot bat buoc.

        Tham so:
            df: bang du lieu pandas vua nap tu nguon.

        Tra ve:
            None.

        Ngoai le:
            DuLieuRongError: khi bang du lieu rong (0 dong).
            ThieuCotError: khi thieu mot hoac nhieu cot bat buoc.
        """
        if df.empty:
            raise DuLieuRongError(f"Bang du lieu rong tai tep: {self.duong_dan}")
        cot_thieu = sorted(set(self.cot_bat_buoc) - set(df.columns))
        if cot_thieu:
            raise ThieuCotError(
                f"Tep {self.duong_dan} thieu cot bat buoc: {cot_thieu}"
            )

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Nap du lieu tu nguon va tra ve DataFrame tho chua qua lam sach.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            DataFrame pandas chua du lieu tho.

        Ngoai le:
            LoiDuAnError: khi tep loi, rong hoac thieu cot bat buoc.
        """
