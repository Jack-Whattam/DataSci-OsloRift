import matplotlib.pyplot as plt
import numpy as np
#import tasplot
import textwrap
from scipy.interpolate import make_interp_spline
import scipy.spatial
import scipy.interpolate as interpolate
from matplotlib.collections import PatchCollection
from matplotlib import patches

import matplotlib.font_manager as fm
font_path = '/usr/share/fonts/google-roboto/Roboto-Regular.ttf'
font = fm.FontProperties(fname=font_path)


def pearce1996_axes(ax):
    """Setup the axes for the Pearce 1996 plot."""
    
    color=(0.6, 0.6, 0.6)
    
    font = fm.FontProperties(fname=font_path, size=6)
    font2 = fm.FontProperties(fname=font_path, size=5)

    # Log scale
    ax.set_yscale('log')
    ax.set_xscale('log')
    
    # Boundary lines
    bx = np.array([0.67, 0.67, 0.67, 0.065, 0.67, 5.52, 2.81, 2.81, 0.01, 20, 0.01, 20])
    by = np.array([0.2, 0.002, 0.2, 2, 0.2, 2, 0.002, 0.985, 0.008, 0.067, 0.026, 0.2])
    bx = np.vstack([bx[0::2], bx[1::2]])
    by = np.vstack([by[0::2], by[1::2]])
    
    # Boundary plot
    ax.plot(bx, by, '-', color=color, linewidth=0.75, zorder=0)
    
    # Limits
    ax.set_xlim([0.01, 50])
    ax.set_ylim([0.002, 2])


    axes = [ax]

    x_label = 'Nb/Y'
    y_label = 'Zr/Ti'

    # Clear existing labels
    ax.set_xlabel('', fontproperties=font)
    ax.set_ylabel('', fontproperties=font)

    # Annotate for X and Y-axis labels, using the custom font
    ax.annotate(x_label, xy=(0.98, 0.015), xycoords='axes fraction', ha='right', va='bottom', fontproperties=font, weight='bold')
    ax.annotate(y_label, xy=(0.015, 0.98), xycoords='axes fraction', ha='left', va='top', fontproperties=font, weight='bold')

    # Customize tick parameters to use the Google font
    ax.tick_params(axis='both', direction='in', width=0.4, length=2, right=True)
    ax.tick_params(axis='both', which='minor', direction='in', width=0.4, length=1.2, right=True)

    # Set the font for ticks using the loaded font properties
    for tick in ax.get_xticklabels():
        tick.set_fontproperties(font)  # Set font for x-ticks
    for tick in ax.get_yticklabels():
        tick.set_fontproperties(font)  # Set font for y-ticks
    
    # Text annotations
    annotations = [
        (0.9, 0.18, 'trach.'),
        (0.9, 0.07, 'trachy-'),
        (0.9, 0.05, 'andes.'),
        (0.9, 0.0075, 'alk.'),
        (0.9, 0.0055, 'bas.'),
        (10, 0.1, 'tephri-'),
        (10, 0.07, 'phonolite'),
        (10, 0.01, 'foidite'),
        (10, 0.4, 'phonolite'),
        (0.2, 1, 'alk. rhyolite'),
        (0.1, 0.4, 'rhyolite +'),
        (0.1, 0.3, 'dacite'),
        (0.02, 0.025, 'andes. +'),
        (0.02, 0.018, 'bas.andes.'),
        (0.02, 0.0055, 'basalt')
    ]

    annotations2 = [
        (0.007, 0.003, 'basic', 90),
        (0.007, 0.015, 'intermediate', 90),
        (0.007, 0.2, 'evolved', 90),
        (0.02, 0.0015, 'subalk.'),
        (1.4, 0.0015, 'alk.'),
        (14.25, 0.0015, 'ultra-alk.')
    ]
    
    for annotation in annotations:
        ax.text(annotation[0], annotation[1], annotation[2], color=color, fontproperties=font2,
                rotation=annotation[3] if len(annotation) == 4 else 0)

    for annotation in annotations2:
        ax.text(annotation[0], annotation[1], annotation[2], fontproperties=font2,
                rotation=annotation[3] if len(annotation) == 4 else 0)

    ax.spines['top'].set_linewidth(0.4)
    ax.spines['right'].set_linewidth(0.4)
    ax.spines['bottom'].set_linewidth(0.4)
    ax.spines['left'].set_linewidth(0.4)
    ax.xaxis.label.set_fontproperties(font)
    ax.yaxis.label.set_fontproperties(font)

