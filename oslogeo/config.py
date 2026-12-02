"""Paths and fonts, worked out per machine so the same notebooks run on any laptop.

Data and figures are NOT in the git repo. By default they are expected next to it:

    OsloRift/
        DataSci/        <- this repo (git clone)
        Geochem_Data/   <- data + figures (synced separately)

To use another location, set the environment variable OSLORIFT_DATA
(e.g. in ~/.bashrc:  export OSLORIFT_DATA=~/Dropbox/OsloRift/Geochem_Data).
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

#: Root of the Geochem_Data folder
DATA = Path(os.environ.get('OSLORIFT_DATA', REPO.parent / 'Geochem_Data')).expanduser()

#: Commonly used sub-folders
SHEETS = DATA / 'Python_Sheets'      # main spreadsheets (GeoChem_Combined_2024.xlsx, ...)
MCS = DATA / 'MCS_Modelling'         # Magma Chamber Simulator outputs
FIGS = DATA / 'Plot_Figs'            # saved figures

PATHS = {'REPO': REPO, 'DATA': DATA, 'SHEETS': SHEETS, 'MCS': MCS, 'FIGS': FIGS}

# --- Fonts -----------------------------------------------------------------
_FONT_CANDIDATES = [
    '/usr/share/fonts/google-roboto/Roboto-Regular.ttf',          # Fedora
    '/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Regular.ttf',  # Debian/Ubuntu
    '/usr/share/fonts/truetype/roboto/Roboto-Regular.ttf',
    str(Path.home() / 'Library/Fonts/Roboto-Regular.ttf'),         # macOS (user)
    '/Library/Fonts/Roboto-Regular.ttf',                           # macOS (system)
    str(Path.home() / '.local/share/fonts/Roboto-Regular.ttf'),
]

#: Path to Roboto if found, else None (matplotlib default font is then used)
FONT_PATH = next((p for p in _FONT_CANDIDATES if Path(p).exists()), None)


def font(size=None, **kwargs):
    """Roboto FontProperties at the given size (falls back to the default font)."""
    from matplotlib import font_manager as fm
    if FONT_PATH:
        return fm.FontProperties(fname=FONT_PATH, size=size, **kwargs)
    return fm.FontProperties(size=size, **kwargs)


def check_paths():
    """Print every configured path and whether it exists on this machine."""
    for name, p in PATHS.items():
        print(f"{name:7s} {'ok     ' if p.exists() else 'MISSING'} {p}")
    print(f"FONT    {'ok     ' if FONT_PATH else 'MISSING (using default)'} {FONT_PATH or ''}")
