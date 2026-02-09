# pages/TheShow.py
# The Show page - Fixed width and style issues
from pathlib import Path
from typing import List, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QSizePolicy, QScrollArea
)
from PySide6.QtCore import Qt, QTimer, QSize, Signal
from PySide6.QtGui import QPixmap, QFont, QColor
import os

# Import colors from styles
try:
    from ..styles import ACCENT_YELLOW
    # Check if BACKGROUND_BLACK exists, if not use default
    try:
        from ..styles import BACKGROUND_BLACK
    except ImportError:
        BACKGROUND_BLACK = "#0A0A0A"
except ImportError:
    # Fallback values if styles.py doesn't have these constants
    ACCENT_YELLOW = "#FFD52C"
    BACKGROUND_BLACK = "#0A0A0A"

class TheShowPage(QWidget):
    """
    "The Show" page with full-width banner and Games page color scheme
    """
    def __init__(self, font_family: str = None, parent=None):
        super().__init__(parent)
        self.font_family = font_family or "VT323"
        self.accent = ACCENT_YELLOW
        self.bg_color = BACKGROUND_BLACK

        # poster filenames (5 posters with arrows)
        self.poster_files = [
            "Show.jpg", "Show_2.jpg", "Show_3.jpg", "Show_4.jpg", "Show_5.jpg"
        ]
        
        # character data with longer descriptions
        self.characters = [
            ("LUCY", "Lucy.webp", 
             "Lucy MacLean is a Vault 33 dweller who embarks on a perilous journey across the wasteland to find her kidnapped father. "
             "Trained as a medic in the vault, she brings a unique skillset to the harsh world above. Her optimism and unwavering belief "
             "in humanity's goodness often clash with the brutal reality of the wasteland. Lucy represents the last generation of "
             "pre-war ideals - a beacon of hope in a world that has largely forgotten what hope looks like. Her journey is one of "
             "discovery, not just of the world outside, but of her own strength and resilience."),
             
            ("MAXIMUS", "Maximus.webp", 
             "Maximus is a dedicated soldier of the Brotherhood of Steel, sworn to protect humanity from the dangers of unchecked technology. "
             "Clad in formidable power armor, he is a force to be reckoned with on any battlefield. Beneath his loyalty to the Brotherhood "
             "lies a man struggling with the rigid dogma of his order. As he encounters survivors who challenge everything he's been taught, "
             "Maximus begins to question whether the ends always justify the means. His character arc explores the conflict between duty "
             "and morality in a world where both concepts have been radically redefined."),
             
            ("THE GHOUL", "TheGoul.webp", 
             "Once known as Cooper Howard, The Ghoul is a 200-year-old irradiated bounty hunter with a complex past that predates the Great War. "
             "His ghoulification has granted him unnaturally extended life but at the cost of his humanity - or so it seems. Cynical, ruthless, "
             "and haunted by memories of the old world, he navigates the wasteland as a mercenary for hire. Beneath his hardened exterior lies "
             "a man trying to make sense of a world that has moved on without him. His journey is one of redemption and reckoning with a past "
             "that won't stay buried."),
             
            ("DOGMEAT", "Dogmeat.webp", 
             "Dogmeat is not just a companion - he's a survivor. This loyal German Shepherd becomes Lucy's most trusted ally after being rescued "
             "from raiders. What makes Dogmeat special is his uncanny intelligence and survival instincts. He can sniff out danger, find hidden "
             "supplies, and navigate treacherous paths that would confuse even experienced wastelanders. In a world where trust is the rarest "
             "commodity, Dogmeat's unwavering loyalty makes him more valuable than any piece of technology. He represents the enduring bond "
             "between humans and animals, even in the most desperate of circumstances.")
        ]

        self.current_poster_index = 0
        self.poster_pixmaps = [None] * len(self.poster_files)

        self._build_ui()
        # Load assets after layout settles
        QTimer.singleShot(100, self._preload_assets_and_render)

    def _assets_root(self):
        """Find the assets directory."""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = current_dir
        while os.path.basename(project_root) != "vault_terminal_app" and project_root != os.path.dirname(project_root):
            project_root = os.path.dirname(project_root)
        if os.path.basename(project_root) != "vault_terminal_app":
            project_root = current_dir
        return os.path.join(project_root, "assets", "TheShow")

    def _build_ui(self):
        # Set page background to match Games page
        self.setStyleSheet(f"background-color: {self.bg_color};")
        
        # Create scroll area for entire page (like Games page)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none; 
                background: transparent;
                margin: 0px;
                padding: 0px;
            }
            QScrollBar:vertical {
                background: rgba(20, 20, 20, 0.8);
                width: 12px;
                margin: 0px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 213, 44, 0.6);
                min-height: 40px;
                border-radius: 6px;
                margin: 2px;
            }
        """)

        # Main container - NO MARGINS for true full-width
        container = QWidget()
        container.setStyleSheet(f"background-color: {self.bg_color}; margin: 0px; padding: 0px;")
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)  # ZERO margins
        container_layout.setSpacing(0)

        # ========== FULL-WIDTH POSTER BANNER WITH ARROWS ==========
        # This is the main container that will fill the entire width
        poster_main_container = QWidget()
        poster_main_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        poster_main_container.setStyleSheet("background: #000; margin: 0px; padding: 0px;")
        poster_main_layout = QHBoxLayout(poster_main_container)
        poster_main_layout.setContentsMargins(0, 0, 0, 0)  # ZERO margins
        poster_main_layout.setSpacing(0)  # ZERO spacing

        # Left arrow - positioned on left edge
        self.left_btn = QPushButton("◀")
        self.left_btn.setFixedWidth(60)
        self.left_btn.setCursor(Qt.PointingHandCursor)
        self.left_btn.setStyleSheet(f"""
            QPushButton {{
                background: rgba(0, 0, 0, 150);
                color: {self.accent};
                border: none;
                font-size: 32px;
                font-weight: bold;
                padding: 0px;
                margin: 0px;
            }}
            QPushButton:hover {{
                background: rgba(255, 213, 44, 200);
                color: #000;
            }}
        """)
        self.left_btn.clicked.connect(self._prev_poster)
        poster_main_layout.addWidget(self.left_btn, alignment=Qt.AlignLeft | Qt.AlignVCenter)

        # CENTER CONTAINER - This will expand to fill available space
        center_container = QWidget()
        center_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        center_container.setStyleSheet("background: #000; margin: 0px; padding: 0px;")
        center_layout = QVBoxLayout(center_container)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        # Poster display area - Will fill entire width
        self.poster_label = QLabel()
        self.poster_label.setAlignment(Qt.AlignCenter)
        self.poster_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.poster_label.setStyleSheet("background: #000; margin: 0px; padding: 0px; border: none;")
        center_layout.addWidget(self.poster_label)

        # Poster counter
        self.counter_label = QLabel("1 / 5")
        self.counter_label.setFont(QFont(self.font_family, 16))
        self.counter_label.setStyleSheet(f"""
            color: {self.accent};
            background: rgba(0, 0, 0, 200);
            padding: 8px 20px;
            border: 2px solid {self.accent};
            border-radius: 20px;
            font-weight: bold;
            margin: 0px;
        """)
        self.counter_label.setFixedHeight(40)
        self.counter_label.setAlignment(Qt.AlignCenter)
        self.counter_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
        # Add counter to center layout (centered)
        center_layout.addWidget(self.counter_label, alignment=Qt.AlignCenter)
        center_layout.setAlignment(Qt.AlignCenter)

        poster_main_layout.addWidget(center_container, stretch=1)  # STRETCH to fill

        # Right arrow - positioned on right edge
        self.right_btn = QPushButton("▶")
        self.right_btn.setFixedWidth(60)
        self.right_btn.setCursor(Qt.PointingHandCursor)
        self.right_btn.setStyleSheet(f"""
            QPushButton {{
                background: rgba(0, 0, 0, 150);
                color: {self.accent};
                border: none;
                font-size: 32px;
                font-weight: bold;
                padding: 0px;
                margin: 0px;
            }}
            QPushButton:hover {{
                background: rgba(255, 213, 44, 200);
                color: #000;
            }}
        """)
        self.right_btn.clicked.connect(self._next_poster)
        poster_main_layout.addWidget(self.right_btn, alignment=Qt.AlignRight | Qt.AlignVCenter)

        container_layout.addWidget(poster_main_container)

        # ========== CONTENT AREA ==========
        content_widget = QWidget()
        content_widget.setStyleSheet(f"background: {self.bg_color}; margin: 0px; padding: 0px;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(30, 30, 30, 30)  # Only content area has margins
        content_layout.setSpacing(40)

        # ========== SEASON SUMMARIES ==========
        seasons_section = QFrame()
        seasons_section.setStyleSheet("background: transparent;")
        seasons_layout = QVBoxLayout(seasons_section)
        seasons_layout.setContentsMargins(0, 0, 0, 0)
        seasons_layout.setSpacing(25)

        # Section header
        season_header = QLabel("SEASON SUMMARIES")
        season_header.setFont(QFont(self.font_family, 26, QFont.Bold))
        season_header.setStyleSheet(f"color: {self.accent}; font-weight: bold; padding-bottom: 10px; border-bottom: 2px solid {self.accent}; margin-bottom: 20px;")
        seasons_layout.addWidget(season_header)

        # Season 1 summary
        s1_frame = QFrame()
        s1_frame.setStyleSheet(f"background: rgba(255,213,44,0.06); border: 1px solid rgba(255,213,44,0.12); border-radius: 8px; padding: 20px;")
        s1_layout = QVBoxLayout(s1_frame)
        s1_layout.setContentsMargins(0, 0, 0, 0)
        s1_layout.setSpacing(12)
        
        s1_title = QLabel("SEASON 1 - COMPLETED")
        s1_title.setFont(QFont(self.font_family, 20, QFont.Bold))
        s1_title.setStyleSheet(f"color: {self.accent};")
        s1_layout.addWidget(s1_title)
        
        s1_content = QLabel(
            "The inaugural season follows Lucy MacLean as she leaves the safety of Vault 33 to search for her kidnapped father Hank. "
            "Her journey across the irradiated wasteland of Los Angeles brings her into contact with The Ghoul, a mysterious mercenary "
            "bounty hunter, and Maximus, a squire of the Brotherhood of Steel. Together and apart, they navigate treacherous factions "
            "including the enigmatic Enclave remnants and the fanatical New California Republic. The season explores themes of family, "
            "loyalty, and what it means to be human in a world forever changed by nuclear fire. Key revelations about Vault-Tec's true "
            "purpose and the origins of the wasteland's power structures come to light, setting the stage for larger conflicts to come."
        )
        s1_content.setWordWrap(True)
        s1_content.setStyleSheet(f"color: rgba(255,213,44,0.92); line-height: 1.6;")
        s1_content.setFont(QFont(self.font_family, 16))
        s1_layout.addWidget(s1_content)
        
        seasons_layout.addWidget(s1_frame)

        # Season 2 summary
        s2_frame = QFrame()
        s2_frame.setStyleSheet(f"background: rgba(255,213,44,0.06); border: 1px solid rgba(255,213,44,0.12); border-radius: 8px; padding: 20px;")
        s2_layout = QVBoxLayout(s2_frame)
        s2_layout.setContentsMargins(0, 0, 0, 0)
        s2_layout.setSpacing(12)
        
        s2_title = QLabel("SEASON 2 - COMING SOON")
        s2_title.setFont(QFont(self.font_family, 20, QFont.Bold))
        s2_title.setStyleSheet(f"color: {self.accent};")
        s2_layout.addWidget(s2_title)
        
        s2_content = QLabel(
            "Following the explosive revelations of Season 1, our protagonists find themselves scattered across different corners "
            "of the wasteland with new alliances and enemies. Lucy must come to terms with shocking truths about her family's "
            "past while navigating a dangerous new landscape. The Ghoul continues his relentless pursuit of answers about his "
            "pre-war life, uncovering secrets that could reshape the entire wasteland. Maximus faces internal conflict within "
            "the Brotherhood of Steel as he questions their methods and ultimate goals. New threats emerge from the shadows, "
            "including a mysterious organization with deep ties to Vault-Tec's original plans. Season 2 promises higher stakes, "
            "deeper mysteries, and the unraveling of the wasteland's oldest secrets as the true nature of the apocalypse comes to light."
        )
        s2_content.setWordWrap(True)
        s2_content.setStyleSheet(f"color: rgba(255,213,44,0.92); line-height: 1.6;")
        s2_content.setFont(QFont(self.font_family, 16))
        s2_layout.addWidget(s2_content)
        
        seasons_layout.addWidget(s2_frame)

        content_layout.addWidget(seasons_section)

        # ========== CHARACTER PROFILES ==========
        chars_section = QFrame()
        chars_section.setStyleSheet("background: transparent;")
        chars_layout = QVBoxLayout(chars_section)
        chars_layout.setContentsMargins(0, 0, 0, 0)
        chars_layout.setSpacing(40)

        # Section header
        chars_header = QLabel("MAIN CHARACTERS")
        chars_header.setFont(QFont(self.font_family, 26, QFont.Bold))
        chars_header.setStyleSheet(f"color: {self.accent}; font-weight: bold; padding-bottom: 10px; border-bottom: 2px solid {self.accent}; margin-bottom: 25px;")
        chars_layout.addWidget(chars_header)

        # Store character widgets
        self.char_img_labels = []

        # Create character profiles - VERTICAL STACK (one below another)
        for i, (name, filename, description) in enumerate(self.characters):
            # Main character container - FULL WIDTH
            char_container = QFrame()
            char_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            char_container.setStyleSheet(f"background: rgba(0,0,0,0.18); border: 1px solid rgba(255,213,44,0.12); border-radius: 10px; padding: 0px;")
            char_layout = QVBoxLayout(char_container)
            char_layout.setContentsMargins(0, 0, 0, 0)
            char_layout.setSpacing(0)

            # Character name header
            name_header = QLabel(name)
            name_header.setFont(QFont(self.font_family, 22, QFont.Bold))
            name_header.setStyleSheet(f"color: {self.accent}; background: rgba(255,213,44,0.08); padding: 15px 30px; border-top-left-radius: 9px; border-top-right-radius: 9px; border-bottom: 2px solid rgba(255,213,44,0.3);")
            name_header.setAlignment(Qt.AlignCenter)
            char_layout.addWidget(name_header)

            # Image container - FULL WIDTH, no height limits
            img_container = QWidget()
            img_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            img_container.setStyleSheet("background: #000; margin: 0px; padding: 0px;")
            img_layout = QVBoxLayout(img_container)
            img_layout.setContentsMargins(0, 0, 0, 0)
            
            # Character image - WILL FILL ENTIRE CONTAINER WIDTH
            img_label = QLabel()
            img_label.setAlignment(Qt.AlignCenter)
            img_label.setScaledContents(False)
            img_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            img_label.setStyleSheet("background: transparent; margin: 0px; padding: 0px;")
            img_layout.addWidget(img_label)
            
            char_layout.addWidget(img_container)

            # Description container - BELOW the image (not overlapping)
            desc_container = QFrame()
            desc_container.setStyleSheet("background: rgba(0,0,0,0.25);")
            desc_layout = QVBoxLayout(desc_container)
            desc_layout.setContentsMargins(25, 25, 25, 25)
            
            # Character description - BIGGER FONT
            desc_label = QLabel(description)
            desc_label.setWordWrap(True)
            # FIXED: Removed the problematic CSS that was causing parsing errors
            desc_label.setStyleSheet(f"color: rgba(255,213,44,0.92);")
            desc_label.setFont(QFont(self.font_family, 18))  # Increased font size
            desc_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            desc_layout.addWidget(desc_label)
            
            char_layout.addWidget(desc_container)
            chars_layout.addWidget(char_container)
            
            self.char_img_labels.append(img_label)
            
            # Add spacing between characters
            if i < len(self.characters) - 1:
                spacer = QFrame()
                spacer.setFixedHeight(30)
                spacer.setStyleSheet("background: transparent;")
                chars_layout.addWidget(spacer)

        content_layout.addWidget(chars_section)
        content_layout.addStretch()

        container_layout.addWidget(content_widget)

        # Set container into scroll area
        scroll.setWidget(container)

        # Main layout for this page
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    def _preload_assets_and_render(self):
        """Load all assets and render the page."""
        assets_path = self._assets_root()
        
        # Preload poster pixmaps
        for i, fname in enumerate(self.poster_files):
            path = os.path.join(assets_path, fname)
            if os.path.exists(path):
                pm = QPixmap(path)
                if not pm.isNull():
                    self.poster_pixmaps[i] = pm
        
        # Load first poster
        if self.poster_pixmaps[0] is None:
            first_path = os.path.join(assets_path, self.poster_files[0])
            if os.path.exists(first_path):
                pm = QPixmap(first_path)
                if not pm.isNull():
                    self.poster_pixmaps[0] = pm
        
        # Load current poster
        self._load_current_poster()
        
        # Load character images
        QTimer.singleShot(100, self._load_character_images)

    def _load_character_images(self):
        """Load character images with proper scaling - FULL WIDTH."""
        assets_path = self._assets_root()
        for i, (_, filename, _) in enumerate(self.characters):
            if i < len(self.char_img_labels):
                path = os.path.join(assets_path, filename)
                if os.path.exists(path):
                    pm = QPixmap(path)
                    if not pm.isNull():
                        label = self.char_img_labels[i]
                        
                        # Get the ACTUAL width of the container
                        container = label.parent().parent() if label.parent() else None
                        if container:
                            # Get container width (full width minus margins)
                            container_width = container.width()
                            
                            if container_width > 0:
                                # SCALE TO FILL ENTIRE WIDTH
                                scaled_pm = pm.scaledToWidth(container_width, Qt.SmoothTransformation)
                                
                                # Set the pixmap
                                label.setPixmap(scaled_pm)
                                label.setAlignment(Qt.AlignCenter)
                                
                                # Update container height to match image
                                container.setFixedHeight(scaled_pm.height())
                        else:
                            # Fallback: scale to 800px width
                            scaled_pm = pm.scaledToWidth(800, Qt.SmoothTransformation)
                            label.setPixmap(scaled_pm)
                            label.setAlignment(Qt.AlignCenter)

    def _load_current_poster(self):
        """Load and display current poster - FULL WIDTH from max left to max right."""
        if self.poster_label.width() < 20:
            QTimer.singleShot(50, self._load_current_poster)
            return
        
        pm = self.poster_pixmaps[self.current_poster_index]
        
        # If not loaded yet, try to load from file
        if pm is None:
            assets_path = self._assets_root()
            path = os.path.join(assets_path, self.poster_files[self.current_poster_index])
            if os.path.exists(path):
                pm = QPixmap(path)
                if not pm.isNull():
                    self.poster_pixmaps[self.current_poster_index] = pm
        
        if pm and not pm.isNull():
            # Get the ACTUAL available width of the poster label
            available_width = self.poster_label.width()
            
            if available_width > 0:
                # SCALE TO FILL ENTIRE WIDTH (from max left to max right)
                scaled = pm.scaledToWidth(available_width, Qt.SmoothTransformation)
                
                # Set the pixmap - it will now fill the entire width
                self.poster_label.setPixmap(scaled)
                self.poster_label.setAlignment(Qt.AlignCenter)
                
                # Update the container height to match
                if self.poster_label.parent():
                    container = self.poster_label.parent()
                    container.setFixedHeight(scaled.height())
            else:
                # Fallback if width not available yet
                QTimer.singleShot(50, self._load_current_poster)
        else:
            # Fallback
            self.poster_label.clear()
            self.poster_label.setText(f"POSTER {self.current_poster_index + 1}")
            self.poster_label.setStyleSheet(f"color: {self.accent}; font-size: 28px; font-weight: bold; background: #000;")
            self.poster_label.setAlignment(Qt.AlignCenter)
        
        self._update_counter()

    def _update_counter(self):
        """Update the poster counter."""
        self.counter_label.setText(f"{self.current_poster_index + 1} / {len(self.poster_files)}")

    def _prev_poster(self):
        """Go to previous poster."""
        self.current_poster_index = (self.current_poster_index - 1) % len(self.poster_files)
        QTimer.singleShot(10, self._load_current_poster)

    def _next_poster(self):
        """Go to next poster."""
        self.current_poster_index = (self.current_poster_index + 1) % len(self.poster_files)
        QTimer.singleShot(10, self._load_current_poster)

    def resizeEvent(self, event):
        """Handle window resize - reload images to fit new size."""
        super().resizeEvent(event)
        # Reload current poster to fit new size
        QTimer.singleShot(100, self._load_current_poster)
        
        # Reload character images
        QTimer.singleShot(150, self._load_character_images)