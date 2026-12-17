"""Mo-dun phan tich tac dong khan gia, cap dau co dinh va bat thuong lap day."""

from typing import Any

import numpy as np
import pandas as pd


class BoPhanTichKhanGia:
    """Lop chuyen trach phan tich lap day khan dai, cap dau co dinh va nguong khan gia."""

    def __init__(self, df_mo_rong: pd.DataFrame, cau_hinh: dict[str, Any]) -> None:
        """Khoi tao bo phan tich khan gia tu bang du lieu da gan giai doan.

        Tham so:
            df_mo_rong: DataFrame da bo sung giai_doan, hieu_diem_nha va ty_le_lap_day.
            cau_hinh: Tu dien cau hinh he thong.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self.df = df_mo_rong
        self.cau_hinh = cau_hinh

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
        ty_le = self.df["ty_le_lap_day"].dropna()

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

    def tinh_tuong_quan_lap_day_va_diem(self) -> dict[str, float | int]:
        """Tinh he so tuong quan Pearson giua ty le lap day va hieu diem san nha.

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            Tu dien gom he_so_tuong_quan_r va so_tran_hop_le.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        hop_le = self.df.dropna(subset=["ty_le_lap_day", "hieu_diem_nha"])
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
        ngay_moc = str(nang_cao["ngay_bat_dau_dong_cua_2019"])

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
        df_mr = self.df.copy()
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
        """Tong hop chi so theo 5 che do khan dai (san trong, han che, binh thuong).

        Tham so:
            Khong co tham so ngoai self.

        Tra ve:
            DataFrame 10 cot thong ke theo che do khan dai.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        df_mr = self.df.copy()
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

    def trich_khoa_ap_luc_khan_dai(self) -> dict[str, int | float]:
        """Trich xuat 14 khoa phang ve cap dau co dinh va nguong khan gia.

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
