"""
Small reusable widgets and overlays:
- LogoWidget
- CRTVignetteOverlay
- ScanlineBar
"""
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor, QPen, QLinearGradient, QRadialGradient, QBrush, QPixmap
from PySide6.QtCore import Qt
from .styles import ACCENT_YELLOW

class LogoWidget(QWidget):
    """Vault-Tec Logo using image file."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(100, 80)
        
        # Load your logo image
        self.logo_pixmap = QPixmap("vault_terminal_app/assets/LOGO/logo.jpg")
        
        # Scale the image to fit the widget while maintaining aspect ratio
        if not self.logo_pixmap.isNull():
            self.logo_pixmap = self.logo_pixmap.scaled(
                self.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        
        if not self.logo_pixmap.isNull():
            # Center the image in the widget
            x = (self.width() - self.logo_pixmap.width()) // 2
            y = (self.height() - self.logo_pixmap.height()) // 2
            p.drawPixmap(x, y, self.logo_pixmap)
        else:
            # Fallback to the original drawn logo if image fails to load
            pen = QPen(QColor(ACCENT_YELLOW))
            pen.setWidth(2)
            p.setPen(pen)
            # Outer
            p.drawEllipse(6, 6, 20, 20)
            # Inner fill
            p.setBrush(QColor(ACCENT_YELLOW))
            p.drawEllipse(14, 14, 8, 8)
            # Accents
            p.setBrush(Qt.NoBrush)
            p.drawLine(28, 16, 44, 16)
            p.drawLine(2, 16, 18, 16)
            p.drawLine(18, 6, 10, 0)
            p.drawLine(42, 6, 50, 0)
        
        p.end()


class CRTVignetteOverlay(QWidget):
    """
    Combines static scanlines (interlacing) and a vignette (dark corners)
    into a single overlay for that curved-screen look.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        # 1. Draw static horizontal scanlines (interlacing effect)
        p.setPen(Qt.NoPen)
        scanline_color = QColor(0, 0, 0, 60)
        p.setPen(QPen(scanline_color, 1))
        for y in range(0, self.height(), 4):
            p.drawLine(0, y, self.width(), y)

        # 2. Draw Vignette (Radial Gradient to darken corners)
        radius = max(self.width(), self.height())
        gradient = QRadialGradient(self.rect().center(), radius)
        gradient.setColorAt(0.0, QColor(0, 0, 0, 0))   # Transparent center
        gradient.setColorAt(0.3, QColor(0, 0, 0, 0))
        gradient.setColorAt(1.0, QColor(0, 0, 0, 200))  # Dark corners

        p.setBrush(QBrush(gradient))
        p.setPen(Qt.NoPen)
        p.drawRect(self.rect())
        p.end()


class ScanlineBar(QWidget):
    """The moving bright bar (tuned to be subtle)."""
    def __init__(self, parent=None, height=100):
        super().__init__(parent)
        self.h = height
        self.setFixedHeight(self.h)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        painter = QPainter(self)
        grad = QLinearGradient(0, 0, 0, self.h)
        grad.setColorAt(0.0, QColor(255, 213, 44, 0))
        grad.setColorAt(0.5, QColor(255, 213, 44, 24))  # subtle warm bar
        grad.setColorAt(1.0, QColor(255, 213, 44, 0))
        painter.fillRect(self.rect(), grad)
        painter.end()