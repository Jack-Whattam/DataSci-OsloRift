"""oslogeo - shared code for the Oslo Rift geochemistry / sediment notebooks.

    import oslogeo as og
    og.catalogue()              # list everything available
    og.catalogue('datasets')    # or one section: paths, datasets, styles, <style set name>,
                                #   ratios, normalisers, templates, functions

Modules
    config     paths (DATA, SHEETS, MCS, FIGS), font()
    data       DATASETS, load(), load_sheets(), list_sheets()
    styles     UNIT/TYPE/PHASE/GROUP colour+marker tables, LABELS, style_axes(), legends
    chem       normalisers, RATIO_SETS, process_ratios(), Eu*, alteration indices, MCS ratios
    templates  TAS, Pearce 1996, Hughes 1972, alteration panel, harker_grid
    plotting   plot_groups(), plot_reference(), plot_MCS_model(), draw_hull(), save()
    physics    Stokes / drag-coefficient crystal settling
"""
import inspect as _inspect

from . import chem, config, data, physics, plotting, styles, templates
from .chem import (CHONDRITE, NORMALISERS, PRIMITIVE_MANTLE, RATIO_SETS, Alteration_Ratios,
                   MCS_Ratios, add_ratios, add_sums, eunum_gd, eunum_tb, list_ratios, normalise,
                   process_ratios, to_numeric)
from .config import DATA, FIGS, MCS, PATHS, SHEETS, check_paths, font
from .data import DATASETS, list_sheets, load, load_mcs, load_sheets
from .plotting import (draw_hull, plot_dataset, plot_groups, plot_MCS_model, plot_models,
                       plot_reference, save)
from .styles import (LABELS, STYLE_SETS, add_style_columns, duplicate_labels, fig_legend, get_style,
                     label, legend_without_duplicate_labels, style_axes, wrap_labels)
from .templates import TEMPLATES, harker_grid

__version__ = '0.1.0'

_SECTIONS = ('paths', 'datasets', 'styles', 'ratios', 'normalisers', 'templates', 'functions')


def _head(title):
    print(f"\n=== {title} " + "=" * max(0, 60 - len(title)))


def _first_line(obj):
    return (_inspect.getdoc(obj) or '').split('\n')[0]


def catalogue(section=None):
    """Print the options available in the package.

    section: None (everything) or one of
             'paths', 'datasets', 'styles', 'ratios', 'normalisers', 'templates', 'functions',
             or a style-set name such as 'type', 'unit', 'phase', 'group'
             (shows every value with its colour and marker).
    """
    if section in STYLE_SETS:
        table, col, desc = STYLE_SETS[section]
        _head(f"style set '{section}' - {desc} (column {col})")
        for k, v in table.items():
            print(f"  {k!s:30s} {v['color']:11s} {v['marker']}")
        return
    if section is not None and section not in _SECTIONS:
        raise ValueError(f"Unknown section {section!r}. Choose from {_SECTIONS + tuple(STYLE_SETS)}")

    if section in (None, 'paths'):
        _head('paths  (oslogeo.config; override with env var OSLORIFT_DATA)')
        check_paths()
    if section in (None, 'datasets'):
        _head("datasets  ->  og.load('name', ratios=None, styles=False)")
        for k, (f, s, d) in DATASETS.items():
            print(f"  {k:26s} {d:45s} [{f} : {s}]")
    if section in (None, 'styles'):
        _head("style sets  ->  og.plot_groups(df, axes, by='name'); og.catalogue('name') for values")
        for k, (t, col, d) in STYLE_SETS.items():
            print(f"  {k:12s} {d:45s} column={col}  ({len(t)} values)")
    if section in (None, 'ratios'):
        _head("ratio sets  ->  og.process_ratios(df, 'name')  or  og.load(..., ratios='name')")
        for k, pairs in RATIO_SETS.items():
            print(f"  {k:16s} {', '.join(p[0] for p in pairs)}")
        print("  (og.list_ratios('name') shows numerator/denominator)")
    if section in (None, 'normalisers'):
        _head('normalisers  (og.chem)')
        for k, (t, d) in NORMALISERS.items():
            print(f"  {k:18s} {d}\n  {'':18s} {t}")
    if section in (None, 'templates'):
        _head("templates  ->  og.templates.<function>(ax)")
        for k, (fn, d) in TEMPLATES.items():
            print(f"  {k:12s} {fn.__name__ + str(_inspect.signature(fn)):45.45s} {d}")
    if section in (None, 'functions'):
        _head('functions  (help(og.<name>) for details)')
        for mod in (data, chem, plotting, styles, physics):
            names = [n for n, o in _inspect.getmembers(mod, _inspect.isfunction)
                     if o.__module__ == mod.__name__ and not n.startswith('_')]
            print(f"  [{mod.__name__.split('.')[-1]}]")
            for n in names:
                print(f"    {n:32s} {_first_line(getattr(mod, n))[:70]}")
