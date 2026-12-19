"""Truc quan hoa ket qua phan tich loi the san nha ra 5 tep anh PNG.

Mo-dun nay nap matplotlib theo co che tri hoan (lazy import) va cung cap lop
TrinhVeBieuDoBongDa cung ham ve_bieu_do de xuat 5 bieu do h1..h5.
"""

from pathlib import Path
from typing import Any
import pandas as pd

from .phan_tich import BoPhanTichLoiTheSanNha


# Bang mau chu ky Pitch & Cards (Bong da 60-30-10, than thien mu mau do-luc)
_MAU_NEN = "#FFFFFF"
_MAU_CHU_CHINH = "#1E293B"
_MAU_CHU_TRUC = "#334155"
_MAU_CHU_PHU = "#475569"
_MAU_XAM_COT = "#94A3B8"
_MAU_NAVY = "#146C43"
_MAU_XANH_SLATE = "#529975"
_MAU_XANH_NHAT = "#95C5AC"
_MAU_XANH_TUOI = "#059669"
_MAU_DO = "#D55E00"
_MAU_CAM = "#E69F00"
_MAU_NEN_COVID = "#FFF5F0"
_MAU_VIEN_COVID = "#F0B28C"
_MAU_VIEN_TRUC = "#94A3B8"
_MAU_LUOI = "#E2E8F0"
_CHU_KY_NHOM = "Nguồn: Transfermarkt (5 giải hàng đầu châu Âu) | Nhóm 22"

_TEN_GIAI_DAY_DU = {
    "ES1": "La Liga (ES1)",
    "FR1": "Ligue 1 (FR1)",
    "GB1": "Premier League (GB1)",
    "IT1": "Serie A (IT1)",
    "L1": "Bundesliga (L1)",
}


def _lay_pyplot() -> tuple[Any, Any]:
    """Nap matplotlib.pyplot voi backend Agg theo co che tri hoan (lazy import).

    Tham so:
        Khong co tham so.

    Tra ve:
        Cap (matplotlib.pyplot, matplotlib.patches.Patch) de ve anh ra tep.

    Ngoai le:
        Khong phat ra ngoai le.
    """
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib.patches import Patch
    import matplotlib.pyplot as plt

    return plt, Patch


