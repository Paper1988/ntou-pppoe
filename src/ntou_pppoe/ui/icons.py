from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QByteArray, QSize
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtSvg import QSvgRenderer

_ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"


def icon(
    name: str,
    color: str = "#6B7280",
    size: int = 24,
) -> QIcon:
    """Load a Lucide icon with the requested color."""

    path = _ICON_DIR / f"{name}.svg"

    if not path.is_file():
        raise FileNotFoundError(f"Lucide icon not found: {path}")

    svg = path.read_text(encoding="utf-8")

    svg = svg.replace(
        'stroke="currentColor"',
        f'stroke="{color}"',
    )

    svg = svg.replace(
        'stroke="#000000"',
        f'stroke="{color}"',
    )

    svg = svg.replace(
        'stroke="black"',
        f'stroke="{color}"',
    )

    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))

    pixmap = QPixmap(QSize(size, size))
    pixmap.fill("transparent")

    from PySide6.QtGui import QPainter

    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()

    return QIcon(pixmap)
