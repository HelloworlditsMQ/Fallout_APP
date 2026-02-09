from typing import Dict
import os

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QStackedWidget, QListWidget, QListWidgetItem, QProgressBar, QLineEdit,
    QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, QSize, QTimer, Signal
from PySide6.QtGui import QFont, QMovie, QPixmap

from ..styles import ACCENT_YELLOW
from ..models.character import Character

# Minimal skill metadata (kept local to avoid circular imports)
_SKILL_METADATA = {
    "Barter": "Skill in trading and negotiation. Affects buying/selling prices.",
    "Big Guns": "Operation of heavy weapons such as miniguns and rocket launchers.",
    "Energy Weapons": "Skill in using laser and plasma arms.",
    "Explosives": "Handling explosive weapons and traps.",
    "Lockpick": "Opening locked doors and containers without keys.",
    "Medicine": "Treating injuries and using medical tools.",
    "Melee Weapons": "Close combat using knives, clubs and blades.",
    "Repair": "Repairing and modifying equipment and crafting ammo.",
    "Science": "Hacking terminals and crafting high-tech items.",
    "Small Guns": "Use and maintenance of small firearms such as pistols and rifles.",
    "Sneak": "Moving quietly and remaining undetected.",
    "Speech": "Persuasion and dialogue influence.",
    "Unarmed": "Hand-to-hand combat skill."
}

# Recreate SPECIAL descriptions locally (no import from special module)
_SPECIAL_DESCRIPTIONS = {
    "S": "Strength is a measure of your raw physical power. It affects how much you can carry, and the damage of melee attacks.",
    "P": "Perception is environmental awareness and affects hit chance in V.A.T.S.",
    "E": "Endurance affects total Health and stamina drain.",
    "C": "Charisma affects persuasion and prices when you barter.",
    "I": "Intelligence affects experience gain and tech skills.",
    "A": "Agility affects Action Points and stealth abilities.",
    "L": "Luck affects criticals and chance-based outcomes."
}


