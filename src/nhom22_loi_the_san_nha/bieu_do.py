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
