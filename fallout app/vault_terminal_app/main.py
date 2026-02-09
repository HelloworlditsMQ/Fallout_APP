"""
Entry point for the Vault Terminal app.
Run with: python -m vault_terminal_app.main
"""
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from .utils import ensure_font
from .window import MainWindow

def run():
    app = QApplication(sys.argv)
    font_family = ensure_font() or "VT323"
    # Set app font to VT323 for consistent rendering
    app.setFont(QFont(font_family, 12))
    window = MainWindow(font_family=font_family)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    run()