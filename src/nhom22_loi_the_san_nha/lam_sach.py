import re
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import lay_cau_hinh_he_thong
from .lop_co_so import(
    DuLieuRongError,
    ThieuCotError,
    DuLieuKhongHopLeError
)

class BoLamSachBongDa:
    """Lam sach va chuan hoa du lieu bong da"""
    def __init__(self, df:pd.DataFrame, cau_hinh : dict |None = None) -> None:
        """Khoi tao bo du lieu lam sach bong da
            Tham so:
                df : DataFrame du lieu tho
                cau_hinh : Dictionary chua cau hinh he thong
                    Neu la None thi su dung cau hinh mac dinh
            Tra ve: 
                None
            Ngoai le:
                CauHinhKhongHopLeError : Khi cau hinh khong hop le
        """

        self.df = df.copy()

        if cau_hinh is None:
            cau_hinh = lay_cau_hinh_he_thong()

        self.cau_hinh = cau_hinh
        chuan_hoa = self.cau_hinh["chuan_hoa_danh_muc"]
        self._regex_vong_dau = re.compile(chuan_hoa["mau_regex_vong_dau"])
        self._regex_tien_te = re.compile(chuan_hoa["mau_regex_tien_te"])
        self.so_o_kieu_sai = 0
        self.so_dong_trung = 0
        self.so_dong_ngoai_pham_vi = 0
        self.so_dong_thieu_ban_thang = 0
        self.so_dong_ngay_hong = 0

    def __len__(self) -> int :

        """ Tra ve so dong du lieu hien tai

        Tham so:
            Khong co tham so bo sung
        Tra ve:
            So dong cua DataFrame
        Ngoai le: 
            Khong co

        """
        return len(self.df)

    def __repr__(self) -> str:
        """ Tra ve thong tin cua bo lam sach
        Tham so:
            Khong co tham so bo sung
        Tra ve:
            Chuoi mo ta doi tuong
        Ngoai le:
            Khong co
        """
        return (
            f"BoLamSachBongDa ("
            f"so_dong = {len(self.df)},"
            f"so_cot = {len(self.df.columns)})"
        )

    def kiem_tra_dau_vao(self) -> None:
        """ Kiem tra tinh hop le cua du lieu dau vao
            Tham so:
                Khong co tham so bo sung
            Tra ve:
                None
            Ngoai le:
                DuLieuRongError : Khi DataFrame rong.
                ThieuCotError : Khi thieu cot bat buoc.
                DuLieuKhongHopLeError : Khi cot quan trong toan NaN
        """

        # 1. Kiem tra DataFrame rong
        if self.df.empty:
            raise DuLieuRongError("Du lieu dau vao rong.")
        
        # 2. Kiem tra cac cot bat buoc tu cau hinh
        cot_bat_buoc = self.cau_hinh["danh_sach_cot"]["tran_dau_bat_buoc"]
        cot_thieu = set(cot_bat_buoc) - set(self.df.columns)
        if cot_thieu :
            raise ThieuCotError(f"Thieu cot bat buoc {sorted(cot_thieu)}")
        
        # 3. Kiem tra cac cot quan trong toan NaN
        cot_quan_trong = ["home_club_goals","away_club_goals","attendance"]
        for cot in cot_quan_trong:
            if self.df[cot].isna().all():
                raise DuLieuKhongHopLeError(
                    f"Cot {cot} toan gia tri NaN"
                )

        # 4. Fallback khi thieu du lieu tu nguon thu hai 
        cot_nguon_2 = ["home_stadium_seats","home_net_transfer_record"] 
        for cot in cot_nguon_2:
            if cot not in self.df.columns:
                self.df[cot] = np.nan

    def chuan_hoa_danh_muc_va_loc(self,df:pd.DataFrame) -> pd.DataFrame:
        """ Loc pham vi de tai va chuan hoa vong dau
            Tham so:
                df : DataFrame du lieu tran dau
            Tra ve:
                DataFrame da loc va chuan hoa dong dau
            Ngoai le:
                KeyError : Khi thieu khoa cau hinh hoac cot du lieu

        """

        pham_vi = self.cau_hinh["pham_vi"]

        giai_dau = pham_vi["giai_dau"]
        mua_dau = pham_vi["mua_dau"]
        mua_cuoi = pham_vi["mua_cuoi"]

        # 1. Loc pham vi de tai
        dieu_kien = (df["competition_id"].isin(giai_dau) & df["season"].between(mua_dau,mua_cuoi))
        # 2. Dem so dong nam ngoai pham vi
        self.so_dong_ngoai_pham_vi = int((~dieu_kien).sum())
        df = df[dieu_kien].copy()
        # 3. Chuan hoa vong dau bang bieu thuc chinh quy da bien dich
        df["so_vong"] = (
            df["round"]
            .astype("string")
            .str.extract(self._regex_vong_dau, expand=False)
            .astype("Int64")
        )
        return df

    def _chuyen_tien_te(self, gia_tri: Any) -> float:
        """ Chuyen chuoi tien te sang don vi trieu EUR

            Tham so:
                gia_tri : Gia tri tien te can chuyen doi
            Tra ve:
                So thuc tinh theo trieu EUR hoac np.nan
            Ngoai le:
                Khong co voi chuoi sai dinh dang
        """

        if pd.isna(gia_tri):
            return np.nan

        gia_tri = str(gia_tri).strip()

        if gia_tri == "+-0":
            return 0.0

        ket_qua = self._regex_tien_te.fullmatch(gia_tri)

        if ket_qua is None :
            return np.nan

        dau,so,don_vi = ket_qua.groups()

        try : 
            so = float(so)
        except ValueError:
            return np.nan

        if dau == "-":
            so = -abs(so)

        if don_vi == "k":
            so = so / 1000
        elif don_vi != "m":
            so = so/1000000

        return so


    def chuan_hoa_kieu_du_lieu(self,df : pd.DataFrame) -> pd.DataFrame:
        """ Chuan hoa kieu du lieu ngay va tien te
        
            Tham so:
                df : DataFrame can chuan hoa.
            Tra ve:
                DataFrame da chuan hoa kieu du lieu.
            Ngoai le:
                KeyError : Khi thieu cot hoac khoa cau hinh.
        """

        df = df.copy()
        self.so_o_kieu_sai = 0

        # 1. Dem so o date can chuan hoa
        if not pd.api.types.is_datetime64_any_dtype(df["date"]):
            self.so_o_kieu_sai += int(df["date"].notna().sum())

        # 2. Dem so o tien te can chuan hoa
        self.so_o_kieu_sai += int(df["home_net_transfer_record"].notna().sum())

        # 3. Chuyen doi kieu du lieu date
        df["date"] = pd.to_datetime(df["date"],errors= "coerce").astype("datetime64[ns]")

        # 4. Dem va loai bo dong co ngay hong
        self.so_dong_ngay_hong = int(df["date"].isna().sum())
        df = df.dropna(subset = ["date"]).copy()

        # 5. Chuan hoa tien te
        if (
            "home_net_transfer_trieu_eur" not in df.columns
            or 
            df["home_net_transfer_record"].notna().any()
        ):
            df["home_net_transfer_trieu_eur"] = (
                df["home_net_transfer_record"]
                .apply(self._chuyen_tien_te)
                .astype("float64")
            )
        return df

    def xu_ly_thieu_va_trung(self, df:pd.DataFrame) -> pd.DataFrame:
        """ Xu ly du lieu thieu va ban ghi trung lap
            Tham so:
                df : dataFrame can lam sach
            Tra ve:
                DataFrame da xu ly du lieu thieu va trung lap
            Ngoai le:
                KeyError : Khi thieu cot can xu ly
        """

        df = df.copy()

        # 1. Dem so dong trung lap
        self.so_dong_trung = int(df["game_id"].duplicated().sum())
        # 2. Loai bo cac tran dau trung lap
        df = df.drop_duplicates(subset = ["game_id"], keep = "first")
        # 3. Kiem tra cac tran dau thieu ban thang
        thieu_ban_thang = ( df["home_club_goals"].isna() | df["away_club_goals"].isna())

        self.so_dong_thieu_ban_thang = int(thieu_ban_thang.sum())

        # 4. Loai bo cac tran dau thieu ban thang
        df = df[~thieu_ban_thang].copy()

        # 5.Giu nguyen attendance bi NaN
        return df


    def tao_cot_phan_tich(self, df:pd.DataFrame) -> pd.DataFrame:
        """ Tao cac cot phuc vu phan tich loi the san nha.
            Tham so:
                df : DataFrame da duoc lam sach
            Tra ve:
                DataFrame co cac cot phan tich bo sung
            Ngoai le:
                KeyError : Khi thieu cot can thiet 
        """

        df = df.copy()

        ban_nha = df["home_club_goals"]
        ban_khach = df["away_club_goals"]

        thang_nha = ban_nha > ban_khach
        hoa = ban_nha == ban_khach
        thua_nha = ban_nha < ban_khach

        # 1. Tinh diem doi nha
        df["home_points"] = np.select([thang_nha,hoa],[3,1],default=0)

        # 2. Tinh diem doi khach
        df["away_points"] = np.select([thua_nha,hoa],[3,1],default=0)

        # 3. Xac dinh ket qua doi nha
        df["ket_qua_nha"] = np.select(
            [thang_nha, hoa, thua_nha],
            ["Thang", "Hoa", "Thua"],
            default="Khong_xac_dinh",
        )
        # 4. Xac dinh trang thai khan gia
        df["trang_thai_khan_gia"] = np.where(df["attendance"].isna(),"Thieu_so_lieu","Co_so_lieu")

        return df
    

    def chuan_hoa_dau_ra(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa DataFrame cho ra 19 cot.

        Tham so:
            df: DataFrame da duoc lam sach.

        Tra ve:
            DataFrame gom 19 cot theo thu tu chuan.

        Ngoai le:
            ThieuCotError: Khi thieu cot dau ra.
        """

        danh_sach_cot = [
            "game_id",
            "competition_id",
            "season",
            "round",
            "so_vong",
            "date",
            "home_club_id",
            "home_club_name",
            "home_club_goals",
            "away_club_id",
            "away_club_name",
            "away_club_goals",
            "attendance",
            "home_stadium_seats",
            "home_net_transfer_trieu_eur",
            "home_points",
            "away_points",
            "ket_qua_nha",
            "trang_thai_khan_gia",
        ]

        cot_thieu = set(danh_sach_cot) - set(df.columns)

        if cot_thieu:
            raise ThieuCotError(
                f"Thieu cot dau ra: {sorted(cot_thieu)}"
            )

        return df[danh_sach_cot].reset_index(drop=True)

    def lam_sach(self) -> pd.DataFrame:
        """ Thuc hien toan bo quy trinh lam sach du lieu
            Tham so:
                Khong co tham so bo sung
            Tra ve:
                DataFrame sach gom 19 cot
            Ngoai le:
                DuLieuRongError : Khi du lieu rong
                ThieuCotError : Khi thieu cot bat buoc
                DuLieuKhongHopLeError : Khi du lieu khong hop le
        """

        # 1. Kiem tra du lieu dau vao
        self.kiem_tra_dau_vao()

        # 2. Loc pham vi va chuan hoa vong dau
        df = self.chuan_hoa_danh_muc_va_loc(self.df)

        # 3. Chuan hoa kieu du lieu
        df = self.chuan_hoa_kieu_du_lieu(df)

        # 4. Xu ly du lieu thieu va trung lap
        df = self.xu_ly_thieu_va_trung(df)

        if df.empty:
            raise DuLieuRongError("Khong con du lieu sau khi lam sach")

        # 5. Tao cac cot phan tich
        df = self.tao_cot_phan_tich(df)

        # 6. Chuan hoa ra 19 cot
        df = self.chuan_hoa_dau_ra(df)

        self.df = df

        return self.df.copy()

    def thong_ke_so_voi(self, sau: pd.DataFrame) -> dict[str, int]:
        """Thong ke doi chieu bang du lieu truoc (self.df) va sau khi lam sach.

        Tham so:
            sau: DataFrame sau khi lam sach.

        Tra ve:
            Dictionary gom 4 chi so thong ke lam sach.

        Ngoai le:
            ThieuCotError: Khi thieu cot can thong ke.
        """
        thong_ke = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }

        truoc = self.df
        if truoc.empty or sau.empty:
            return thong_ke

        cot_bat_buoc = {"game_id", "attendance", "date"}
        if not cot_bat_buoc.issubset(truoc.columns):
            raise ThieuCotError("Du lieu truoc lam sach thieu cot.")

        if "game_id" not in sau.columns:
            raise ThieuCotError("Du lieu sau lam sach thieu game_id.")

        ma_tran_dau = set(sau["game_id"])
        df = truoc[truoc["game_id"].isin(ma_tran_dau)].copy()

        thong_ke["ban_ghi_trung"] = int(df["game_id"].duplicated().sum())
        df = df.drop_duplicates(subset=["game_id"], keep="first")

        thong_ke["gia_tri_thieu"] = int(df["attendance"].isna().sum())

        if not pd.api.types.is_datetime64_any_dtype(df["date"]):
            thong_ke["kieu_sai"] += int(df["date"].notna().sum())

        if "home_net_transfer_record" in df.columns:
            thong_ke["kieu_sai"] += int(
                df["home_net_transfer_record"].notna().sum()
            )

        if "so_vong" in sau.columns:
            thong_ke["danh_muc_chuan_hoa"] = int(
                sau.loc[
                    sau["game_id"].isin(df["game_id"]),
                    "so_vong",
                ].notna().sum()
            )

        return thong_ke


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach du lieu bong da theo 19 cot.

    Tham so:
        df: DataFrame du lieu dau vao.

    Tra ve:
        DataFrame da duoc lam sach.

    Ngoai le:
        DuLieuRongError: Khi du lieu rong.
        ThieuCotError: Khi thieu cot bat buoc.
        DuLieuKhongHopLeError: Khi du lieu khong hop le.
    """
    return BoLamSachBongDa(df).lam_sach()

def hop_nhat_cau_lac_bo(
    df_games: pd.DataFrame,
    df_clubs: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Hop nhat du lieu tran dau va cau lac bo
        Tham so:
            df_games : du lieu tran dau
            df_clubs : du lieu cau lac bo
        Tra ve:
            DataFrame da ghep va dictionary thong ke lech khoa.
        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            DuLieuKhongHopLeError: Khi khoa CLB khong hop le hoac so dong sau ghep thay doi.
    """
    # 1. Kiem tra kieu du lieu dau vao
    if df_games.empty or df_clubs.empty:
        raise DuLieuRongError("Du lieu dau vao rong.")
    
    cot_games = {"home_club_id", "away_club_id"}
    cot_clubs = {
        "club_id",
        "name",
        "stadium_seats",
        "net_transfer_record",
    }

    if not cot_games.issubset(df_games.columns):
        raise ThieuCotError("Du lieu tran dau thieu cot.")

    if not cot_clubs.issubset(df_clubs.columns):
        raise ThieuCotError("Du lieu cau lac bo thieu cot.")

    if (
        df_clubs["club_id"].isna().any()
        or not df_clubs["club_id"].is_unique
    ):
        raise DuLieuKhongHopLeError("club_id khong hop le.")

    # 2. Kiem tra lech khoa bang set
    ma_clb = set(df_clubs["club_id"])

    lech_nha = ~df_games["home_club_id"].isin(ma_clb)
    lech_khach = ~df_games["away_club_id"].isin(ma_clb)
    lech_bat_ky = lech_nha | lech_khach

    ma_clb_le = (
        set(df_games["home_club_id"].dropna())
        | set(df_games["away_club_id"].dropna())
    ) - ma_clb

    thong_ke = {
        "lech_nha": int(lech_nha.sum()),
        "lech_khach": int(lech_khach.sum()),
        "lech_bat_ky": int(lech_bat_ky.sum()),
        "so_ma_clb_le": len(ma_clb_le),
    }

    # 3. Loai bo cac cot cu de tranh hau to _x, _y
    df = df_games.drop(
        columns=[
            "home_club_name",
            "away_club_name",
            "home_stadium_seats",
            "home_net_transfer_record",
        ],
        errors="ignore",
    ).copy()

    # 4. Tao bang tra cuu doi nha
    clubs_home = df_clubs[
        ["club_id", "name", "stadium_seats", "net_transfer_record"]
    ].rename(columns={
        "club_id": "home_club_id",
        "name": "home_club_name",
        "stadium_seats": "home_stadium_seats",
        "net_transfer_record": "home_net_transfer_record",
    })

    # 5. Tao bang tra cuu doi khach
    clubs_away = df_clubs[
        ["club_id", "name"]
    ].rename(columns={
        "club_id": "away_club_id",
        "name": "away_club_name",
    })

    # 6. Merge doi nha
    df = df.merge(
        clubs_home,
        on="home_club_id",
        how="left",
        validate="many_to_one",
        indicator="_khop_nha",
    )

    # 7. Merge doi khach
    df = df.merge(
        clubs_away,
        on="away_club_id",
        how="left",
        validate="many_to_one",
        indicator="_khop_khach",
    )

    # 8. Doi chieu thong ke lech khoa sau merge
    lech_nha_merge = df["_khop_nha"].eq("left_only")
    lech_khach_merge = df["_khop_khach"].eq("left_only")

    if (
        lech_nha_merge.sum() != thong_ke["lech_nha"]
        or lech_khach_merge.sum() != thong_ke["lech_khach"]
        or (lech_nha_merge | lech_khach_merge).sum()
        != thong_ke["lech_bat_ky"]
    ):
        raise DuLieuKhongHopLeError(
            "Thong ke lech khoa khong nhat quan."
        )

    # 9. Kiem tra so dong sau khi ghep
    if len(df) != len(df_games):
        raise DuLieuKhongHopLeError(
            "So dong thay doi sau khi ghep."
        )

    df = df.drop(columns=["_khop_nha", "_khop_khach"])

    return df, thong_ke


def thong_ke_lam_sach(
    truoc: pd.DataFrame,
    sau: pd.DataFrame,
) -> dict[str, int]:
    """Thong ke du lieu truoc va sau khi lam sach qua lop BoLamSachBongDa.

    Tham so:
        truoc: DataFrame truoc khi lam sach.
        sau: DataFrame sau khi lam sach.

    Tra ve:
        Dictionary gom 4 chi so thong ke lam sach.

    Ngoai le:
        ThieuCotError: Khi thieu cot can thong ke.
    """
    return BoLamSachBongDa(truoc).thong_ke_so_voi(sau)