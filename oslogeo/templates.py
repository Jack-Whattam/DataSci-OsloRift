"""Classification-diagram backgrounds and multi-panel figure layouts.

To see what exists:   oslogeo.catalogue('templates')
Use:                   fig, ax = plt.subplots(); og.templates.tas(ax)
Add a new one:         decorate a function with @template('name', 'description').
"""
import textwrap
from collections import namedtuple

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import make_interp_spline

from .config import font
from .styles import label as _label

TEMPLATES = {}


def template(name, description):
    """Register a function so it appears in catalogue('templates')."""
    def register(fn):
        TEMPLATES[name] = (fn, description)
        return fn
    return register


GREY = (0.6, 0.6, 0.6)


def _thin_spines(ax, width=0.4):
    for side in ('top', 'right', 'bottom', 'left'):
        ax.spines[side].set_linewidth(width)


def wrap_text(text, width):
    """Wrap text to a given width."""
    return "\n".join(textwrap.wrap(text, width=width))


# ---------------------------------------------------------------------------
@template('pearce1996', 'Pearce 1996 Nb/Y vs Zr/Ti volcanic classification (log-log)')
def pearce1996_axes(ax):
    """Set up the axes for the Pearce 1996 plot."""
    color = GREY
    f6, f5 = font(6), font(5)

    ax.set_yscale('log')
    ax.set_xscale('log')

    bx = np.array([0.67, 0.67, 0.67, 0.065, 0.67, 5.52, 2.81, 2.81, 0.01, 20, 0.01, 20])
    by = np.array([0.2, 0.002, 0.2, 2, 0.2, 2, 0.002, 0.985, 0.008, 0.067, 0.026, 0.2])
    bx = np.vstack([bx[0::2], bx[1::2]])
    by = np.vstack([by[0::2], by[1::2]])
    ax.plot(bx, by, '-', color=color, linewidth=0.75, zorder=0)

    ax.set_xlim([0.01, 50])
    ax.set_ylim([0.002, 2])

    ax.set_xlabel('', fontproperties=f6)
    ax.set_ylabel('', fontproperties=f6)
    ax.annotate('Nb/Y', xy=(0.98, 0.015), xycoords='axes fraction', ha='right', va='bottom',
                fontproperties=f6, weight='bold')
    ax.annotate('Zr/Ti', xy=(0.015, 0.98), xycoords='axes fraction', ha='left', va='top',
                fontproperties=f6, weight='bold')

    ax.tick_params(axis='both', direction='in', width=0.4, length=2, right=True)
    ax.tick_params(axis='both', which='minor', direction='in', width=0.4, length=1.2, right=True)
    for tick in ax.get_xticklabels() + ax.get_yticklabels():
        tick.set_fontproperties(f6)

    fields = [
        (0.9, 0.18, 'trach.'), (0.9, 0.07, 'trachy-'), (0.9, 0.05, 'andes.'),
        (0.9, 0.0075, 'alk.'), (0.9, 0.0055, 'bas.'), (10, 0.1, 'tephri-'),
        (10, 0.07, 'phonolite'), (10, 0.01, 'foidite'), (10, 0.4, 'phonolite'),
        (0.2, 1, 'alk. rhyolite'), (0.1, 0.4, 'rhyolite +'), (0.1, 0.3, 'dacite'),
        (0.02, 0.025, 'andes. +'), (0.02, 0.018, 'bas.andes.'), (0.02, 0.0055, 'basalt'),
    ]
    groups = [
        (0.007, 0.003, 'basic', 90), (0.007, 0.015, 'intermediate', 90),
        (0.007, 0.2, 'evolved', 90), (0.02, 0.0015, 'subalk.'),
        (1.4, 0.0015, 'alk.'), (14.25, 0.0015, 'ultra-alk.'),
    ]
    for a in fields:
        ax.text(a[0], a[1], a[2], color=color, fontproperties=f5, rotation=a[3] if len(a) == 4 else 0)
    for a in groups:
        ax.text(a[0], a[1], a[2], fontproperties=f5, rotation=a[3] if len(a) == 4 else 0)

    _thin_spines(ax)
    ax.xaxis.label.set_fontproperties(f6)
    ax.yaxis.label.set_fontproperties(f6)


