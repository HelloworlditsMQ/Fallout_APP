"""
GamesPage + GameDetailPage (updated visuals and layout per request)

Changes in this version:
- The ENTIRE GamesPage now scrolls (title, description, AND game tiles together)
- Removed the problematic nested scroll area that only scrolled the games
- GameDetailPage content background is dark (#050505) to match the terminal style.
- Description and Tips use QLabel (not QTextEdit) so they do not produce their own scrollbars;
  the entire GameDetailPage is inside a single QScrollArea (only the page scrolls).
- Tips are placed at the bottom of the content and will expand naturally (no inner scroll).
- Screenshots section is hidden if no screenshots found. When present, screenshots are
  arranged in rows of up to 2 columns (supports 2 or 4 screenshots).
- Hero used is the same image used in the catalog (passed as hero_path). If missing,
  the code falls back to selecting an image from the game's folder.
- Handles folder name normalization (case/hyphen/underscore tolerant).
"""
from pathlib import Path
from typing import List, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QScrollArea, QGridLayout, QSizePolicy,
    QFrame, QPushButton, QHBoxLayout, QSpacerItem, QSizePolicy as QSP
)
from PySide6.QtGui import QPixmap, QFont
from PySide6.QtCore import Qt, Signal, QSize, QTimer
from ..styles import ACCENT_YELLOW
from ..resources import game_metadata, UNIVERSAL_TIP

_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")


