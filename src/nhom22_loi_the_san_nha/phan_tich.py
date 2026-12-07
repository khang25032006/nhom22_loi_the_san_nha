"""Mo-dun phan tich bien dong loi the san nha va moi lien he voi khan gia."""

from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import lay_cau_hinh_he_thong
from .lop_co_so import DuLieuKhongHopLeError, DuLieuRongError, ThieuCotError


_COT_BAT_BUOC_PHAN_TICH = [
    "season",
    "home_club_name",
    "away_club_name",
    "home_club_goals",
    "away_club_goals",
    "attendance",
    "home_stadium_seats",
    "home_points",
    "away_points",
]

_THU_TU_4_GIAI_DOAN = [
    "Truoc_COVID",
    "Chuyen_tiep_2019",
    "Gian_cach_2020",
    "Sau_COVID",
]
_THU_TU_NHOM_VONG = ["Dau_mua", "Giua_mua", "Cuoi_mua", "Khong_ro"]


class HoSoCauLacBo:
    """Lop thuc the luu thong ke thi dau san nha va san khach cua mot CLB."""

    def __init__(
        self,
        ten_clb: str,
        so_tran_san_nha: int,
        so_tran_san_khach: int,
        diem_nha_tb: float,
        diem_khach_tb: float,
        giai_dau: str = "",
    ) -> None:
        """Khoi tao ho so thong ke cho mot cau lac bo.

        Tham so:
            ten_clb: ten cau lac bo.
            so_tran_san_nha: so tran thi dau tren san nha.
            so_tran_san_khach: so tran thi dau tren san khach.
            diem_nha_tb: diem trung binh moi tran tren san nha.
            diem_khach_tb: diem trung binh moi tran tren san khach.
            giai_dau: ma giai dau chinh cua cau lac bo (vd: GB1, ES1).

        Tra ve:
            None.

        Ngoai le:
            DuLieuKhongHopLeError: khi so tran san nha hoac san khach bi am.
        """
        if so_tran_san_nha < 0 or so_tran_san_khach < 0:
            raise DuLieuKhongHopLeError("So tran cua CLB khong duoc am.")
        self.ten_clb = str(ten_clb)
        self.so_tran_san_nha = int(so_tran_san_nha)
        self.so_tran_san_khach = int(so_tran_san_khach)
        self.diem_nha_tb = float(diem_nha_tb)
        self.diem_khach_tb = float(diem_khach_tb)
        self.giai_dau = str(giai_dau)

    @property
    def tong_so_tran(self) -> int:
        """Tra ve tong so tran da thi dau o ca san nha lan san khach.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Tong so tran dang so nguyen.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return self.so_tran_san_nha + self.so_tran_san_khach

    @property
    def home_advantage(self) -> float:
        """Tinh chi so loi the san nha (Home PPG - Away PPG) lam tron 3 so le.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Chenh lech diem trung binh san nha tru san khach.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return round(self.diem_nha_tb - self.diem_khach_tb, 3)

    def __lt__(self, other: object) -> bool:
        """So sanh thu tu hai CLB theo home_advantage de dung voi sorted().

        Tham so:
            other: doi tuong HoSoCauLacBo can so sanh.

        Tra ve:
            True neu CLB hien tai co loi the san nha thap hon other.

        Ngoai le:
            Khong phat ra ngoai le; tra ve NotImplemented neu khac kieu.
        """
        if not isinstance(other, HoSoCauLacBo):
            return NotImplemented
        return (self.home_advantage, self.tong_so_tran) < (
            other.home_advantage,
            other.tong_so_tran,
        )

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien tom tat doi tuong HoSoCauLacBo.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Chuoi tom tat ten CLB, tong so tran va home_advantage.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return (
            f"HoSoCauLacBo(ten={self.ten_clb!r}, "
            f"so_tran={self.tong_so_tran}, ha={self.home_advantage})"
        )