def TAS_axes(ax):
    """Setup the axes for the Pearce 1996 plot."""
    from scipy.interpolate import make_interp_spline
    from collections import namedtuple

    color=(0.6, 0.6, 0.6)
    
    font = fm.FontProperties(fname=font_path, size=6)
    font2 = fm.FontProperties(fname=font_path, size=5)

    # Prepare the field information
    FieldLine = namedtuple('FieldLine', 'x1 y1 x2 y2')
    lines = (FieldLine(x1=41, y1=0, x2=41, y2=7),
             FieldLine(x1=41, y1=7, x2=52.5, y2=14),
             FieldLine(x1=45, y1=0, x2=45, y2=5),
             FieldLine(x1=41, y1=3, x2=45, y2=3),
             FieldLine(x1=45, y1=5, x2=61, y2=13.5),
             FieldLine(x1=45, y1=5, x2=52, y2=5),
             FieldLine(x1=52, y1=5, x2=69, y2=8),
             FieldLine(x1=49.4, y1=7.3, x2=52, y2=5),
             FieldLine(x1=52, y1=5, x2=52, y2=0),
             FieldLine(x1=48.4, y1=11.5, x2=53, y2=9.3),
             FieldLine(x1=53, y1=9.3, x2=57, y2=5.9),
             FieldLine(x1=57, y1=5.9, x2=57, y2=0),
             FieldLine(x1=52.5, y1=14, x2=57.6, y2=11.7),
             FieldLine(x1=57.6, y1=11.7, x2=63, y2=7),
             FieldLine(x1=63, y1=7, x2=63, y2=0),
             FieldLine(x1=69, y1=12, x2=69, y2=8),
             FieldLine(x1=45, y1=9.4, x2=49.4, y2=7.3),
             FieldLine(x1=69, y1=8, x2=77, y2=0))

    FieldName = namedtuple('FieldName', 'name x y rotation')
    names = (FieldName('Picro\nbasalt', 43, 2, 0),
             FieldName('Basalt', 48.5, 2, 0),
             FieldName('Basaltic\nandesite', 54.5, 2, 0),
             FieldName('Andesite', 60, 2, 0),
             FieldName('Dacite', 68.5, 2, 0),
             FieldName('Rhyolite', 76, 9, 0),
             FieldName('Trachyte\n(Q < 20%)\n\nTrachydacite\n(Q > 20%)',
                       64.5, 11.5, 0),
             FieldName('Basaltic\ntrachyandesite', 53, 8, -20),
             FieldName('Trachy-\nbasalt', 49, 6.2, 0),
             FieldName('Trachyandesite', 57.2, 9, 0),
             FieldName('Phonotephrite', 49, 9.6, 0),
             FieldName('Tephriphonolite', 53.0, 11.8, 0),
             FieldName('Phonolite', 57.5, 13.5, 0),
             FieldName('Tephrite\n(Ol < 10%)', 45, 8, 0),
             FieldName('Foidite', 44, 11.5, 0),
             FieldName('Basanite\n(Ol > 10%)', 43.5, 6.5, 0))

    # Plot the lines and fields
    for line in lines:
        ax.plot([line.x1, line.x2], [line.y1, line.y2],
                       '-', color=color, linewidth=0.75, zorder=0)
    for name in names:
        ax.text(name.x, name.y, name.name, color=color, font=font2,
                 horizontalalignment='center', verticalalignment='top',
                 rotation=name.rotation, zorder=0)

    # Define arrays for calc-alkaline/tholeiitic boundary
    x = np.array([39, 41.5, 43.28, 45.47, 48.18, 51.02, 53.72, 56.58, 60.47, 66.82, 77.15])
    y = np.array([0, 1.12, 2, 3, 4, 5, 6.15, 7, 8, 9, 9.8])

    # Create a smooth curve using spline interpolation
    x_smooth = np.linspace(x.min(), x.max(), 20)  # 500 points in the range of x
    spl = make_interp_spline(x, y, k=3)  # Cubic spline interpolation
    y_smooth = spl(x_smooth)


    #plot calc-alkaline/tholeitic discrimination line
    ax.plot(x_smooth, y_smooth, linewidth=0.75, linestyle='--', c='k', dashes=(4, 5), zorder=0)

    x_label = 'SiO$_2$ (wt%)'
    y_label = 'Na$_2$O + K$_2$O (wt%)'

    # Clear existing labels
    ax.set_xlabel('', fontproperties=font)
    ax.set_ylabel('', fontproperties=font)

    ax.annotate(x_label, xy=(0.525, -0.075), xycoords='axes fraction', ha='right', va='bottom', fontproperties=font, weight='bold')
    ax.annotate(y_label, xy=(-0.055, 0.5), xycoords='axes fraction', ha='left', va='top', fontproperties=font, weight='bold', rotation=90)

    for tick in ax.get_xticklabels():
        tick.set_fontproperties(font)  # Set font for x-ticks
    for tick in ax.get_yticklabels():
        tick.set_fontproperties(font)  # Set font for y-ticks

    ax.tick_params('both', direction='in', length=2, width=0.4, right=False, which='major', pad=1)
    ax.spines['top'].set_linewidth(0.4)
    ax.spines['right'].set_linewidth(0.4)
    ax.spines['bottom'].set_linewidth(0.4)
    ax.spines['left'].set_linewidth(0.4)
    for label in (ax.get_xticklabels() + ax.get_yticklabels()):
        label.set_fontproperties(font)  # Change fontname
    ax.xaxis.label.set_fontproperties(font)
    ax.yaxis.label.set_fontproperties(font)

