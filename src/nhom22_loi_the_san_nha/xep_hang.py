"""Mo-dun luu ho so va xep hang muc do phu thuoc san nha cua cac cau lac bo."""

from typing import Any

import pandas as pd

from .lop_co_so import DuLieuKhongHopLeError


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


class BoXepHangCauLacBo:
    """Lop chuyen trach xep hang CLB phu thuoc san nha chung va theo tung giai."""

    def __init__(self, df: pd.DataFrame, cau_hinh: dict[str, Any]) -> None:
        """Khoi tao bo xep hang CLB tu bang tran dau sach va cau hinh.

        Tham so:
            df: DataFrame tran dau da lam sach va kiem tra cot bat buoc.
            cau_hinh: Tu dien cau hinh he thong.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self.df = df
        self.cau_hinh = cau_hinh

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