class TrinhVeBieuDoBongDa:
    """Lop trinh bay bieu do dung Quan he chua voi BoPhanTichLoiTheSanNha."""

    def __init__(
        self,
        bo_phan_tich: BoPhanTichLoiTheSanNha,
        dpi: int | None = None,
    ) -> None:
        """Khoi tao trinh ve bieu do voi bo phan tich va cau hinh tu YAML.

        Tham so:
            bo_phan_tich: Doi tuong BoPhanTichLoiTheSanNha chua so lieu sach.
            dpi: Do phan giai anh PNG; neu None se doc tu cau_hinh.yaml.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le khi khoi tao.
        """
        self.bo_phan_tich = bo_phan_tich
        ch_bd = bo_phan_tich.cau_hinh.get("bieu_do", {})
        self.dpi = int(dpi if dpi is not None else ch_bd.get("dpi", 150))
        self.so_clb_hien_thi = int(ch_bd.get("so_clb_hien_thi", 10))
        self.top_noi_bat = int(ch_bd.get("top_noi_bat", 3))
        self.top_moi_giai = int(ch_bd.get("top_moi_giai", 5))

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta cau hinh cua trinh ve bieu do.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Chuoi tom tat dpi va cac nguong hien thi bieu do.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return (
            f"TrinhVeBieuDoBongDa(dpi={self.dpi}, "
            f"so_clb_hien_thi={self.so_clb_hien_thi}, "
            f"top_noi_bat={self.top_noi_bat}, "
            f"top_moi_giai={self.top_moi_giai})"
        )

    @staticmethod
    def _chuan_bi_thu_muc(thu_muc_ra: str | Path) -> Path:
        """Tao thu muc dich neu chua ton tai va tra ve Path chuan hoa.

        Tham so:
            thu_muc_ra: Duong dan thu muc luu cac tep PNG dau ra.

        Tra ve:
            Doi tuong Path tro toi thu muc dich da san sang ghi tep.

        Ngoai le:
            OSError: Khi khong the tao thu muc tai duong dan chi dinh.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return thu_muc

    @staticmethod
    def _dinh_dang_khung_truc(ax: Any, truc_luoi: str = "y") -> None:
        """Thiet lap nen trang sach, bo vien tren/phai va luoi manh cho khung ve.

        Tham so:
            ax: Doi tuong Axes cua matplotlib can dinh dang.
            truc_luoi: Huong duong luoi nen ('y', 'x', hoac 'both').

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        ax.set_facecolor(_MAU_NEN)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(_MAU_VIEN_TRUC)
        ax.spines["left"].set_linewidth(0.8)
        ax.spines["bottom"].set_color(_MAU_VIEN_TRUC)
        ax.spines["bottom"].set_linewidth(0.8)
        ax.tick_params(colors=_MAU_CHU_PHU, labelsize=9)
        ax.grid(
            axis=truc_luoi,
            linestyle="--",
            linewidth=0.6,
            color=_MAU_LUOI,
            alpha=0.9,
        )

    @staticmethod
    def _them_chu_ky(fig: Any, phu_chu: str = _CHU_KY_NHOM) -> None:
        """Ghi dong chu ky nguon du lieu dong bo o goc duoi phai bieu do.

        Tham so:
            fig: Doi tuong Figure cua matplotlib.
            phu_chu: Noi dung ghi chu ngan o chan trang bieu do.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        fig.text(
            0.99,
            0.012,
            phu_chu,
            ha="right",
            va="bottom",
            fontsize=7.8,
            color=_MAU_CHU_PHU,
            style="italic",
        )

    @staticmethod
    def _gan_nhan_diem_h1(
        ax: Any,
        mua: Any,
        ha: Any,
        tb_chung: float,
        y_min: float,
        vi_tri_day: int,
    ) -> None:
        """Gan nhan gia tri chong chong cheo cho cac diem tren bieu do h1.

        Tham so:
            ax: Doi tuong Axes cua matplotlib cho bieu do h1.
            mua: Mang nam mua giai tren truc hoanh.
            ha: Mang gia tri Home Advantage tren truc tung.
            tb_chung: Gia tri trung binh toan giai doan de tranh trung duong net dut.
            y_min: Can duoi truc tung hien tai.
            vi_tri_day: Chi so mua dat gia tri thap nhat de to noi bat.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        the_nen = dict(
            boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.85
        )
        for i, (x_v, y_v) in enumerate(zip(mua, ha)):
            la_day = y_v < tb_chung or (
                0 < i < len(ha) - 1 and y_v < ha[i - 1] and y_v < ha[i + 1]
            )
            lech_y = -17 if (la_day and y_v - y_min > 0.12) else 9
            mau_chu = _MAU_DO if i == vi_tri_day else _MAU_NAVY
            ax.annotate(
                f"{y_v:.3f}",
                (x_v, y_v),
                textcoords="offset points",
                xytext=(0, lech_y),
                ha="center",
                fontsize=8.2,
                fontweight="bold" if i == vi_tri_day else "normal",
                color=mau_chu,
                bbox=the_nen,
                zorder=6,
            )

    def ve_xu_huong_mua_giai(self, thu_muc_ra: str | Path) -> Path:
        """Ve bieu do duong bien dong Home Advantage qua cac mua giai (h1).

        Tham so:
            thu_muc_ra: Duong dan thu muc luu tep PNG dau ra.

        Tra ve:
            Duong dan Path toi tep h1_bien_dong_loi_the_san_nha.png.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        thu_muc = self._chuan_bi_thu_muc(thu_muc_ra)
        bang_mua = self.bo_phan_tich.tong_hop_theo(["season"])
        moc = self.bo_phan_tich.cau_hinh.get("moc_thoi_gian", {})
        nam_ct = float(moc.get("nam_chuyen_tiep", 2019))
        nam_dc = float(moc.get("nam_dong_cua", 2020))

        mua = bang_mua["season"].to_numpy()
        ha = bang_mua["home_advantage"].to_numpy(dtype=float)
        tb_chung = float(ha.mean())
        y_min = min(0.0, float(ha.min()) - 0.16)
        y_max = max(float(ha.max()) * 1.28, 0.72)

        plt, _ = _lay_pyplot()
        fig, ax = plt.subplots(figsize=(10.6, 5.5))
        fig.patch.set_facecolor("white")
        self._dinh_dang_khung_truc(ax, "y")

        ax.axvspan(
            nam_ct - 0.5,
            nam_dc + 0.5,
            color=_MAU_NEN_COVID,
            alpha=0.95,
            zorder=1,
            label=f"Giai đoạn COVID-19 ({int(nam_ct)}-{int(nam_dc)})",
        )
        for bien in (nam_ct - 0.5, nam_dc + 0.5):
            ax.axvline(
                bien, color=_MAU_VIEN_COVID, linestyle="--", linewidth=0.9, zorder=1
            )
        ax.fill_between(
            mua, max(0.0, y_min), ha, color=_MAU_NAVY, alpha=0.06, zorder=2
        )
        ax.axhline(
            tb_chung, linestyle="--", color=_MAU_CHU_PHU, linewidth=1.3, zorder=3,
            label=f"Trung bình 12 mùa ({tb_chung:.3f} điểm/trận)",
        )
        ax.plot(
            mua,
            ha,
            marker="o",
            markersize=7.2,
            markerfacecolor="white",
            markeredgecolor=_MAU_NAVY,
            markeredgewidth=2.1,
            linewidth=2.4,
            color=_MAU_NAVY,
            zorder=4,
            label="Home Advantage (Điểm nhà - Điểm khách)",
        )
        vi_tri_day = int(ha.argmin())
        ax.scatter(
            [mua[vi_tri_day]], [ha[vi_tri_day]], s=95, color=_MAU_DO, zorder=5,
            label=f"Đáy mùa {int(mua[vi_tri_day])} ({ha[vi_tri_day]:.3f})",
        )
        self._gan_nhan_diem_h1(ax, mua, ha, tb_chung, y_min, vi_tri_day)

        if y_min < 0:
            ax.axhline(0.0, color=_MAU_VIEN_TRUC, linewidth=0.9)
        ax.set_title(
            "Biến động Lợi thế Sân nhà (Home Advantage) theo Mùa giải",
            fontsize=13, fontweight="bold", color=_MAU_CHU_CHINH, pad=12,
        )
        ax.set_xlabel("Mùa giải (năm bắt đầu)", fontsize=10, color=_MAU_CHU_TRUC)
        ax.set_ylabel(
            "Chênh lệch điểm sân nhà - khách (điểm/trận)",
            fontsize=10,
            color=_MAU_CHU_TRUC,
        )
        ax.set_ylim(bottom=y_min, top=y_max)
        ax.set_xticks(mua)
        ax.legend(
            loc="upper right",
            fontsize=8.4,
            facecolor="white",
            edgecolor=_MAU_LUOI,
            framealpha=0.95,
        )
        self._them_chu_ky(fig)
        fig.tight_layout(rect=[0.0, 0.03, 1.0, 1.0])

        tep_ra = thu_muc / "h1_bien_dong_loi_the_san_nha.png"
        fig.savefig(tep_ra, dpi=self.dpi, facecolor="white")
        plt.close(fig)
        return tep_ra

    @staticmethod
    def _gan_nhan_h2(ax: Any, bars: Any, top_n: pd.DataFrame, k_noi_bat: int) -> None:
        """Gan nhan so lieu ben phai cot va in dam Top CLB noi bat tren h2.

        Tham so:
            ax: Doi tuong Axes cua matplotlib cho bieu do h2.
            bars: Tap BarContainer tra ve tu ax.barh().
            top_n: DataFrame danh sach Top CLB da sap xep nguoc de ve.
            k_noi_bat: So CLB noi bat can to mau do va in dam.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        n_bars = len(top_n)
        for idx, (bar, ha_val, n_tran) in enumerate(
            zip(bars, top_n["home_advantage"], top_n["so_tran"])
        ):
            la_noi_bat = idx >= n_bars - k_noi_bat
            ax.text(
                max(bar.get_width(), 0.0) + 0.016,
                bar.get_y() + bar.get_height() / 2,
                f"{ha_val:+.3f} ({n_tran} trận)",
                va="center",
                fontsize=8.6,
                fontweight="bold" if la_noi_bat else "normal",
                color=_MAU_XANH_TUOI if la_noi_bat else _MAU_CHU_PHU,
            )
        for idx, nhan in enumerate(ax.get_yticklabels()):
            if idx >= n_bars - k_noi_bat:
                nhan.set_fontweight("bold")
                nhan.set_color(_MAU_CHU_CHINH)
            else:
                nhan.set_color(_MAU_CHU_PHU)

    def ve_top_clb_chenh_lech(self, thu_muc_ra: str | Path) -> Path:
        """Ve bieu do cot ngang Top CLB chenh lech cao nhat voi chu giai 2 mau (h2).

        Tham so:
            thu_muc_ra: Duong dan thu muc luu tep PNG dau ra.

        Tra ve:
            Duong dan Path toi tep h2_top_clb_chenh_lech.png.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        thu_muc = self._chuan_bi_thu_muc(thu_muc_ra)
        bang_clb = self.bo_phan_tich.xep_hang_clb()
        nguong_hien = int(self.bo_phan_tich.cau_hinh.get("pham_vi", {}).get("toi_thieu_tran", 100))
        if bang_clb.empty:
            bang_clb = self.bo_phan_tich.xep_hang_clb(toi_thieu_tran=1)
            nguong_hien = 1

        top_n = bang_clb.head(self.so_clb_hien_thi).iloc[::-1]
        n_bars = len(top_n)
        k_noi_bat = min(self.top_noi_bat, n_bars)
        mau_cot = [
            _MAU_XANH_TUOI if i >= n_bars - k_noi_bat else _MAU_XAM_COT
            for i in range(n_bars)
        ]
        df_goc = self.bo_phan_tich.df
        tb_chung = float((df_goc["home_points"] - df_goc["away_points"]).mean())

        plt, Patch = _lay_pyplot()
        fig, ax = plt.subplots(figsize=(10.6, 5.8))
        fig.patch.set_facecolor("white")
        self._dinh_dang_khung_truc(ax, "x")

        nhan_y = [
            f"#{n_bars - i}  {d['ten_clb']} ({d['competition_id']})"
            if d.get("competition_id")
            else f"#{n_bars - i}  {d['ten_clb']}"
            for i, (_, d) in enumerate(top_n.iterrows())
        ]
        bars = ax.barh(
            nhan_y,
            top_n["home_advantage"],
            color=mau_cot,
            height=0.66,
            edgecolor="white",
            linewidth=0.9,
            zorder=3,
        )
        duong_tb = ax.axvline(
            tb_chung,
            linestyle="--",
            color="#64748B",
            linewidth=1.4,
            zorder=4,
            label=f"TB toàn giải ({tb_chung:+.3f})",
        )
        self._gan_nhan_h2(ax, bars, top_n, k_noi_bat)

        ax.set_xlabel(
            "Chênh lệch điểm sân nhà - sân khách (điểm/trận)",
            fontsize=10,
            color=_MAU_CHU_TRUC,
        )
        ax.set_ylabel("Câu lạc bộ", fontsize=10, color=_MAU_CHU_TRUC)
        min_x = float(top_n["home_advantage"].min()) if not top_n.empty else 0.0
        max_x = float(top_n["home_advantage"].max()) if not top_n.empty else 1.0
        x_left = min(0.0, min_x * 1.15)
        if x_left < 0:
            ax.axvline(0.0, color=_MAU_VIEN_TRUC, linewidth=0.9)
        ax.set_xlim(left=x_left, right=max(max_x * 1.30, 1.0))

        chu_giai = [
            Patch(facecolor=_MAU_XANH_TUOI, label=f"Top {k_noi_bat} CLB phụ thuộc nhất"),
            Patch(facecolor=_MAU_XAM_COT, label="Các CLB còn lại trong Top"),
            duong_tb,
        ]
        fig.suptitle(
            f"Top {n_bars} CLB có Lợi thế Sân nhà lớn nhất (tối thiểu {nguong_hien} trận)",
            fontsize=13,
            fontweight="bold",
            color=_MAU_CHU_CHINH,
            y=0.97,
        )
        fig.legend(
            handles=chu_giai,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.915),
            ncol=3,
            frameon=False,
            fontsize=8.6,
        )
        self._them_chu_ky(fig)
        fig.tight_layout(rect=[0.0, 0.03, 1.0, 0.86])

        tep_ra = thu_muc / "h2_top_clb_chenh_lech.png"
        fig.savefig(tep_ra, dpi=self.dpi, facecolor="white")
        plt.close(fig)
        return tep_ra

    @staticmethod
    def _ve_hai_khung_h3(
        ax1: Any,
        ax2: Any,
        bang_gd: pd.DataFrame,
        nhan_x: list[str],
        mau_cot: list[str],
    ) -> None:
        """Ve 2 subplot cho bieu do h3 (Home Advantage va Ty le lap day 4 giai doan).

        Tham so:
            ax1: Khung con ben trai ve Home Advantage.
            ax2: Khung con ben phai ve ty le lap day khan dai.
            bang_gd: DataFrame ket qua tong hop theo giai_doan.
            nhan_x: Danh sach nhan truc X cho 4 giai doan.
            mau_cot: Danh sach ma mau tuong ung voi 4 giai doan.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        ha_vals = bang_gd["home_advantage"]
        bars1 = ax1.bar(
            nhan_x, ha_vals, color=mau_cot, width=0.56, edgecolor="white", linewidth=1.1
        )
        ha_truoc_s = bang_gd.loc[bang_gd["giai_doan"] == "Truoc_COVID", "home_advantage"]
        ha_truoc = float(ha_truoc_s.iloc[0]) if not ha_truoc_s.empty else 0.0
        for gd, bar, val in zip(bang_gd["giai_doan"], bars1, ha_vals):
            cao = float(bar.get_height())
            nhan_ha = f"{val:.3f}"
            if str(gd) == "Gian_cach_2020" and ha_truoc > 0:
                pct = ((float(val) - ha_truoc) / ha_truoc) * 100.0
                nhan_ha = f"{val:.3f}\n({pct:+.1f}%)"
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                cao + 0.015 if cao >= 0 else cao - 0.08,
                nhan_ha,
                ha="center",
                fontsize=8.6,
                fontweight="bold" if str(gd) == "Gian_cach_2020" else "normal",
                color=_MAU_DO if str(gd) == "Gian_cach_2020" else _MAU_CHU_TRUC,
            )
        if ha_truoc > 0:
            ax1.axhline(
                ha_truoc,
                color=_MAU_NAVY,
                linestyle="--",
                linewidth=1.1,
                label=f"Mốc Trước COVID ({ha_truoc:.3f})",
            )
            ax1.legend(loc="upper right", fontsize=8.2, facecolor="white")
        y1_min = min(0.0, float(ha_vals.min()) * 1.35)
        if y1_min < 0:
            ax1.axhline(0.0, color=_MAU_VIEN_TRUC, linewidth=0.9)
        ax1.set_title(
            "Lợi thế sân nhà qua 4 giai đoạn", fontsize=11, fontweight="bold", color=_MAU_CHU_CHINH
        )
        ax1.set_xlabel("Giai đoạn", fontsize=9.5, color=_MAU_CHU_TRUC)
        ax1.set_ylabel("Chênh lệch điểm (điểm/trận)", fontsize=9.5, color=_MAU_CHU_TRUC)
        ax1.set_ylim(y1_min, max(float(ha_vals.max()) * 1.28, 0.65))

        gia_tri_ld = bang_gd["ty_le_lap_day_tb"].fillna(0.0)
        bars2 = ax2.bar(
            nhan_x, gia_tri_ld, color=mau_cot, width=0.56, edgecolor="white", linewidth=1.1
        )
        for gd, bar, val, n_co, n_tong in zip(
            bang_gd["giai_doan"],
            bars2,
            gia_tri_ld,
            bang_gd["so_tran_co_khan_gia"],
            bang_gd["so_tran"],
        ):
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 1.8,
                f"{val:.1f}%\n(n={n_co}/{n_tong})",
                ha="center",
                fontsize=8.2,
                fontweight="bold" if str(gd) == "Gian_cach_2020" else "normal",
                color=_MAU_DO if str(gd) == "Gian_cach_2020" else _MAU_CHU_TRUC,
            )
        ax2.axhline(
            100.0, color="#64748B", linestyle="--", linewidth=1.0, label="Mức 100% sức chứa"
        )
        ax2.legend(loc="upper right", fontsize=8.2, facecolor="white")
        ax2.set_title(
            "Tỷ lệ lấp đầy khán đài (tách 2019 & 2020)",
            fontsize=11,
            fontweight="bold",
            color=_MAU_CHU_CHINH,
        )
        ax2.set_xlabel("Giai đoạn", fontsize=9.5, color=_MAU_CHU_TRUC)
        ax2.set_ylabel("Tỷ lệ lấp đầy sân (% sức chứa)", fontsize=9.5, color=_MAU_CHU_TRUC)
        ax2.set_ylim(0, max(float(gia_tri_ld.max()) * 1.28, 114.0))

    def ve_lap_day_va_loi_the(self, thu_muc_ra: str | Path) -> Path:
        """Ve hai subplot tach rieng cho 4 giai doan COVID (tach 2019 vs 2020) (h3).

        Tham so:
            thu_muc_ra: Duong dan thu muc luu tep PNG dau ra.

        Tra ve:
            Duong dan Path toi tep h3_lap_day_khan_dai_covid.png.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        thu_muc = self._chuan_bi_thu_muc(thu_muc_ra)
        bang_gd = self.bo_phan_tich.tong_hop_theo(["giai_doan"])
        pham_vi = self.bo_phan_tich.cau_hinh.get("pham_vi", {})
        moc = self.bo_phan_tich.cau_hinh.get("moc_thoi_gian", {})
        nam_ct = int(moc.get("nam_chuyen_tiep", 2019))
        nam_dc = int(moc.get("nam_dong_cua", 2020))
        mua_dau = int(pham_vi.get("mua_dau", 2014))
        tc_den = int(moc.get("truoc_covid_den", 2018))
        sc_tu = int(moc.get("sau_covid_tu", 2021))
        mua_cuoi = int(pham_vi.get("mua_cuoi", 2025))
        ten_dep = {
            "Truoc_COVID": f"Trước COVID\n({mua_dau}-{tc_den})",
            "Chuyen_tiep_2019": f"Chuyển tiếp\n({nam_ct})",
            "Gian_cach_2020": f"Đóng cửa\n({nam_dc})",
            "Sau_COVID": f"Sau COVID\n({sc_tu}-{mua_cuoi})",
        }
        nhan_x = [ten_dep.get(str(g), str(g)) for g in bang_gd["giai_doan"]]
        mau_map = {
            "Truoc_COVID": _MAU_NAVY,
            "Chuyen_tiep_2019": _MAU_CAM,
            "Gian_cach_2020": _MAU_DO,
            "Sau_COVID": _MAU_XANH_SLATE,
        }
        mau_cot = [mau_map.get(str(g), _MAU_CHU_PHU) for g in bang_gd["giai_doan"]]

        plt, Patch = _lay_pyplot()
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.5))
        fig.patch.set_facecolor("white")
        self._dinh_dang_khung_truc(ax1, "y")
        self._dinh_dang_khung_truc(ax2, "y")
        self._ve_hai_khung_h3(ax1, ax2, bang_gd, nhan_x, mau_cot)

        chu_giai_gd = [
            Patch(facecolor=_MAU_NAVY, label="Trước COVID"),
            Patch(facecolor=_MAU_CAM, label=f"Chuyển tiếp ({nam_ct})"),
            Patch(facecolor=_MAU_DO, label=f"Đóng cửa ({nam_dc})"),
            Patch(facecolor=_MAU_XANH_SLATE, label="Sau COVID"),
        ]
        fig.suptitle(
            "Biến động Lợi thế Sân nhà & Lấp đầy Khán đài (Tách 2019 vs 2020)",
            fontsize=13,
            fontweight="bold",
            color=_MAU_CHU_CHINH,
            y=0.97,
        )
        fig.legend(
            handles=chu_giai_gd,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.915),
            ncol=4,
            frameon=False,
            fontsize=9.0,
        )
        self._them_chu_ky(fig)
        fig.tight_layout(rect=[0.0, 0.03, 1.0, 0.86])

        tep_ra = thu_muc / "h3_lap_day_khan_dai_covid.png"
        fig.savefig(tep_ra, dpi=self.dpi, facecolor="white")
        plt.close(fig)
        return tep_ra

    @staticmethod
    def _ve_the_tom_tat_h4(
        ax: Any,
        bang_giai: pd.DataFrame,
        patch_cls: Any,
        top_moi_giai: int,
    ) -> None:
        """Ve o chu giai va bang tom tat CLB dan dau moi giai tai o thu 6 cua h4.

        Tham so:
            ax: Doi tuong Axes cho o cuoi cung (index 5) trong luoi 2x3.
            bang_giai: Bang ket qua tu xep_hang_clb_theo_giai().
            patch_cls: Lop matplotlib.patches.Patch de tao chu giai mau.
            top_moi_giai: So luong CLB top moi giai dang hien thi.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        ax.axis("off")
        chu_giai = [
            patch_cls(facecolor=_MAU_XANH_TUOI, label="Dẫn đầu mỗi giải (#1)"),
            patch_cls(
                facecolor=_MAU_XAM_COT,
                label=f"Các CLB còn lại trong Top {top_moi_giai}",
            ),
        ]
        ax.legend(
            handles=chu_giai,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.96),
            frameon=True,
            facecolor=_MAU_NEN,
            edgecolor=_MAU_LUOI,
            fontsize=9.4,
            title="Chú giải Top CLB từng giải",
            title_fontsize=9.8,
        )
        top_1 = bang_giai[bang_giai["hang_trong_giai"] == 1]
        dong_tom_tat = ["CLB phụ thuộc sân nhà nhất (#1):"]
        for _, d in top_1.iterrows():
            dong_tom_tat.append(
                f"• {d['competition_id']}: {d['ten_clb']} ({d['home_advantage']:+.3f})"
            )
        ax.text(
            0.5,
            0.34,
            "\n".join(dong_tom_tat),
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=8.8,
            color=_MAU_CHU_TRUC,
            linespacing=1.45,
            bbox=dict(
                boxstyle="round,pad=0.55",
                facecolor=_MAU_NEN,
                edgecolor=_MAU_LUOI,
                linewidth=0.9,
            ),
        )

    def ve_top_clb_moi_giai(self, thu_muc_ra: str | Path) -> Path:
        """Ve Top CLB phu thuoc san nha nhat cho tung giai trong 5 giai dau (h4).

        Tham so:
            thu_muc_ra: Duong dan thu muc luu tep PNG dau ra.

        Tra ve:
            Duong dan Path toi tep h4_top5_clb_moi_giai.png.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        thu_muc = self._chuan_bi_thu_muc(thu_muc_ra)
        bang_giai = self.bo_phan_tich.xep_hang_clb_theo_giai()
        nguong_hien = int(
            self.bo_phan_tich.cau_hinh.get("pham_vi", {}).get("toi_thieu_tran", 100)
        )
        if bang_giai.empty:
            bang_giai = self.bo_phan_tich.xep_hang_clb_theo_giai(toi_thieu_tran=1)
            nguong_hien = 1

        ds_giai = sorted(bang_giai["competition_id"].unique().tolist())
        plt, Patch = _lay_pyplot()
        fig, axes = plt.subplots(2, 3, figsize=(14.4, 8.4))
        fig.patch.set_facecolor("white")
        o_ve = axes.ravel()
        max_ha = (
            float(bang_giai["home_advantage"].max()) if not bang_giai.empty else 1.0
        )
        gioi_han_x = max(max_ha * 1.72, 1.48)

        for idx, ax in enumerate(o_ve):
            if idx >= len(ds_giai):
                if idx == 5:
                    self._ve_the_tom_tat_h4(ax, bang_giai, Patch, self.top_moi_giai)
                else:
                    ax.axis("off")
                continue

            self._dinh_dang_khung_truc(ax, "x")
            ma_giai = ds_giai[idx]
            sub = bang_giai[bang_giai["competition_id"] == ma_giai].iloc[::-1]
            mau = [
                _MAU_XANH_TUOI if i == len(sub) - 1 else _MAU_XAM_COT
                for i in range(len(sub))
            ]
            nhan_clb = [
                f"#{int(h)} {ten}"
                for h, ten in zip(sub["hang_trong_giai"], sub["ten_clb"])
            ]
            bars = ax.barh(
                nhan_clb,
                sub["home_advantage"],
                color=mau,
                height=0.64,
                edgecolor="white",
                linewidth=0.8,
            )
            for i, (bar, val, n_tr) in enumerate(
                zip(bars, sub["home_advantage"], sub["so_tran"])
            ):
                x_txt = max(bar.get_width(), 0.0) + 0.02
                la_top1 = i == len(sub) - 1
                ax.text(
                    x_txt,
                    bar.get_y() + bar.get_height() / 2,
                    f"{val:+.3f} ({n_tr})",
                    va="center",
                    fontsize=8.2,
                    fontweight="bold" if la_top1 else "normal",
                    color=_MAU_XANH_TUOI if la_top1 else _MAU_CHU_PHU,
                )
            for i, nhan in enumerate(ax.get_yticklabels()):
                if i == len(sub) - 1:
                    nhan.set_fontweight("bold")
                    nhan.set_color(_MAU_CHU_CHINH)
                else:
                    nhan.set_color(_MAU_CHU_PHU)
            tieu_de = _TEN_GIAI_DAY_DU.get(str(ma_giai), f"Giải {ma_giai}")
            ax.set_title(tieu_de, fontsize=11, fontweight="bold", color=_MAU_CHU_CHINH)
            x_trai = min(float(sub["home_advantage"].min()) * 1.2, 0.0)
            ax.set_xlim(x_trai, gioi_han_x)
            ax.axvline(0.0, color=_MAU_VIEN_TRUC, linewidth=0.9, linestyle="--")
            ax.set_xlabel("Home Advantage (điểm/trận)", fontsize=8.5, color=_MAU_CHU_TRUC)
            ax.set_ylabel("Câu lạc bộ", fontsize=8.5, color=_MAU_CHU_TRUC)

        fig.suptitle(
            f"Top {self.top_moi_giai} CLB phụ thuộc Sân nhà nhất theo từng Giải "
            f"(>= {nguong_hien} trận)",
            fontsize=13.5,
            fontweight="bold",
            color=_MAU_CHU_CHINH,
            y=0.97,
        )
        self._them_chu_ky(fig)
        fig.tight_layout(rect=[0.0, 0.03, 1.0, 0.94])

        tep_ra = thu_muc / "h4_top5_clb_moi_giai.png"
        fig.savefig(tep_ra, dpi=self.dpi, facecolor="white")
        plt.close(fig)
        return tep_ra

    @staticmethod
    def _ve_khung_cap_dau_co_dinh(ax: Any, cap: dict[str, Any]) -> None:
        """Ve khung trai cua bieu do h5 so sanh cung cap dau truoc va trong COVID.

        Tham so:
            ax: Doi tuong Axes cua matplotlib cho khung con ben trai.
            cap: Tu dien ket qua tu phan_tich_cap_dau_co_dinh().

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        nhom_x = ["Điểm TB\nĐội nhà", "Điểm TB\nĐội khách", "Home Advantage\n(Nhà - Khách)"]
        truoc_vals = [
            cap["truoc_covid"]["diem_nha"],
            cap["truoc_covid"]["diem_khach"],
            cap["truoc_covid"]["home_advantage"],
        ]
        trong_vals = [
            cap["san_trong"]["diem_nha"],
            cap["san_trong"]["diem_khach"],
            cap["san_trong"]["home_advantage"],
        ]
        x1, rong = [0.0, 1.0, 2.0], 0.33
        b1 = ax.bar(
            [v - rong / 2 for v in x1],
            truoc_vals,
            width=rong,
            color=_MAU_NAVY,
            edgecolor="white",
            linewidth=1.0,
            label="Có khán giả (Trước COVID)",
        )
        b2 = ax.bar(
            [v + rong / 2 for v in x1],
            trong_vals,
            width=rong,
            color=_MAU_DO,
            edgecolor="white",
            linewidth=1.0,
            label="Sân trống (Đóng cửa COVID)",
        )
        for bar in list(b1) + list(b2):
            cao = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                cao + 0.035 if cao >= 0 else cao - 0.14,
                f"{cao:.3f}",
                ha="center",
                va="bottom",
                fontsize=8.4,
                color=_MAU_CHU_TRUC,
            )

        max_y1 = max([abs(v) for v in truoc_vals + trong_vals] + [1.2])
        min_y1 = min(truoc_vals + trong_vals + [0.0])
        for xi, v_tr, v_trong in zip(x1, truoc_vals, trong_vals):
            delta = float(v_trong) - float(v_tr)
            dinh = max(float(v_tr), float(v_trong), 0.0)
            mau_d = _MAU_NAVY if delta > 0 and xi == 1.0 else _MAU_DO
            ax.text(
                xi,
                dinh + max_y1 * 0.11,
                f"Δ {delta:+.3f}",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="bold",
                color=mau_d,
                bbox=dict(
                    boxstyle="round,pad=0.22", facecolor="white", edgecolor=mau_d, linewidth=0.8
                ),
            )

        ax.set_ylim(min(0.0, min_y1 * 1.28), max_y1 * 1.42)
        ax.set_xticks(x1)
        ax.set_xticklabels(nhom_x, fontsize=9)
        ax.set_xlabel("Chỉ số so sánh cùng cặp đấu", fontsize=9.5, color=_MAU_CHU_TRUC)
        ax.set_ylabel("Điểm trung bình mỗi trận (điểm/trận)", fontsize=9.5, color=_MAU_CHU_TRUC)
        so_cap_fmt = f"{int(cap['so_cap_dau']):,}".replace(",", ".")
        ax.set_title(
            f"Cùng {so_cap_fmt} cặp đấu (A tiếp B tại sân A)\n"
            f"Bàn thắng: Nhà {cap['truoc_covid']['ban_nha']:.3f} -> "
            f"{cap['san_trong']['ban_nha']:.3f} | "
            f"Khách {cap['truoc_covid']['ban_khach']:.3f} -> "
            f"{cap['san_trong']['ban_khach']:.3f}",
            fontsize=10.2,
            fontweight="bold",
            color=_MAU_CHU_CHINH,
        )
        ax.axhline(0.0, color=_MAU_VIEN_TRUC, linewidth=0.9)
        ax.legend(
            loc="upper right",
            fontsize=8.3,
            facecolor="white",
            edgecolor=_MAU_LUOI,
            framealpha=0.95,
        )

    @staticmethod
    def _ve_khung_nguong_khan_gia(
        ax: Any,
        nguong: pd.DataFrame,
        patch_cls: Any,
        cau_hinh: dict[str, Any],
    ) -> None:
        """Ve khung phai cua bieu do h5 theo 5 che do mat do khan gia.

        Tham so:
            ax: Doi tuong Axes cua matplotlib cho khung con ben phai.
            nguong: Bang ket qua tu tong_hop_nguong_khan_gia().
            patch_cls: Lop matplotlib.patches.Patch de tao chu giai mau.
            cau_hinh: Tu dien cau hinh chua nguong_lap_day_vang va dong.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        nang_cao = cau_hinh.get("phan_tich_nang_cao", {})
        nam_dc = int(cau_hinh.get("moc_thoi_gian", {}).get("nam_dong_cua", 2020))
        nguong_vang = float(nang_cao.get("nguong_lap_day_vang", 50.0))
        nguong_dong = float(nang_cao.get("nguong_lap_day_dong", 80.0))
        moc_vang = str(int(nguong_vang)) if nguong_vang.is_integer() else f"{nguong_vang:g}"
        moc_dong = str(int(nguong_dong)) if nguong_dong.is_integer() else f"{nguong_dong:g}"
        khoa_v = f"3_Vang_<{moc_vang}%"
        khoa_tb = f"4_Trung_binh_{moc_vang}_{moc_dong}%"
        khoa_d = f"5_Dong_>={moc_dong}%"

        nhan_dep = {
            "1_San_trong_COVID": "Sân trống\n(COVID)",
            "2_Han_che_2020": f"Hạn chế\n({nam_dc})",
            khoa_v: f"Vắng\n(<{moc_vang}%)",
            khoa_tb: f"Trung bình\n({moc_vang}-{moc_dong}%)",
            khoa_d: f"Đông\n(>={moc_dong}%)",
        }
        mau_nguong = {
            "1_San_trong_COVID": _MAU_DO,
            "2_Han_che_2020": _MAU_CAM,
            khoa_v: _MAU_XANH_NHAT,
            khoa_tb: _MAU_XANH_SLATE,
            khoa_d: _MAU_NAVY,
        }
        if not nguong.empty:
            nhan_x2 = [nhan_dep.get(str(c), str(c)) for c in nguong["che_do"]]
            mau_cot2 = [mau_nguong.get(str(c), _MAU_CHU_PHU) for c in nguong["che_do"]]
            ha_vals2 = nguong["home_advantage"].tolist()
            bars2 = ax.bar(
                nhan_x2, ha_vals2, color=mau_cot2, width=0.56, edgecolor="white", linewidth=1.0
            )
            for cd, bar, ha_v, n_tr, bk_v in zip(
                nguong["che_do"], bars2, ha_vals2, nguong["so_tran"], nguong["ban_khach_tb"]
            ):
                cao = float(bar.get_height())
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    max(cao, 0.0) + 0.018,
                    f"{ha_v:.3f}\n(n={n_tr})\nKhách {bk_v:.2f} bàn",
                    ha="center",
                    va="bottom",
                    fontsize=7.7,
                    fontweight="bold" if str(cd) == "1_San_trong_COVID" else "normal",
                    color=_MAU_DO if str(cd) == "1_San_trong_COVID" else _MAU_CHU_TRUC,
                )
            san_trong_rows = nguong[nguong["che_do"] == "1_San_trong_COVID"]
            if not san_trong_rows.empty:
                moc_st = float(san_trong_rows["home_advantage"].iloc[0])
                ax.axhline(moc_st, color=_MAU_DO, linestyle="--", linewidth=1.0, alpha=0.75)
            max_y2 = max([abs(float(v)) for v in ha_vals2] + [0.6])
            min_y2 = min([float(v) for v in ha_vals2] + [0.0])
            ax.set_ylim(min(0.0, min_y2 * 1.25), max_y2 * 1.46)
        else:
            ax.set_ylim(0.0, 1.0)

        ax.set_xlabel("Chế độ khán giả theo mật độ sân", fontsize=9.5, color=_MAU_CHU_TRUC)
        ax.set_ylabel("Home Advantage (điểm/trận)", fontsize=9.5, color=_MAU_CHU_TRUC)
        ax.set_title(
            "So sánh theo 5 chế độ mật độ khán giả\n"
            "(Vắng hẳn khán giả là sụt sâu; có khán giả là áp lực bật lại)",
            fontsize=10.2,
            fontweight="bold",
            color=_MAU_CHU_CHINH,
        )
        chu_giai_2 = [
            patch_cls(facecolor=_MAU_DO, label="Sân trống hoàn toàn"),
            patch_cls(facecolor=_MAU_CAM, label=f"Mở cửa hạn chế {nam_dc}"),
            patch_cls(
                facecolor=_MAU_NAVY,
                label="Có khán giả (đậm dần theo độ đầy)",
            ),
        ]
        ax.legend(
            handles=chu_giai_2,
            loc="upper right",
            fontsize=8.2,
            facecolor="white",
            edgecolor=_MAU_LUOI,
            framealpha=0.95,
        )
        ax.axhline(0.0, color=_MAU_VIEN_TRUC, linewidth=0.9)

    def ve_ap_luc_khan_dai_len_cau_thu(self, thu_muc_ra: str | Path) -> Path:
        """Ve bieu do ap luc khan dai len cau thu (cap dau co dinh & nguong) (h5).

        Tham so:
            thu_muc_ra: Duong dan thu muc luu tep PNG dau ra.

        Tra ve:
            Duong dan Path toi tep h5_ap_luc_khan_dai_len_cau_thu.png.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        thu_muc = self._chuan_bi_thu_muc(thu_muc_ra)
        cap = self.bo_phan_tich.phan_tich_cap_dau_co_dinh()
        nguong = self.bo_phan_tich.tong_hop_nguong_khan_gia()

        plt, Patch = _lay_pyplot()
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.8))
        fig.patch.set_facecolor("white")
        self._dinh_dang_khung_truc(ax1, "y")
        self._dinh_dang_khung_truc(ax2, "y")

        self._ve_khung_cap_dau_co_dinh(ax1, cap)
        self._ve_khung_nguong_khan_gia(
            ax2, nguong, Patch, self.bo_phan_tich.cau_hinh
        )

        fig.suptitle(
            "Bằng chứng sức ép khán đài lên cầu thủ "
            "(Khóa cặp đấu & Mật độ khán giả)",
            fontsize=13,
            fontweight="bold",
            color=_MAU_CHU_CHINH,
            y=0.97,
        )
        self._them_chu_ky(fig)
        fig.tight_layout(rect=[0.0, 0.03, 1.0, 0.93])

        tep_ra = thu_muc / "h5_ap_luc_khan_dai_len_cau_thu.png"
        fig.savefig(tep_ra, dpi=self.dpi, facecolor="white")
        plt.close(fig)
        return tep_ra

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve du 5 bieu do h1..h5 vao thu_muc_ra va tra ve danh sach tep.

        Tham so:
            thu_muc_ra: Duong dan thu muc luu cac tep PNG dau ra.

        Tra ve:
            Danh sach duong dan Path toi 5 tep PNG vua tao.

        Ngoai le:
            OSError: Khi khong the tao thu muc hoac ghi tep PNG.
        """
        thu_muc = self._chuan_bi_thu_muc(thu_muc_ra)
        return [
            self.ve_xu_huong_mua_giai(thu_muc),
            self.ve_top_clb_chenh_lech(thu_muc),
            self.ve_lap_day_va_loi_the(thu_muc),
            self.ve_top_clb_moi_giai(thu_muc),
            self.ve_ap_luc_khan_dai_len_cau_thu(thu_muc),
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve du 5 bieu do PNG vao thu_muc_ra tu DataFrame da lam sach.

    Tham so:
        df: Bang du lieu da lam sach gom cac cot phan tich bat buoc.
        thu_muc_ra: Duong dan thu muc luu 5 tep PNG dau ra.

    Tra ve:
        Danh sach duong dan Path toi 5 tep PNG vua tao.

    Ngoai le:
        DuLieuRongError: Khi df truyen vao rong.
        ThieuCotError: Khi df thieu cot bat buoc phuc vu phan tich.
    """
    bo_pt = BoPhanTichLoiTheSanNha(df)
    return TrinhVeBieuDoBongDa(bo_pt).ve_tat_ca(Path(thu_muc_ra))