def Hughes1972_axes(ax):
    """Create axes and labels for Hughes 1972 alteration diagram""" 
    
     # Line data for Hughes alteration plot
    x = np.array([4.027, 9.839, 11.988, 14.035, 18.448, 23.861, 28.646, 32.176, 35.13, 37.508, 38.937])
    y = np.array([3.142, 3.369, 3.611, 3.979, 5.066, 6.522, 8.011, 9.459, 10.95, 12.431, 13.414])
    xx = np.array([9.81, 19.817, 39.783, 50.377, 59.668, 67.355])
    yy = np.array([1.558, 2.373, 4.238, 5.731, 7.565, 10.502])
    
    # Create smooth curve
    spline = make_interp_spline(x, y)
    x_smooth = np.linspace(min(x), max(x), 100)
    y_smooth = spline(x_smooth)
    spline_yy = make_interp_spline(xx, yy)
    xx_smooth = np.linspace(min(xx), max(xx), 100)
    yy_smooth = spline_yy(xx_smooth)
    ax3.plot(x_smooth, y_smooth, 'k-')
    ax3.plot(xx_smooth, yy_smooth, 'k-')

    xlabel = 'KdN'
    ylabel = 'KpN'

    # Clear existing labels
    ax.set_xlabel('', fontproperties=font)
    ax.set_ylabel('', fontproperties=font)

    # Annotate for X and Y-axis labels, using the custom font
    ax.annotate(x_label, xy=(0.98, 0.015), xycoords='axes fraction', ha='right', va='bottom', fontproperties=font, fontsize=12)
    ax.annotate(y_label, xy=(0.015, 0.98), xycoords='axes fraction', ha='left', va='top', fontproperties=font, fontsize=12)

    # Customize tick parameters to use the Google font
    ax.tick_params(axis='both', direction='out', width=1, length=5, right=False, labelsize=15)
    ax.tick_params(axis='both', which='minor', direction='out', width=1, length=1, right=False)

    # Set the font for ticks using the loaded font properties
    for tick in ax.get_xticklabels():
        tick.set_fontproperties(font)  # Set font for x-ticks
    for tick in ax.get_yticklabels():
        tick.set_fontproperties(font)  # Set font for y-ticks
    
    # Text annotations
    annotations = [
        (0.9,0.18, 'trach.'),
        (10,4,'S'),
        (10,6,'K'),
        (10,2,'N'),
        (5,12.5,'Keratophyre(K)'),
        (5,11,'Spillite(S)'),
        (5,9.5,'Normal(N)')
    ]
    
    for annotation in annotations:
        ax.text(annotation[0], annotation[1], annotation[2], fontproperties=font, size=10,
                rotation=annotation[3] if len(annotation) == 4 else 0)


