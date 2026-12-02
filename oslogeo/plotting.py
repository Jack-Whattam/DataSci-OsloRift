"""Reusable plotting functions: grouped scatter, reference datasets, MCS model lines, hulls, saving."""
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .config import FIGS
from .styles import STYLE_SETS, wrap_labels

# House defaults (the ms/edg/alp/ln constants repeated at the top of most notebooks)
SAMPLE_KW = dict(s=20, edgecolor='dimgrey', alpha=0.9, linewidth=0.3, zorder=1)
REFERENCE_KW = dict(s=2, alpha=0.25, linewidth=0.6, zorder=-30)


def _pairs(axes, pairs):
    """Column pairs for each axis: explicit `pairs`, or ax.xcol/ax.ycol set by a template."""
    if pairs is None:
        pairs = [(ax.xcol, ax.ycol) for ax in axes]
    return list(zip(axes, pairs))


def plot_groups(df, axes, by='type', pairs=None, column=None, legend_ax=None, wrap=11, **kwargs):
    """Scatter `df` on every axis, coloured and marked by a style set.

    by:      a STYLE_SETS name ('type', 'unit', 'phase', 'group', 'type_muted', ...)
    pairs:   [(x, y), ...] one per axis; omit if axes come from templates.harker_grid
    column:  dataframe column to group on (default: the style set's usual column)
    kwargs:  override SAMPLE_KW (s, edgecolor, alpha, linewidth, zorder)
    One legend entry per group is added (label = group value).
    """
    table, default_col, _ = STYLE_SETS[by]
    column = column or default_col
    kw = {**SAMPLE_KW, **kwargs}
    axes = list(getattr(axes, 'flat', axes))
    legend_ax = legend_ax or axes[0]
    for value in df[column].dropna().unique():
        sub = df[df[column] == value]
        st = table.get(value)
        if st is None:
            print(f"plot_groups: {value!r} not in '{by}' styles - skipped")
            continue
        for ax, (x, y) in _pairs(axes, pairs):
            if x in sub.columns and y in sub.columns:
                ax.scatter(sub[x], sub[y], color=st['color'], marker=st['marker'], **kw)
        legend_ax.scatter([], [], color=st['color'], marker=st['marker'], alpha=0.6, s=30,
                          label=wrap_labels(str(value), wrap))


def plot_reference(datasets, axes, pairs=None, colors=None, cmap='vikO', cmap_range=(0.1, 0.9),
                   marker='o', legend_ax=None, wrap=11, **kwargs):
    """Plot comparison datasets as hollow markers.

    datasets: {'label': DataFrame, ...}
    colors:   {'label': colour} or list; default spreads `cmap` (a cmcrameri name) over cmap_range
    kwargs:   override REFERENCE_KW (s, alpha, linewidth, zorder)
    """
    kw = {**REFERENCE_KW, **kwargs}
    axes = list(getattr(axes, 'flat', axes))
    legend_ax = legend_ax or axes[0]
    if colors is None:
        from cmcrameri import cm as cmc
        colors = getattr(cmc, cmap)(np.linspace(*cmap_range, max(len(datasets), 2)))
    if not isinstance(colors, dict):
        colors = dict(zip(datasets, colors))
    for name, df in datasets.items():
        for ax, (x, y) in _pairs(axes, pairs):
            if x in df.columns and y in df.columns:
                ax.scatter(df[x], df[y], facecolors='none', edgecolors=[colors[name]], marker=marker, **kw)
        legend_ax.scatter([], [], facecolors='none', edgecolors=[colors[name]], marker=marker,
                          linewidth=kw['linewidth'], s=kw['s'], label=wrap_labels(name, wrap))


def plot_dataset(dataset, dataset_name, axes, column_pairs, s, color, label, alpha=1,
                 edgecolor='black', linewidth=1, marker='o'):
    """Scatter column_pairs[i] of `dataset` on axes[i] (original Plotting_Defs version)."""
    for i, (x_col, y_col) in enumerate(column_pairs):
        if i >= len(axes):
            break
        ax = axes[i]
        if x_col in dataset.columns and y_col in dataset.columns:
            ax.scatter(dataset[x_col], dataset[y_col], s=s, color=color, edgecolors=edgecolor,
                       alpha=alpha, linewidth=linewidth, marker=marker, label=label)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)
        else:
            print(f"Columns '{x_col}' or '{y_col}' missing in dataset '{dataset_name}'. Skipping.")


