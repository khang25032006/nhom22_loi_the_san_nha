"""Truc quan hoa ket qua phan tich loi the san nha ra 5 tep anh PNG.

[Nguoi phu trach: Tien (Data Analyst)]
[Moc / Ngay: Tuan 13 (07/12 - 10/12)]
[Task 3: Nap matplotlib theo co che tri hoan, doc cau hinh bieu do tu YAML,
 va ve du 5 bieu do h1..h5 phuc vu bao cao va thuyet trinh]
"""

from pathlib import Path
from typing import Any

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