def Alteration_Plot_axes():
    """Create axes and labels for alteration diagram subplots""" 
    fig, [[ax1, ax2, ax3], [ax4, ax5, ax6]] = plt.subplots(nrows=2, ncols=3, figsize=(8, 5))

    # Line data for Hughes alteration plot
    x = np.array([4.027, 9.839, 11.988, 14.035, 18.448, 23.861, 28.646, 32.176, 35.13, 37.508, 38.937])
    y = np.array([3.142, 3.369, 3.611, 3.979, 5.066, 6.522, 8.011, 9.459, 10.95, 12.431, 13.414])
    xx = np.array([9.81, 19.817, 39.783, 50.377, 59.668, 67.355])
    yy = np.array([1.558, 2.373, 4.238, 5.731, 7.565, 10.502])
    
    # Create smooth curve
    spline = make_interp_spline(x, y)
    x_smooth = np.linspace(min(x), max(x), 100)
    y_smooth = spline(x_smooth)
    spline_yy = make_interp_spline(xx, yy)
    xx_smooth = np.linspace(min(xx), max(xx), 100)
    yy_smooth = spline_yy(xx_smooth)
    ax3.plot(x_smooth, y_smooth, 'k-')
    ax3.plot(xx_smooth, yy_smooth, 'k-')

    axes = [ax1, ax2, ax3, ax4, ax5, ax6]

    # Define labels
    x_labels = ['Na$_2$O/Al$_2$O$_3$', 'CaO', 'KdN', 'CIA', 'Zr', 'Al']
    y_labels = ['Zr', 'LOI', 'KpN', 'LOI', 'REEs', 'CCPI']

    # Annotate for X and Y-axis labels, using the custom font
    for ax, x_label, y_label in zip(axes, x_labels, y_labels):
        ax.set_xlabel('', fontproperties=font)  # Clear existing labels
        ax.set_ylabel('', fontproperties=font)
        # Annotate for X-axis labels
        ax.annotate(x_label, xy=(0.98, 0.015), xycoords='axes fraction', ha='right', va='bottom', fontproperties=font, fontsize=7)
        # Annotate for Y-axis labels
        ax.annotate(y_label, xy=(0.015, 0.98), xycoords='axes fraction', ha='left', va='top', fontproperties=font, fontsize=7)

    # Customize tick parameters to use the Google font
    for ax in axes:
        # Set the font for ticks using the loaded font properties
        for tick in ax.get_xticklabels():
            tick.set_fontproperties(font)  # Set font for x-ticks
        for tick in ax.get_yticklabels():
            tick.set_fontproperties(font)  # Set font for y-ticks
        ax.spines['top'].set_linewidth(0.4)
        ax.spines['right'].set_linewidth(0.4)
        ax.spines['bottom'].set_linewidth(0.4)
        ax.spines['left'].set_linewidth(0.4)
        ax.tick_params(axis='both', direction='in', width=1, length=3, right=False, labelsize=7)
        ax.tick_params(axis='both', which='minor', direction='in', width=0.75, length=1.5, right=False)


    # Set axis limits
    ax1.set_xlim(0, 0.6)
    ax2.set_xlim(0, 14)
    ax3.set_xlim(0, 90)
    ax4.set_xlim(0, 20)
    ax5.set_xlim(0, 2000)
    ax6.set_xlim(0, 100)

    ax1.set_ylim(0, 2000)
    ax2.set_ylim(0, 10)
    ax3.set_ylim(0, 16)
    ax4.set_ylim(0, 6)
    ax5.set_ylim(0, 1000)
    ax6.set_ylim(0, 100)

    # Use the wrap_text function to wrap text before displaying it
    ax3.text(14, 12, wrap_text('Na-meta-somatism', 6), fontproperties=font, fontsize=7)
    ax3.text(55, 12, wrap_text('Weakly altered', 6), fontproperties=font, fontsize=7)
    ax3.text(70, 7, wrap_text('K-meta-somatism', 6), fontproperties=font, fontsize=7)

    # Return the axes for further customization or data plotting if needed
    return fig, (ax1, ax2, ax3, ax4, ax5, ax6)

def wrap_text(text, width):
    """ Wraps text to given width using textwrap. """
    return "\n".join(textwrap.wrap(text, width=width))