class BoPhanTichLoiTheSanNha:
    """Lop phan tich loi the san nha va moi lien he voi luong khan gia."""

    def __init__(
        self,
        nguon_sach: Any,
        cau_hinh: dict[str, Any] | None = None,
    ) -> None:
        """Khoi tao bo phan tich tu DataFrame sach hoac doi tuong lam sach.

        Tham so:
            nguon_sach: DataFrame sach hoac doi tuong chua thuoc tinh df.
            cau_hinh: tu dien cau hinh tuy chon; None de doc tu YAML.

        Tra ve:
            None.

        Ngoai le:
            DuLieuKhongHopLeError: khi nguon du lieu truyen vao khong hop le.
            DuLieuRongError: khi bang du lieu dau vao rong.
            ThieuCotError: khi thieu cot bat buoc phuc vu phan tich.
        """
        if isinstance(nguon_sach, pd.DataFrame):
            df_nguon = nguon_sach.copy()
            self._bo_lam_sach: Any = None
            ch_nguon = cau_hinh
        elif hasattr(nguon_sach, "df"):
            df_nguon = nguon_sach.df.copy()
            self._bo_lam_sach = nguon_sach
            ch_nguon = (
                cau_hinh
                if cau_hinh is not None
                else getattr(nguon_sach, "cau_hinh", None)
            )
        else:
            raise DuLieuKhongHopLeError("Nguon du lieu phan tich khong hop le.")

        self.cau_hinh = ch_nguon if ch_nguon is not None else lay_cau_hinh_he_thong()

        if df_nguon.empty:
            raise DuLieuRongError("Du lieu dua vao bo phan tich dang rong.")

        cot_thieu = sorted(set(_COT_BAT_BUOC_PHAN_TICH) - set(df_nguon.columns))
        if cot_thieu:
            raise ThieuCotError(
                f"Bang phan tich thieu cac cot bat buoc: {cot_thieu}"
            )

        self.df = df_nguon

    @property
    def bo_lam_sach(self) -> Any:
        """Tra ve doi tuong BoLamSachBongDa goc neu khoi tao qua quan he chua.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Doi tuong BoLamSachBongDa hoac None neu khoi tao tu DataFrame roi.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return self._bo_lam_sach

    def __getitem__(self, mua_giai: int) -> pd.DataFrame:
        """Truy xuat nhanh bang du lieu cua mot mua giai bang cu phap bo[nam].

        Tham so:
            mua_giai: nam bat dau mua giai can trich xuat.

        Tra ve:
            Ban sao DataFrame chi chua cac tran trong mua giai duoc chon.

        Ngoai le:
            DuLieuKhongHopLeError: khi khong tim thay tran nao cho mua giai nay.
        """
        kq = self.df[self.df["season"] == mua_giai].copy()
        if kq.empty:
            raise DuLieuKhongHopLeError(
                f"Khong co du lieu tran dau cho mua giai {mua_giai}."
            )
        return kq

    @property
    def ty_le_thang_san_nha_chung(self) -> float:
        """Tinh phan tram tran doi nha gianh chien thang tren toan tap du lieu.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Ty le phan tram (%) thang san nha lam tron 2 chu so thap phan.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        thang_nha = (self.df["home_club_goals"] > self.df["away_club_goals"]).mean()
        return round(float(thang_nha * 100.0), 2)

    @staticmethod
    def tinh_ty_le_lap_day(
        khan_gia: pd.Series,
        suc_chua: pd.Series,
    ) -> pd.Series:
        """Tinh ty le lap day khan dai (%) bang vector hoa NumPy, xu ly chia 0.

        Tham so:
            khan_gia: Series chua so luong khan gia den san.
            suc_chua: Series chua suc chua san van dong (home_stadium_seats).

        Tra ve:
            Series chua ty le phan tram lap day (NaN neu thieu hoac suc chua <= 0).

        Ngoai le:
            Khong phat ra ngoai le.
        """
        mang_kg = pd.to_numeric(khan_gia, errors="coerce").to_numpy(dtype=float)
        mang_sc = pd.to_numeric(suc_chua, errors="coerce").to_numpy(dtype=float)
        hop_le = (mang_sc > 0) & (~np.isnan(mang_kg))
        mau_so = np.where(mang_sc > 0, mang_sc, 1.0)
        ty_le = np.where(hop_le, (mang_kg / mau_so) * 100.0, np.nan)
        return pd.Series(
            np.round(ty_le, 2),
            index=khan_gia.index,
            name="ty_le_lap_day",
        )

    def gan_giai_doan_covid(self) -> pd.DataFrame:
        """Gan nhan 4 giai doan COVID, nhom vong dau va ty le lap day cho tung tran.

        Tham so:
            Khong nhan tham so ngoai (su dung self.df va self.cau_hinh).

        Tra ve:
            Ban sao DataFrame da bo sung cac cot giai_doan, nhom_vong_dau va
            ty_le_lap_day.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        df = self.df.copy()
        moc = self.cau_hinh["moc_thoi_gian"]
        nam = pd.to_numeric(df["season"], errors="coerce")

        dieu_kien_gd = [
            nam <= int(moc["truoc_covid_den"]),
            nam == int(moc["nam_chuyen_tiep"]),
            nam == int(moc["nam_dong_cua"]),
            nam >= int(moc["sau_covid_tu"]),
        ]
        df["giai_doan"] = np.select(
            dieu_kien_gd,
            _THU_TU_4_GIAI_DOAN,
            default="Khac",
        )

        nang_cao = self.cau_hinh["phan_tich_nang_cao"]
        if "so_vong" in df.columns:
            vong = pd.to_numeric(df["so_vong"], errors="coerce")
            vong_dau = int(nang_cao["vong_dau_het"])
            vong_giua = int(nang_cao["vong_giua_het"])
            dieu_kien_vong = [
                (vong >= 1) & (vong <= vong_dau),
                (vong > vong_dau) & (vong <= vong_giua),
                vong > vong_giua,
            ]
            df["nhom_vong_dau"] = np.select(
                dieu_kien_vong,
                ["Dau_mua", "Giua_mua", "Cuoi_mua"],
                default="Khong_ro",
            )
        else:
            df["nhom_vong_dau"] = "Khong_ro"

        df["ty_le_lap_day"] = self.tinh_ty_le_lap_day(
            df["attendance"],
            df["home_stadium_seats"],
        )
        return df

    def kiem_tra_bat_thuong_lap_day(self) -> dict[str, float | int]:
        """Thong ke cac tran co ty le lap day khan dai vuot nguong cau hinh (> 100%).

        Tham so:
            Khong nhan tham so ngoai (doc nguong gioi_han_lap_day_phan_tram tu cau hinh).

        Tra ve:
            Tu dien gom so_tran_hop_le, so_tran_vuot_100, ty_le_vuot_phan_tram,
            va ty_le_lap_day_max.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        nguong = float(
            self.cau_hinh["phan_tich_nang_cao"]["gioi_han_lap_day_phan_tram"]
        )
        ty_le = self.tinh_ty_le_lap_day(
            self.df["attendance"],
            self.df["home_stadium_seats"],
        ).dropna()

        so_hop_le = int(len(ty_le))
        if so_hop_le == 0:
            return {
                "so_tran_hop_le": 0,
                "so_tran_vuot_100": 0,
                "ty_le_vuot_phan_tram": 0.0,
                "ty_le_lap_day_max": 0.0,
            }

        so_vuot = int((ty_le > nguong).sum())
        ty_le_vuot = round((so_vuot / so_hop_le) * 100.0, 2)
        return {
            "so_tran_hop_le": so_hop_le,
            "so_tran_vuot_100": so_vuot,
            "ty_le_vuot_phan_tram": ty_le_vuot,
            "ty_le_lap_day_max": round(float(ty_le.max()), 2),
        }

    def tong_hop_theo(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop 16 chi so loi the san nha va khan gia theo cac cot phan nhom.

        Tham so:
            theo: Danh sach ten cot dung de phan nhom (vi du ["giai_doan"]).

        Tra ve:
            DataFrame chua cac cot phan nhom va 16 chi so thong ke da lam tron.

        Ngoai le:
            ThieuCotError: Khi danh sach theo rong hoac chua cot khong ton tai.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot phan nhom 'theo' khong duoc rong.")

        df_mo_rong = self.gan_giai_doan_covid()
        cot_thieu = sorted(set(theo) - set(df_mo_rong.columns))
        if cot_thieu:
            raise ThieuCotError(
                f"Khong tim thay cot phan nhom trong du lieu: {cot_thieu}"
            )

        nguong_lap_day = float(
            self.cau_hinh["phan_tich_nang_cao"]["gioi_han_lap_day_phan_tram"]
        )
        ban_nha = pd.to_numeric(df_mo_rong["home_club_goals"], errors="coerce")
        ban_khach = pd.to_numeric(df_mo_rong["away_club_goals"], errors="coerce")
        diem_nha = pd.to_numeric(df_mo_rong["home_points"], errors="coerce")
        diem_khach = pd.to_numeric(df_mo_rong["away_points"], errors="coerce")
        khan_gia = pd.to_numeric(df_mo_rong["attendance"], errors="coerce")
        ty_le_ld = df_mo_rong["ty_le_lap_day"]

        bang_tam = df_mo_rong[theo].copy()
        bang_tam["_co_att"] = khan_gia.notna().astype(int)
        bang_tam["_thieu_att"] = khan_gia.isna().astype(int)
        bang_tam["_thang_nha"] = (diem_nha == 3).astype(int)
        bang_tam["_thang_khach"] = (diem_khach == 3).astype(int)
        bang_tam["_hoa"] = ((diem_nha == 1) & (diem_khach == 1)).astype(int)
        bang_tam["_ban_nha"] = ban_nha
        bang_tam["_ban_khach"] = ban_khach
        bang_tam["_hieu_so"] = ban_nha - ban_khach
        bang_tam["_diem_nha"] = diem_nha
        bang_tam["_diem_khach"] = diem_khach
        bang_tam["_attendance"] = khan_gia
        bang_tam["_ty_le_ld"] = ty_le_ld
        bang_tam["_vuot_100"] = (ty_le_ld > nguong_lap_day).where(
            ty_le_ld.notna(), np.nan
        )

        nhom = bang_tam.groupby(theo, dropna=False, sort=False)
        kq = nhom.agg(
            so_tran=("_co_att", "size"),
            so_tran_co_khan_gia=("_co_att", "sum"),
            ty_le_thieu_att=("_thieu_att", "mean"),
            ty_le_thang_nha=("_thang_nha", "mean"),
            ty_le_thang_khach=("_thang_khach", "mean"),
            ty_le_hoa=("_hoa", "mean"),
            ban_nha_tb=("_ban_nha", "mean"),
            ban_khach_tb=("_ban_khach", "mean"),
            hieu_so_ban_thang_tb=("_hieu_so", "mean"),
            diem_nha_tb=("_diem_nha", "mean"),
            diem_khach_tb=("_diem_khach", "mean"),
            ty_le_lap_day_tb=("_ty_le_ld", "mean"),
            ty_le_lap_day_tran_100=("_vuot_100", "mean"),
            trung_vi_khan_gia=("_attendance", "median"),
            std_khan_gia=("_attendance", "std"),
        ).reset_index()

        cac_cot_phan_tram = [
            "ty_le_thieu_att",
            "ty_le_thang_nha",
            "ty_le_thang_khach",
            "ty_le_hoa",
            "ty_le_lap_day_tran_100",
        ]
        for cot in cac_cot_phan_tram:
            kq[cot] = (kq[cot] * 100.0).round(2)

        kq["home_advantage"] = (kq["diem_nha_tb"] - kq["diem_khach_tb"]).round(3)
        for cot in [
            "ban_nha_tb",
            "ban_khach_tb",
            "hieu_so_ban_thang_tb",
            "diem_nha_tb",
            "diem_khach_tb",
        ]:
            kq[cot] = kq[cot].round(3)

        kq["ty_le_lap_day_tb"] = kq["ty_le_lap_day_tb"].round(2)
        kq["trung_vi_khan_gia"] = kq["trung_vi_khan_gia"].round(1)
        kq["std_khan_gia"] = kq["std_khan_gia"].round(1)

        thu_tu_16_chi_so = [
            "so_tran",
            "so_tran_co_khan_gia",
            "ty_le_thieu_att",
            "ty_le_thang_nha",
            "ty_le_thang_khach",
            "ty_le_hoa",
            "ban_nha_tb",
            "ban_khach_tb",
            "hieu_so_ban_thang_tb",
            "diem_nha_tb",
            "diem_khach_tb",
            "home_advantage",
            "ty_le_lap_day_tb",
            "ty_le_lap_day_tran_100",
            "trung_vi_khan_gia",
            "std_khan_gia",
        ]
        kq = kq[list(theo) + thu_tu_16_chi_so]

        if "giai_doan" in theo:
            kq["giai_doan"] = pd.Categorical(
                kq["giai_doan"],
                categories=_THU_TU_4_GIAI_DOAN + ["Khac"],
                ordered=True,
            )
        if "nhom_vong_dau" in theo:
            kq["nhom_vong_dau"] = pd.Categorical(
                kq["nhom_vong_dau"],
                categories=_THU_TU_NHOM_VONG,
                ordered=True,
            )

        cot_sap_xep = [c for c in ["season", "giai_doan", "nhom_vong_dau"] if c in theo]
        if cot_sap_xep:
            kq = kq.sort_values(cot_sap_xep, kind="stable")
            for cot_cat in ["giai_doan", "nhom_vong_dau"]:
                if cot_cat in kq.columns:
                    kq[cot_cat] = kq[cot_cat].astype(str)

        return kq.reset_index(drop=True)