# ---------------------------------------------------------------------------
@template('tas', 'Total alkali vs silica fields with calc-alkaline/tholeiitic discrimination line')
def TAS_axes(ax):
    """Set up the axes for the TAS plot."""
    color = GREY
    f6, f5 = font(6), font(5)

    FieldLine = namedtuple('FieldLine', 'x1 y1 x2 y2')
    lines = (FieldLine(41, 0, 41, 7), FieldLine(41, 7, 52.5, 14), FieldLine(45, 0, 45, 5),
             FieldLine(41, 3, 45, 3), FieldLine(45, 5, 61, 13.5), FieldLine(45, 5, 52, 5),
             FieldLine(52, 5, 69, 8), FieldLine(49.4, 7.3, 52, 5), FieldLine(52, 5, 52, 0),
             FieldLine(48.4, 11.5, 53, 9.3), FieldLine(53, 9.3, 57, 5.9), FieldLine(57, 5.9, 57, 0),
             FieldLine(52.5, 14, 57.6, 11.7), FieldLine(57.6, 11.7, 63, 7), FieldLine(63, 7, 63, 0),
             FieldLine(69, 12, 69, 8), FieldLine(45, 9.4, 49.4, 7.3), FieldLine(69, 8, 77, 0))

    FieldName = namedtuple('FieldName', 'name x y rotation')
    names = (FieldName('Picro\nbasalt', 43, 2, 0),
             FieldName('Basalt', 48.5, 2, 0),
             FieldName('Basaltic\nandesite', 54.5, 2, 0),
             FieldName('Andesite', 60, 2, 0),
             FieldName('Dacite', 68.5, 2, 0),
             FieldName('Rhyolite', 76, 9, 0),
             FieldName('Trachyte\n(Q < 20%)\n\nTrachydacite\n(Q > 20%)', 64.5, 11.5, 0),
             FieldName('Basaltic\ntrachyandesite', 53, 8, -20),
             FieldName('Trachy-\nbasalt', 49, 6.2, 0),
             FieldName('Trachyandesite', 57.2, 9, 0),
             FieldName('Phonotephrite', 49, 9.6, 0),
             FieldName('Tephriphonolite', 53.0, 11.8, 0),
             FieldName('Phonolite', 57.5, 13.5, 0),
             FieldName('Tephrite\n(Ol < 10%)', 45, 8, 0),
             FieldName('Foidite', 44, 11.5, 0),
             FieldName('Basanite\n(Ol > 10%)', 43.5, 6.5, 0))

    for ln in lines:
        ax.plot([ln.x1, ln.x2], [ln.y1, ln.y2], '-', color=color, linewidth=0.75, zorder=0)
    for n in names:
        ax.text(n.x, n.y, n.name, color=color, font=f5, horizontalalignment='center',
                verticalalignment='top', rotation=n.rotation, zorder=0)

    # Calc-alkaline / tholeiitic discrimination line
    x = np.array([39, 41.5, 43.28, 45.47, 48.18, 51.02, 53.72, 56.58, 60.47, 66.82, 77.15])
    y = np.array([0, 1.12, 2, 3, 4, 5, 6.15, 7, 8, 9, 9.8])
    x_smooth = np.linspace(x.min(), x.max(), 20)
    y_smooth = make_interp_spline(x, y, k=3)(x_smooth)
    ax.plot(x_smooth, y_smooth, linewidth=0.75, linestyle='--', c='k', dashes=(4, 5), zorder=0)

    ax.set_xlabel('', fontproperties=f6)
    ax.set_ylabel('', fontproperties=f6)
    ax.annotate('SiO$_2$ (wt%)', xy=(0.525, -0.075), xycoords='axes fraction', ha='right',
                va='bottom', fontproperties=f6, weight='bold')
    ax.annotate('Na$_2$O + K$_2$O (wt%)', xy=(-0.055, 0.5), xycoords='axes fraction', ha='left',
                va='top', fontproperties=f6, weight='bold', rotation=90)

    ax.tick_params('both', direction='in', length=2, width=0.4, right=False, which='major', pad=1)
    _thin_spines(ax)
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontproperties(f6)
    ax.xaxis.label.set_fontproperties(f6)
    ax.yaxis.label.set_fontproperties(f6)


# ---------------------------------------------------------------------------
_HUGHES_UPPER = (np.array([4.027, 9.839, 11.988, 14.035, 18.448, 23.861, 28.646, 32.176, 35.13, 37.508, 38.937]),
                 np.array([3.142, 3.369, 3.611, 3.979, 5.066, 6.522, 8.011, 9.459, 10.95, 12.431, 13.414]))
_HUGHES_LOWER = (np.array([9.81, 19.817, 39.783, 50.377, 59.668, 67.355]),
                 np.array([1.558, 2.373, 4.238, 5.731, 7.565, 10.502]))


def _hughes_lines(ax):
    for x, y in (_HUGHES_UPPER, _HUGHES_LOWER):
        xs = np.linspace(x.min(), x.max(), 100)
        ax.plot(xs, make_interp_spline(x, y)(xs), 'k-')


