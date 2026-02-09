from functools import partial
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFrame,
    QGraphicsDropShadowEffect, QSizePolicy
)
from PySide6.QtCore import Qt, QSize, Signal, QRect, QTimer
from PySide6.QtGui import QFont, QMovie, QPixmap, QColor, QFontMetrics, QPainter, QBrush
import os

# Use app accent color
try:
    from ..styles import ACCENT_YELLOW
except ImportError:
    ACCENT_YELLOW = "#FFD700"

from ..models.character import Character


class WrapLabel(QLabel):
    """QLabel that reports heightForWidth so Qt can size wrapped text reliably."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setWordWrap(True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    def heightForWidth(self, width):
        if width <= 0:
            width = self.minimumWidth()
        fm = self.fontMetrics()
        rect = fm.boundingRect(0, 0, width, 10_000, Qt.TextWordWrap, self.text() or "")
        return rect.height()

    def sizeHint(self):
        w = self.width() if self.width() > 0 else self.minimumWidth()
        return QSize(w, self.heightForWidth(w))


class ValueBar(QWidget):
    """
    Simple horizontal bar used to give a quick visual of the stat value.
    Value is expected in range 1..10.
    """
    def __init__(self, parent=None, value=5, maxv=10, height=12, accent=ACCENT_YELLOW):
        super().__init__(parent)
        self._value = value
        self._max = maxv
        self._h = height
        self.accent = QColor(accent)
        self.setFixedHeight(self._h)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumWidth(60)

    def set_value(self, v):
        self._value = max(0, min(self._max, int(v)))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        rect = self.rect().adjusted(1, 1, -1, -1)
        bg = QColor(12, 12, 12, 230)
        painter.setBrush(QBrush(bg))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(rect, 3, 3)
        pct = (self._value / float(self._max)) if self._max else 0.0
        fill_w = int(rect.width() * pct)
        if fill_w > 0:
            grad_rect = QRect(rect.left(), rect.top(), fill_w, rect.height())
            painter.setBrush(QBrush(self.accent))
            painter.drawRoundedRect(grad_rect, 3, 3)
        painter.end()


class StatRow(QWidget):
    """Single stat row with stronger Fallout-style selection visuals."""
    def __init__(self, stat_key, label_text, parent=None, mini_min_width=140, name_width=160, accent_char="▶", accent_color=ACCENT_YELLOW):
        super().__init__(parent)
        self.stat_key = stat_key
        self.parent_widget = parent
        self._base_name = label_text
        self.accent_char = accent_char or ""
        self.accent_color = accent_color

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(6, 6, 6, 6)
        self.layout.setSpacing(8)

        # Selection indicator - narrow vertical bar visually resembling Fallout cursor
        self.sel_indicator = QLabel("")
        self.sel_indicator.setFixedWidth(8)
        self.sel_indicator.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        self.layout.addWidget(self.sel_indicator)

        # Accent glyph (small left marker)
        self.accent_label = QLabel(self.accent_char)
        self.accent_label.setFont(QFont(parent.font_family, 12))
        self.accent_label.setFixedWidth(18)
        self.accent_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        self.layout.addWidget(self.accent_label)

        # Name label - FIXED width so selection doesn't shift other controls
        self.name_label = QLabel(self._base_name.upper())
        self.name_label.setFont(QFont(parent.font_family, 12))

        # Calculate dynamic width to prevent clipping (give extra safety padding)
        fm = QFontMetrics(self.name_label.font())
        text_width = fm.horizontalAdvance(self._base_name.upper()) + 28  # padding to avoid clipping (esp. "INTELLIGENCE")
        self.name_label.setFixedWidth(max(name_width, text_width))

        self.name_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        # Keep consistent padding so selection doesn't shift layout
        self.name_label.setStyleSheet(f"color: {ACCENT_YELLOW}; background: transparent; padding:4px;")
        self.name_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        self.layout.addWidget(self.name_label)

        # Decrease button - flat, transparent background, bold accent-colored text
        self.minus_btn = QPushButton("-")
        btn_size = QSize(28, 24)
        self.minus_btn.setFixedSize(btn_size)
        self.minus_btn.setFont(QFont(parent.font_family, 11, QFont.Bold))
        self.minus_btn.setCursor(Qt.PointingHandCursor)
        self.minus_btn.setFlat(True)
        self.minus_btn.setStyleSheet(f"background: transparent; color: {self.accent_color}; font-weight: bold; border: none;")
        self.layout.addWidget(self.minus_btn)

        # Numeric value (keeps a visible boxed area regardless of selection)
        self.value_label = QLabel(str(parent.default_stat_val if parent else 5))
        self.value_label.setFont(QFont(parent.font_family, 12))

        # Lock value label size using font metrics
        fm_val = QFontMetrics(self.value_label.font())
        w = fm_val.horizontalAdvance("10") + 16  # width for "10" plus padding
        h = fm_val.height() + 10  # font height plus padding
        self.value_label.setFixedSize(w, h)

        self.value_label.setAlignment(Qt.AlignCenter)
        # consistent boxed look to avoid shifting when selected/unselected
        self.value_label.setStyleSheet("color: #E6FFD9; background: rgba(18,18,18,220); padding:4px; border-radius:3px;")
        self.layout.addWidget(self.value_label)

        # Increase button - flat, transparent background, bold accent-colored text
        self.plus_btn = QPushButton("+")
        self.plus_btn.setFixedSize(btn_size)
        self.plus_btn.setFont(QFont(parent.font_family, 11, QFont.Bold))
        self.plus_btn.setCursor(Qt.PointingHandCursor)
        self.plus_btn.setFlat(True)
        self.plus_btn.setStyleSheet(f"background: transparent; color: {self.accent_color}; font-weight: bold; border: none;")
        self.layout.addWidget(self.plus_btn)

        # Visual bar
        self.value_bar = ValueBar(parent=self, value=parent.default_stat_val if parent else 5, accent=self.accent_color)
        self.value_bar.setMaximumWidth(160)
        self.layout.addWidget(self.value_bar)

        # Mini description kept at a fixed width to prevent layout shifting when toggled.
        self.mini_label = WrapLabel()
        self.mini_label.setFont(QFont(parent.font_family, 10))
        self.mini_label.setStyleSheet(f"color: {ACCENT_YELLOW}; background: transparent; padding:4px;")
        # Reserve width (fixed) so when the text appears/disappears it doesn't shift other widgets
        self.mini_label.setFixedWidth(mini_min_width)
        self.mini_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        # Do NOT hide the widget (hide causes layout reflow) — we'll clear/set text instead.
        self.layout.addWidget(self.mini_label)

        # Default unselected styling
        self._apply_unselected_style()

    def _apply_selected_style(self):
        # strong selection: inverted accent background for name and value, vertical accent bar
        self.sel_indicator.setStyleSheet(f"background: {self.accent_color}; border-radius:2px;")
        self.accent_label.setStyleSheet(f"color: {self.accent_color};")
        # keep same padding and fixed widths to prevent shifts
        self.name_label.setStyleSheet(f"background: {self.accent_color}; color: #111111; padding:4px; border-radius:3px;")
        # do NOT change font-weight on value_label to avoid metric changes; only change background/color
        self.value_label.setStyleSheet(f"background: {self.accent_color}; color: #111111; padding:4px; border-radius:3px;")
        # ensure mini label uses visible accent color when selected
        self.mini_label.setStyleSheet(f"color: {ACCENT_YELLOW}; background: transparent; padding:4px;")

    def _apply_unselected_style(self):
        # flat terminal look: no panel, muted accent text; maintain same padding as selected so layout stays stable
        self.sel_indicator.setStyleSheet("background: transparent;")
        self.accent_label.setStyleSheet(f"color: {self.accent_color};")
        self.name_label.setStyleSheet(f"color: {ACCENT_YELLOW}; background: transparent; padding:4px;")
        self.value_label.setStyleSheet("color: #E6FFD9; background: rgba(18,18,18,220); padding:4px; border-radius:3px;")
        # Instead of hiding the mini_label (which causes layout shifts), clear its text so the reserved width remains.
        self.mini_label.setText("")

    def set_value(self, v):
        self.value_label.setText(str(v))
        self.value_bar.set_value(v)
        if hasattr(self.parent_widget, "level_descriptions"):
            arr = self.parent_widget.level_descriptions.get(self.stat_key)
            if arr and 1 <= v <= len(arr):
                self.mini_label.setText(arr[v - 1])
            else:
                self.mini_label.setText(str(v))
        else:
            self.mini_label.setText(str(v))

    def set_selected(self, selected):
        if selected:
            self._apply_selected_style()
        else:
            self._apply_unselected_style()


class SpecialPage(QWidget):
    """
    SPECIAL page:
    - Uses reserved mini description width so +/- / number / - don't shift.
    - Points display fixed and reliable (big number + label) at bottom-center of left column.
    - When window is wide, mini descriptions expand to use right-side space.
    - Removed background colors for the points widget and its labels.
    - Big points number size controlled by self.big_point_size (can be tuned).
    """
    done_requested = Signal(object)

    def __init__(self, font_family=None):
        super().__init__()
        self.font_family = font_family or "VT323"
        self.accent_color = ACCENT_YELLOW  # Store accent color as instance attribute
        self.setFocusPolicy(Qt.StrongFocus)

        # Defaults
        self.default_stat_val = 5
        self.default_pool = 5

        self.stats = {s: self.default_stat_val for s in "SPECIAL"}
        self.points_left = self.default_pool
        self.selected_stat = "S"

        self.special_images = {
            "S": "FO4Strength.webp",
            "P": "FO4Perception.webp",
            "E": "FO4Endurance.webp",
            "C": "FO4Charisma.webp",
            "I": "FO4Intelligence.webp",
            "A": "FO4Agility.webp",
            "L": "FO4Luck.webp"
        }

        self.special_descriptions = {
            "S": "Strength is a measure of your raw physical power. It affects how much you can carry, and determines the effectiveness of all melee attacks.",
            "P": "Perception is your sense of environmental awareness and affects the hit chance in V.A.T.S.",
            "E": "Endurance is a measure of your overall physical fitness. It affects your total Health and the Action Point drain from sprinting.",
            "C": "Charisma is your ability to charm and convince others. It affects your success to persuade in dialogue and prices when you barter.",
            "I": "Intelligence is a measure of your overall mental acuity, and affects the number of Experience Points earned.",
            "A": "Agility is a measure of your overall finesse and reflexes. It determines your Action Points in V.A.T.S. and your ability to sneak.",
            "L": "Luck is a measure of your general good fortune. It affects the recharge rate of Critical Hits, and your chances of finding better items."
        }

        self.level_descriptions = {
            "S": [
                "Wet Noodle","Beached Jellyfish","Doughy Baby","Lightweight","Average Joe",
                "Barrel Chested","Beach Bully","Circus Strongman","Doomsday Pecs","Hercules' Bigger Cousin",
            ],
            "P": [
                "Deaf Bat","Senile Mole","Squinting Newt","Unsuspecting Trout","Wary Trout",
                "Alert Coyote","Big-eyed Tiger","Monocled Falcon","Sniper Hawk","Eagle with Telescope",
            ],
            "E": [
                "Basically Dead","Crumbly","Do Not Bend","Handle with Care","Stain-resistant",
                "Hardy","Tough-as-nails","Flame Retardant","Bulletproof","Unstoppable",
            ],
            "C": [
                "Misanthrope","Old Hermit","Creepy Undertaker","Peevish Librarian","Substitute Teacher",
                "Cheery Salesman","Diplomat","Movie Star","Casanova","Cult Leader",
            ],
            "I": [
                "Sub-brick","Vegetable","Cretin","Knucklehead","Knowledgeable",
                "Gifted","Smartypants","Know-it-all","Genius","Omniscient",
            ],
            "A": [
                "Walking Disaster","Accident Prone","Oaf","Butterfingers","Under Control",
                "Catlike","Knife Thrower","Knife Catcher","Acrobatic Marvel","Walks on Water",
            ],
            "L": [
                "13 Pitch-black Cats","Broken Gypsy Mirror","Sickly Albatross","Spilled Salt","Coin Flip",
                "Stacked Deck","Lucky 7","Leprechaun's Foot","21-Leaf Clover","Two-headed Coin Flip",
            ],
        }

        self.desired_fps = 28

        self.BASE_W = 300
        self.BASE_H = 218
        self.MAX_W = 720
        self.ASPECT = self.BASE_H / self.BASE_W

        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = current_dir
        while os.path.basename(project_root) != "vault_terminal_app" and project_root != os.path.dirname(project_root):
            project_root = os.path.dirname(project_root)
        if os.path.basename(project_root) != "vault_terminal_app":
            project_root = current_dir
        self.assets_path = os.path.join(project_root, "assets", "SPECIAL")

        self.current_movie = None
        self.current_pixmap = None
        self.stat_rows = {}

        # dynamic minimum widths used for layout decisions
        self.mini_min_width = 260  # wider so single-line descriptions are more likely
        self.name_width = 160

        # Big points number size (pt). Increase if you want a larger number.
        self.big_point_size = 52

        self.init_ui()
        QTimer.singleShot(60, lambda: self._ensure_image_for_current_stat())

    def init_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(24)

        # Use instance attribute for accent color
        accent = self.accent_color

        # LEFT: flat list (no boxed background)
        left_frame = QFrame()
        left_frame.setObjectName("special_left_frame")
        self.left_frame = left_frame  # keep reference for resize calculations
        left_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(6, 6, 6, 6)
        left_layout.setSpacing(6)
        left_frame.setMinimumHeight(self.BASE_H + 300)
        left_frame.setMinimumWidth(420)

        # Title row with up/down navigation buttons
        title_row = QHBoxLayout()
        title = QLabel("VAULT-TEC S.P.E.C.I.A.L.")
        title.setFont(QFont(self.font_family, 16))
        title.setStyleSheet(f"color: {accent}; font-weight: bold;")
        title_row.addWidget(title, alignment=Qt.AlignLeft)

        title_row.addStretch()

        self.up_btn = QPushButton("▲")
        self.up_btn.setFixedSize(34, 26)
        self.up_btn.setFont(QFont(self.font_family, 10))
        self.up_btn.setCursor(Qt.PointingHandCursor)
        self.up_btn.setStyleSheet(f"color: #111; background: {accent}; border-radius: 4px;")
        self.up_btn.clicked.connect(self._select_prev_stat)
        title_row.addWidget(self.up_btn)

        self.down_btn = QPushButton("▼")
        self.down_btn.setFixedSize(34, 26)
        self.down_btn.setFont(QFont(self.font_family, 10))
        self.down_btn.setCursor(Qt.PointingHandCursor)
        self.down_btn.setStyleSheet(f"color: #111; background: {accent}; border-radius: 4px;")
        self.down_btn.clicked.connect(self._select_next_stat)
        title_row.addWidget(self.down_btn)

        left_layout.addLayout(title_row)

        mini_min_width = self.mini_min_width
        name_width = self.name_width
        accent_glyph = "■"
        for stat in self.stats.keys():
            row = StatRow(stat, self.get_stat_desc(stat), parent=self,
                          mini_min_width=mini_min_width, name_width=name_width, accent_char=accent_glyph, accent_color=accent)
            row.set_value(self.stats[stat])
            row.plus_btn.clicked.connect(partial(self.change_stat, stat, +1))
            row.minus_btn.clicked.connect(partial(self.change_stat, stat, -1))

            def make_mouse_press(s, r=row):
                def mp(ev):
                    self.select_stat(s)
                    self.setFocus(Qt.MouseFocusReason)
                    QWidget.mousePressEvent(r, ev)
                return mp
            row.mousePressEvent = make_mouse_press(stat)
            left_layout.addWidget(row)
            self.stat_rows[stat] = row

        # Push remaining space above the points widget so points stay at the bottom
        left_layout.addStretch()

        # Points area: bottom-centered, fixed and reliable
        points_widget = QWidget()
        points_widget.setObjectName("points_widget")
        self.points_widget = points_widget  # keep reference for styling/resizing
        pts_layout = QVBoxLayout(points_widget)
        pts_layout.setContentsMargins(0, 6, 0, 6)
        pts_layout.setSpacing(4)

        # Use the configured big_point_size
        big_point_size = self.big_point_size
        self.points_big_label = QLabel(str(self.points_left))
        big_font = QFont(self.font_family, big_point_size, QFont.Bold)
        self.points_big_label.setFont(big_font)
        # Explicit font-size in pt to guard against global rules and ensure it's large
        self.points_big_label.setStyleSheet(f"color: {accent}; font-size: {big_point_size}pt; font-weight: bold; background: transparent;")
        self.points_big_label.setAlignment(Qt.AlignCenter)
        # Ensure the label has enough vertical space for the chosen font (prevents clipping)
        fm = QFontMetrics(big_font)
        # generous extra padding to avoid clipping of tall glyphs
        self.points_big_label.setMinimumHeight(fm.height() + 24)
        self.points_big_label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        pts_layout.addWidget(self.points_big_label, alignment=Qt.AlignHCenter)

        self.points_small_label = QLabel("POINTS AVAILABLE")
        self.points_small_label.setFont(QFont(self.font_family, 12))
        # Removed background for small label as requested
        self.points_small_label.setStyleSheet(f"color: {accent}; background: transparent;")
        self.points_small_label.setAlignment(Qt.AlignCenter)
        self.points_small_label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        sfm = QFontMetrics(QFont(self.font_family, 12))
        self.points_small_label.setMinimumHeight(sfm.height() + 8)
        pts_layout.addWidget(self.points_small_label, alignment=Qt.AlignHCenter)

        # Keep the points widget flexible in width, but fixed vertically (no giant boxed height)
        points_widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        # Ensure the container itself has no background (transparent)
        points_widget.setStyleSheet("background: transparent;")
        left_layout.addWidget(points_widget, alignment=Qt.AlignHCenter)

        root.addWidget(left_frame, stretch=3)

        # RIGHT: image + description
        right_frame = QFrame()
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(8, 8, 8, 8)
        right_layout.setSpacing(12)
        right_frame.setMinimumWidth(340)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(16)
        shadow.setXOffset(0)
        shadow.setYOffset(0)
        shadow.setColor(QColor(0, 0, 0, 180))
        right_frame.setGraphicsEffect(shadow)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background: transparent;")
        self.image_label.setAttribute(Qt.WA_TranslucentBackground, True)
        self.image_label.setAutoFillBackground(False)
        self.image_label.setFixedSize(self.BASE_W, self.BASE_H)
        right_layout.addWidget(self.image_label, alignment=Qt.AlignCenter)

        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setFont(QFont(self.font_family, 10))
        self.desc_label.setStyleSheet(f"color: {accent};")
        self.desc_label.setFixedWidth(self.BASE_W)
        right_layout.addWidget(self.desc_label, alignment=Qt.AlignCenter)

        btn_row = QWidget()
        btn_layout = QHBoxLayout(btn_row)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.setSpacing(12)

        self.reset_btn = QPushButton("[ RESET ]")
        self.reset_btn.setFont(QFont(self.font_family, 12))
        self.reset_btn.clicked.connect(self.reset_to_defaults)
        self.reset_btn.setStyleSheet(f"padding:4px; color: #111; background: {accent}; border-radius:4px;")
        btn_layout.addWidget(self.reset_btn)

        self.done_btn = QPushButton("[ DONE ]")
        self.done_btn.setFont(QFont(self.font_family, 12))
        self.done_btn.setStyleSheet(f"padding:4px; color: #111; background: {accent}; border-radius:4px;")
        self.done_btn.clicked.connect(self._on_done)
        btn_layout.addWidget(self.done_btn)

        right_layout.addWidget(btn_row, alignment=Qt.AlignCenter)
        root.addWidget(right_frame, stretch=2)

        self.update_rows()
        self.select_stat(self.selected_stat)
        self.update_points_display()
        # keep points widget transparent by default (no "warm" background)
        self._update_points_style()

    def get_stat_desc(self, stat):
        return {
            "S": "Strength", "P": "Perception", "E": "Endurance",
            "C": "Charisma", "I": "Intelligence", "A": "Agility", "L": "Luck"
        }.get(stat, "")

    def update_rows(self):
        for k, row in self.stat_rows.items():
            is_sel = (k == self.selected_stat)
            row.set_value(self.stats[k])
            row.set_selected(is_sel)

            # Enable buttons only for selected row and dim others
            row.plus_btn.setEnabled(is_sel)
            row.minus_btn.setEnabled(is_sel)

            # Dim others visually - ensure color string used
            opacity = "1.0" if is_sel else "0.35"
            row.plus_btn.setStyleSheet(f"background: transparent; color: {self.accent_color}; border:none; opacity:{opacity};")
            row.minus_btn.setStyleSheet(f"background: transparent; color: {self.accent_color}; border:none; opacity:{opacity};")

    def select_stat(self, stat):
        if stat not in self.stats:
            return
        self.selected_stat = stat
        try:
            self.setFocus(Qt.OtherFocusReason)
        except Exception:
            pass
        self.update_rows()
        self.set_special_image(stat)
        self._update_long_description(stat)
        self._update_points_style()
        QTimer.singleShot(40, lambda: self._ensure_image_for_current_stat())

    def _update_points_style(self):
        """Keep points widget and labels background-free; color only."""
        try:
            # Ensure container has no background and labels have only color (no background)
            self.points_widget.setStyleSheet("background: transparent;")
            # Use the configured point size to set stylesheet font-size explicitly
            self.points_big_label.setStyleSheet(f"color: {self.accent_color}; font-size: {self.big_point_size}pt; font-weight: bold; background: transparent;")
            self.points_small_label.setStyleSheet(f"color: {self.accent_color}; background: transparent;")
        except Exception:
            # fallback — clear styles
            self.points_widget.setStyleSheet("")
            self.points_big_label.setStyleSheet("")
            self.points_small_label.setStyleSheet("")

    def _select_prev_stat(self):
        keys = list(self.stats.keys())
        idx = keys.index(self.selected_stat) if self.selected_stat in keys else 0
        idx = max(0, idx - 1)
        self.select_stat(keys[idx])

    def _select_next_stat(self):
        keys = list(self.stats.keys())
        idx = keys.index(self.selected_stat) if self.selected_stat in keys else 0
        idx = min(len(keys) - 1, idx + 1)
        self.select_stat(keys[idx])

    def keyPressEvent(self, ev):
        if ev.key() in (Qt.Key_Up, Qt.Key_Left):
            self._select_prev_stat()
            ev.accept()
            return
        if ev.key() in (Qt.Key_Down, Qt.Key_Right):
            self._select_next_stat()
            ev.accept()
            return
        super().keyPressEvent(ev)

    def change_stat(self, stat, delta):
        # Only allow changes to selected stat
        if stat != self.selected_stat:
            return

        old = self.stats[stat]
        new = old + delta
        if new < 1 or new > 10:
            return
        if delta > 0 and self.points_left <= 0:
            return
        if delta > 0:
            self.points_left -= 1
        else:
            self.points_left += 1
        self.stats[stat] = new
        row = self.stat_rows.get(stat)
        if row:
            row.set_value(new)
        for k, r in self.stat_rows.items():
            r.set_selected(k == self.selected_stat)
        self.update_points_display()
        if self.selected_stat == stat:
            self._update_long_description(stat)
            QTimer.singleShot(30, lambda: self.set_special_image(stat))

    def update_points_display(self):
        # Fixed, reliable update of big numeric label + small static text
        self.points_big_label.setText(str(self.points_left))
        self.points_small_label.setText("POINTS AVAILABLE")
        self._update_done_button_state()

    def _update_done_button_state(self):
        try:
            c = Character(
                stats=self.stats.copy(),
                points_left=self.points_left,
                default_stat_val=self.default_stat_val,
                default_pool=self.default_pool
            )
            ok = getattr(c, "validate", lambda: True)()
        except Exception:
            ok = False
        if hasattr(self, "done_btn") and self.done_btn is not None:
            self.done_btn.setEnabled(bool(ok))

    def reset_to_defaults(self):
        self.stats = {s: self.default_stat_val for s in "SPECIAL"}
        self.points_left = self.default_pool
        self.update_rows()
        self.update_points_display()
        if self.selected_stat in self.stats:
            self.set_special_image(self.selected_stat)
            self._update_long_description(self.selected_stat)
            self._update_points_style()
            QTimer.singleShot(40, lambda: self._ensure_image_for_current_stat())

    def _update_long_description(self, stat):
        longdesc = self.special_descriptions.get(stat, "")
        self.desc_label.setText(longdesc)

    def set_special_image(self, stat):
        filename = self.special_images.get(stat)
        if not filename:
            self.image_label.clear()
            self.current_movie = None
            self.current_pixmap = None
            return

        path = os.path.join(self.assets_path, filename)
        self._update_long_description(stat)

        if not os.path.exists(path):
            self.image_label.clear()
            self.current_movie = None
            self.current_pixmap = None
            return

        if self.current_movie:
            try:
                self.current_movie.stop()
            except Exception:
                pass
            self.current_movie = None

        movie = QMovie(path)
        if movie.isValid():
            size = self.image_label.size()
            if size.width() <= 0 or size.height() <= 0:
                size = QSize(self.BASE_W, self.BASE_H)
            movie.setScaledSize(size)
            try:
                movie.setCacheMode(QMovie.CacheAll)
            except Exception:
                pass
            try:
                delay_ms = movie.nextFrameDelay()
                if delay_ms and delay_ms > 0:
                    original_fps = 1000.0 / delay_ms
                    speed_percent = int(self.desired_fps / original_fps * 100)
                    speed_percent = max(1, min(1000, speed_percent))
                    movie.setSpeed(speed_percent)
            except Exception:
                pass

            self.image_label.setMovie(movie)
            movie.start()
            self.current_movie = movie
            self.current_pixmap = None
            return

        pix = QPixmap(path)
        if pix and not pix.isNull():
            target_w = self.image_label.width() or self.BASE_W
            scaled = pix.scaledToWidth(target_w, Qt.SmoothTransformation) if pix.width() > target_w else pix
            self.image_label.setPixmap(scaled)
            self.image_label.setFixedHeight(scaled.height())
            self.current_pixmap = pix
            self.current_movie = None
            return

        self.image_label.clear()
        self.current_movie = None
        self.current_pixmap = None

    def _ensure_image_for_current_stat(self):
        # mirror SkillsPage approach: if image_label too small, retry shortly, else reload scaled image
        if self.image_label.width() < 10:
            QTimer.singleShot(40, self._ensure_image_for_current_stat)
            return
        try:
            self.set_special_image(self.selected_stat)
        except Exception:
            pass

    def _on_done(self):
        character = Character(
            stats=self.stats.copy(),
            points_left=self.points_left,
            default_stat_val=self.default_stat_val,
            default_pool=self.default_pool
        )
        if getattr(character, "validate", lambda: True)():
            try:
                self.done_requested.emit(character)
            except Exception as e:
                print(f"ERROR emitting done_requested: {e}")
        else:
            print("SpecialPage: cannot emit done_requested — character invalid")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        parent_w = self.width()
        if parent_w < 900:
            fraction = 0.32
        elif parent_w < 1200:
            fraction = 0.40
        else:
            fraction = 0.45
        right_w = int(parent_w * fraction)
        new_w = max(self.BASE_W, min(self.MAX_W, right_w))
        new_h = int(new_w * self.ASPECT)

        # Resize image and description on right
        self.image_label.setFixedSize(new_w, new_h)
        self.desc_label.setFixedWidth(new_w)

        # Adjust movie or pixmap scaling
        if self.current_movie:
            try:
                self.current_movie.setScaledSize(QSize(new_w, new_h))
            except Exception:
                pass
        elif self.current_pixmap:
            scaled = self.current_pixmap.scaledToWidth(new_w, Qt.SmoothTransformation) if self.current_pixmap.width() > new_w else self.current_pixmap
            self.image_label.setPixmap(scaled)
            self.image_label.setFixedHeight(scaled.height())

        # Expand the reserved mini description width to use the right-side available space
        try:
            left_w = self.left_frame.width() if hasattr(self, "left_frame") else int(self.width() * 0.6)
            # give the mini description up to ~42% of the left column but not less than the configured minimum
            new_mini_w = max(self.mini_min_width, int(left_w * 0.42))
            for r in self.stat_rows.values():
                try:
                    r.mini_label.setFixedWidth(new_mini_w)
                except Exception:
                    pass
            # Also adjust the points widget width so it looks balanced and uses available room
            try:
                # cap at a sensible maximum so it doesn't become too wide
                max_pw = max(320, min(int(left_w * 0.75), 560))
                self.points_widget.setMaximumWidth(max_pw)
            except Exception:
                pass
        except Exception:
            pass

        QTimer.singleShot(30, lambda: self._ensure_image_for_current_stat())