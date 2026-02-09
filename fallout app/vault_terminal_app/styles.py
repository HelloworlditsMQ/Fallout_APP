"""
Colors and stylesheet generator.
Keep ACCENT_YELLOW and other palette items here, plus a function
that returns the app stylesheet (given a font family).
"""
ACCENT_YELLOW = "#ffd52c"
TERMINAL_BG_BASE = "#050505"
TERMINAL_BG_2 = "#0c0c0f"
DARK_BG = "#161618"
BACKGROUND_BLACK = "#161618"  
GLOW_COLOR = "rgba(255,213,44,0.85)"

def create_stylesheet(font_family: str) -> str:
    fam = font_family or "VT323"
    css = f"""
            QWidget {{
                color: {ACCENT_YELLOW};
                font-family: "{fam}", "Consolas", "Monospace", monospace;
                font-size: 20pt;
            }}

            /* Main Container look */
            QWidget#terminalContainer {{
                background: qradialgradient(
                    cx:0.12, cy:0.12, radius:1,
                    stop:0 {DARK_BG},
                    stop:0.3 {TERMINAL_BG_2},
                    stop:1 {TERMINAL_BG_BASE}
                );
                border: 3px solid rgba(255,213,44,0.08);
                border-radius: 14px;
            }}

            QLabel#brandLabel {{
                font-size: 33pt;
                font-weight: bold;
                color: {ACCENT_YELLOW};
            }}

            QFrame#headerLine {{
                color: {ACCENT_YELLOW};
                border: 1px solid rgba(255,213,44,0.12);
                margin-top: 6px;
                margin-bottom: 6px;
            }}

            QPushButton#navButton {{
                background: transparent;
                border: 1px solid transparent;
                padding: 6px 10px;
                color: rgba(255,213,44,0.95);
            }}
            QPushButton#navButton:hover {{
                background-color: rgba(255,213,44,0.12);
            }}

            QPushButton#vaultButton {{
                    text-align: left;
                    padding: 8px 12px;
                    background-color: rgba(80,80,80,80.80);   
                    color: rgba(255,213,44,1);          
                    border: 2px solid rgba(255,213,44,0.3); 
                    border-radius: 10px;
                    font-size: 15pt;  
            }}
            QPushButton#vaultButton:hover {{
                background-color: rgba(255,213,44,0.06);
            }}

            QPushButton#actionButton {{
                background-color: {ACCENT_YELLOW};
                border: 1px solid rgba(0,0,0,0.12);
                color: #111;
                padding: 6px 10px;
                font-weight: bold;
            }}
            QPushButton#actionButton:hover {{
                background-color: rgba(255,213,44,0.95);
            }}

            QLineEdit, QTextEdit {{
                background-color: rgba(0,0,0,0.28);
                border: 1px solid rgba(255,213,44,0.12);
                color: {ACCENT_YELLOW};
                padding: 6px;
                selection-background-color: rgba(255,213,44,0.9);
                selection-color: #000;
            }}
        """
    return css