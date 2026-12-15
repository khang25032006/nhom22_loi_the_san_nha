"""Mo-dun phan tich bien dong loi the san nha va moi lien he voi khan gia."""

from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import lay_cau_hinh_he_thong
from .lam_sach import BoLamSachBongDa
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
        nguon_sach: BoLamSachBongDa | pd.DataFrame,
        cau_hinh: dict[str, Any] | None = None,
    ) -> None:
        """Khoi tao bo phan tich tu BoLamSachBongDa hoac DataFrame sach.

        Tham so:
            nguon_sach: Doi tuong BoLamSachBongDa hoac DataFrame da lam sach.
            cau_hinh: Tu dien cau hinh tuy chon; None de doc tu YAML.

        Tra ve:
            None.

        Ngoai le:
            DuLieuKhongHopLeError: Khi nguon du lieu truyen vao khong hop le.
            DuLieuRongError: Khi bang du lieu dau vao rong.
            ThieuCotError: Khi thieu cot bat buoc phuc vu phan tich.
        """
        if isinstance(nguon_sach, BoLamSachBongDa):
            df_nguon = nguon_sach.df.copy()
            self._bo_lam_sach: BoLamSachBongDa | None = nguon_sach
            ch_nguon = cau_hinh if cau_hinh is not None else nguon_sach.cau_hinh
        elif isinstance(nguon_sach, pd.DataFrame):
            df_nguon = nguon_sach.copy()
            self._bo_lam_sach = None
            ch_nguon = cau_hinh
        else:
            raise DuLieuKhongHopLeError(
                "Nguon du lieu phan tich phai la BoLamSachBongDa hoac DataFrame."
            )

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
    def bo_lam_sach(self) -> BoLamSachBongDa | None:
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
        vong_dau = int(nang_cao["vong_dau_het"])
        vong_giua = int(nang_cao["vong_giua_het"])
        nhan_vong = [
            f"Dau_mua (1-{vong_dau})",
            f"Giua_mua ({vong_dau + 1}-{vong_giua})",
            f"Cuoi_mua ({vong_giua + 1}+)",
        ]
        if "so_vong" in df.columns:
            vong = pd.to_numeric(df["so_vong"], errors="coerce")
            dieu_kien_vong = [
                (vong >= 1) & (vong <= vong_dau),
                (vong > vong_dau) & (vong <= vong_giua),
                vong > vong_giua,
            ]
            df["nhom_vong_dau"] = np.select(
                dieu_kien_vong,
                nhan_vong,
                default="Khong_ro",
            )
        else:
            df["nhom_vong_dau"] = "Khong_ro"

        diem_nha = pd.to_numeric(df["home_points"], errors="coerce")
        diem_khach = pd.to_numeric(df["away_points"], errors="coerce")
        df["hieu_diem_nha"] = diem_nha - diem_khach

        nguong_ld = float(nang_cao["gioi_han_lap_day_phan_tram"])
        df["ty_le_lap_day"] = self.tinh_ty_le_lap_day(
            df["attendance"],
            df["home_stadium_seats"],
        )
        df["ty_le_lap_day_cat_nguong"] = df["ty_le_lap_day"].clip(upper=nguong_ld)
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
        bang_tam["_ty_le_ld_cat"] = df_mo_rong["ty_le_lap_day_cat_nguong"]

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
            ty_le_lap_day_tran_100=("_ty_le_ld_cat", "mean"),
            trung_vi_khan_gia=("_attendance", "median"),
            std_khan_gia=("_attendance", "std"),
        ).reset_index()

        cac_cot_phan_tram = [
            "ty_le_thieu_att",
            "ty_le_thang_nha",
            "ty_le_thang_khach",
            "ty_le_hoa",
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
        kq["ty_le_lap_day_tran_100"] = kq["ty_le_lap_day_tran_100"].round(2)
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
        return self._sap_xep_ket_qua_tong_hop(kq, theo)

    def _sap_xep_ket_qua_tong_hop(
        self,
        kq: pd.DataFrame,
        theo: list[str],
    ) -> pd.DataFrame:
        """Sap xep bang tong hop theo thu tu tu nhien cua mua, giai doan va vong.

        Tham so:
            kq: Bang ket qua tong hop chua sap xep.
            theo: Danh sach ten cot dung de phan nhom.

        Tra ve:
            DataFrame da sap xep va dat lai chi so tu 0.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        if "giai_doan" in theo:
            kq["giai_doan"] = pd.Categorical(
                kq["giai_doan"],
                categories=_THU_TU_4_GIAI_DOAN + ["Khac"],
                ordered=True,
            )
        if "nhom_vong_dau" in theo:
            nang_cao = self.cau_hinh["phan_tich_nang_cao"]
            vong_dau = int(nang_cao["vong_dau_het"])
            vong_giua = int(nang_cao["vong_giua_het"])
            thu_tu_vong = [
                f"Dau_mua (1-{vong_dau})",
                f"Giua_mua ({vong_dau + 1}-{vong_giua})",
                f"Cuoi_mua ({vong_giua + 1}+)",
                "Khong_ro",
            ]
            kq["nhom_vong_dau"] = pd.Categorical(
                kq["nhom_vong_dau"],
                categories=thu_tu_vong,
                ordered=True,
            )

        cot_sap_xep = [c for c in ["season", "giai_doan", "nhom_vong_dau"] if c in theo]
        if cot_sap_xep:
            kq = kq.sort_values(cot_sap_xep, kind="stable")
            for cot_cat in ["giai_doan", "nhom_vong_dau"]:
                if cot_cat in kq.columns:
                    kq[cot_cat] = kq[cot_cat].astype(str)

        return kq.reset_index(drop=True)

    def bang_cheo_giai_dau_covid(self) -> pd.DataFrame:
        """Tao bang cheo pivot_table Home Advantage theo giai dau x 4 giai doan.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            DataFrame bang cheo co them cot muc_giam_2020 (neu du 2 moc so sanh).

        Ngoai le:
            ThieuCotError: Khi du lieu thieu cot 'competition_id'.
        """
        if "competition_id" not in self.df.columns:
            raise ThieuCotError("Bang phan tich thieu cot 'competition_id'.")

        df_mr = self.gan_giai_doan_covid()
        bang = df_mr.pivot_table(
            index="competition_id",
            columns="giai_doan",
            values="hieu_diem_nha",
            aggfunc="mean",
        ).round(3)
        bang.columns.name = None

        cac_cot = [cot for cot in _THU_TU_4_GIAI_DOAN if cot in bang.columns]
        bang = bang[cac_cot].copy()
        if "Truoc_COVID" in bang.columns and "Gian_cach_2020" in bang.columns:
            chenh = bang["Gian_cach_2020"] - bang["Truoc_COVID"]
            bang["muc_giam_2020"] = chenh.round(3)
        return bang.reset_index()

    def tinh_tuong_quan_lap_day_va_diem(self) -> dict[str, float | int]:
        """Tinh he so tuong quan Pearson giua ty le lap day va hieu diem san nha.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            Tu dien gom he_so_tuong_quan_r va so_tran_hop_le.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        df_mr = self.gan_giai_doan_covid()
        hop_le = df_mr.dropna(subset=["ty_le_lap_day", "hieu_diem_nha"])
        so_hop_le = int(len(hop_le))
        if so_hop_le < 2:
            return {"he_so_tuong_quan_r": 0.0, "so_tran_hop_le": so_hop_le}

        mang_x = hop_le["ty_le_lap_day"].to_numpy(dtype=float)
        mang_y = hop_le["hieu_diem_nha"].to_numpy(dtype=float)
        if np.std(mang_x) == 0 or np.std(mang_y) == 0:
            return {"he_so_tuong_quan_r": 0.0, "so_tran_hop_le": so_hop_le}

        r_val = float(np.corrcoef(mang_x, mang_y)[0, 1])
        return {
            "he_so_tuong_quan_r": round(r_val, 4),
            "so_tran_hop_le": so_hop_le,
        }

    def xep_hang_clb(self, toi_thieu_tran: int | None = None) -> pd.DataFrame:
        """Tich luy bang dict Python va xep hang CLB bang HoSoCauLacBo + sorted().

        Tham so:
            toi_thieu_tran: Nguong tong so tran toi thieu; mac dinh doc tu cau_hinh.

        Tra ve:
            DataFrame 8 cot xep hang CLB giam dan theo home_advantage.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        if toi_thieu_tran is None:
            toi_thieu_tran = int(
                self.cau_hinh["pham_vi"].get("toi_thieu_tran", 100)
            )

        cot_giai = (
            self.df["competition_id"].astype(str)
            if "competition_id" in self.df.columns
            else [""] * len(self.df)
        )
        thong_ke: dict[str, list[Any]] = {}
        for nha, khach, d_nha, d_khach, giai in zip(
            self.df["home_club_name"],
            self.df["away_club_name"],
            self.df["home_points"],
            self.df["away_points"],
            cot_giai,
        ):
            ten_nha = str(nha)
            if ten_nha not in thong_ke:
                thong_ke[ten_nha] = [0, 0, 0.0, 0.0, giai]
            thong_ke[ten_nha][0] += 1
            thong_ke[ten_nha][2] += float(d_nha)

            ten_khach = str(khach)
            if ten_khach not in thong_ke:
                thong_ke[ten_khach] = [0, 0, 0.0, 0.0, giai]
            thong_ke[ten_khach][1] += 1
            thong_ke[ten_khach][3] += float(d_khach)

        ds_clb: list[HoSoCauLacBo] = []
        for ten, (n_nha, n_khach, tong_nha, tong_khach, giai) in thong_ke.items():
            if n_nha > 0 and n_khach > 0 and (n_nha + n_khach) >= toi_thieu_tran:
                ds_clb.append(
                    HoSoCauLacBo(
                        ten_clb=ten,
                        so_tran_san_nha=n_nha,
                        so_tran_san_khach=n_khach,
                        diem_nha_tb=tong_nha / n_nha,
                        diem_khach_tb=tong_khach / n_khach,
                        giai_dau=str(giai),
                    )
                )

        ds_sap_xep = sorted(ds_clb, reverse=True)
        cot_ra = [
            "ten_clb",
            "competition_id",
            "so_tran",
            "so_tran_san_nha",
            "so_tran_san_khach",
            "diem_nha_tb",
            "diem_khach_tb",
            "home_advantage",
        ]
        if not ds_sap_xep:
            return pd.DataFrame(columns=cot_ra)

        dong_ra = [
            {
                "ten_clb": clb.ten_clb,
                "competition_id": clb.giai_dau,
                "so_tran": clb.tong_so_tran,
                "so_tran_san_nha": clb.so_tran_san_nha,
                "so_tran_san_khach": clb.so_tran_san_khach,
                "diem_nha_tb": round(clb.diem_nha_tb, 3),
                "diem_khach_tb": round(clb.diem_khach_tb, 3),
                "home_advantage": clb.home_advantage,
            }
            for clb in ds_sap_xep
        ]
        return pd.DataFrame(dong_ra, columns=cot_ra)

    def xep_hang_clb_theo_giai(
        self,
        toi_thieu_tran: int | None = None,
        top_moi_giai: int | None = None,
    ) -> pd.DataFrame:
        """Xep hang Top N CLB phu thuoc san nha nhat trong tung giai dau.

        Tham so:
            toi_thieu_tran: Nguong so tran toi thieu; None de doc tu cau_hinh.
            top_moi_giai: So CLB lay o moi giai; None de doc tu cau_hinh (mac dinh 5).

        Tra ve:
            DataFrame 9 cot gom competition_id, hang_trong_giai va cac chi so CLB.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        if top_moi_giai is None:
            top_moi_giai = int(
                self.cau_hinh.get("bieu_do", {}).get("top_moi_giai", 5)
            )
        bang = self.xep_hang_clb(toi_thieu_tran=toi_thieu_tran)
        cot_ra = [
            "competition_id",
            "hang_trong_giai",
            "ten_clb",
            "so_tran",
            "so_tran_san_nha",
            "so_tran_san_khach",
            "diem_nha_tb",
            "diem_khach_tb",
            "home_advantage",
        ]
        if bang.empty or bang["competition_id"].eq("").all():
            return pd.DataFrame(columns=cot_ra)

        cac_nhom: list[pd.DataFrame] = []
        for _, nhom in bang.groupby("competition_id", sort=True):
            top_g = nhom.head(top_moi_giai).copy()
            top_g["hang_trong_giai"] = range(1, len(top_g) + 1)
            cac_nhom.append(top_g[cot_ra])
        if not cac_nhom:
            return pd.DataFrame(columns=cot_ra)
        return pd.concat(cac_nhom, ignore_index=True)

    def _xac_dinh_san_trong_covid(self, df_mr: pd.DataFrame) -> pd.Series:
        """Xac dinh cac tran da san trong trong dot dich COVID-19 (2019-2020).

        Tham so:
            df_mr: DataFrame da gan cot giai_doan va ty_le_lap_day.

        Tra ve:
            Series boolean danh dau cac tran da khong khan gia.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        moc = self.cau_hinh.get("moc_thoi_gian", {})
        nang_cao = self.cau_hinh.get("phan_tich_nang_cao", {})
        nam_ct = int(moc.get("nam_chuyen_tiep", 2019))
        nam_dc = int(moc.get("nam_dong_cua", 2020))
        ngay_moc = str(nang_cao.get("ngay_bat_dau_dong_cua_2019", "2020-03-10"))

        dong_2020 = (df_mr["season"] == nam_dc) & df_mr["attendance"].isna()
        if "date" not in df_mr.columns:
            return dong_2020
        ngay = pd.to_datetime(df_mr["date"], errors="coerce")
        dong_2019 = (df_mr["season"] == nam_ct) & (ngay >= pd.Timestamp(ngay_moc))
        return dong_2020 | dong_2019

    def phan_tich_cap_dau_co_dinh(self) -> dict[str, Any]:
        """So sanh cung cap dau (A tiep B tai san A) giua Truoc_COVID va San_trong.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            Tu dien chua so_cap_dau va cac chi so truoc_covid, san_trong, chenh_lech.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        df_mr = self.gan_giai_doan_covid()
        df_mr["_san_trong"] = self._xac_dinh_san_trong_covid(df_mr)

        cot_nha = (
            "home_club_id" if "home_club_id" in df_mr.columns else "home_club_name"
        )
        cot_khach = (
            "away_club_id" if "away_club_id" in df_mr.columns else "away_club_name"
        )
        cot_giai = (
            df_mr["competition_id"].astype(str)
            if "competition_id" in df_mr.columns
            else pd.Series("", index=df_mr.index)
        )
        df_mr["_cap_dau"] = (
            cot_giai
            + "_"
            + df_mr[cot_nha].astype(str)
            + "_"
            + df_mr[cot_khach].astype(str)
        )

        truoc = (
            df_mr[df_mr["giai_doan"] == "Truoc_COVID"]
            .groupby("_cap_dau")
            .agg(
                ban_nha=("home_club_goals", "mean"),
                ban_khach=("away_club_goals", "mean"),
                diem_nha=("home_points", "mean"),
                diem_khach=("away_points", "mean"),
                ha=("hieu_diem_nha", "mean"),
            )
        )
        trong = (
            df_mr[df_mr["_san_trong"]]
            .groupby("_cap_dau")
            .agg(
                ban_nha=("home_club_goals", "mean"),
                ban_khach=("away_club_goals", "mean"),
                diem_nha=("home_points", "mean"),
                diem_khach=("away_points", "mean"),
                ha=("hieu_diem_nha", "mean"),
            )
        )
        ghep = truoc.merge(
            trong,
            left_index=True,
            right_index=True,
            how="inner",
            suffixes=("_truoc", "_trong"),
        )

        khoa = [
            ("ban_nha", "ban_nha"),
            ("ban_khach", "ban_khach"),
            ("diem_nha", "diem_nha"),
            ("diem_khach", "diem_khach"),
            ("home_advantage", "ha"),
        ]
        if ghep.empty:
            rong = {ten_ra: 0.0 for ten_ra, _ in khoa}
            return {
                "so_cap_dau": 0,
                "truoc_covid": dict(rong),
                "san_trong": dict(rong),
                "chenh_lech": dict(rong),
            }

        truoc_ra = {
            ten_ra: round(float(ghep[f"{cot}_truoc"].mean()), 3)
            for ten_ra, cot in khoa
        }
        trong_ra = {
            ten_ra: round(float(ghep[f"{cot}_trong"].mean()), 3)
            for ten_ra, cot in khoa
        }
        chenh_ra = {
            ten_ra: round(
                float((ghep[f"{cot}_trong"] - ghep[f"{cot}_truoc"]).mean()), 3
            )
            for ten_ra, cot in khoa
        }
        return {
            "so_cap_dau": int(len(ghep)),
            "truoc_covid": truoc_ra,
            "san_trong": trong_ra,
            "chenh_lech": chenh_ra,
        }

    def tong_hop_nguong_khan_gia(self) -> pd.DataFrame:
        """Tong hop chi so theo 5 nguong khan gia (hieu ung cong tac nguong).

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            DataFrame 10 cot thong ke theo che do khan dai (san trong, han che, v.v.).

        Ngoai le:
            Khong phat ra ngoai le.
        """
        df_mr = self.gan_giai_doan_covid()
        san_trong = self._xac_dinh_san_trong_covid(df_mr)
        nam_dc = int(
            self.cau_hinh.get("moc_thoi_gian", {}).get("nam_dong_cua", 2020)
        )

        han_che_2020 = (
            (df_mr["season"] == nam_dc)
            & (~san_trong)
            & df_mr["attendance"].notna()
        )
        binh_thuong = (~san_trong) & (df_mr["season"] != nam_dc)
        occ = df_mr["ty_le_lap_day_cat_nguong"]
        nang_cao = self.cau_hinh.get("phan_tich_nang_cao", {})
        nguong_vang = float(nang_cao.get("nguong_lap_day_vang", 50.0))
        nguong_dong = float(nang_cao.get("nguong_lap_day_dong", 80.0))
        moc_vang = (
            str(int(nguong_vang)) if nguong_vang.is_integer() else f"{nguong_vang:g}"
        )
        moc_dong = (
            str(int(nguong_dong)) if nguong_dong.is_integer() else f"{nguong_dong:g}"
        )
        thu_tu_5_nguong = [
            "1_San_trong_COVID",
            "2_Han_che_2020",
            f"3_Vang_<{moc_vang}%",
            f"4_Trung_binh_{moc_vang}_{moc_dong}%",
            f"5_Dong_>={moc_dong}%",
        ]

        df_mr["che_do"] = np.select(
            [
                san_trong,
                han_che_2020,
                binh_thuong & occ.notna() & (occ < nguong_vang),
                binh_thuong & occ.notna() & (occ < nguong_dong),
                binh_thuong & occ.notna() & (occ >= nguong_dong),
            ],
            thu_tu_5_nguong,
            default="Khac",
        )
        hop_le = df_mr[df_mr["che_do"] != "Khac"]
        cot_ra = [
            "che_do",
            "so_tran",
            "khan_gia_tb",
            "ban_nha_tb",
            "ban_khach_tb",
            "diem_nha_tb",
            "diem_khach_tb",
            "home_advantage",
            "ty_le_thang_nha",
            "ty_le_thang_khach",
        ]
        if hop_le.empty:
            return pd.DataFrame(columns=cot_ra)

        cac_hang: list[dict[str, Any]] = []
        for che_do in thu_tu_5_nguong:
            nhom = hop_le[hop_le["che_do"] == che_do]
            if nhom.empty:
                continue
            kg = nhom["attendance"].dropna()
            thang_nha = (
                nhom["home_club_goals"] > nhom["away_club_goals"]
            ).mean() * 100.0
            thang_khach = (
                nhom["away_club_goals"] > nhom["home_club_goals"]
            ).mean() * 100.0
            cac_hang.append(
                {
                    "che_do": che_do,
                    "so_tran": int(len(nhom)),
                    "khan_gia_tb": (
                        round(float(kg.mean()), 1) if not kg.empty else np.nan
                    ),
                    "ban_nha_tb": round(float(nhom["home_club_goals"].mean()), 3),
                    "ban_khach_tb": round(float(nhom["away_club_goals"].mean()), 3),
                    "diem_nha_tb": round(float(nhom["home_points"].mean()), 3),
                    "diem_khach_tb": round(float(nhom["away_points"].mean()), 3),
                    "home_advantage": round(float(nhom["hieu_diem_nha"].mean()), 3),
                    "ty_le_thang_nha": round(float(thang_nha), 2),
                    "ty_le_thang_khach": round(float(thang_khach), 2),
                }
            )
        return pd.DataFrame(cac_hang, columns=cot_ra)

    @staticmethod
    def _so_thuc_an_toan(gia_tri: Any, mac_dinh: float = 0.0) -> float:
        """Chuyen gia tri so sang float an toan, tranh None hoac NaN trong JSON.

        Tham so:
            gia_tri: Gia tri dau vao co the la so, None hoac NaN.
            mac_dinh: Gia tri float du phong khi gia_tri thieu.

        Tra ve:
            Gia tri kieu float hop le.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        if gia_tri is None or pd.isna(gia_tri):
            return float(mac_dinh)
        return float(gia_tri)

    def _trich_khoa_ap_luc_khan_dai(self) -> dict[str, int | float]:
        """Trich xuat cac khoa phang ve cap dau co dinh va nguong khan gia.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            Tu dien phang gom 14 chi so ap luc khan dai dang int hoac float.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        cap = self.phan_tich_cap_dau_co_dinh()
        bang_nguong = self.tong_hop_nguong_khan_gia()
        theo_cd = {dong["che_do"]: dong for _, dong in bang_nguong.iterrows()}
        cd_trong = theo_cd.get("1_San_trong_COVID")
        cd_hc = theo_cd.get("2_Han_che_2020")

        return {
            "so_cap_dau_co_dinh": int(cap["so_cap_dau"]),
            "cap_dau_ha_truoc": float(cap["truoc_covid"]["home_advantage"]),
            "cap_dau_ha_san_trong": float(cap["san_trong"]["home_advantage"]),
            "cap_dau_ban_khach_truoc": float(cap["truoc_covid"]["ban_khach"]),
            "cap_dau_ban_khach_san_trong": float(cap["san_trong"]["ban_khach"]),
            "cap_dau_diem_khach_truoc": float(cap["truoc_covid"]["diem_khach"]),
            "cap_dau_diem_khach_san_trong": float(cap["san_trong"]["diem_khach"]),
            "so_tran_san_trong_covid": (
                int(cd_trong["so_tran"]) if cd_trong is not None else 0
            ),
            "ha_san_trong_covid": self._so_thuc_an_toan(
                cd_trong["home_advantage"] if cd_trong is not None else None
            ),
            "ban_khach_san_trong_covid": self._so_thuc_an_toan(
                cd_trong["ban_khach_tb"] if cd_trong is not None else None
            ),
            "so_tran_han_che_2020": (
                int(cd_hc["so_tran"]) if cd_hc is not None else 0
            ),
            "khan_gia_tb_han_che_2020": self._so_thuc_an_toan(
                cd_hc["khan_gia_tb"] if cd_hc is not None else None
            ),
            "ha_han_che_2020": self._so_thuc_an_toan(
                cd_hc["home_advantage"] if cd_hc is not None else None
            ),
            "ban_khach_han_che_2020": self._so_thuc_an_toan(
                cd_hc["ban_khach_tb"] if cd_hc is not None else None
            ),
        }

    def tom_tat_ket_qua(self) -> dict[str, object]:
        """Tong hop tu dien phang cac con so trong tam tra loi cau hoi nghien cuu.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            Tu dien phang (chi gom int, float, str; khong dict long hay None)
            de ghi vao ket_qua/tom_tat.json.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        bang_gd = self.tong_hop_theo(["giai_doan"])
        ha_gd = dict(zip(bang_gd["giai_doan"], bang_gd["home_advantage"]))
        ld_gd = dict(zip(bang_gd["giai_doan"], bang_gd["ty_le_lap_day_tb"]))

        bang_mua = self.tong_hop_theo(["season"])
        dong_thap = bang_mua.loc[bang_mua["ty_le_thang_nha"].idxmin()]

        nam_dong_cua = int(
            self.cau_hinh.get("moc_thoi_gian", {}).get("nam_dong_cua", 2020)
        )
        ty_le_nam_dong_cua: float | None = None
        if nam_dong_cua in set(self.df["season"]):
            df_dc = self[nam_dong_cua]
            thang_dc = (df_dc["home_club_goals"] > df_dc["away_club_goals"]).mean()
            ty_le_nam_dong_cua = round(float(thang_dc * 100.0), 2)

        # Fallback toi_thieu_tran=1 khi chay tren tap du lieu mau nho
        bang_clb = self.xep_hang_clb()
        if bang_clb.empty:
            bang_clb = self.xep_hang_clb(toi_thieu_tran=1)
        clb_top = str(bang_clb.iloc[0]["ten_clb"]) if not bang_clb.empty else ""
        ha_top = (
            float(bang_clb.iloc[0]["home_advantage"]) if not bang_clb.empty else 0.0
        )

        tuong_quan = self.tinh_tuong_quan_lap_day_va_diem()
        bat_thuong = self.kiem_tra_bat_thuong_lap_day()

        giai_giam_manh = ""
        if "competition_id" in self.df.columns:
            bang_cheo = self.bang_cheo_giai_dau_covid()
            if (
                "muc_giam_2020" in bang_cheo.columns
                and bang_cheo["muc_giam_2020"].notna().any()
            ):
                dong_giam = bang_cheo.loc[bang_cheo["muc_giam_2020"].idxmin()]
                giai_giam_manh = (
                    f"{dong_giam['competition_id']} "
                    f"({float(dong_giam['muc_giam_2020']):+.3f})"
                )

        bang_moi_giai = self.xep_hang_clb_theo_giai(top_moi_giai=1)
        if bang_moi_giai.empty:
            bang_moi_giai = self.xep_hang_clb_theo_giai(
                toi_thieu_tran=1, top_moi_giai=1
            )

        kq: dict[str, object] = {
            "tong_so_tran_phan_tich": int(len(self.df)),
            "ty_le_thang_nha_chung": float(self.ty_le_thang_san_nha_chung),
            "home_advantage_truoc_covid": self._so_thuc_an_toan(
                ha_gd.get("Truoc_COVID")
            ),
            "home_advantage_chuyen_tiep_2019": self._so_thuc_an_toan(
                ha_gd.get("Chuyen_tiep_2019")
            ),
            "home_advantage_gian_cach_2020": self._so_thuc_an_toan(
                ha_gd.get("Gian_cach_2020")
            ),
            "home_advantage_sau_covid": self._so_thuc_an_toan(
                ha_gd.get("Sau_COVID")
            ),
            "ty_le_lap_day_2019": self._so_thuc_an_toan(
                ld_gd.get("Chuyen_tiep_2019")
            ),
            "ty_le_lap_day_2020": self._so_thuc_an_toan(
                ld_gd.get("Gian_cach_2020")
            ),
            "ty_le_lap_day_sau_covid": self._so_thuc_an_toan(
                ld_gd.get("Sau_COVID")
            ),
            "giai_giam_manh_nhat_2020": giai_giam_manh,
            "mua_thang_nha_thap_nhat": int(dong_thap["season"]),
            "ty_le_thang_nha_mua_thap_nhat": float(dong_thap["ty_le_thang_nha"]),
            "clb_chenh_lech_cao_nhat": clb_top,
            "muc_chenh_lech_cao_nhat": ha_top,
            "tuong_quan_lap_day_r": float(tuong_quan["he_so_tuong_quan_r"]),
            "so_tran_co_khan_gia_hop_le": int(tuong_quan["so_tran_hop_le"]),
            "so_tran_lap_day_vuot_100": int(bat_thuong["so_tran_vuot_100"]),
            "ty_le_lap_day_max": float(bat_thuong["ty_le_lap_day_max"]),
        }

        if ty_le_nam_dong_cua is not None:
            kq["ty_le_thang_nha_nam_dong_cua"] = ty_le_nam_dong_cua

        for _, dong in bang_moi_giai.iterrows():
            ma_giai = str(dong["competition_id"]).strip().lower()
            if ma_giai:
                kq[f"top_1_{ma_giai}"] = (
                    f"{dong['ten_clb']} ({float(dong['home_advantage']):+.3f})"
                )

        kq.update(self._trich_khoa_ap_luc_khan_dai())

        if self._bo_lam_sach is not None:
            kq["so_tran_truoc_loc_dau_vao"] = int(
                len(self._bo_lam_sach)
                + self._bo_lam_sach.so_dong_ngoai_pham_vi
                + self._bo_lam_sach.so_dong_ngay_hong
                + self._bo_lam_sach.so_dong_thieu_ban_thang
                + self._bo_lam_sach.so_dong_trung
            )
            kq["so_tran_ngoai_pham_vi_da_loai"] = int(
                self._bo_lam_sach.so_dong_ngoai_pham_vi
            )
        return kq


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop 16 chi so loi the san nha va khan gia theo danh sach cot.

    Tham so:
        df: Bang du lieu da lam sach.
        theo: Danh sach ten cot dung de phan nhom (vi du ['giai_doan']).

    Tra ve:
        DataFrame moi, moi dong la mot nhom kem 16 chi so thong ke mo ta.

    Ngoai le:
        DuLieuRongError: Khi df truyen vao rong.
        ThieuCotError: Khi df thieu cot bat buoc hoac cot trong theo khong co.
    """
    return BoPhanTichLoiTheSanNha(df).tong_hop_theo(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra ve tu dien phang chua cac chi so trong tam tra loi cau hoi nghien cuu.

    Tham so:
        df: Bang du lieu da lam sach.

    Tra ve:
        Tu dien phang (chi gom int, float, str) phuc vu ghi ket_qua/tom_tat.json.

    Ngoai le:
        DuLieuRongError: Khi df truyen vao rong.
        ThieuCotError: Khi df thieu cot bat buoc phuc vu phan tich.
    """
    return BoPhanTichLoiTheSanNha(df).tom_tat_ket_qua()
