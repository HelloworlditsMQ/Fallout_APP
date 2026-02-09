"""
MainWindow wiring with GamesPage -> GameDetailPage navigation.
Replace the previous window.py with this updated version (or copy the changes).
tree /F /A
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget, QGraphicsDropShadowEffect, QGraphicsOpacityEffect
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QEvent
from PySide6.QtGui import QFont, QColor, QPixmap
from .widgets import LogoWidget, CRTVignetteOverlay, ScanlineBar
from .pages.home import HomePage
from .pages.games import GamesPage, GameDetailPage
from .pages.register import RegisterPage
from .pages.special import SpecialPage
from .pages.skills import SkillsPage
from .pages.player import PlayerPage
from .pages.TheShow import TheShowPage
from .styles import create_stylesheet, ACCENT_YELLOW
import random

class MainWindow(QMainWindow):
    def __init__(self, font_family=None):
        super().__init__()
        self.setWindowTitle("Vault-Tec Terminal Interface — Styled")
        self.setMinimumSize(950, 650)
        self.font_family = font_family or "VT323"

        # Central Container (The CRT Screen)
        self.central_container = QWidget()
        self.central_container.setObjectName("terminalContainer")
        self.setCentralWidget(self.central_container)

        # Add visual glow effect to the screen content
        glow = QGraphicsDropShadowEffect(self)
        glow.setBlurRadius(26)
        glow.setColor(QColor(255, 213, 44, 180))
        glow.setOffset(0, 0)
        self.central_container.setGraphicsEffect(glow)

        self.main_layout = QVBoxLayout(self.central_container)
        self.main_layout.setContentsMargins(26, 26, 26, 26)
        self.main_layout.setSpacing(8)

        # -- Header --
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 8)

        # Logo - using the LogoWidget from widgets.py
        logo = LogoWidget()
        header_layout.addWidget(logo)
        header_layout.addStretch()  # This pushes nav buttons to the right

        # We'll create the stack before hooking nav buttons so lambdas can reference it safely
        self.stack = QStackedWidget()
        self.home_page = HomePage(font_family=self.font_family)
        self.games_page = GamesPage(font_family=self.font_family)
        self.register_page = RegisterPage(font_family=self.font_family)
        self.special_page = SpecialPage(font_family=self.font_family)
        # create detail page and wire later
        self.game_detail_page = GameDetailPage(font_family=self.font_family)
        # TheShow page
        self.the_show_page = TheShowPage(font_family=self.font_family)

        self.stack.addWidget(self.home_page)        # index 0
        self.stack.addWidget(self.games_page)       # index 1
        self.stack.addWidget(self.register_page)    # index 2
        self.stack.addWidget(self.game_detail_page) # index 3
        self.stack.addWidget(self.special_page)     # index 4
        self.stack.addWidget(self.the_show_page)    # index 5

        # Nav
        self.nav_btns = []
        # Add THE SHOW nav entry (index 5). Order here controls header layout.
        for text, idx in [("HOME", 0), ("ARCHIVES", 1), ("THE SHOW", 5), ("RESERVATION", 2), ("S.P.E.C.I.A.L", 4)]:
            btn = QPushButton(f"[{text}]")
            btn.setObjectName("navButton")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFlat(True)
            btn.setFont(QFont(self.font_family, 11))
            btn.clicked.connect(lambda ch, i=idx: self.stack.setCurrentIndex(i))
            header_layout.addWidget(btn)
            self.nav_btns.append(btn)

        self.main_layout.addWidget(header_widget)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setObjectName("headerLine")
        self.main_layout.addWidget(line)

        # -- Stack (added after header) --
        self.main_layout.addWidget(self.stack)

        # -- Footer --
        footer = QLabel("Vault-Tec Industries (TM) | Nuclear Protection on a Budget")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet(f"font-size: 13pt; opacity: 0.85; margin-top: 10px; color: rgba(255,213,44,0.9);")
        footer.setFont(QFont(self.font_family, 10))
        self.main_layout.addWidget(footer)

        # connect games selection to open detail
        self.games_page.game_selected.connect(self._open_game_detail)
        # connect back from detail to games page
        self.game_detail_page.back_requested.connect(lambda: self.stack.setCurrentWidget(self.games_page))

        # connect SpecialPage done_requested to open SkillsPage
        # No need to disconnect first since this MainWindow creates the SpecialPage just above,
        # so there will be no prior connections to remove. Connecting once is sufficient.
        self.special_page.done_requested.connect(self._open_skills_page)

        # -- Overlays and animations unchanged from original...
        self.vignette = CRTVignetteOverlay(self.central_container)
        self.vignette.setGeometry(0, 0, self.width(), self.height())
        self.vignette.raise_()

        self.scanline = ScanlineBar(self.central_container, height=90)
        self.scanline.move(0, -120)
        self.scanline.setFixedWidth(self.width())
        self.scanline.raise_()

        self.scan_anim = QPropertyAnimation(self.scanline, b"pos", self)
        self.scan_anim.setStartValue(QPoint(0, -self.scanline.h))
        self.scan_anim.setEndValue(QPoint(0, self.height()))
        self.scan_anim.setDuration(6000)
        self.scan_anim.setLoopCount(-1)
        self.scan_anim.start()

        self.flicker_overlay = QWidget(self.central_container)
        self.flicker_overlay.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.flicker_overlay.setStyleSheet("background-color: rgba(0, 0, 0, 8);")
        self.flicker_overlay.resize(self.width(), self.height())
        self.flicker_overlay.raise_()

        self.flicker_effect = QGraphicsOpacityEffect(self.flicker_overlay)
        self.flicker_overlay.setGraphicsEffect(self.flicker_effect)

        self.flicker_timer = QTimer(self)
        self.flicker_timer.timeout.connect(self._do_flicker)
        self.flicker_timer.start(110)

        self.central_container.installEventFilter(self)
        self._apply_stylesheet()

    def _open_game_detail(self, game_id: str):
        # resolve image path from the games page
        img_path = self.games_page.get_image_path(game_id)
        # set up detail page (image may be None and GameDetailPage handles fallback)
        self.game_detail_page.set_game(game_id, img_path)
        self.stack.setCurrentWidget(self.game_detail_page)

    def _open_skills_page(self, character):
        """
        Create SkillsPage on demand from the Character snapshot emitted by SpecialPage.
        SkillsPage is not part of the main nav; we add it to the stack, show it,
        and remove it when the user goes back (fresh instance each time).
        """
        # Instantiate SkillsPage with the character snapshot
        skills_page = SkillsPage(character, font_family=self.font_family)
        # Add to stack and show
        self.stack.addWidget(skills_page)
        self.stack.setCurrentWidget(skills_page)

        # Connect back_requested to remove the page and return to special_page
        def _on_skills_back():
            try:
                self.stack.setCurrentWidget(self.special_page)
                # remove and delete the skills page instance
                self.stack.removeWidget(skills_page)
                skills_page.deleteLater()
            except Exception:
                pass

        skills_page.back_requested.connect(_on_skills_back)

        # Connect skills_page done_requested to open the PlayerPage (similar pattern)
        skills_page.done_requested.connect(self._open_player_page)

    def _open_player_page(self, character):
        """
        Open a PlayerPage created from the Character snapshot emitted by SkillsPage.
        PlayerPage is created on demand, added to the stack, and removed when Back is pressed.
        """
        player_page = PlayerPage(character, font_family=self.font_family)
        self.stack.addWidget(player_page)
        self.stack.setCurrentWidget(player_page)

        def _on_player_back():
            try:
                # Return to the skills page (assumes it is still in the stack and visible previously)
                # We find the most recent SkillsPage instance in the stack (searching widgets).
                for i in range(self.stack.count()-1, -1, -1):
                    w = self.stack.widget(i)
                    if isinstance(w, SkillsPage):
                        self.stack.setCurrentWidget(w)
                        break
                # remove and delete the player page instance
                self.stack.removeWidget(player_page)
                player_page.deleteLater()
            except Exception:
                pass

        player_page.back_requested.connect(_on_player_back)

    def _reset_to_home(self):
        self.stack.setCurrentIndex(0)

    def eventFilter(self, source, event):
        if source is self.central_container and event.type() == QEvent.Resize:
            rect = source.rect()
            self.vignette.setGeometry(rect)
            self.flicker_overlay.setGeometry(rect)
            self.scanline.setFixedWidth(rect.width())
            self.scan_anim.stop()
            self.scan_anim.setStartValue(QPoint(0, -self.scanline.h))
            self.scan_anim.setEndValue(QPoint(0, rect.height()))
            self.scan_anim.start()
        return super().eventFilter(source, event)

    def _do_flicker(self):
        op = random.uniform(0.08, 0.18)
        self.flicker_effect.setOpacity(op)

    def _apply_stylesheet(self):
        css = create_stylesheet(self.font_family)
        self.setStyleSheet(css)