"""Truc quan hoa ket qua phan tich loi the san nha ra 5 tep anh PNG.

Mo-dun nay nap matplotlib theo co che tri hoan (lazy import) va cung cap lop
TrinhVeBieuDoBongDa cung ham ve_bieu_do de xuat 5 bieu do h1..h5.
"""

from pathlib import Path
from typing import Any
import pandas as pd

from .phan_tich import BoPhanTichLoiTheSanNha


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

        plt, _ = _lay_pyplot()
        fig, ax = plt.subplots(figsize=(10, 5.2))
        ax.plot(
            bang_mua["season"],
            bang_mua["home_advantage"],
            marker="o",
            linewidth=2.2,
            color="#1B4F72",
            label="Home Advantage (Home PPG - Away PPG)",
        )
        tb_chung = float(bang_mua["home_advantage"].mean())
        ax.axhline(
            tb_chung,
            linestyle="--",
            color="#7F8C8D",
            linewidth=1.3,
            label=f"Trung bình toàn giai đoạn ({tb_chung:.3f} điểm/trận)",
        )
        ax.axvspan(
            nam_ct - 0.5,
            nam_dc + 0.5,
            color="#F5B7B1",
            alpha=0.35,
            label=f"Giai đoạn COVID-19 ({int(nam_ct)}-{int(nam_dc)})",
        )
        for x_val, y_val in zip(bang_mua["season"], bang_mua["home_advantage"]):
            ax.annotate(
                f"{y_val:.3f}",
                (x_val, y_val),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=8,
            )

        y_min = min(0.0, float(bang_mua["home_advantage"].min()) - 0.15)
        y_max = max(float(bang_mua["home_advantage"].max()) * 1.24, 0.7)
        if y_min < 0:
            ax.axhline(0.0, color="#ABB2B9", linewidth=0.9)

        ax.set_title(
            "Biến động Lợi thế Sân nhà (Home Advantage) theo Mùa giải",
            fontsize=12,
            fontweight="bold",
        )
        ax.set_xlabel("Mùa giải (năm bắt đầu)", fontsize=10)
        ax.set_ylabel("Chênh lệch điểm sân nhà - khách (điểm/trận)", fontsize=10)
        ax.set_ylim(bottom=y_min, top=y_max)
        ax.set_xticks(bang_mua["season"])
        ax.grid(axis="y", linestyle=":", alpha=0.6)
        ax.legend(loc="upper right", fontsize=8.5)
        fig.tight_layout()

        tep_ra = thu_muc / "h1_bien_dong_loi_the_san_nha.png"
        fig.savefig(tep_ra, dpi=self.dpi)
        plt.close(fig)
        return tep_ra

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
        nguong_hien = int(
            self.bo_phan_tich.cau_hinh.get("pham_vi", {}).get("toi_thieu_tran", 100)
        )
        if bang_clb.empty:
            bang_clb = self.bo_phan_tich.xep_hang_clb(toi_thieu_tran=1)
            nguong_hien = 1

        top_n = bang_clb.head(self.so_clb_hien_thi).iloc[::-1]
        n_bars = len(top_n)
        k_noi_bat = min(self.top_noi_bat, n_bars)
        mau_cot = [
            "#C0392B" if idx >= n_bars - k_noi_bat else "#2874A6"
            for idx in range(n_bars)
        ]

        plt, Patch = _lay_pyplot()
        fig, ax = plt.subplots(figsize=(10, 5.5))
        nhan_y = [
            f"{dong['ten_clb']} ({dong['competition_id']})"
            if dong.get("competition_id")
            else str(dong["ten_clb"])
            for _, dong in top_n.iterrows()
        ]
        bars = ax.barh(nhan_y, top_n["home_advantage"], color=mau_cot)
        for bar, ha_val, n_tran in zip(
            bars, top_n["home_advantage"], top_n["so_tran"]
        ):
            x_txt = max(bar.get_width(), 0.0) + 0.015
            ax.text(
                x_txt,
                bar.get_y() + bar.get_height() / 2,
                f"{ha_val:+.3f} ({n_tran} trận)",
                va="center",
                fontsize=8.5,
            )

        ax.set_title(
            f"Top {n_bars} CLB có Lợi thế Sân nhà lớn nhất "
            f"(tối thiểu {nguong_hien} trận)",
            fontsize=12,
            fontweight="bold",
            pad=26,
        )
        ax.set_xlabel(
            "Chênh lệch điểm sân nhà - sân khách (điểm/trận)", fontsize=10
        )
        ax.set_ylabel("Câu lạc bộ", fontsize=10)
        min_x = float(top_n["home_advantage"].min()) if not top_n.empty else 0.0
        max_x = float(top_n["home_advantage"].max()) if not top_n.empty else 1.0
        x_left = min(0.0, min_x * 1.15)
        if x_left < 0:
            ax.axvline(0.0, color="#7F8C8D", linewidth=0.9)
        ax.set_xlim(left=x_left, right=max(max_x * 1.28, 1.0))
        ax.grid(axis="x", linestyle=":", alpha=0.6)

        chu_giai = [
            Patch(
                facecolor="#C0392B",
                label=f"Top {k_noi_bat} CLB phụ thuộc sân nhà nhất",
            ),
            Patch(facecolor="#2874A6", label="Các CLB còn lại trong Top"),
        ]
        ax.legend(
            handles=chu_giai,
            loc="lower center",
            bbox_to_anchor=(0.5, 1.01),
            ncol=2,
            frameon=False,
            fontsize=8.5,
        )
        fig.tight_layout()

        tep_ra = thu_muc / "h2_top_clb_chenh_lech.png"
        fig.savefig(tep_ra, dpi=self.dpi)
        plt.close(fig)
        return tep_ra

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
        mua_dau = int(pham_vi.get("mua_dau", 2014))
        mua_cuoi = int(pham_vi.get("mua_cuoi", 2025))
        truoc_den = int(moc.get("truoc_covid_den", 2018))
        nam_ct = int(moc.get("nam_chuyen_tiep", 2019))
        nam_dc = int(moc.get("nam_dong_cua", 2020))
        sau_tu = int(moc.get("sau_covid_tu", 2021))
        ten_dep = {
            "Truoc_COVID": f"Trước COVID\n({mua_dau}-{truoc_den})",
            "Chuyen_tiep_2019": f"Chuyển tiếp\n({nam_ct})",
            "Gian_cach_2020": f"Đóng cửa\n({nam_dc})",
            "Sau_COVID": f"Sau COVID\n({sau_tu}-{mua_cuoi})",
        }
        nhan_x = [ten_dep.get(str(g), str(g)) for g in bang_gd["giai_doan"]]
        mau_sac_map = {
            "Truoc_COVID": "#2E86C1",
            "Chuyen_tiep_2019": "#E67E22",
            "Gian_cach_2020": "#C0392B",
            "Sau_COVID": "#27AE60",
        }
        mau_cot = [mau_sac_map.get(str(g), "#5D6D7E") for g in bang_gd["giai_doan"]]

        plt, _ = _lay_pyplot()
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.0))

        ha_vals = bang_gd["home_advantage"]
        bars1 = ax1.bar(
            nhan_x,
            ha_vals,
            color=mau_cot,
            label="Home Advantage (điểm/trận)",
        )
        for bar, val in zip(bars1, ha_vals):
            cao = float(bar.get_height())
            y_txt = cao + 0.015 if cao >= 0 else cao - 0.055
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                y_txt,
                f"{val:.3f}",
                ha="center",
                fontsize=9,
            )
        y1_min = min(0.0, float(ha_vals.min()) * 1.32)
        y1_max = max(float(ha_vals.max()) * 1.25, 0.6)
        if y1_min < 0:
            ax1.axhline(0.0, color="#7F8C8D", linewidth=0.9)
        ax1.set_title("Lợi thế sân nhà qua 4 giai đoạn", fontsize=11, fontweight="bold")
        ax1.set_xlabel("Giai đoạn", fontsize=9.5)
        ax1.set_ylabel("Chênh lệch điểm (điểm/trận)", fontsize=9.5)
        ax1.set_ylim(y1_min, y1_max)
        ax1.legend(loc="upper right", fontsize=8.5)
        ax1.grid(axis="y", linestyle=":", alpha=0.6)

        gia_tri_ld = bang_gd["ty_le_lap_day_tb"].fillna(0.0)
        bars2 = ax2.bar(
            nhan_x,
            gia_tri_ld,
            color=mau_cot,
            label="Lấp đầy TB (attendance / home_stadium_seats)",
        )
        for bar, val, n_co, n_tong in zip(
            bars2, gia_tri_ld, bang_gd["so_tran_co_khan_gia"], bang_gd["so_tran"]
        ):
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 1.5,
                f"{val:.1f}%\n(n={n_co}/{n_tong})",
                ha="center",
                fontsize=8,
            )
        ax2.set_title(
            "Tỷ lệ lấp đầy khán đài (tách 2019 & 2020)",
            fontsize=11,
            fontweight="bold",
        )
        ax2.set_xlabel("Giai đoạn", fontsize=9.5)
        ax2.set_ylabel("Tỷ lệ lấp đầy sân (% sức chứa)", fontsize=9.5)
        ax2.set_ylim(0, max(float(gia_tri_ld.max()) * 1.24, 105.0))
        ax2.legend(loc="upper right", fontsize=8)
        ax2.grid(axis="y", linestyle=":", alpha=0.6)

        fig.suptitle(
            "Biến động Lợi thế Sân nhà & Lấp đầy Khán đài (Tách 2019 vs 2020)",
            fontsize=12.5,
            fontweight="bold",
        )
        fig.tight_layout()

        tep_ra = thu_muc / "h3_lap_day_khan_dai_covid.png"
        fig.savefig(tep_ra, dpi=self.dpi)
        plt.close(fig)
        return tep_ra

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
        fig, axes = plt.subplots(2, 3, figsize=(14.0, 8.2))
        o_ve = axes.ravel()
        max_ha = (
            float(bang_giai["home_advantage"].max()) if not bang_giai.empty else 1.0
        )
        gioi_han_x = max(max_ha * 1.58, 1.15)

        for idx, ax in enumerate(o_ve):
            if idx >= len(ds_giai):
                ax.axis("off")
                if idx == 5:
                    chu_giai = [
                        Patch(facecolor="#C0392B", label="Dẫn đầu mỗi giải (#1)"),
                        Patch(
                            facecolor="#2874A6",
                            label=f"Các CLB còn lại trong Top {self.top_moi_giai}",
                        ),
                    ]
                    ax.legend(
                        handles=chu_giai,
                        loc="center",
                        frameon=True,
                        fontsize=9.5,
                        title="Chú giải Top CLB từng giải",
                    )
                continue

            ma_giai = ds_giai[idx]
            sub = bang_giai[bang_giai["competition_id"] == ma_giai].iloc[::-1]
            mau = [
                "#C0392B" if i == len(sub) - 1 else "#2874A6"
                for i in range(len(sub))
            ]
            bars = ax.barh(sub["ten_clb"], sub["home_advantage"], color=mau)
            for bar, val, n_tr in zip(bars, sub["home_advantage"], sub["so_tran"]):
                x_txt = max(bar.get_width(), 0.0) + 0.02
                ax.text(
                    x_txt,
                    bar.get_y() + bar.get_height() / 2,
                    f"{val:+.3f} ({n_tr})",
                    va="center",
                    fontsize=8,
                )
            ax.set_title(f"Giải {ma_giai}", fontsize=11, fontweight="bold")
            x_trai = min(float(sub["home_advantage"].min()) * 1.2, 0.0)
            ax.set_xlim(x_trai, gioi_han_x)
            ax.axvline(0.0, color="#7F8C8D", linewidth=0.9, linestyle="--")
            ax.set_xlabel("Home Advantage (điểm/trận)", fontsize=8.5)
            ax.set_ylabel("Câu lạc bộ", fontsize=8.5)
            ax.grid(axis="x", linestyle=":", alpha=0.55)

        fig.suptitle(
            f"Top {self.top_moi_giai} CLB phụ thuộc Sân nhà nhất theo từng Giải "
            f"(>= {nguong_hien} trận)",
            fontsize=13,
            fontweight="bold",
        )
        fig.tight_layout()

        tep_ra = thu_muc / "h4_top5_clb_moi_giai.png"
        fig.savefig(tep_ra, dpi=self.dpi)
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
        nhom_x = [
            "Điểm TB\nĐội nhà",
            "Điểm TB\nĐội khách",
            "Home Advantage\n(Nhà - Khách)",
        ]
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
        x1 = [0.0, 1.0, 2.0]
        rong = 0.34
        b1 = ax.bar(
            [v - rong / 2 for v in x1],
            truoc_vals,
            width=rong,
            color="#1B4F72",
            label="Có khán giả (Trước COVID)",
        )
        b2 = ax.bar(
            [v + rong / 2 for v in x1],
            trong_vals,
            width=rong,
            color="#C0392B",
            label="Sân trống (Đóng cửa COVID)",
        )
        for bar in list(b1) + list(b2):
            cao = bar.get_height()
            y_txt = cao + 0.03 if cao >= 0 else cao - 0.12
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                y_txt,
                f"{cao:.3f}",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

        max_y1 = max([abs(v) for v in truoc_vals + trong_vals] + [1.2])
        min_y1 = min(truoc_vals + trong_vals + [0.0])
        ax.set_ylim(min(0.0, min_y1 * 1.25), max_y1 * 1.32)
        ax.set_xticks(x1)
        ax.set_xticklabels(nhom_x, fontsize=9)
        ax.set_xlabel("Chỉ số so sánh cùng cặp đấu", fontsize=9.5)
        ax.set_ylabel("Điểm trung bình mỗi trận (điểm/trận)", fontsize=9.5)
        ax.set_title(
            f"Cùng {cap['so_cap_dau']} cặp đấu (A tiếp B tại sân A)\n"
            f"Bàn thắng: Nhà {cap['truoc_covid']['ban_nha']:.3f} -> "
            f"{cap['san_trong']['ban_nha']:.3f} | "
            f"Khách {cap['truoc_covid']['ban_khach']:.3f} -> "
            f"{cap['san_trong']['ban_khach']:.3f}",
            fontsize=10,
            fontweight="bold",
        )
        ax.axhline(0.0, color="#7F8C8D", linewidth=0.8)
        ax.grid(axis="y", linestyle=":", alpha=0.6)
        ax.legend(loc="upper right", fontsize=8.5, frameon=True)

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
        moc = cau_hinh.get("moc_thoi_gian", {})
        nam_dc = int(moc.get("nam_dong_cua", 2020))
        nguong_vang = float(nang_cao.get("nguong_lap_day_vang", 50.0))
        nguong_dong = float(nang_cao.get("nguong_lap_day_dong", 80.0))
        moc_vang = (
            str(int(nguong_vang)) if nguong_vang.is_integer() else f"{nguong_vang:g}"
        )
        moc_dong = (
            str(int(nguong_dong)) if nguong_dong.is_integer() else f"{nguong_dong:g}"
        )
        khoa_vang = f"3_Vang_<{moc_vang}%"
        khoa_tb = f"4_Trung_binh_{moc_vang}_{moc_dong}%"
        khoa_dong = f"5_Dong_>={moc_dong}%"

        nhan_dep = {
            "1_San_trong_COVID": "Sân trống\n(COVID)",
            "2_Han_che_2020": f"Hạn chế\n({nam_dc})",
            khoa_vang: f"Vắng\n(<{moc_vang}%)",
            khoa_tb: f"Trung bình\n({moc_vang}-{moc_dong}%)",
            khoa_dong: f"Đông\n(>={moc_dong}%)",
        }
        mau_nguong = {
            "1_San_trong_COVID": "#C0392B",
            "2_Han_che_2020": "#E67E22",
            khoa_vang: "#2E86C1",
            khoa_tb: "#2874A6",
            khoa_dong: "#1B4F72",
        }
        if not nguong.empty:
            nhan_x2 = [nhan_dep.get(str(c), str(c)) for c in nguong["che_do"]]
            mau_cot2 = [
                mau_nguong.get(str(c), "#5D6D7E") for c in nguong["che_do"]
            ]
            ha_vals2 = nguong["home_advantage"].tolist()
            bars2 = ax.bar(nhan_x2, ha_vals2, color=mau_cot2)
            for bar, ha_v, n_tr, bk_v in zip(
                bars2,
                ha_vals2,
                nguong["so_tran"],
                nguong["ban_khach_tb"],
            ):
                cao = float(bar.get_height())
                y_pos = max(cao, 0.0) + 0.015
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    y_pos,
                    f"{ha_v:.3f}\n(n={n_tr})\nKhách {bk_v:.2f}b",
                    ha="center",
                    va="bottom",
                    fontsize=7.8,
                )
            max_y2 = max([abs(float(v)) for v in ha_vals2] + [0.6])
            min_y2 = min([float(v) for v in ha_vals2] + [0.0])
            ax.set_ylim(min(0.0, min_y2 * 1.25), max_y2 * 1.38)
        else:
            ax.set_ylim(0.0, 1.0)

        ax.set_xlabel("Chế độ khán giả theo mật độ sân", fontsize=9.5)
        ax.set_ylabel("Home Advantage (điểm/trận)", fontsize=9.5)
        ax.set_title(
            "Hiệu ứng công tắc ngưỡng theo mật độ khán giả\n"
            "(Vắng hẳn khán giả là sụt sâu; có khán giả là áp lực bật lại)",
            fontsize=10,
            fontweight="bold",
        )
        chu_giai_2 = [
            patch_cls(facecolor="#C0392B", label="Sân trống hoàn toàn"),
            patch_cls(facecolor="#E67E22", label="Mở cửa hạn chế 2020"),
            patch_cls(facecolor="#2874A6", label="Có khán giả bình thường"),
        ]
        ax.legend(
            handles=chu_giai_2, loc="upper right", fontsize=8.0, frameon=True
        )
        ax.axhline(0.0, color="#7F8C8D", linewidth=0.8)
        ax.grid(axis="y", linestyle=":", alpha=0.6)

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
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6))

        self._ve_khung_cap_dau_co_dinh(ax1, cap)
        self._ve_khung_nguong_khan_gia(
            ax2, nguong, Patch, self.bo_phan_tich.cau_hinh
        )

        fig.suptitle(
            "Bằng chứng sức ép khán đài lên cầu thủ "
            "(Khóa cặp đấu & Công tắc ngưỡng)",
            fontsize=12.5,
            fontweight="bold",
        )
        fig.tight_layout()

        tep_ra = thu_muc / "h5_ap_luc_khan_dai_len_cau_thu.png"
        fig.savefig(tep_ra, dpi=self.dpi)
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
