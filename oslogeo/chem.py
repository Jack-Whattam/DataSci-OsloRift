"""Geochemical calculations: normalisation values, element ratios, Eu anomalies, alteration indices.

To see what exists:   oslogeo.catalogue('ratios')   /   oslogeo.catalogue('normalisers')
"""
import re

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Normalisation values (ppm). Values exactly as used in the original code;
# they match McDonough & Sun (1995) CI chondrite / primitive mantle (rounded).
# ---------------------------------------------------------------------------
CHONDRITE = {'La': 0.237, 'Sm': 0.148, 'Eu': 0.0563, 'Gd': 0.199, 'Tb': 0.0361,
             'Dy': 0.246, 'Yb': 0.161}
PRIMITIVE_MANTLE = {'Th': 0.079, 'Nb': 0.66, 'La': 0.65}

#: TiO2 (wt%) -> Ti (ppm)
TIO2_TO_TI = 5995

NORMALISERS = {
    'chondrite': (CHONDRITE, '(N) columns - CI chondrite, McDonough & Sun 1995'),
    'primitive_mantle': (PRIMITIVE_MANTLE, '(Pm) columns - primitive mantle, McDonough & Sun 1995'),
}

REE = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']

# ---------------------------------------------------------------------------
# Ratio sets: (output column, numerator column, denominator column)
# ('Dy/Dy*', None, None) is a special case computed from La(N), Dy(N), Yb(N).
#
# Sets are copied exactly from the notebooks they came from. The same name can
# mean different things in different sets (see Dy/Yb(N)) - pick the set, or pass
# your own list to add_ratios().
# ---------------------------------------------------------------------------
RATIO_SETS = {
    # From Harker_Diagrams.ipynb (duplicates removed).
    # CHECK against source publications: 'Dy/Yb(N)', 'La/Sm(N)' and 'Sm/Yb(N)' here divide a
    # raw value by a normalised one (e.g. Dy / Yb(N)), unlike 'strat' which uses Dy(N)/Yb(N).
    # Removed: ('Alk', 'K2O', 'Na2O') - ratios divide, so this overwrote Alk with K2O/Na2O.
    # Alk (Na2O + K2O) is now added by chem.add_sums / data.load.
    'harker': [
        ('Ti/Y', 'Ti', 'Y'),
        ('TiK', 'K2O', 'TiO2'),
        ('Ba/La', 'Ba', 'La'),
        ('Ba/Zr', 'Ba', 'Zr'),
        ('Dy/Yb', 'Dy', 'Yb'),
        ('Dy/Dy*', None, None),
        ('Dy/Yb(N)', 'Dy', 'Yb(N)'),     # CHECK
        ('La/Y', 'La', 'Y'),
        ('La/Yb', 'La', 'Yb'),
        ('La/Sm', 'La', 'Sm'),
        ('La/Nb', 'La', 'Nb'),
        ('La/Sm(N)', 'La', 'Sm(N)'),     # CHECK
        ('Nb/Zr', 'Nb', 'Zr'),
        ('Nb/Ta', 'Nb', 'Ta'),
        ('Rb/Nd', 'Rb', 'Nd'),
        ('Rb/Nb', 'Rb', 'Nb'),
        ('Rb/Sr', 'Rb', 'Sr'),
        ('Rb/Ba', 'Rb', 'Ba'),
        ('Sm/Yb', 'Sm', 'Yb'),
        ('Sr/Y', 'Sr', 'Y'),
        ('Sm/Yb(N)', 'Sm', 'Yb(N)'),     # CHECK
        ('Th/Nd', 'Th', 'Nd'),
        ('Th/U', 'Th', 'U'),
        ('Th/Nb', 'Th', 'Nb'),
        ('Th/Y', 'Th', 'Y'),
        ('Th/Ta', 'Th', 'Ta'),
        ('Th/La', 'Th', 'La'),
        ('Th/Yb', 'Th', 'Yb'),
        ('Th/Zr', 'Th', 'Zr'),
        ('Zr/Nb', 'Zr', 'Nb'),
        ('Zr/Hf', 'Zr', 'Hf'),
        ('Ce/Pb', 'Ce', 'Pb'),
        ('Nb/U', 'Nb', 'U'),
    ],
    # From Strat_Chem.ipynb
    'strat': [
        ('La/Yb', 'La', 'Yb'),
        ('Dy/Yb', 'Dy', 'Yb'),
        ('Dy/Yb(N)', 'Dy(N)', 'Yb(N)'),
        ('La/Yb(N)', 'La(N)', 'Yb(N)'),
        ('Dy/Dy*', None, None),
        ('Th/La', 'Th', 'La'),
        ('Th/Zr', 'Th', 'Zr'),
        ('Th/Nb', 'Th', 'Nb'),
        ('La/Nb', 'La', 'Nb'),
        ('La/Nb(Pm)', 'La(Pm)', 'Nb(Pm)'),
        ('Th/Nb(Pm)', 'Th(Pm)', 'Nb(Pm)'),
    ],
    # From Sed_Proxies.ipynb (sediment provenance proxies, duplicates removed)
    'sed_provenance': [
        ('Th/Cr', 'Th', 'Cr'),
        ('Zr/Cr', 'Zr', 'Cr'),
        ('Zr/MgO', 'Zr', 'MgO'),
        ('Hf/Cr', 'Hf', 'Cr'),
        ('Cr/Th', 'Cr', 'Th'),
        ('Al/Ti', 'Al2O3', 'TiO2'),
        ('La/Cr', 'La', 'Cr'),
        ('V/Cr', 'V', 'Cr'),
        ('Th/U', 'Th', 'U'),
        ('Th/Sc', 'Th', 'Sc'),
        ('Nb/Th', 'Nb', 'Th'),
        ('Zr/Hf', 'Zr', 'Hf'),
        ('Y/Nb', 'Y', 'Nb'),
        ('Mg/Fe', 'MgO', 'Fe2O3(T)'),
        ('Ce/Pb', 'Ce', 'Pb'),
        ('Hf/Nd', 'Hf', 'Nd'),
    ],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def below_detection_to_value(value):
    """'<0.5' -> 0.5 (the detection limit); other values unchanged."""
    if isinstance(value, str) and value.strip().startswith('<'):
        try:
            return float(re.sub('[^0-9.]', '', value))
        except ValueError:
            return np.nan
    return value


def to_numeric(df, columns):
    """Convert columns to numbers in place ('<x' becomes x, junk becomes NaN)."""
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col].apply(below_detection_to_value), errors='coerce')
    return df