@template('hughes1972', 'Hughes 1972 igneous spectrum: KdN (100*K2O/(K2O+Na2O)) vs KpN (K2O+Na2O)')
def Hughes1972_axes(ax):
    """Hughes 1972 alteration diagram on a single axis.
    (Repaired: the original referenced undefined ax3 / x_label / y_label.)"""
    f12 = font(12)
    _hughes_lines(ax)
    ax.set_xlabel('')
    ax.set_ylabel('')
    ax.annotate('KdN', xy=(0.98, 0.015), xycoords='axes fraction', ha='right', va='bottom', fontproperties=f12)
    ax.annotate('KpN', xy=(0.015, 0.98), xycoords='axes fraction', ha='left', va='top', fontproperties=f12)
    ax.tick_params(axis='both', direction='out', width=1, length=5, right=False, labelsize=15)
    ax.tick_params(axis='both', which='minor', direction='out', width=1, length=1, right=False)
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontproperties(f12)
    f10 = font(10)
    for x, y, s in [(10, 4, 'S'), (10, 6, 'K'), (10, 2, 'N'), (5, 12.5, 'Keratophyre(K)'),
                    (5, 11, 'Spillite(S)'), (5, 9.5, 'Normal(N)')]:
        ax.text(x, y, s, fontproperties=f10)


# ---------------------------------------------------------------------------
@template('alteration', '2x3 alteration panel: Na2O/Al2O3-Zr, CaO-LOI, Hughes, CIA-LOI, Zr-REEs, Al-CCPI')
def Alteration_Plot_axes():
    """Create the 2x3 alteration figure. Returns fig, (ax1..ax6)."""
    f7 = font(7)
    fig, [[ax1, ax2, ax3], [ax4, ax5, ax6]] = plt.subplots(nrows=2, ncols=3, figsize=(8, 5))
    _hughes_lines(ax3)
    axes = [ax1, ax2, ax3, ax4, ax5, ax6]

    x_labels = ['Na$_2$O/Al$_2$O$_3$', 'CaO', 'KdN', 'CIA', 'Zr', 'Al']
    y_labels = ['Zr', 'LOI', 'KpN', 'LOI', 'REEs', 'CCPI']
    for ax, xl, yl in zip(axes, x_labels, y_labels):
        ax.set_xlabel('')
        ax.set_ylabel('')
        ax.annotate(xl, xy=(0.98, 0.015), xycoords='axes fraction', ha='right', va='bottom', fontproperties=f7)
        ax.annotate(yl, xy=(0.015, 0.98), xycoords='axes fraction', ha='left', va='top', fontproperties=f7)
    for ax in axes:
        for t in ax.get_xticklabels() + ax.get_yticklabels():
            t.set_fontproperties(f7)
        _thin_spines(ax)
        ax.tick_params(axis='both', direction='in', width=1, length=3, right=False, labelsize=7)
        ax.tick_params(axis='both', which='minor', direction='in', width=0.75, length=1.5, right=False)

    for ax, xl, yl in zip(axes, [0.6, 14, 90, 20, 2000, 100], [2000, 10, 16, 6, 1000, 100]):
        ax.set_xlim(0, xl)
        ax.set_ylim(0, yl)

    ax3.text(14, 12, wrap_text('Na-meta-somatism', 6), fontproperties=f7)
    ax3.text(55, 12, wrap_text('Weakly altered', 6), fontproperties=f7)
    ax3.text(70, 7, wrap_text('K-meta-somatism', 6), fontproperties=f7)
    return fig, (ax1, ax2, ax3, ax4, ax5, ax6)


# ---------------------------------------------------------------------------
HARKER_MAJORS = ['TiO2', 'Fe2O3(T)', 'MgO', 'Al2O3', 'CaO', 'P2O5', 'Na2O', 'K2O']


@template('harker_grid', 'Grid of x vs many y (Harker diagrams). Labels taken from the column names')
def harker_grid(x='SiO2', ys=HARKER_MAJORS, ncols=2, figsize=(3.5, 4.75), size=5,
                label_xy=(0.075, 0.8), xlabel_xy=(0.93, 0.08)):
    """Create a sharex grid with one panel per y column.

    Returns fig, axes (flat list, same order as `ys`). Each axis has attributes
    ax.xcol / ax.ycol so plotting helpers know which columns belong on it.
    """
    nrows = -(-len(ys) // ncols)
    fig, axs = plt.subplots(nrows=nrows, ncols=ncols, sharex='col', figsize=figsize)
    axes = list(np.atleast_1d(axs).flat)
    for ax in axes[len(ys):]:
        ax.set_visible(False)
    axes = axes[:len(ys)]
    f = font(size)
    for i, (ax, y) in enumerate(zip(axes, ys)):
        ax.xcol, ax.ycol = x, y
        ax.set_ylabel(_label(y), fontproperties=f)
        ax.yaxis.set_label_coords(*label_xy)
        if i >= len(ys) - ncols:
            ax.set_xlabel(_label(x), fontproperties=f)
            ax.xaxis.set_label_coords(*xlabel_xy)
    return fig, axes
