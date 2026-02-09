from typing import Dict
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QHBoxLayout, QFrame, QSizePolicy, QPushButton, QListView
)
from PySide6.QtCore import Qt, Signal, QTimer, QSize
from PySide6.QtGui import QFont, QPixmap, QFontMetrics
import os

from ..styles import ACCENT_YELLOW
from ..models.character import Character


class SkillListItem(QWidget):
    """Skill row with marker | name | value"""
    def __init__(self, name: str, value: int, font_family: str, selected: bool = False):
        super().__init__()
        self.name = name
        self.base_value = int(value)
        self.font_family = font_family

        # Make the whole widget able to expand horizontally inside the QListWidget
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        layout = QHBoxLayout(self)
        # Increase vertical padding inside the widget for a "bigger" click area
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        self.marker = QLabel()
        self.marker.setFixedWidth(24)  # Slightly wider for the block
        self.marker.setAlignment(Qt.AlignCenter)
        self.marker.setFont(QFont(self.font_family, 14))  # Larger font for marker
        layout.addWidget(self.marker)

        self.label = QLabel(name)
        self.label.setFont(QFont(self.font_family, 14))
        # Allow the name label to expand to take available horizontal space
        self.label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        # Remove extra internal margins on the label to avoid accidental clipping
        self.label.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)

        self.val_label = QLabel()
        self.val_label.setFont(QFont(self.font_family, 14))
        self.val_label.setFixedWidth(60)
        self.val_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(self.val_label)

        # Compute a safe minimum height using the font metrics so descenders (g, y, p, etc.)
        # are not clipped. Use lineSpacing which includes descent + leading.
        fm = QFontMetrics(self.label.font())
        self._min_height = fm.lineSpacing() + 16
        self.setMinimumHeight(self._min_height)

        self.set_selected(selected)

    def sizeHint(self) -> QSize:
        # Provide a slightly larger sizeHint so the QListWidget gives more room for the widget
        sh = super().sizeHint()
        return QSize(max(sh.width(), 300), max(sh.height(), self._min_height))

    def set_selected(self, selected: bool):
        """Styles the item when it is actually 'Tagged' (one of the 3 selected)"""
        if selected:
            self.marker.setText("■")
            self.marker.setStyleSheet(f"color: {ACCENT_YELLOW};")
            self.label.setStyleSheet(f"color: {ACCENT_YELLOW}; font-weight: bold;")
            self.val_label.setStyleSheet(f"color: {ACCENT_YELLOW}; font-weight: bold;")

            # Stronger background for the tagged item
            self.setStyleSheet(f"background-color: rgba(255, 213, 44, 50); border-radius: 4px;")
            val = min(100, self.base_value + 15)
        else:
            self.marker.setText("")
            self.marker.setStyleSheet(f"color: {ACCENT_YELLOW};")  # Default text color
            self.label.setStyleSheet(f"color: {ACCENT_YELLOW}; font-weight: normal;")
            self.val_label.setStyleSheet(f"color: {ACCENT_YELLOW}; font-weight: normal;")

            # Transparent background when not tagged (lets the ListWidget focus show through)
            self.setStyleSheet("background-color: transparent;")
            val = self.base_value

        self.val_label.setText(f"{val}%")

    def update_base_value(self, new_base: int):
        self.base_value = int(new_base)
        self.set_selected(bool(self.marker.text()))


