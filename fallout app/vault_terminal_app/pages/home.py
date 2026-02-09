"""
HomePage widget.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ..styles import ACCENT_YELLOW

class HomePage(QWidget):
    def __init__(self, font_family=None):
        super().__init__()
        self.font_family = font_family
        layout = QVBoxLayout()
        title = QLabel("WELCOME TO VAULT-TEC")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"font-size: 40pt; font-weight: bold; color: {ACCENT_YELLOW};")
        title.setFont(QFont(self.font_family or "VT323", 28))

        subtitle = QLabel("PREPARING FOR THE FUTURE")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"font-size: 14pt; margin-top: 5px; color: {ACCENT_YELLOW};")
        subtitle.setFont(QFont(self.font_family or "VT323", 12))

        description = QLabel(
            "Vault-Tec Corporation is dedicated to ensuring humanity’s survival.\n\n"
            "Register today and secure your place underground."
        )
        description.setAlignment(Qt.AlignCenter)
        description.setStyleSheet("margin-top: 30px; line-height: 1.2; color: rgba(255,213,44,0.9);")
        description.setFont(QFont(self.font_family or "VT323", 12))

        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(description)
        layout.addStretch()
        self.setLayout(layout)