def ensure_columns(df, columns):
    """Add any missing columns, filled with NaN."""
    for col in columns:
        if col not in df.columns:
            df[col] = np.nan
    return df


def add_sums(df):
    """Add Alk = Na2O + K2O, and Fe2O3(T) = FeO + Fe2O3 if only FeO/Fe2O3 exist (MCS output)."""
    if {'Na2O', 'K2O'} <= set(df.columns):
        df['Alk'] = df['Na2O'] + df['K2O']
    if 'Fe2O3(T)' not in df.columns and {'FeO', 'Fe2O3'} <= set(df.columns):
        df['Fe2O3(T)'] = df['FeO'] + df['Fe2O3']
    return df


def add_Ti(df):
    """Ti (ppm) from TiO2 (wt%)."""
    if 'TiO2' in df.columns:
        df['TiO2'] = pd.to_numeric(df['TiO2'], errors='coerce')
        df['Ti'] = df['TiO2'] * TIO2_TO_TI
    return df


def normalise(df):
    """Add chondrite (N) and primitive-mantle (Pm) normalised columns, e.g. 'La(N)', 'Th(Pm)'.
    The source columns are converted to numbers in place (non-numbers -> NaN)."""
    for table, tag in ((CHONDRITE, 'N'), (PRIMITIVE_MANTLE, 'Pm')):
        for el, v in table.items():
            if el in df.columns:
                df[el] = pd.to_numeric(df[el], errors='coerce')
                df[f'{el}({tag})'] = df[el] / v
    return df


