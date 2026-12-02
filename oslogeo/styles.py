"""Colour/marker tables for every grouping, axis labels, and axis/legend helpers.

Each style table maps a category value -> {'color': ..., 'marker': ...}.
To see what exists:   oslogeo.catalogue('styles')   or   oslogeo.catalogue('type')
To add a new unit or rock type, add one line to the right table below.
"""
import textwrap

from .config import font

# ---------------------------------------------------------------------------
# Style tables
# ---------------------------------------------------------------------------

#: Stratigraphic units (column: Unit_Name)
UNIT = {
    'Storhaug Tephra':             dict(color='#a0714a', marker='X'),
    'Storhaug Ignimbrite':         dict(color='#f08c1c', marker='^'),
    'Gruvevei Ignimbrite':         dict(color='#a5f764', marker='^'),
    'Kapteinsmyra Ignimbrite':     dict(color='#943847', marker='^'),
    'Linderudkollen Ignimbrite':   dict(color='#e70000', marker='^'),
    'Langevann Ignimbrite':        dict(color='#909486', marker='^'),
    'Alnsjo Ignimbrite':           dict(color='#d4627c', marker='^'),
    'Kringlefjell Ignimbrite':     dict(color='#0E919D', marker='^'),
    'Svartkulp Ignimbrite':        dict(color='#d800ff', marker='^'),
    'Kringlefjell Basalt 3':       dict(color='#573254', marker='s'),
    'Kringlefjell Basalt 4':       dict(color='#573254', marker='s'),
    'Lachmansfjell Basalt':        dict(color='#0b802e', marker='s'),
    'Gruvevei Basalt':             dict(color='#66cb8e', marker='s'),
    'Breisjøhogdene Basalt':       dict(color='#6861df', marker='s'),
    'Syenite':                     dict(color='#ffcffd', marker='D'),
    'Nordmakite':                  dict(color='#fea2fa', marker='D'),
    'Linderudkollen Tuff Breccia': dict(color='#6e00ea', marker='o'),
    'Rhomb Porphyry':              dict(color='#000000', marker='>'),
    'Kringlefjell Tuff':           dict(color='#edf01c', marker='X'),
}

#: Rock / composition types (column: Rock_Type)
TYPE = {
    'BSA': dict(color='#000000', marker='s'),
    'BTF': dict(color='#4f827d', marker='s'),
    'IGN': dict(color='#e03b3b', marker='^'),
    'TPH': dict(color='#dc8b47', marker='X'),
    'SYN': dict(color='#c77873', marker='D'),
    'NDK': dict(color='#fea2fa', marker='D'),
    'RP':  dict(color='#000000', marker='>'),
    'MST': dict(color='#1e90ff', marker='>'),
    'CGM': dict(color='#57ef93', marker='o'),
}

#: Muted greys/pastels version of TYPE, as used in Sed_Proxies
TYPE_MUTED = {
    'BSA': dict(color='#595959ff', marker='s'),
    'BTF': dict(color='#7b7b7bff', marker='s'),
    'IGN': dict(color='#ac9d93ff', marker='^'),
    'TPH': dict(color='#dd9c7fff', marker='X'),
    'SYN': dict(color='#cea0c1ff', marker='D'),
    'NDK': dict(color='#b8b8b8ff', marker='D'),
    'MST': dict(color='#ac7171ff', marker='>'),
    'CGM': dict(color='#efd4c3ff', marker='o'),
}

#: Eruptive phases (column: Phase)
#: NOTE: 'three' and 'four' share a colour in the original Plotting_Defs - check if intended.
PHASE = {
    'one':   dict(color='#4E86E1', marker='s'),
    'two':   dict(color='#E8BD76', marker='s'),
    'three': dict(color='#76E884', marker='s'),   # marker was missing originally (KeyError)
    'four':  dict(color='#76E884', marker='s'),
    'five':  dict(color='#E876DA', marker='s'),
}

#: Alternative phase palette used in Eu_MCS, MCS_Data_Plotting_All, Shand_Plot
PHASE_MCS = {
    'one':   dict(color='#000000', marker='s'),
    'two':   dict(color='#e03b3b', marker='^'),
    'three': dict(color='#573254', marker='o'),   # marker was missing originally
    'four':  dict(color='#dc8b47', marker='X'),
    'five':  dict(color='#c77873', marker='D'),
}

#: Alteration / grade groups (column: Group)
GROUP = {
    'Mafic':      dict(color='#000000', marker='s'),
    'High_Grade': dict(color='#dea13d', marker='^'),
    'Low_Grade':  dict(color='#3dde50', marker='v'),
    'Intrusive':  dict(color='#fea2fa', marker='o'),
}

#: name -> (table, default dataframe column, description)
STYLE_SETS = {
    'unit':       (UNIT,       'Unit_Name', 'Stratigraphic units'),
    'type':       (TYPE,       'Rock_Type', 'Rock/composition types'),
    'type_muted': (TYPE_MUTED, 'Rock_Type', 'Muted rock-type palette (Sed_Proxies)'),
    'phase':      (PHASE,      'Phase',     'Eruptive phases'),
    'phase_mcs':  (PHASE_MCS,  'Phase',     'Alternative phase palette (MCS notebooks)'),
    'group':      (GROUP,      'Group',     'Alteration groups'),
}


def get_style(style_set, value, key=None):
    """Look up a style. get_style('type', 'IGN') -> {'color':..., 'marker':...};
    get_style('type', 'IGN', 'color') -> '#e03b3b'."""
    table = STYLE_SETS[style_set][0]
    try:
        entry = table[value]
    except KeyError:
        raise KeyError(f"{value!r} is not in the '{style_set}' style table. "
                       f"Known values: {list(table)}. Add it in oslogeo/styles.py") from None
    return entry[key] if key else entry