def _normalize_name(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


class ClickableImageTile(QFrame):
    """Catalog tile (unchanged behavior)."""
    def __init__(self, img_path: Path, title: str, max_width: int = 420, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.NoFrame)
        self.setObjectName("gameTile")
        self.img_path = img_path
        self.game_id = img_path.stem.lower()
        self.title = title
        self.max_width = max_width

        self.setStyleSheet(f"""
            QFrame#gameTile {{
                background: rgba(0,0,0,0.18);
                border-radius: 6px;
                border: 1px solid rgba(255,213,44,0.06);
            }}
            QLabel#caption {{
                color: {ACCENT_YELLOW};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        self.img_label = QLabel()
        self.img_label.setAlignment(Qt.AlignCenter)
        self.img_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.img_label)

        self.caption = QLabel(self.title)
        self.caption.setObjectName("caption")
        self.caption.setAlignment(Qt.AlignCenter)
        self.caption.setWordWrap(True)
        self.caption.setFont(QFont("VT323", 12))
        layout.addWidget(self.caption)

        self._load_pixmap()
        self.setFocusPolicy(Qt.StrongFocus)

    def _load_pixmap(self):
        pix = QPixmap(str(self.img_path))
        if pix.isNull():
            placeholder = QPixmap(self.max_width, int(self.max_width * 0.56))
            placeholder.fill(Qt.black)
            self.img_label.setPixmap(placeholder)
            self.img_label.setFixedHeight(placeholder.height())
            return
        scaled = pix.scaledToWidth(self.max_width, Qt.SmoothTransformation) if pix.width() > self.max_width else pix
        self.img_label.setPixmap(scaled)
        self.img_label.setFixedHeight(scaled.height())

    def mousePressEvent(self, event):
        p = self.parent()
        while p is not None:
            handler = getattr(p, "_on_tile_clicked", None)
            if callable(handler):
                handler(self.game_id)
                break
            p = p.parent()
        super().mousePressEvent(event)


class GamesPage(QWidget):
    """Catalog page emitting game_selected(game_id)."""
    game_selected = Signal(str)

    def __init__(self, font_family: str = None, assets_subdir: str = "assets/games", parent=None):
        super().__init__(parent)
        self.font_family = font_family or "VT323"
        self.assets_dir = Path(__file__).resolve().parent.parent.joinpath(assets_subdir).resolve()
        if not self.assets_dir.exists():
            self.assets_dir.mkdir(parents=True, exist_ok=True)

        # MAIN LAYOUT with a single scroll area
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)  # No margins on main layout
        root.setSpacing(0)

        # Create a scroll area for the ENTIRE page
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: rgba(20, 20, 20, 0.8);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 213, 44, 0.6);
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        root.addWidget(self.scroll)

        # Create a container widget for ALL content
        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        
        # Main vertical layout for the content
        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(12)

        # Title
        big_title = QLabel("So… You're Thinking About Going Aboveground")
        big_title.setFont(QFont(self.font_family, 30, QFont.Bold))
        big_title.setStyleSheet(f"color: {ACCENT_YELLOW};")
        big_title.setWordWrap(True)
        big_title.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        content_layout.addWidget(big_title)

        # Description
        note_body = QLabel(
            "A note from the Vault-Tec Simulation Dept.\n\n"
            "These scenarios were developed through scientific projections obtained from roughly "
            "2,000,000 documented tests using the SimTek 5000, Vault-Tec Science Service's most advanced post-nuclear simulation.\n\n"
            "The Vault-Tec Documentation Department has used the most likely projections as the basis for this guide. "
            "As this information was gleaned through simulation, we cannot guarantee 100% accuracy. It is possible "
            "that things aboveground will be worse. For this reason, we must remind and implore you that your only real "
            "safety lies in a comfortable and sensible life underground."
        )
        note_body.setWordWrap(True)
        note_body.setStyleSheet("color: rgba(255,213,44,0.92); font-size: 13pt;")
        note_body.setFont(QFont(self.font_family, 11))
        content_layout.addWidget(note_body)

        # Games grid container
        self.grid_holder = QWidget()
        self.grid_holder.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(self.grid_holder)
        self.grid_layout.setContentsMargins(6, 6, 6, 6)
        self.grid_layout.setSpacing(12)
        content_layout.addWidget(self.grid_holder, 1)  # Stretch factor for grid

        # Set the scroll area's widget
        self.scroll.setWidget(self.content_widget)

        self.tiles = []
        self._populate_tiles()

    def _discover_images(self) -> List[Path]:
        imgs = []
        for p in sorted(self.assets_dir.iterdir(), key=lambda p: p.name.lower()):
            if p.suffix.lower() in _IMAGE_EXTS and p.is_file():
                imgs.append(p)
        return imgs

    def _nice_title_for(self, path: Path) -> str:
        stem = path.stem
        overrides = {
            "fallout-1": "Fallout 1",
            "fallout-2": "Fallout 2",
            "fallout-3": "Fallout 3",
            "fallout-4": "Fallout 4",
            "fallout-new-vegas": "Fallout: New Vegas",
            "fallout76": "Fallout 76",
        }
        return overrides.get(stem.lower(), stem.replace("-", " ").replace("_", " ").title())

    def _populate_tiles(self):
        imgs = self._discover_images()
        if not imgs:
            label = QLabel(
                "No game images were found in the assets/games/ folder.\n"
                "Please add your images (e.g. fallout-1.webp) to vault_terminal_app/assets/games/."
            )
            label.setWordWrap(True)
            label.setStyleSheet("color: rgba(255,213,44,0.9);")
            label.setFont(QFont(self.font_family, 12))
            self.grid_layout.addWidget(label, 0, 0)
            return

        cols = 3
        for i, p in enumerate(imgs):
            title = self._nice_title_for(p)
            tile = ClickableImageTile(p, title, max_width=360, parent=self.grid_holder)
            self.tiles.append(tile)
            row = i // cols
            col = i % cols
            self.grid_layout.addWidget(tile, row, col)

    def get_image_path(self, game_id: str) -> Optional[Path]:
        for p in self._discover_images():
            if p.stem.lower() == game_id.lower():
                return p
        return None

    def _on_tile_clicked(self, game_id: str):
        self.game_selected.emit(game_id)


class GameDetailPage(QWidget):
    """Full-width hero + scrollable content; dark background; tips are non-scrollable and at bottom."""
    back_requested = Signal()

    def __init__(self, font_family: str = None, assets_subdir: str = "assets/games", parent=None):
        super().__init__(parent)
        self.font_family = font_family or "VT323"
        self.assets_dir = Path(__file__).resolve().parent.parent.joinpath(assets_subdir).resolve()

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # top row with Back button (keeps hero unobstructed)
        top_row = QWidget()
        tr_layout = QHBoxLayout(top_row)
        tr_layout.setContentsMargins(12, 12, 12, 12)
        tr_layout.setSpacing(8)
        self.back_btn = QPushButton("[ BACK ]")
        self.back_btn.setObjectName("navButton")
        self.back_btn.clicked.connect(lambda: self.back_requested.emit())
        tr_layout.addWidget(self.back_btn, alignment=Qt.AlignLeft)
        tr_layout.addStretch()
        root.addWidget(top_row)

        # scroll area for the whole page content
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        root.addWidget(self.scroll, 1)

        # content holder with dark background to match terminal
        self.content = QWidget()
        self.content.setStyleSheet("background-color: #050505;")  # main page background
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(24, 12, 24, 24)
        self.content_layout.setSpacing(14)
        self.scroll.setWidget(self.content)

        # hero image
        self.hero_label = QLabel()
        self.hero_label.setAlignment(Qt.AlignCenter)
        self.hero_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.hero_pixmap: Optional[QPixmap] = None
        self.content_layout.addWidget(self.hero_label)

        # title area (big & bold)
        self.title_label = QLabel()
        self.title_label.setFont(QFont(self.font_family, 26, QFont.Bold))
        self.title_label.setStyleSheet(f"color: {ACCENT_YELLOW};")
        self.title_label.setWordWrap(True)
        self.content_layout.addWidget(self.title_label)

        # subheadline
        self.sub_label = QLabel()
        self.sub_label.setFont(QFont(self.font_family, 12))
        self.sub_label.setStyleSheet("color: rgba(255,213,44,0.9);")
        self.content_layout.addWidget(self.sub_label)

        # description (plain label so it expands and doesn't create its own scrollbar)
        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet("color: rgba(255,213,44,0.95); background: transparent;")
        self.desc_label.setFont(QFont(self.font_family, 12))
        self.desc_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self.content_layout.addWidget(self.desc_label)

        # Screenshots title (centered pill)
        self.screenshots_title = QLabel("Screenshots")
        self.screenshots_title.setAlignment(Qt.AlignCenter)
        self.screenshots_title.setFont(QFont(self.font_family, 12, QFont.Bold))
        self.screenshots_title.setStyleSheet(
            "background: rgba(255,213,44,0.06); color: rgba(255,213,44,0.98); padding:8px 18px; border-radius:16px;"
        )
        self.content_layout.addWidget(self.screenshots_title, alignment=Qt.AlignCenter)

        # screenshot grid
        self.screens_grid_holder = QWidget()
        self.screens_grid_holder.setStyleSheet("background: transparent;")
        self.screens_grid = QGridLayout(self.screens_grid_holder)
        self.screens_grid.setContentsMargins(6, 6, 6, 6)
        self.screens_grid.setSpacing(12)
        self.content_layout.addWidget(self.screens_grid_holder)

        # Tips title
        self.tips_title = QLabel("Tips from The Vault")
        self.tips_title.setAlignment(Qt.AlignCenter)
        self.tips_title.setFont(QFont(self.font_family, 12, QFont.Bold))
        self.tips_title.setStyleSheet(
            "background: rgba(255,213,44,0.06); color: rgba(255,213,44,0.98); padding:8px 18px; border-radius:16px;"
        )
        self.content_layout.addWidget(self.tips_title, alignment=Qt.AlignCenter)

        # tips label (plain label so it is part of the page scroll, not independently scrollable)
        self.tips_label = QLabel()
        self.tips_label.setWordWrap(True)
        self.tips_label.setStyleSheet("color: rgba(255,213,44,0.95); background: transparent;")
        self.tips_label.setFont(QFont(self.font_family, 12))
        self.content_layout.addWidget(self.tips_label)

        # final spacer so page can scroll past bottom
        self.content_layout.addItem(QSpacerItem(20, 40, QSP.Minimum, QSP.Expanding))

    def _find_screens_folder(self, game_id: str) -> Optional[Path]:
        norm = _normalize_name(game_id)
        if not self.assets_dir.exists():
            return None
        for p in self.assets_dir.iterdir():
            if p.is_dir():
                if _normalize_name(p.name) == norm:
                    return p
        return None

    def _collect_screenshots(self, folder: Optional[Path]) -> List[Path]:
        imgs = []
        if not folder or not folder.exists():
            return imgs
        for p in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
            if p.suffix.lower() in _IMAGE_EXTS and p.is_file():
                imgs.append(p)
        return imgs

    def set_game(self, game_id: str, hero_path: Optional[Path]):
        meta = game_metadata.get(game_id.lower(), {})
        headline = meta.get("headline") or game_id.replace("-", " ").replace("_", " ").title()
        sub = meta.get("subheadline", "")
        desc_text = meta.get("description", "No description available.")
        tips_list = meta.get("tips", [])
        if UNIVERSAL_TIP:
            tips_list = tips_list + ["", UNIVERSAL_TIP]

        self.title_label.setText(headline)
        self.sub_label.setText(sub)
        self.desc_label.setText(desc_text)

        # set hero from passed hero_path (catalog tile)
        self.hero_pixmap = None
        if hero_path and hero_path.exists():
            pm = QPixmap(str(hero_path))
            if not pm.isNull():
                self.hero_pixmap = pm

        # fallback: try to find an image in the game's folder
        if self.hero_pixmap is None:
            folder = self._find_screens_folder(game_id)
            imgs = self._collect_screenshots(folder)
            if imgs:
                # pick last (sorted) as a fallback hero
                pm = QPixmap(str(imgs[-1]))
                if not pm.isNull():
                    self.hero_pixmap = pm

        QTimer.singleShot(10, self._update_hero_scaled)

        # Build screenshots grid
        folder = self._find_screens_folder(game_id)
        screens = self._collect_screenshots(folder)
        # clear existing grid
        while self.screens_grid.count():
            item = self.screens_grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        if not screens:
            self.screenshots_title.setVisible(False)
            self.screens_grid_holder.setVisible(False)
        else:
            self.screenshots_title.setVisible(True)
            self.screens_grid_holder.setVisible(True)
            # place screenshots into grid, two columns per row, support 2 or 4 (or any even/odd)
            for idx, img_path in enumerate(screens):
                lbl = QLabel()
                lbl.setAlignment(Qt.AlignCenter)
                lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                pix = QPixmap(str(img_path))
                if pix.isNull():
                    ph = QPixmap(400, 220)
                    ph.fill(Qt.black)
                    lbl.setPixmap(ph)
                    lbl.setFixedHeight(ph.height())
                else:
                    # compute thumbnail width (approx half of content width)
                    content_w = max(300, self.content.width() - (self.content_layout.contentsMargins().left() + self.content_layout.contentsMargins().right()))
                    thumb_w = (content_w - 30) // 2
                    scaled = pix.scaledToWidth(max(220, thumb_w), Qt.SmoothTransformation)
                    lbl.setPixmap(scaled)
                    lbl.setFixedHeight(scaled.height())
                row = idx // 2
                col = idx % 2
                self.screens_grid.addWidget(lbl, row, col)

        # Tips text
        tips_text = "\n\n".join(tips_list) if tips_list else "No tips available."
        self.tips_label.setText(tips_text)

        # scroll to top of detail page
        QTimer.singleShot(20, lambda: self.scroll.verticalScrollBar().setValue(0))

    def _update_hero_scaled(self):
        if not self.hero_pixmap:
            ph = QPixmap(1200, 420)
            ph.fill(Qt.black)
            self.hero_label.setPixmap(ph)
            self.hero_label.setFixedHeight(ph.height())
            return
        available_w = self.scroll.viewport().width() - (self.content_layout.contentsMargins().left() + self.content_layout.contentsMargins().right())
        if available_w <= 0:
            available_w = min(1200, self.hero_pixmap.width())
        scaled = self.hero_pixmap.scaledToWidth(int(available_w), Qt.SmoothTransformation)
        self.hero_label.setPixmap(scaled)
        self.hero_label.setFixedHeight(scaled.height())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(10, self._update_hero_scaled)
        # Regenerate screenshot thumbnails to better fit new width:
        # re-run set_game with same data is heavier; for responsiveness we can
        # re-scale existing screenshot labels if needed, but simpler approach:
        # caller will call set_game on page switch; thumbnails stay as-is for now.