# ---------------------------------------------------------------------------
# Ratios
# ---------------------------------------------------------------------------
def process_ratios(df, ratio_pairs):
    """Return a copy of df with normalised columns, Ti, and the requested ratios.

    ratio_pairs: a list of (output, numerator, denominator), or the name of a RATIO_SETS entry.
    """
    if df is None:
        return None
    if isinstance(ratio_pairs, str):
        ratio_pairs = RATIO_SETS[ratio_pairs]
    df = df.copy()
    ensure_columns(df, ['Dy', 'Yb', 'La', 'Eu', 'Th', 'Zr', 'Nb', 'Sm'])
    normalise(df)
    # Fixed: was TiO2 / 5995, which gives Ti in nonsense units. TiO2 wt% * 5995 = Ti ppm.
    add_Ti(df)

    for out, num, den in ratio_pairs:
        if out == 'Dy/Dy*':
            if {'Dy(N)', 'La(N)', 'Yb(N)'} <= set(df.columns):
                df[out] = df['Dy(N)'] / ((df['La(N)'] ** (4 / 13)) * (df['Yb(N)'] ** (9 / 13)))
        elif num in df.columns and den in df.columns:
            n = pd.to_numeric(df[num], errors='coerce')
            d = pd.to_numeric(df[den], errors='coerce')
            mask = n.notna() & d.notna()
            df.loc[mask, out] = n[mask] / d[mask]
    return df


add_ratios = process_ratios


def list_ratios(set_name=None):
    """Print the ratios in one set, or all sets."""
    for name, pairs in RATIO_SETS.items():
        if set_name and name != set_name:
            continue
        print(f"{name}:")
        for out, num, den in pairs:
            print(f"    {out:12s} = {num} / {den}" if num else f"    {out:12s} (special)")


# ---------------------------------------------------------------------------
# Eu anomaly
# ---------------------------------------------------------------------------
def eunum_gd(df, eu_col='Eu', sm_col='Sm', gd_col='Gd'):
    """Eu* = Eu(N) / sqrt(Sm(N) * Gd(N))  -> column 'Eu*'."""
    if {eu_col, sm_col, gd_col} <= set(df.columns):
        df['Eu*'] = (df[eu_col] / CHONDRITE['Eu']) / (
            ((df[sm_col] / CHONDRITE['Sm']) * (df[gd_col] / CHONDRITE['Gd'])) ** 0.5)
    else:
        print(f"Columns missing in DataFrame: {eu_col}, {sm_col}, {gd_col}")
    return df


def eunum_tb(df, eu_col='Eu', sm_col='Sm', tb_col='Tb'):
    """Eu*Tb = Eu(N) / sqrt(Sm(N) * Tb(N))  -> column 'Eu*Tb' (for datasets missing Gd)."""
    if {eu_col, sm_col, tb_col} <= set(df.columns):
        df['Eu*Tb'] = (df[eu_col] / CHONDRITE['Eu']) / (
            ((df[sm_col] / CHONDRITE['Sm']) * (df[tb_col] / CHONDRITE['Tb'])) ** 0.5)
    else:
        print(f"Columns missing in DataFrame: {eu_col}, {sm_col}, {tb_col}")
    return df


# ---------------------------------------------------------------------------
# Alteration indices
# ---------------------------------------------------------------------------
MOLAR_MASS = {'Al2O3': 101.96, 'CaO': 56.08, 'Na2O': 61.98, 'K2O': 94.20}


