"""Named datasets and spreadsheet loading.

Sheets are referenced by NAME, not index, so inserting a sheet in a workbook
can't silently change which data a notebook loads.

To see what exists:   oslogeo.catalogue('datasets')
Use:                   volc = og.load('volc')            # one dataset
                       models = og.load_sheets(og.MCS / 'Feb26/MCSData_Feb26.xlsx', [2, 3, 4])
Add a dataset:         add a line to DATASETS below.
"""
from pathlib import Path

import pandas as pd

from .chem import add_sums, process_ratios
from .config import SHEETS
from .styles import add_style_columns

# name -> (workbook in SHEETS folder, sheet name, description)
DATASETS = {
    # --- This study (GeoChem_Combined_2024.xlsx) ---
    'all':          ('GeoChem_Combined_2024.xlsx', 'Chem_All',  'All Alnsjø samples'),
    'volc':         ('GeoChem_Combined_2024.xlsx', 'Chem_Volc', 'Alnsjø volcanic samples'),
    'sed':          ('GeoChem_Combined_2024.xlsx', 'Chem_Sed',  'Alnsjø sedimentary samples'),
    'MST':          ('GeoChem_Combined_2024.xlsx', 'MST', 'Rock type MST'),
    'IGN':          ('GeoChem_Combined_2024.xlsx', 'IGN', 'Rock type IGN'),
    'SYN':          ('GeoChem_Combined_2024.xlsx', 'SYN', 'Rock type SYN'),
    'BSA':          ('GeoChem_Combined_2024.xlsx', 'BSA', 'Rock type BSA'),
    'BTF':          ('GeoChem_Combined_2024.xlsx', 'BTF', 'Rock type BTF'),
    'CGM':          ('GeoChem_Combined_2024.xlsx', 'CGM', 'Rock type CGM'),
    'TPH':          ('GeoChem_Combined_2024.xlsx', 'TPH', 'Rock type TPH'),
    'RP':           ('GeoChem_Combined_2024.xlsx', 'RP',  'Rhomb porphyry'),
    # --- Normalisers ---
    'chondrite':    ('Chondrites_All.xlsx', 'M_S_95', 'CI chondrite, McDonough & Sun 1995'),
    # --- Oslo Rift basalts (Oslo_Basalt_Others.xlsx) ---
    'b1_vestfold2002':    ('Oslo_Basalt_Others.xlsx', 'Neuman_2002_Vestfold',  'B1 basalts Vestfold, Neumann 2002'),
    'b1_jeloya2002':      ('Oslo_Basalt_Others.xlsx', 'Neumann_2002_Jeloya',   'B1 basalts Jeløya, Neumann 2002'),
    'b1_neumann1990':     ('Oslo_Basalt_Others.xlsx', 'Basalt_Neumann_1990',   'Basalts, Neumann 1990'),
    'b1_krokskogen1978':  ('Oslo_Basalt_Others.xlsx', 'Larsen1978_Krokskogen', 'Krokskogen basalts, Larsen 1978'),
    'b1_neumann2025':     ('Oslo_Basalt_Others.xlsx', 'Neumann_2025_Compiled', 'B1 basalts compiled, Neumann 2025'),
    # --- Oslo Rift intrusions (Intrusions_Others_All.xlsx) ---
    'intrusions':           ('Intrusions_Others_All.xlsx', 'Combined',                  'All intrusions combined'),
    'syenite_andersen2003': ('Intrusions_Others_All.xlsx', 'Syenite_Andersen2003',      'Syenite, Andersen 2003'),
    'syenite_andersen1984': ('Intrusions_Others_All.xlsx', 'Syenite_Andersen1984',      'Syenite, Andersen 1984'),
    'mixed_petersen1997':   ('Intrusions_Others_All.xlsx', 'Mixed_Petersen1997',        'Mixed intrusives, Petersen 1997'),
    'akerite_borg2011':     ('Intrusions_Others_All.xlsx', 'Akerite_Borg2011_MSc',      'Akerite, Borg 2011 (MSc)'),
    'syenite_groome2017':   ('Intrusions_Others_All.xlsx', 'Syenite_Groome2017_MSc',    'Syenite, Groome 2017 (MSc)'),
    'larvikite_neumann1980': ('Intrusions_Others_All.xlsx', 'Larvikite_Neuman1980',     'Larvikite, Neumann 1980'),
    'granite_nilsen1992':   ('Intrusions_Others_All.xlsx', 'tryvannGranite_Nilsen1992', 'Tryvann granite, Nilsen 1992'),
    'granite_tronnes1992':  ('Intrusions_Others_All.xlsx', 'DrammenGranite_Tronnes92',  'Drammen granite, Trønnes 1992'),
    'granite_tronnes1992_trace': ('Intrusions_Others_All.xlsx', 'Tronnes92Grn_TraceOnly', 'Drammen granite traces only, Trønnes 1992'),
    # --- Global references ---
    'morb':         ('Ref_Basalts.xlsx', 'MORB_Gale2013', 'MORB, Gale et al. 2013'),
    'oib':          ('Ref_Basalts.xlsx', 'OIB_GeoRocAve', 'OIB, GEOROC average'),
}


def load(name, ratios=None, styles=False, sums=True, **read_kwargs):
    """Load a named dataset.

    ratios: None, a RATIO_SETS name (e.g. 'harker'), or a list of (out, num, den)
    styles: True to add Rcolor/Rmarker, Tcolor/Tmarker, Pcolor/Pmarker columns
    sums:   add Alk (Na2O+K2O) and Fe2O3(T) where possible
    """
    try:
        file, sheet, _ = DATASETS[name]
    except KeyError:
        raise KeyError(f"No dataset {name!r}. Run oslogeo.catalogue('datasets') to list them.") from None
    df = pd.read_excel(SHEETS / file, sheet_name=sheet, **read_kwargs)
    if sums:
        add_sums(df)
    if ratios is not None:
        df = process_ratios(df, ratios)
    if styles:
        add_style_columns(df)
    return df


def list_sheets(path):
    """Print and return the sheet names of a workbook (with indices)."""
    names = pd.ExcelFile(path).sheet_names
    for i, n in enumerate(names):
        print(f"Index {i}: {n}")
    return names


def load_sheets(path, sheets=None, sums=True, **read_kwargs):
    """Load several sheets of one workbook into {sheet_name: DataFrame}.

    sheets: list of indices and/or names; None = all sheets.
    Replaces the 'B3FC_indices = [2,3,4] ... for idx in ...' blocks in the MCS notebooks.
    """
    path = Path(path)
    names = pd.ExcelFile(path).sheet_names
    wanted = names if sheets is None else [names[s] if isinstance(s, int) else s for s in sheets]
    out = {}
    for n in wanted:
        df = pd.read_excel(path, sheet_name=n, **read_kwargs)
        out[n] = add_sums(df) if sums else df
    return out


load_mcs = load_sheets
