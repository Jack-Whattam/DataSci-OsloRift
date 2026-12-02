"""Compatibility shim: this module moved into the oslogeo package (DataSci/oslogeo/).

Existing notebooks keep working unchanged. For new code use:
    import oslogeo as og
    og.catalogue()
"""
try:
    import oslogeo  # noqa: F401  (installed with: pip install -e DataSci)
except ImportError:  # not installed - fall back to the repo folder
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from oslogeo.chem import eunum_gd, eunum_tb, MCS_Ratios, process_ratios
from oslogeo.styles import (Rcolor, Rmarker, Tcolor, Tmarker, Pcolor, Pmarker, Gcolor, Gmarker,
                            duplicate_labels, legend_without_duplicate_labels, wrap_labels)
from oslogeo.plotting import plot_dataset, plot_MCS_model, calculate_hull, draw_hull
