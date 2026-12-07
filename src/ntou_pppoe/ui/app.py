from __future__ import annotations

import sys

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ntou_pppoe.core.manager import ConnectionManager
from ntou_pppoe.core.state import ConnectionState
from ntou_pppoe.ui.icons import icon

BACKGROUND = "#FDFBFA"
CARD = "#FFFFFF"
BORDER = "#E5E7EB"

TEXT = "#111827"
SECONDARY = "#6B7280"

BLUE = "#2563EB"
BLUE_HOVER = "#1D4ED8"

GREEN = "#22C55E"
RED = "#EF4444"


class MainWindow(QMainWindow):
    """Main NTOU PPPoE Manager window."""

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("NTOU PPPoE Manager")
        self.setMinimumSize(760, 680)
        self.resize(820, 720)

        self.manager = ConnectionManager()

        self._build_ui()
        self._refresh_connection_state()

    def _build_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet(
            f"""
            QWidget {{
                background: {BACKGROUND};
                color: {TEXT};
                font-family: "Segoe UI";
            }}

            QPushButton {{
                border: none;
            }}
            """
        )

        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._create_navbar())

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(
            28,
            30,
            28,
            30,
        )
        content_layout.setSpacing(24)

        title = QLabel("連線狀態")
        title.setFont(
            QFont(
                "Segoe UI",
                22,
                QFont.Weight.Bold,
            )
        )

        content_layout.addWidget(title)

        cards = QHBoxLayout()
        cards.setSpacing(16)

        cards.addWidget(
            self._create_connection_card(),
            1,
        )

        cards.addWidget(
            self._create_health_card(),
            1,
        )

        content_layout.addLayout(cards)

        details_title = QLabel("連線資訊")
        details_title.setFont(
            QFont(
                "Segoe UI",
                13,
                QFont.Weight.DemiBold,
            )
        )

        content_layout.addWidget(details_title)

        content_layout.addWidget(self._create_details_card())

        content_layout.addStretch()

        root.addWidget(content)

    def _create_navbar(self) -> QFrame:
        """Create the application navigation bar."""

        navbar = QFrame()
        navbar.setFixedHeight(56)
        navbar.setStyleSheet(
            f"""
            QFrame {{
                background: {CARD};
                border-bottom: 1px solid {BORDER};
            }}
            """
        )

        layout = QHBoxLayout(navbar)
        layout.setContentsMargins(20, 0, 20, 0)

        brand = QLabel("NTOU PPPoE Manager")
        brand.setFont(
            QFont(
                "Segoe UI",
                14,
                QFont.Weight.DemiBold,
            )
        )

        settings = QPushButton()
        settings.setIcon(
            icon(
                "settings",
                color=SECONDARY,
                size=18,
            )
        )
        settings.setIconSize(QSize(18, 18))
        settings.setFixedSize(32, 32)
        settings.setCursor(Qt.CursorShape.PointingHandCursor)
        settings.setStyleSheet(
            """
            QPushButton {
                background: transparent;
                border-radius: 8px;
            }

            QPushButton:hover {
                background: #F3F4F6;
            }

            QPushButton:pressed {
                background: #E5E7EB;
            }
            """
        )

        layout.addWidget(brand)
        layout.addStretch()
        layout.addWidget(settings)

        return navbar

    def _create_connection_card(self) -> QFrame:
        """Create the connection status card."""

        card = self._create_card()
        card.setMinimumHeight(220)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("連線狀態")
        title.setFont(
            QFont(
                "Segoe UI",
                13,
                QFont.Weight.DemiBold,
            )
        )

        layout.addWidget(title)

        connection = QHBoxLayout()
        connection.setSpacing(10)

        self.connection_icon = QLabel()

        self.connection_status = QLabel()
        self.connection_status.setFont(
            QFont(
                "Segoe UI",
                18,
                QFont.Weight.DemiBold,
            )
        )

        self.connection_profile = QLabel(self.manager.pppoe.connection_name)
        self.connection_profile.setStyleSheet(
            f"""
            QLabel {{
                color: {SECONDARY};
                font-size: 12px;
            }}
            """
        )

        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)
        text_layout.addWidget(self.connection_status)
        text_layout.addWidget(self.connection_profile)

        connection.addWidget(self.connection_icon)
        connection.addLayout(text_layout)
        connection.addStretch()

        layout.addLayout(connection)
        layout.addStretch()

        self.reconnect_button = QPushButton("重新連線")
        self.reconnect_button.setIcon(
            icon(
                "refresh-cw",
                color="#FFFFFF",
                size=15,
            )
        )
        self.reconnect_button.setIconSize(QSize(15, 15))
        self.reconnect_button.setFixedHeight(32)
        self.reconnect_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reconnect_button.setFont(
            QFont(
                "Segoe UI",
                10,
                QFont.Weight.DemiBold,
            )
        )
        self.reconnect_button.setStyleSheet(
            f"""
            QPushButton {{
                background: {BLUE};
                color: white;
                border-radius: 8px;
                padding: 0 16px;
            }}

            QPushButton:hover {{
                background: {BLUE_HOVER};
            }}

            QPushButton:pressed {{
                background: #1E40AF;
            }}

            QPushButton:disabled {{
                background: #93C5FD;
            }}
            """
        )
        self.reconnect_button.clicked.connect(self._reconnect)

        layout.addWidget(self.reconnect_button)

        return card

    def _create_health_card(self) -> QFrame:
        """Create the network health card."""

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("網路狀態")
        title.setFont(
            QFont(
                "Segoe UI",
                13,
                QFont.Weight.DemiBold,
            )
        )
        layout.addWidget(title)

        self.health_labels = {}

        items = [
            ("pppoe", "PPPoE"),
            ("internet", "網際網路"),
            ("dns", "DNS"),
        ]

        for key, name in items:
            row = QHBoxLayout()
            row.setContentsMargins(2, 0, 0, 0)
            row.setSpacing(8)

            name_label = QLabel(name)
            name_label.setStyleSheet(
                f"""
                QLabel {{
                    color: {SECONDARY};
                    font-size: 12px;
                }}
                """
            )

            status_label = QLabel("檢查中")
            status_label.setStyleSheet(
                f"""
                QLabel {{
                    color: {TEXT};
                    font-size: 12px;
                }}
                """
            )

            row.addWidget(name_label)
            row.addStretch()
            row.addWidget(status_label)

            layout.addLayout(row)

            self.health_labels[key] = status_label

        return card

    def _create_check_row(
        self,
        key: str,
        name: str,
    ) -> tuple[QHBoxLayout, QLabel, QLabel]:
        """Create a network health row."""

        layout = QHBoxLayout()
        layout.setSpacing(9)

        icon_label = QLabel()

        icon_names = {
            "cable": "cable",
            "internet": "globe",
            "dns": "server",
        }

        icon_label.setPixmap(
            icon(
                icon_names.get(key, "globe"),
                color=SECONDARY,
                size=16,
            ).pixmap(16, 16)
        )

        name_label = QLabel(name)
        name_label.setStyleSheet(
            f"""
            QLabel {{
                color: {SECONDARY};
                font-size: 12px;
            }}
            """
        )

        status_label = QLabel("檢查中")
        status_label.setStyleSheet(
            f"""
            QLabel {{
                color: {TEXT};
                font-size: 12px;
            }}
            """
        )

        check_icon = QLabel()

        layout.addWidget(icon_label)
        layout.addWidget(name_label)
        layout.addStretch()
        layout.addWidget(status_label)
        layout.addWidget(check_icon)

        return layout, status_label, check_icon

    def _create_details_card(self) -> QFrame:
        """Create the network details card."""

        card = self._create_card()
        card.setMinimumHeight(168)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        self.detail_labels: dict[str, QLabel] = {}

        details = [
            ("ipv4", "IPv4"),
            ("gateway", "Gateway"),
            ("dns", "DNS"),
            ("last_check", "最後檢查"),
        ]

        for key, label in details:
            row, value = self._create_detail_row(
                label,
                "未取得",
            )

            self.detail_labels[key] = value
            layout.addLayout(row)

        return card

    def _create_detail_row(
        self,
        label_text: str,
        value_text: str,
    ) -> tuple[QHBoxLayout, QLabel]:
        """Create a network detail row."""

        layout = QHBoxLayout()
        layout.setSpacing(12)

        label = QLabel(label_text)
        label.setStyleSheet(
            f"""
            QLabel {{
                color: {SECONDARY};
                font-size: 12px;
            }}
            """
        )

        value = QLabel(value_text)
        value.setStyleSheet(
            f"""
            QLabel {{
                color: {TEXT};
                font-size: 12px;
            }}
            """
        )

        layout.addWidget(label)
        layout.addStretch()
        layout.addWidget(value)

        return layout, value

    def _set_health_status(
        self,
        key: str,
        ok: bool,
    ) -> None:
        """Update a network health status item."""

        label = self.health_labels[key]

        if ok:
            label.setText("✓ 正常")
            label.setProperty("status", "success")
        else:
            label.setText("✕ 異常")
            label.setProperty("status", "error")

        label.style().unpolish(label)
        label.style().polish(label)

    def _refresh_connection_state(self) -> None:
        """Refresh the displayed connection and network information."""

        connected = self.manager.pppoe.is_connected()

        if connected:
            self.manager.state = ConnectionState.CONNECTED
            self._set_connection_status(True)
        else:
            self.manager.state = ConnectionState.DISCONNECTED
            self._set_connection_status(False)

        diagnostics = self.manager.get_diagnostics()

        self.detail_labels["ipv4"].setText(diagnostics.ipv4_address or "未取得")

        self.detail_labels["gateway"].setText(diagnostics.default_gateway or "未取得")

        self.detail_labels["dns"].setText(
            diagnostics.dns_servers[0] if diagnostics.dns_servers else "未取得"
        )

        from datetime import datetime

        self.detail_labels["last_check"].setText(datetime.now().strftime("%H:%M:%S"))

        # 更新網路狀態
        health = self.manager.health_check()

        self._set_health_status(
            "pppoe",
            health.pppoe_ok,
        )

        self._set_health_status(
            "internet",
            health.https_ok,
        )

        self._set_health_status(
            "dns",
            health.dns_ok,
        )

    def _set_connection_status(self, connected: bool) -> None:
        """Update the connection status UI."""

        if connected:
            self.connection_icon.setPixmap(
                icon(
                    "circle-check",
                    color=GREEN,
                    size=28,
                ).pixmap(28, 28)
            )

            self.connection_status.setText("已連線")

            self.reconnect_button.setEnabled(True)
        else:
            self.connection_icon.setPixmap(
                icon(
                    "circle-x",
                    color=RED,
                    size=28,
                ).pixmap(28, 28)
            )

            self.connection_status.setText("未連線")

            self.reconnect_button.setEnabled(True)

    def _reconnect(self) -> None:
        """Reconnect the PPPoE connection."""

        self.reconnect_button.setEnabled(False)
        self.reconnect_button.setText("連線中…")

        QApplication.processEvents()

        try:
            if self.manager.pppoe.is_connected():
                disconnect_result = self.manager.disconnect()

                if not disconnect_result.success:
                    raise RuntimeError(disconnect_result.output)

            result = self.manager.connect()

            if not result.success:
                raise RuntimeError(result.output)

            self._refresh_connection_state()

        except Exception as exc:
            self.manager.state = ConnectionState.DISCONNECTED
            self._set_connection_status(False)

            QMessageBox.critical(
                self,
                "重新連線失敗",
                str(exc),
            )

        finally:
            self.reconnect_button.setEnabled(True)
            self.reconnect_button.setText("重新連線")

    @staticmethod
    def _create_card() -> QFrame:
        """Create a standard application card."""

        card = QFrame()
        card.setStyleSheet(
            f"""
            QFrame {{
                background: {CARD};
                border: 1px solid {BORDER};
                border-radius: 16px;
            }}
            """
        )

        return card


def main() -> int:
    """Start the GUI application."""

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