def Alteration_Ratios(df):
    """Return a copy of df with alteration indices:

    Alk, KpN  = K2O + Na2O                       (Hughes 1972 y-axis)
    KdN       = 100 * K2O / (K2O + Na2O)         (Hughes 1972 x-axis)
    CIA       = 100 * Al2O3 / (Al2O3 + CaO + Na2O + K2O), all molar
    REEs      = sum of REE
    N_Al      = Na2O / Al2O3
    Al        = 100 * (MgO + Fe2O3T) / (K2O + MgO + Na2O + CaO)   CHECK: Ishikawa AI is
                100 * (K2O + MgO) / (K2O + MgO + Na2O + CaO)
    CCPI      = 100 * (MgO + Fe2O3T) / (MgO + Fe2O3T + Na2O + K2O)
    """
    if df is None:
        return None
    df = df.copy()
    # Fixed: missing comma previously produced a single bogus column 'Fe2O3(T)Zr'
    ensure_columns(df, ['Al2O3', 'CaO', 'Na2O', 'K2O', 'MgO', 'Fe2O3(T)', 'Zr'] + REE)
    to_numeric(df, REE)

    for oxide, mm in MOLAR_MASS.items():
        df[f'{oxide}_MolarMass'] = mm
        df[oxide] = pd.to_numeric(df[oxide], errors='coerce')
        df[f'{oxide}_Moles'] = df[oxide] / mm

    df['Alk'] = df['K2O'] + df['Na2O']
    df['KdN'] = (df['K2O'] * 100) / (df['K2O'] + df['Na2O'])
    df['KpN'] = df['K2O'] + df['Na2O']
    # Fixed: previously used K2O wt% instead of K2O moles in the denominator
    df['CIA'] = df['Al2O3_Moles'] / (df['Al2O3_Moles'] + df['CaO_Moles']
                                     + df['Na2O_Moles'] + df['K2O_Moles']) * 100
    df['REEs'] = df[REE].sum(axis=1)
    df['N_Al'] = df['Na2O'] / df['Al2O3']
    df['Al'] = 100 * (df['MgO'] + df['Fe2O3(T)']) / (df['K2O'] + df['MgO'] + df['Na2O'] + df['CaO'])
    df['CCPI'] = 100 * (df['MgO'] + df['Fe2O3(T)']) / (df['MgO'] + df['Fe2O3(T)'] + df['Na2O'] + df['K2O'])
    return df


alteration_ratios = Alteration_Ratios


# ---------------------------------------------------------------------------
# MCS model ratios
# ---------------------------------------------------------------------------
def MCS_Ratios(MCS, output_dict=None):
    """Read every sheet of an MCS workbook and add normalised values and ratios.

    Returns (dict sheet_name -> DataFrame, sheet_names). Rows missing Dy/Yb/La/Eu are dropped.
    """
    if output_dict is None:
        output_dict = {}
    sheet_names = pd.ExcelFile(MCS).sheet_names
    for name in sheet_names:
        df = pd.read_excel(MCS, sheet_name=name).dropna(subset=['Dy', 'Yb', 'La', 'Eu']).copy()
        df['Dy(N)'] = df['Dy'] / CHONDRITE['Dy']
        df['Yb(N)'] = df['Yb'] / CHONDRITE['Yb']
        df['La(N)'] = df['La'] / CHONDRITE['La']
        df['Eu(N)'] = df['Eu'] / CHONDRITE['Eu']
        df['La(Pm)'] = df['La'] / PRIMITIVE_MANTLE['La']
        df['Th(Pm)'] = df['Th'] / PRIMITIVE_MANTLE['Th']
        df['Nb(Pm)'] = df['Nb'] / PRIMITIVE_MANTLE['Nb']
        df['La/Yb'] = df['La'] / df['Yb']
        df['Dy/Yb'] = df['Dy'] / df['Yb']
        df['Sm/Yb'] = df['Sm'] / df['Yb']
        df['Dy/Yb(N)'] = df['Dy(N)'] / df['Yb(N)']
        df['La/Yb(N)'] = df['La(N)'] / df['Yb(N)']
        df['Dy/Dy*'] = df['Dy(N)'] / ((df['La(N)'] ** (4 / 13)) * (df['Yb(N)'] ** (9 / 13)))
        df['Th/Zr'] = df['Th'] / df['Zr']
        df['Th/La'] = df['Th'] / df['La']
        df['Th/Nb'] = df['Th'] / df['Nb']
        df['Nb/Th'] = df['Nb'] / df['Th']
        df['La/Nb'] = df['La'] / df['Nb']
        df['Nb/La'] = df['Nb'] / df['La']
        df['La/Nb(Pm)'] = df['La(Pm)'] / df['Nb(Pm)']
        df['Th/Nb(Pm)'] = df['Th(Pm)'] / df['Nb(Pm)']
        output_dict[name] = df
    return output_dict, sheet_names