class PlayerPage(QWidget):
    """
    Player / Pip-Boy-like page with three sections:
      - STATUS: shows animated player gif, name entry box, HP/Level/AP boxes
      - SPECIAL: shows read-only SPECIAL list and descriptions (values from Character)
      - SKILLS: shows read-only skills computed from Character

    Navigation:
      - Top tabs: STATUS / SPECIAL / SKILLS (switch the stacked area)
      - Bottom: Start Game (no-op currently) and Back (emits back_requested)
    """

    back_requested = Signal()
    start_requested = Signal(object)  # emits Character when Start is pressed

    def __init__(self, character: Character = None, font_family: str = None, parent=None):
        super().__init__(parent)
        self.font_family = font_family or "VT323"
        self.character = character.clone() if isinstance(character, Character) else Character()
        self.accent = ACCENT_YELLOW

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        # Top tabs
        tabs_row = QHBoxLayout()
        tabs_row.setSpacing(8)

        self.status_btn = QPushButton("STATUS")
        self.special_btn = QPushButton("SPECIAL")
        self.skills_btn = QPushButton("SKILLS")
        for btn in (self.status_btn, self.special_btn, self.skills_btn):
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFont(QFont(self.font_family, 12))
            btn.setFlat(True)
            btn.setStyleSheet(self._tab_style(active=(btn is self.status_btn)))
        self.status_btn.clicked.connect(lambda: self._set_tab(0))
        self.special_btn.clicked.connect(lambda: self._set_tab(1))
        self.skills_btn.clicked.connect(lambda: self._set_tab(2))

        tabs_row.addWidget(self.status_btn)
        tabs_row.addWidget(self.special_btn)
        tabs_row.addWidget(self.skills_btn)
        tabs_row.addStretch()
        root.addLayout(tabs_row)

        # Stacked content area
        self.stack = QStackedWidget()
        self.stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._build_status_tab()
        self._build_special_tab()
        self._build_skills_tab()

        root.addWidget(self.stack, stretch=1)

        # Bottom action row: Back at left, Start Journey at right
        bottom_row = QHBoxLayout()
        self.back_btn = QPushButton("[ BACK ]")
        self.back_btn.setFont(QFont(self.font_family, 12))
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.setStyleSheet(f"padding:6px; background:{self.accent}; color:#111;")
        self.back_btn.clicked.connect(lambda: self.back_requested.emit())
        bottom_row.addWidget(self.back_btn, alignment=Qt.AlignLeft)

        bottom_row.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # CHANGED: Changed "START GAME" to "START JOURNEY"
        self.start_btn = QPushButton("[ START JOURNEY ]")
        self.start_btn.setFont(QFont(self.font_family, 14))
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.start_btn.setStyleSheet(f"padding:8px 24px; background:{self.accent}; color:#111; font-weight:bold;")
        self.start_btn.clicked.connect(self._on_start)
        bottom_row.addWidget(self.start_btn, alignment=Qt.AlignRight)

        root.addLayout(bottom_row)

        QTimer.singleShot(40, self._refresh_all)

    def _tab_style(self, active=False):
        if active:
            return f"color: {self.accent}; font-weight:bold; text-decoration: underline;"
        return f"color: {self.accent};"

    def _set_tab(self, idx: int):
        self.stack.setCurrentIndex(idx)
        self.status_btn.setStyleSheet(self._tab_style(active=(idx == 0)))
        self.special_btn.setStyleSheet(self._tab_style(active=(idx == 1)))
        self.skills_btn.setStyleSheet(self._tab_style(active=(idx == 2)))
        QTimer.singleShot(30, self._refresh_current_tab)

    #
    # STATUS tab
    #
    def _build_status_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignTop)

        # Character GIF (centered). Asset: assets/PLAYER/Player.gif
        self.player_movie_label = QLabel()
        self.player_movie_label.setAlignment(Qt.AlignCenter)
        # Use a square area so the gif doesn't collapse into a thin line
        size = QSize(260, 260)
        self.player_movie_label.setFixedSize(size)
        self.player_movie_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        layout.addWidget(self.player_movie_label, alignment=Qt.AlignHCenter)

        # Name box area - centered and narrow
        name_box = QFrame()
        name_layout = QVBoxLayout(name_box)
        name_layout.setContentsMargins(6, 6, 6, 6)
        name_layout.setSpacing(6)
        name_box.setStyleSheet(f"border:3px solid rgba(255,213,44,0.12); background: transparent;")
        name_box.setFixedWidth(260)  # keep it aligned with gif width
        
        # FIX #1: Add a spacer before the name input to lower it
        name_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter name")
        self.name_edit.setFont(QFont(self.font_family, 12))
        # Use accent-yellowish placeholder and text color matching app palette
        # qproperty-placeholderTextColor is supported by Qt to style placeholder color
        self.name_edit.setStyleSheet(
            "QLineEdit { padding:8px; background: rgba(0,0,0,0.0); color: %s; border: none; }"
            "QLineEdit:qproperty-placeholderTextColor { color: rgba(255,213,44,0.75); }" % self.accent
        )
        name_layout.addWidget(self.name_edit)
        
        # FIX #1: Add a spacer after the name input too
        name_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        
        # center name box
        hb = QHBoxLayout()
        hb.addStretch()
        hb.addWidget(name_box)
        hb.addStretch()
        layout.addLayout(hb)


        # Bars row: 3 boxes (HP | LEVEL | AP) with light-yellow backgrounds
        bars_row = QHBoxLayout()
        bars_row.setSpacing(12)

        # HP box
        self.hp_box = QFrame()
        self.hp_box.setStyleSheet(f"background: {self.accent}; border-radius:4px;")
        self.hp_box.setFixedWidth(140)
        hp_layout = QVBoxLayout(self.hp_box)
        hp_layout.setContentsMargins(8, 6, 8, 6)
        self.hp_label = QLabel("HP 0/0")
        self.hp_label.setFont(QFont(self.font_family, 11))
        self.hp_label.setStyleSheet("color: #111;")  # dark text on yellow box
        hp_layout.addWidget(self.hp_label, alignment=Qt.AlignCenter)
        bars_row.addWidget(self.hp_box, alignment=Qt.AlignLeft)

        # LEVEL box - UPDATED: Level progress with "LEVEL 1" label above
        level_frame = QFrame()
        level_frame.setStyleSheet(f"background: rgba(255,213,44,0.08); border-radius:4px;")
        lev_layout = QVBoxLayout(level_frame)
        lev_layout.setContentsMargins(6, 4, 6, 4)
        lev_layout.setSpacing(4)  # Add spacing between label and progress bar
        
        # ADDED: "LEVEL 1" label above the progress bar
        self.level_label = QLabel("LEVEL 1")
        self.level_label.setFont(QFont(self.font_family, 10, QFont.Bold))
        self.level_label.setStyleSheet(f"color: {self.accent};")
        self.level_label.setAlignment(Qt.AlignCenter)
        lev_layout.addWidget(self.level_label)
        
        self.level_bar = QProgressBar()
        self.level_bar.setMaximum(100)
        self.level_bar.setValue(0)
        self.level_bar.setTextVisible(True)
        self.level_bar.setFixedHeight(14)
        # UPDATED: Use accent color for the progress chunk
        self.level_bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid rgba(255,213,44,0.12); 
                background: rgba(0,0,0,0.25); 
                color: {self.accent};
                font-size: 9px;
            }}
            QProgressBar::chunk {{
                background: {self.accent};
            }}
        """)
        lev_layout.addWidget(self.level_bar)
        bars_row.addWidget(level_frame, stretch=1)

        # AP box
        self.ap_box = QFrame()
        self.ap_box.setStyleSheet(f"background: {self.accent}; border-radius:4px;")
        self.ap_box.setFixedWidth(140)
        ap_layout = QVBoxLayout(self.ap_box)
        ap_layout.setContentsMargins(8, 6, 8, 6)
        self.ap_label = QLabel("AP 0/0")
        self.ap_label.setFont(QFont(self.font_family, 11))
        self.ap_label.setStyleSheet("color: #111;")
        ap_layout.addWidget(self.ap_label, alignment=Qt.AlignCenter)
        bars_row.addWidget(self.ap_box, alignment=Qt.AlignRight)

        layout.addLayout(bars_row)

        self.stack.addWidget(w)

    #
    # SPECIAL tab (read-only display of Character.stats)
    #
    def _build_special_tab(self):
        w = QWidget()
        layout = QHBoxLayout(w)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(12)

        # Left: list of SPECIAL names + values
        left_col = QVBoxLayout()
        left_col.setSpacing(6)
        self.special_list = QListWidget()
        self.special_list.setSpacing(4)
        # Prevent default blue selection; use accent color and no hover-blue
        self.special_list.setStyleSheet(
            f"QListWidget{{background: transparent; border: none; color: {self.accent};}}"
            f"QListWidget::item:selected{{ background: rgba(255,213,44,0.12); color: {self.accent}; }}"
            f"QListWidget::item:hover{{ background: rgba(255,213,44,0.06); }}"
        )
        self.special_list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        left_col.addWidget(self.special_list)
        layout.addLayout(left_col, stretch=3)

        # Right: larger animated stat image + description
        right_col = QVBoxLayout()
        right_col.setSpacing(8)
        
        # FIX #2: Make the SPECIAL image bigger
        self.stat_image_label = QLabel()
        self.stat_image_label.setAlignment(Qt.AlignCenter)
        # INCREASED size from 320x220 to 360x260
        self.stat_image_label.setFixedSize(360, 260)
        self.stat_image_label.setStyleSheet(f"border: 1px solid rgba(255,213,44,0.2);")
        right_col.addWidget(self.stat_image_label)
        
        # Create a frame for the description with title
        desc_frame = QFrame()
        desc_frame.setStyleSheet(f"border: 1px solid rgba(255,213,44,0.1); border-radius: 4px; padding: 8px;")
        desc_layout = QVBoxLayout(desc_frame)
        desc_layout.setContentsMargins(8, 8, 8, 8)
        
        # FIX #3: Add a title for the SPECIAL attribute
        self.stat_name_label = QLabel()
        self.stat_name_label.setFont(QFont(self.font_family, 14, QFont.Bold))
        self.stat_name_label.setStyleSheet(f"color: {self.accent}; margin-bottom: 8px;")
        desc_layout.addWidget(self.stat_name_label)
        
        self.stat_desc = QLabel()
        self.stat_desc.setWordWrap(True)
        self.stat_desc.setStyleSheet(f"color: {self.accent};")
        desc_layout.addWidget(self.stat_desc)
        
        right_col.addWidget(desc_frame, stretch=1)
        layout.addLayout(right_col, stretch=4)

        self.special_list.itemClicked.connect(self._on_special_item_clicked)

        self.stack.addWidget(w)

    def _populate_special_list(self):
        self.special_list.clear()
        for k in "SPECIAL":
            name = {
                "S": "Strength", "P": "Perception", "E": "Endurance",
                "C": "Charisma", "I": "Intelligence", "A": "Agility", "L": "Luck"
            }[k]
            val = self.character.stats.get(k, 5)
            it = QListWidgetItem(f"{name:12s}    {val}")
            self.special_list.addItem(it)

    def _on_special_item_clicked(self, item: QListWidgetItem):
        text = item.text()
        left = text.split()[0].upper()
        key_map = {
            "STRENGTH": "S", "PERCEPTION": "P", "ENDURANCE": "E",
            "CHARISMA": "C", "INTELLIGENCE": "I", "AGILITY": "A", "LUCK": "L"
        }
        k = key_map.get(left, "S")
        self._show_special_image_and_desc(k)

    def _show_special_image_and_desc(self, stat_key: str):
        # FIX #3: Set the attribute name first
        stat_names = {
            "S": "STRENGTH",
            "P": "PERCEPTION",
            "E": "ENDURANCE",
            "C": "CHARISMA",
            "I": "INTELLIGENCE",
            "A": "AGILITY",
            "L": "LUCK"
        }
        self.stat_name_label.setText(stat_names.get(stat_key, ""))
        
        filename = {
            "S": "FO4Strength.webp",
            "P": "FO4Perception.webp",
            "E": "FO4Endurance.webp",
            "C": "FO4Charisma.webp",
            "I": "FO4Intelligence.webp",
            "A": "FO4Agility.webp",
            "L": "FO4Luck.webp"
        }.get(stat_key)
        
        if not filename:
            self.stat_image_label.clear()
            self.stat_desc.setText("")
            return
            
        path = self._stat_asset_path(filename)
        if path and os.path.exists(path):
            movie = QMovie(path)
            if movie.isValid():
                movie.setScaledSize(self.stat_image_label.size())
                self.stat_image_label.setMovie(movie)
                movie.start()
            else:
                pm = QPixmap(path)
                if not pm.isNull():
                    scaled = pm.scaled(self.stat_image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    self.stat_image_label.setPixmap(scaled)
        else:
            self.stat_image_label.clear()
            
        # FIX #3: Always set the description
        self.stat_desc.setText(_SPECIAL_DESCRIPTIONS.get(stat_key, "No description available."))

    def _stat_asset_path(self, filename: str) -> str:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = current_dir
        while os.path.basename(project_root) != "vault_terminal_app" and project_root != os.path.dirname(project_root):
            project_root = os.path.dirname(project_root)
        if os.path.basename(project_root) != "vault_terminal_app":
            project_root = current_dir
        return os.path.join(project_root, "assets", "SPECIAL", filename)

    #
    # SKILLS tab (read-only)
    #
    def _build_skills_tab(self):
        w = QWidget()
        layout = QHBoxLayout(w)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(12)

        self.skills_list = QListWidget()
        self.skills_list.setSpacing(6)
        self.skills_list.setStyleSheet(
            f"QListWidget{{background: transparent; border: none; color: {self.accent};}}"
            f"QListWidget::item:selected{{ background: rgba(255,213,44,0.12); color: {self.accent}; }}"
            f"QListWidget::item:hover{{ background: rgba(255,213,44,0.06); }}"
        )
        self.skills_list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        layout.addWidget(self.skills_list, stretch=3)

        right_col = QVBoxLayout()
        right_col.setSpacing(8)
        
        # FIX #2: Make the skill image bigger
        self.skill_image_label = QLabel()
        self.skill_image_label.setAlignment(Qt.AlignCenter)
        # INCREASED size from 260x180 to 300x220
        self.skill_image_label.setFixedSize(300, 220)
        self.skill_image_label.setStyleSheet(f"border: 1px solid rgba(255,213,44,0.2);")
        right_col.addWidget(self.skill_image_label)
        
        # Create a frame for the description with title
        skill_desc_frame = QFrame()
        skill_desc_frame.setStyleSheet(f"border: 1px solid rgba(255,213,44,0.1); border-radius: 4px; padding: 8px;")
        skill_desc_layout = QVBoxLayout(skill_desc_frame)
        skill_desc_layout.setContentsMargins(8, 8, 8, 8)
        
        # FIX #3: Add a title for the skill name
        self.skill_name_label = QLabel()
        self.skill_name_label.setFont(QFont(self.font_family, 14, QFont.Bold))
        self.skill_name_label.setStyleSheet(f"color: {self.accent}; margin-bottom: 8px;")
        skill_desc_layout.addWidget(self.skill_name_label)
        
        self.skill_desc_label = QLabel()
        self.skill_desc_label.setWordWrap(True)
        self.skill_desc_label.setStyleSheet(f"color: {self.accent};")
        skill_desc_layout.addWidget(self.skill_desc_label)
        
        right_col.addWidget(skill_desc_frame, stretch=1)
        layout.addLayout(right_col, stretch=4)

        self.skills_list.itemClicked.connect(self._on_skill_clicked)

        self.stack.addWidget(w)

    def _populate_skills_list(self):
        self.skills_list.clear()
        skills = self.character.compute_skills()
        order = [
            "Barter", "Big Guns", "Energy Weapons", "Explosives", "Lockpick", "Medicine",
            "Melee Weapons", "Repair", "Science", "Small Guns", "Sneak", "Speech", "Unarmed"
        ]
        for name in order:
            val = skills.get(name, 0)
            it = QListWidgetItem(f"{name:18s}    {val}%")
            self.skills_list.addItem(it)

        # Make list show all items without scroll: compute height from rows and set fixed height
        count = self.skills_list.count() or 1
        row_h = self.skills_list.sizeHintForRow(0) if count > 0 else 22
        total_h = row_h * count + 8
        # cap so it doesn't grow forever, but large enough for common displays
        max_h = min(total_h, 600)
        self.skills_list.setFixedHeight(max_h)

    def _on_skill_clicked(self, item: QListWidgetItem):
        text = item.text().rstrip()
        # FIX #3: Better parsing of skill name
        # Extract the skill name before the percentage
        parts = text.split()
        # The skill name might be one or two words before the percentage
        if len(parts) >= 3:
            # Handle skills with two words like "Big Guns"
            if parts[0] == "Big" and parts[1] == "Guns":
                name = "Big Guns"
            elif parts[0] == "Energy" and parts[1] == "Weapons":
                name = "Energy Weapons"
            elif parts[0] == "Melee" and parts[1] == "Weapons":
                name = "Melee Weapons"
            elif parts[0] == "Small" and parts[1] == "Guns":
                name = "Small Guns"
            else:
                name = parts[0]  # Single word skill
        else:
            name = parts[0] if parts else ""
        
        # FIX #3: Set the skill name title
        self.skill_name_label.setText(name.upper())
        
        # Get description from metadata
        desc = _SKILL_METADATA.get(name, "No description available.")
        self.skill_desc_label.setText(desc)
        
        # FIX #3: Use correct filename mapping for skill images
        filename_map = {
            "Barter": "Barter.webp",
            "Big Guns": "BigGuns.webp",
            "Big": "BigGuns.webp",  # Also handle single word from list
            "Energy Weapons": "EnergyWeapons.webp",
            "Energy": "EnergyWeapons.webp",
            "Explosives": "Explosives.webp",
            "Lockpick": "Lockpick.webp",
            "Medicine": "Medicine.webp",
            "Melee Weapons": "MeleeWeapons.webp",
            "Melee": "MeleeWeapons.webp",
            "Repair": "Repair.webp",
            "Science": "Science.webp",
            "Small Guns": "SmallGuns.webp",
            "Small": "SmallGuns.webp",
            "Sneak": "Sneak.webp",
            "Speech": "Speech.webp",
            "Unarmed": "Unarmed.webp"
        }
        
        # try to load corresponding image from assets/SKILLS
        filename = filename_map.get(name)
        if filename:
            img_path = self._skill_asset_path(filename)
            if img_path and os.path.exists(img_path):
                pm = QPixmap(img_path)
                if not pm.isNull():
                    scaled = pm.scaled(self.skill_image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    self.skill_image_label.setPixmap(scaled)
                else:
                    self.skill_image_label.clear()
            else:
                self.skill_image_label.clear()
        else:
            self.skill_image_label.clear()

    def _skill_asset_path(self, skill_name: str) -> str:
        # Simplified mapping - just use the filename as is
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = current_dir
        while os.path.basename(project_root) != "vault_terminal_app" and project_root != os.path.dirname(project_root):
            project_root = os.path.dirname(project_root)
        if os.path.basename(project_root) != "vault_terminal_app":
            project_root = current_dir
        return os.path.join(project_root, "assets", "SKILLS", skill_name)

    #
    # Utilities and refreshers
    #
    def _player_asset_path(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = current_dir
        while os.path.basename(project_root) != "vault_terminal_app" and project_root != os.path.dirname(project_root):
            project_root = os.path.dirname(project_root)
        if os.path.basename(project_root) != "vault_terminal_app":
            project_root = current_dir
        return os.path.join(project_root, "assets", "PLAYER", "Player.gif")

    def _refresh_status_tab(self):
        path = self._player_asset_path()
        if os.path.exists(path):
            movie = QMovie(path)
            if movie.isValid():
                # ensure scaled size exactly matches fixed area (square) so image isn't squashed
                size = self.player_movie_label.size()
                movie.setScaledSize(size)
                self.player_movie_label.setMovie(movie)
                movie.start()
            else:
                pm = QPixmap(path)
                if not pm.isNull():
                    scaled = pm.scaled(self.player_movie_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    self.player_movie_label.setPixmap(scaled)
        else:
            self.player_movie_label.clear()

        # HP/AP simple derived values
        E = self.character.stats.get("E", 5)
        A = self.character.stats.get("A", 5)
        max_hp = 30 + (E * 10)
        cur_hp = max_hp
        ap_max = 10 * A
        ap_cur = ap_max

        self.hp_label.setText(f"HP {cur_hp}/{max_hp}")
        self.ap_label.setText(f"AP {ap_cur}/{ap_max}")

        # UPDATED: Level progress calculation and display
        level_percent = min(100, max(0, int((self.character.stats.get("I", 5) - 1) / 9 * 100)))
        self.level_bar.setValue(level_percent)
        # Keep the progress bar text but make it subtle
        self.level_bar.setFormat(f"{level_percent}%")
        
        # "LEVEL 1" label stays as is (it's already set in _build_status_tab)

    def _refresh_special_tab(self):
        self._populate_special_list()
        QTimer.singleShot(30, lambda: self._auto_select_special_item())

    def _auto_select_special_item(self):
        if self.special_list.count() > 0:
            self.special_list.setCurrentRow(0)
            item = self.special_list.currentItem()
            if item:
                self._on_special_item_clicked(item)

    def _refresh_skills_tab(self):
        self._populate_skills_list()
        if self.skills_list.count() > 0:
            self.skills_list.setCurrentRow(0)
            self._on_skill_clicked(self.skills_list.currentItem())

    def _refresh_all(self):
        self._refresh_status_tab()
        self._refresh_special_tab()
        self._refresh_skills_tab()
        QTimer.singleShot(40, self._refresh_current_tab)

    def _refresh_current_tab(self):
        idx = self.stack.currentIndex()
        if idx == 0:
            self._refresh_status_tab()
        elif idx == 1:
            self._refresh_special_tab()
        else:
            self._refresh_skills_tab()

    def _on_start(self):
        char = self.character.clone() if isinstance(self.character, Character) else self.character
        # attach entered name to character if you add a name attribute later
        self.start_requested.emit(char)