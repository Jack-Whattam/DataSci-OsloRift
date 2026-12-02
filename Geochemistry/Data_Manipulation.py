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

from oslogeo.chem import Alteration_Ratios
from oslogeo.physics import calculate_settling, drag_coefficient_settling, interpolate_data
