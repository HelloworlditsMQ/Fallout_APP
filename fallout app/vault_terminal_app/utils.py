# vault_terminal_app/utils.py  (replace ensure_font with this)
import os
import requests
from importlib import resources
from pathlib import Path
from PySide6.QtGui import QFontDatabase
from PySide6.QtCore import QByteArray

VT323_GITHUB_RAW = "https://github.com/google/fonts/raw/main/ofl/vt323/VT323-Regular.ttf"
# Path inside package where you should place the font file
BUNDLED_FONT_PATH = "assets/VT323-Regular.ttf"

def ensure_font():
    """
    Try to register a bundled font (vault_terminal_app/assets/VT323-Regular.ttf).
    If not available, try a local file at cwd or attempt to download as a last resort.
    Returns the registered font family name or None.
    """
    # 1) Try loading the font as package data
    try:
        # resources.files is available in Python 3.9+. It returns a Traversable.
        font_resource = resources.files("vault_terminal_app").joinpath(BUNDLED_FONT_PATH)
        if font_resource.exists():
            font_bytes = font_resource.read_bytes()
            fid = QFontDatabase.addApplicationFontFromData(QByteArray(font_bytes))
            if fid != -1:
                families = QFontDatabase.applicationFontFamilies(fid)
                return families[0] if families else None
    except Exception:
        # fall through to next strategies
        pass

    # 2) Try a relative file path next (useful when running from source)
    local_candidate = Path(__file__).parent / BUNDLED_FONT_PATH
    if local_candidate.exists():
        fid = QFontDatabase.addApplicationFont(str(local_candidate))
        if fid != -1:
            families = QFontDatabase.applicationFontFamilies(fid)
            return families[0] if families else None

    # 3) Last resort: download the font to a local file and register it
    try:
        resp = requests.get(VT323_GITHUB_RAW, timeout=10)
        resp.raise_for_status()
        # write into the package assets so subsequent runs find it
        assets_dir = Path(__file__).parent / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        out_path = assets_dir / "VT323-Regular.ttf"
        out_path.write_bytes(resp.content)
        fid = QFontDatabase.addApplicationFont(str(out_path))
        if fid != -1:
            families = QFontDatabase.applicationFontFamilies(fid)
            return families[0] if families else None
    except Exception as exc:
        print("Failed to load or download VT323 font:", exc)

    return None