class SkillsPage(QWidget):
    back_requested = Signal()
    # New signal that emits a Character snapshot when the user is done
    done_requested = Signal(object)

    DISPLAY_ORDER = [
        "Barter", "Big Guns", "Energy Weapons", "Explosives", "Lockpick", "Medicine",
        "Melee Weapons", "Repair", "Science", "Small Guns", "Sneak", "Speech", "Unarmed",
    ]

    SKILL_IMAGE_MAP = {
        "Barter": "Barter.webp", "Big Guns": "BigGuns.webp", "Energy Weapons": "EnergyWeapons.webp",
        "Explosives": "Explosives.webp", "Lockpick": "Lockpick.webp", "Medicine": "Medicine.webp",
        "Melee Weapons": "MeleeWeapons.webp", "Repair": "Repair.webp", "Science": "Science.webp",
        "Small Guns": "SmallGuns.webp", "Sneak": "Sneak.webp", "Speech": "Speech.webp",
        "Unarmed": "Unarmed.webp",
    }

    def __init__(self, character: Character, font_family: str = None, parent=None):
        super().__init__(parent)
        self.font_family = font_family or "VT323"
        self.character = character.clone() if isinstance(character, Character) else Character()
        self.base_skills = self.character.compute_skills()
        self.selected_skills = set()
        self.skill_descriptions = self._build_skill_metadata()

        root = QHBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(32)

        # === LEFT PANEL ===
        left = QFrame()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)

        # Title Row
        title_row = QHBoxLayout()
        title_label = QLabel("SKILLS")
        title_label.setFont(QFont(self.font_family, 24))
        title_label.setStyleSheet(f"color: {ACCENT_YELLOW}; font-weight: bold;")

        self.counter_label = QLabel("0/3 TAGGED")
        self.counter_label.setFont(QFont(self.font_family, 24))
        self.counter_label.setStyleSheet(f"color: {ACCENT_YELLOW};")

        title_row.addWidget(title_label)
        title_row.addStretch()
        title_row.addWidget(self.counter_label)
        left_layout.addLayout(title_row)

        # Separator Line
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Plain)
        line.setStyleSheet(f"color: {ACCENT_YELLOW}; border: 1px solid {ACCENT_YELLOW};")
        line.setFixedHeight(2)
        left_layout.addWidget(line)

        # The List Widget
        self.list_widget = QListWidget()
        # Hide both scrollbars; we will manage item sizing so horizontal scroll never appears.
        self.list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        # Allow the list to recompute item sizes when its viewport changes
        self.list_widget.setResizeMode(QListView.Adjust)
        self.list_widget.setUniformItemSizes(False)
        self.list_widget.setSpacing(4)

        # Styling improvements
        self.list_widget.setStyleSheet(f"""
            QListWidget {{
                background: transparent;
                border: none;
                outline: none;
            }}
            QListWidget::item {{
                background: transparent;
                border: 1px solid transparent;
                padding: 2px;
                margin-bottom: 4px; /* Space between items */
            }}
            QListWidget::item:hover {{
                background: rgba(255, 213, 44, 15);
                border: 1px solid rgba(255, 213, 44, 50);
            }}
            QListWidget::item:selected {{
                background: rgba(255, 213, 44, 25);
                border: 1px solid {ACCENT_YELLOW}; /* Sharp Yellow Border */
            }}
            QListWidget::item:focus {{
                outline: none;
            }}
        """)

        left_layout.addWidget(self.list_widget)
        root.addWidget(left, stretch=4)  # Give list more width

        # === RIGHT PANEL ===
        right = QFrame()
        right_layout = QVBoxLayout(right)
        right_layout.setSpacing(20)
        right_layout.setContentsMargins(10, 0, 0, 0)

        # Image Container
        img_frame = QFrame()
        img_frame.setStyleSheet(f"border: 2px solid {ACCENT_YELLOW}; background: rgba(0,0,0,0.3);")
        img_layout = QVBoxLayout(img_frame)
        img_layout.setContentsMargins(4, 4, 4, 4)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        img_layout.addWidget(self.image_label)

        right_layout.addWidget(img_frame, stretch=4)

        # Description Box
        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setFont(QFont(self.font_family, 14))
        self.desc_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.desc_label.setStyleSheet(f"""
            color: {ACCENT_YELLOW};
            padding: 10px;
            background: transparent;
        """)
        right_layout.addWidget(self.desc_label, stretch=2)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        back_btn = QPushButton("[ BACK ]")
        self._style_button(back_btn)
        back_btn.clicked.connect(lambda: self.back_requested.emit())
        btn_row.addWidget(back_btn)

        done_btn = QPushButton("[ DONE ]")
        self._style_button(done_btn)
        btn_row.addWidget(done_btn)

        right_layout.addLayout(btn_row)
        root.addWidget(right, stretch=5)

        # Signals
        self.list_widget.itemClicked.connect(self._on_item_clicked)
        self.list_widget.currentRowChanged.connect(self._on_selection_changed)

        # Init
        self._populate_list()

        # Delay selection and a layout pass so size hints match the actual viewport width
        QTimer.singleShot(50, self._initialize_selection)
        QTimer.singleShot(60, self._update_item_size_hints)

        # Wire the done button to emit the done_requested signal with current Character snapshot
        done_btn.clicked.connect(self._on_done)

    def _style_button(self, btn):
        btn.setFont(QFont(self.font_family, 14))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                padding: 8px 24px;
                color: #111;
                background: {ACCENT_YELLOW};
                border: none;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: #ffe066; }}
            QPushButton:pressed {{ background: #ccaa22; }}
        """)

    def _populate_list(self):
        for name in self.DISPLAY_ORDER:
            val = int(self.base_skills.get(name, 0))
            item = QListWidgetItem()
            widget = SkillListItem(name, val, self.font_family)

            # Ensure widget layout has a chance to calculate a sensible size before applying to the item
            widget.adjustSize()
            item.setSizeHint(widget.sizeHint())

            item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)

            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, widget)

    def _initialize_selection(self):
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

    def _on_item_clicked(self, item):
        widget = self.list_widget.itemWidget(item)
        name = widget.name

        if name in self.selected_skills:
            self.selected_skills.remove(name)
        else:
            if len(self.selected_skills) >= 3:
                # Optional: Add a shake animation or sound here
                return
            self.selected_skills.add(name)

        widget.set_selected(name in self.selected_skills)
        self.counter_label.setText(f"{len(self.selected_skills)}/3 TAGGED")

    def _on_selection_changed(self, row):
        if row < 0:
            return
        widget = self.list_widget.itemWidget(self.list_widget.item(row))
        skill_name = widget.name

        desc = self.skill_descriptions.get(skill_name, {}).get("desc", "")
        self.desc_label.setText(f"{skill_name.upper()}\n\n{desc}")

        self._rescale_current_image()

    def _rescale_current_image(self):
        row = self.list_widget.currentRow()
        if row < 0:
            return

        # Ensure label has size before scaling
        if self.image_label.width() < 10:
            QTimer.singleShot(50, self._rescale_current_image)
            return

        widget = self.list_widget.itemWidget(self.list_widget.item(row))
        skill_name = widget.name
        img_path = self._get_skill_image_path(skill_name)

        if img_path and os.path.exists(img_path):
            pm = QPixmap(img_path)
            if not pm.isNull():
                scaled = pm.scaled(
                    self.image_label.size() * 0.9,  # 90% of container to keep margin
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.image_label.setPixmap(scaled)
        else:
            self.image_label.clear()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Update item size hints so widgets get the full viewport width and text won't be clipped
        self._update_item_size_hints()
        self._rescale_current_image()

    def _update_item_size_hints(self):
        # Force each QListWidgetItem to match the list viewport width so the embedded widget has full horizontal space.
        viewport_width = self.list_widget.viewport().width()
        if viewport_width <= 0:
            return
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            widget = self.list_widget.itemWidget(item)
            if widget:
                h = widget.sizeHint().height()
                # Subtract margin to avoid horizontal scrollbar
                item.setSizeHint(QSize(max(100, viewport_width - 8), h))

    def _build_skill_metadata(self):
        return {
            "Barter": {"desc": "Skill in trading and negotiation. Affects buying and selling prices and is used to negotiate better quest rewards."},
            "Big Guns": {"desc": "Operation of heavy weapons including miniguns, rocket launchers, and flamethrowers."},
            "Energy Weapons": {"desc": "Skill in using advanced energy-based weapons such as laser and plasma arms."},
            "Explosives": {"desc": "Skill in handling explosive weapons, disarming mines, and crafting or modifying explosives."},
            "Lockpick": {"desc": "Skill in opening locked doors and containers without the proper key."},
            "Medicine": {"desc": "Skill in treating injuries, using medical tools, and crafting medical supplies, excluding chems."},
            "Melee Weapons": {"desc": "Skill in close-combat fighting using weapons such as knives, clubs, and blades."},
            "Repair": {"desc": "Skill in repairing equipment and crafting or modifying items and ammunition."},
            "Science": {"desc": "Skill in hacking terminals, crafting chems, recycling energy ammunition, and passing science-based dialogue checks."},
            "Small Guns": {"desc": "Use and maintenance of small firearms such as pistols, SMGs, and rifles."},
            "Sneak": {"desc": "Skill in moving quietly, remaining undetected, and stealing without being noticed."},
            "Speech": {"desc": "Skill in persuasion and manipulation. Used to influence dialogue outcomes, avoid combat, gain information, and secure better quest rewards."},
            "Unarmed": {"desc": "Skill in hand-to-hand combat using fists and martial techniques."},
        }

    def _get_skill_image_path(self, skill_name: str) -> str:
        filename = self.SKILL_IMAGE_MAP.get(skill_name)
        if not filename:
            return ""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = current_dir
        while os.path.basename(project_root) != "vault_terminal_app" and project_root != os.path.dirname(project_root):
            project_root = os.path.dirname(project_root)
        assets_path = os.path.join(project_root, "assets", "SKILLS")
        return os.path.join(assets_path, filename)

    def _on_done(self):
        """Emit done_requested with the current Character snapshot (if valid)."""
        # Snapshot the character (clone) and emit if valid
        try:
            char = self.character.clone()
        except Exception:
            char = Character(
                stats=self.character.stats.copy() if hasattr(self.character, "stats") else {s:5 for s in "SPECIAL"},
                points_left=getattr(self.character, "points_left", 5),
                default_stat_val=getattr(self.character, "default_stat_val", 5),
                default_pool=getattr(self.character, "default_pool", 5)
            )
        if getattr(char, "validate", lambda: True)():
            try:
                self.done_requested.emit(char)
            except Exception as e:
                print(f"ERROR emitting done_requested from SkillsPage: {e}")
        else:
            print("SkillsPage: cannot emit done_requested — character invalid")