def plot_MCS_model(dfs, cmap_name, ln2, a2, linestyle, axes, column_pairs, start_marker=True):
    """Plot each MCS model run (dict name -> DataFrame) as a line, colours from a cmcrameri map."""
    from cmcrameri import cm as cmc
    colors = getattr(cmc, cmap_name)(np.linspace(0, 0.8, len(dfs) + 1))
    for index, (sheet_name, df) in enumerate(dfs.items(), start=1):
        color = colors[index]
        for i, (x_col, y_col) in enumerate(column_pairs):
            if i >= len(axes):
                break
            ax = axes[i]
            if x_col in df.columns and y_col in df.columns:
                if start_marker and not df.empty:
                    ax.scatter(df[x_col].iloc[0], df[y_col].iloc[0], color=color, s=50,
                               edgecolors='black', zorder=5, alpha=1.0)
                ax.plot(df[x_col], df[y_col], color=color, alpha=a2, linewidth=ln2,
                        linestyle=linestyle, label=sheet_name)
            else:
                print(f"Columns '{x_col}' or '{y_col}' missing in dataset '{sheet_name}'. Skipping.")


plot_models = plot_MCS_model


# ---------------------------------------------------------------------------
# Smooth hull around a point cloud (replaces the unusable geochem_area in Plotting_Defs)
# ---------------------------------------------------------------------------
def calculate_hull(X, scale=1.1, padding="scale", n_interpolate=100,
                   interpolation="quadratic_periodic", return_hull_points=False):
    """Smooth padded convex hull around 2-column array X. Based on stackoverflow.com/a/17557853."""
    import scipy.interpolate
    import scipy.spatial
    X = np.asarray(X, dtype=float)
    if padding == "scale":
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import MinMaxScaler, StandardScaler
        scaler = make_pipeline(StandardScaler(with_std=False), MinMaxScaler(feature_range=(-1, 1)))
        pts = scaler.fit_transform(X) * scale
        hull = scipy.spatial.ConvexHull(pts, incremental=True)
        hull_points = scaler.inverse_transform(pts[hull.vertices])
    elif padding == "extend" or isinstance(padding, (float, int)):
        add = ((scale - 1) * max(np.ptp(X[:, 0]), np.ptp(X[:, 1]))
               if padding == "extend" else padding)
        pts = np.concatenate([X + [0, add], X - [0, add], X + [add, 0], X - [add, 0]])
        hull_points = pts[scipy.spatial.ConvexHull(pts).vertices]
    else:
        raise ValueError(f"Unknown padding mode: {padding}")
    hull_points = np.concatenate([hull_points, hull_points[:1]])

    nt = np.linspace(0, 1, n_interpolate)
    x, y = hull_points[:, 0], hull_points[:, 1]
    t = np.zeros(x.shape)
    t[1:] = np.sqrt((x[1:] - x[:-1]) ** 2 + (y[1:] - y[:-1]) ** 2)
    t = np.cumsum(t) / np.sum(t)

    si = scipy.interpolate
    if interpolation in (None, "linear", "quadratic"):
        kind = interpolation or "linear"
        x2, y2 = si.interp1d(t, x, kind=kind)(nt), si.interp1d(t, y, kind=kind)(nt)
    elif interpolation == "quadratic_periodic":
        x2 = si.splev(nt, si.splrep(t, x, per=True, k=4))
        y2 = si.splev(nt, si.splrep(t, y, per=True, k=4))
    elif interpolation == "cubic":
        x2 = si.CubicSpline(t, x, bc_type="periodic")(nt)
        y2 = si.CubicSpline(t, y, bc_type="periodic")(nt)
    else:
        x2, y2 = interpolation(t, x, nt), interpolation(t, y, nt)
    X_hull = np.column_stack([x2, y2])
    return (X_hull, hull_points) if return_hull_points else X_hull


def draw_hull(X, ax=None, edgecolor='k', facecolor='none', linewidth=None, alpha=None,
              label=None, x='SiO2', y='Alk', **hull_kwargs):
    """Draw a smooth hull around points. X may be an array or a DataFrame (uses columns x, y)."""
    if hasattr(X, 'columns'):
        X = X[[x, y]].dropna().to_numpy()
    X_hull = calculate_hull(X, **hull_kwargs)
    ax = ax or plt.gca()
    ax.fill(X_hull[:, 0], X_hull[:, 1], facecolor=facecolor, edgecolor=edgecolor,
            linewidth=linewidth, alpha=alpha, label=label)


# ---------------------------------------------------------------------------
def save(fig, name, folder=None, formats=('png', 'svg'), dpi=500, **kwargs):
    """Save to FIGS/<folder>/<name>.png and FIGS/<folder>/SVGs/<name>.svg.

    folder defaults to the current month, e.g. 'Dec26'. Folders are created if needed.
    """
    folder = Path(FIGS) / (folder or date.today().strftime('%b%y'))
    out = []
    for fmt in formats:
        d = folder / 'SVGs' if fmt == 'svg' else folder
        d.mkdir(parents=True, exist_ok=True)
        p = d / f'{name}.{fmt}'
        fig.savefig(p, bbox_inches='tight', dpi=dpi, **kwargs)
        out.append(p)
    return out