def add_style_columns(df, sets=('unit', 'type', 'phase'), suffix_map=None):
    """Add colour/marker columns, e.g. Rcolor/Rmarker, Tcolor/Tmarker, Pcolor/Pmarker
    (the names the existing notebooks expect). Rows with unknown values get NaN."""
    prefixes = {'unit': 'R', 'type': 'T', 'phase': 'P', 'group': 'G'}
    prefixes.update(suffix_map or {})
    for s in sets:
        table, col, _ = STYLE_SETS[s]
        if col not in df.columns:
            continue
        p = prefixes.get(s, s)
        df[f'{p}color'] = df[col].map(lambda v: table.get(v, {}).get('color'))
        df[f'{p}marker'] = df[col].map(lambda v: table.get(v, {}).get('marker'))
    return df


# --- Backwards-compatible lookup functions (used as df.col.apply(Tcolor)) ---
def Rcolor(Unit_Name):  return get_style('unit', Unit_Name, 'color')
def Rmarker(Unit_Name): return get_style('unit', Unit_Name, 'marker')
def Tcolor(Rock_Type):  return get_style('type', Rock_Type, 'color')
def Tmarker(Rock_Type): return get_style('type', Rock_Type, 'marker')
def Pcolor(Phase):      return get_style('phase', Phase, 'color')
def Pmarker(Phase):     return get_style('phase', Phase, 'marker')
def Gcolor(Group):      return get_style('group', Group, 'color')
def Gmarker(Group):     return get_style('group', Group, 'marker')


# ---------------------------------------------------------------------------
# Axis labels: column name -> pretty label
# ---------------------------------------------------------------------------
LABELS = {
    'SiO2': 'SiO$_2$', 'TiO2': 'TiO$_2$', 'Al2O3': 'Al$_2$O$_3$',
    'Fe2O3(T)': 'Fe$_2$O$_3$$^T$', 'Fe2O3': 'Fe$_2$O$_3$', 'FeO': 'FeO', 'MnO': 'MnO',
    'MgO': 'MgO', 'CaO': 'CaO', 'Na2O': 'Na$_2$O', 'K2O': 'K$_2$O', 'P2O5': 'P$_2$O$_5$',
    'Alk': 'Na$_2$O + K$_2$O', 'LOI': 'LOI',
}


def label(col):
    """Pretty axis label for a column (falls back to the column name)."""
    return LABELS.get(col, col)


# ---------------------------------------------------------------------------
# Axis / legend helpers
# ---------------------------------------------------------------------------
def wrap_labels(string, width=11):
    """Wrap a legend label onto several lines."""
    return "\n".join(textwrap.wrap(string, width))


wrap_text = wrap_labels


def style_axes(axes, size=5, spine_width=0.4, tick_length=2, tick_width=0.4, direction=None):
    """Apply the house style (Roboto font, thin spines, short ticks) to one or many axes."""
    f = font(size)
    axes = getattr(axes, 'flat', axes)
    if not hasattr(axes, '__iter__'):
        axes = [axes]
    for ax in axes:
        kw = dict(length=tick_length, width=tick_width, which='major', pad=1)
        if direction:
            kw['direction'] = direction
        ax.tick_params('both', **kw)
        for side in ('top', 'right', 'bottom', 'left'):
            ax.spines[side].set_linewidth(spine_width)
        for t in ax.get_xticklabels() + ax.get_yticklabels():
            t.set_fontproperties(f)
        ax.xaxis.label.set_fontproperties(f)
        ax.yaxis.label.set_fontproperties(f)


def duplicate_labels(ax, markerscale=1., bbox_to_anchor=(1, 1), ncol=1, borderaxespad=0.7,
                     prop='sans', columnspacing=1, labelspacing=1):
    """Legend on `ax` with duplicate labels removed (frameless)."""
    handles, labels = ax.get_legend_handles_labels()
    unique = [(h, l) for i, (h, l) in enumerate(zip(handles, labels)) if l not in labels[:i]]
    ax.legend(*zip(*unique), loc='upper left', bbox_to_anchor=bbox_to_anchor,
              borderaxespad=borderaxespad, ncol=ncol, frameon=False, markerscale=markerscale,
              prop=prop, columnspacing=columnspacing, labelspacing=labelspacing)


def legend_without_duplicate_labels(ax, markerscale=1., bbox_to_anchor=(1, 1), ncol=1):
    """Framed 'Legend' with duplicate labels removed (the version copied into many notebooks)."""
    handles, labels = ax.get_legend_handles_labels()
    unique = [(h, l) for i, (h, l) in enumerate(zip(handles, labels)) if l not in labels[:i]]
    ax.legend(*zip(*unique), loc='upper left', bbox_to_anchor=bbox_to_anchor, borderaxespad=0.7,
              ncol=ncol, frameon=True, title='Legend', markerscale=markerscale,
              title_fontsize=11, fontsize=10, columnspacing=1, labelspacing=1)


def fig_legend(fig, axes, size=5, **kwargs):
    """One de-duplicated legend for the whole figure, collected from all `axes`."""
    seen = {}
    for ax in getattr(axes, 'flat', axes):
        for h, l in zip(*ax.get_legend_handles_labels()):
            if l and not l.startswith('_') and l not in seen:
                seen[l] = h
        if ax.get_legend() is not None:
            ax.get_legend().remove()
    opts = dict(loc='center right', frameon=False, borderaxespad=0, prop=font(size))
    opts.update(kwargs)
    return fig.legend(list(seen.values()), list(seen.keys()), **opts)
