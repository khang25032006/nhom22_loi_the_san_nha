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
    """Lop truu tuong chuan hoa quy trinh kiem tra va nap du lieu CSV."""

    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str]) -> None:
        """Khoi tao bo nap voi duong dan tep va danh sach cac cot bat buoc.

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
        """Kiem tra tep CSV dau vao co ton tai trong du an khong.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Doi tuong Path tro toi tep hop le.

        Ngoai le:
            LoiDuAnError: khi khong tim thay tep tai duong dan duoc khai bao.
        """
        if not self.duong_dan.is_file():
            raise LoiDuAnError(f"Khong tim thay tep du lieu: {self.duong_dan}")
        return self.duong_dan

    def kiem_tra_header_csv(self) -> list[str]:
        """Doc dong tieu de CSV bang thu vien csv truoc khi nap DataFrame.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Danh sach ten cot doc duoc tu dong dau tien trong tep CSV.

        Ngoai le:
            LoiDuAnError: khi khong tim thay tep CSV.
            DuLieuRongError: khi tep CSV rong hoac chi co dong tieu de.
            ThieuCotError: khi dong tieu de thieu it nhat mot cot bat buoc.
        """
        tep = self.kiem_tra_tep_ton_tai()
        with tep.open("r", encoding="utf-8-sig", newline="") as f:
            rder = csv.reader(f)
            try:
                tieu_de = next(rder)
            except StopIteration as loi:
                raise DuLieuRongError(f"Tep CSV rong khong co header: {tep}") from loi

            try:
                next(rder)
            except StopIteration as loi:
                raise DuLieuRongError(
                    f"Tep CSV chi co header, khong co du lieu: {tep}"
                ) from loi

            tieu_de_sach = [cot.strip() for cot in tieu_de]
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
            ThieuCotError: khi thieu it nhat mot cot bat buoc.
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
            Khong co tham so bo sung.

        Tra ve:
            DataFrame pandas chua du lieu tho sau khi kiem tra dau vao.

        Ngoai le:
            LoiDuAnError: khi tep loi, rong hoac thieu cot bat buoc.
        """
