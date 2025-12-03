import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from cmcrameri import cm as cmc
import textwrap


#Data calculation definitions

#Eu* as calculated using Gd
def eunum_gd(df, eu_col='Eu', sm_col='Sm', gd_col='Gd'):
    """
    Compute the Eu* anomaly and add it as a new column in the DataFrame.
    Eu* = (Eu / 0.0563) / ((Sm / 0.148) * (Gd / 0.199))**0.5
    """
    if eu_col in df.columns and sm_col in df.columns and gd_col in df.columns:
        df['Eu*'] = (df[eu_col] / 0.0563) / (((df[sm_col] / 0.148) * (df[gd_col] / 0.199))**0.5)
    else:
        print(f"Columns missing in DataFrame: {eu_col}, {sm_col}, {gd_col}")
    return df

#Eu* as calculated using Tb if datasets missing Gd
def eunum_tb(df, eu_col='Eu', sm_col='Sm', tb_col='Tb'):
    """
    Compute the Eu* anomaly and add it as a new column in the DataFrame.
    Eu* = Eu / (Sm^(2/3) * Tb^(1/3))
    """
    if eu_col in df.columns and sm_col in df.columns and tb_col in df.columns:
        df['Eu*Tb'] = (df[eu_col] / 0.0563) / (((df[sm_col] / 0.148) * (df[tb_col] / 0.0361))**0.5)
    else:
        print(f"Columns missing in DataFrame: {eu_col}, {sm_col}, {tb_col}")
    return df


#Legend definitions
def duplicate_labels(ax, markerscale=1., bbox_to_anchor=(1, 1), ncol=1, borderaxespad=0.7, prop='sans', columnspacing=1, labelspacing=1):
    handles, labels = ax.get_legend_handles_labels()
    unique = [(h, l) for i, (h, l) in enumerate(zip(handles, labels)) if l not in labels[:i]]
    #ax.legend(*zip(*unique), loc='upper left', bbox_to_anchor=bbox_to_anchor, borderaxespad=0.7, ncol=ncol, frameon=True, title='Legend', markerscale=markerscale, title_fontsize=11, fontsize=10, columnspacing=1, labelspacing=1)
    ax.legend(*zip(*unique), loc='upper left', bbox_to_anchor=bbox_to_anchor, borderaxespad=borderaxespad, ncol=ncol, frameon=False, markerscale=markerscale, prop=prop, columnspacing=columnspacing, labelspacing=labelspacing)

#Helper function to wrap labels in legends
def wrap_labels(string, width=11):
    return "\n".join(textwrap.wrap(string, width))

#Color and marker dictionaries

#For units
def Rcolor(Unit_Name):
    '''
    create a color dictionary to look up country codes for coloring scatter plots
    
    returns
    str: named color for matplotlib
    '''
    colors = {'Storhaug Tephra':'#a0714a', 'Storhaug Ignimbrite':'#f08c1c', 'Gruvevei Ignimbrite': '#a5f764',
              'Kapteinsmyra Ignimbrite':'#943847', 'Linderudkollen Ignimbrite':'#e70000', 'Langevann Ignimbrite':'#909486', 
     'Alnsjo Ignimbrite':'#d4627c', 'Kringlefjell Ignimbrite':'#0E919D', 'Svartkulp Ignimbrite':'#d800ff',
    'Kringlefjell Basalt 3':'#573254', 'Kringlefjell Basalt 4':'#573254', 'Lachmansfjell Basalt':'#0b802e', 
     'Gruvevei Basalt':'#66cb8e', 'Syenite':'#ffcffd', 'Nordmakite':'#fea2fa', 'Linderudkollen Tuff Breccia':'#6e00ea', 'Breisjøhogdene Basalt':'#6861df'
    , 'Rhomb Porphyry':'#000000','Kringlefjell Tuff':'#edf01c'}
    
    return colors[Unit_Name]


def Rmarker(Unit_Name):
    '''
    create a color dictionary to look up country codes for coloring scatter plots
    
    returns
    str: named markers for matplotlib
    '''
    markers = {'Storhaug Tephra':'X', 'Storhaug Ignimbrite':'^', 'Gruvevei Ignimbrite':'^', 'Kapteinsmyra Ignimbrite':'^', 
               'Linderudkollen Ignimbrite':'^', 'Langevann Ignimbrite':'^', 'Alnsjo Ignimbrite':'^', 'Kringlefjell Ignimbrite':'^', 
               'Svartkulp Ignimbrite':'^', 'Kringlefjell Basalt 4':'s', 'Kringlefjell Basalt 3':'s', 'Lachmansfjell Basalt':'s', 
               'Gruvevei Basalt':'s', 'Syenite':'D', 'Nordmakite':'D', 'Linderudkollen Tuff Breccia':'o', 
        'Breisjøhogdene Basalt':'s', 'Rhomb Porphyry':'>','Kringlefjell Tuff':'X'}
    
    return markers[Unit_Name]

#For compositional types
def Tcolor(Rock_Type):
    '''
    create a color dictionary to look up codes for coloring scatter plots
    
    returns
    str: named color for matplotlib
    '''
    colors = {'BTF':'#4f827d', 'SYN':'#c77873', 'NDK':'#fea2fa', 'BSA':'#000000', 'TPH':'#dc8b47', 'IGN':'#e03b3b', 'RP':'#000000'}
   
    return colors[Rock_Type]


def Tmarker(Rock_Type):
    '''
    create a color dictionary for scatter plot markers by unit
    
    returns
    str: named markers for matplotlib
    '''
    markers = {'BSA':'s', 'BTF':'s', 'IGN':'^', 
               'TPH':'X', 'SYN':'D', 'NDK':'D', 'RP':'>'}
    
    return markers[Rock_Type]

#For phases
def Pcolor(Phase):
    '''
    create a color dictionary to look up codes for coloring scatter plots
    
    returns
    str: named color for matplotlib
    '''
    #colors = { 'one':'#000000', 'two':'#247287', 'three':'#20cf4d', 'four':'#cf6820', 'five':'#af20cf'}
    colors = {'one':'#4E86E1', 'two':'#E8BD76', 'three':'#76E884', 'four':'#76E884', 'five':'#E876DA'}
   
    return colors[Phase]


def Pmarker(Phase):
    '''
    create a color dictionary for scatter plot markers by unit
    
    returns
    str: named markers for matplotlib
    '''
    markers = {'one':'s', 'two':'s', 'four':'s', 'five':'s'}
    
    return markers[Phase]


def Gcolor(Group):
    '''
    create a color dictionary to look up codes for coloring scatter plots
    
    returns
    str: named color for matplotlib
    '''
    colors = { 'Mafic':'#000000', 'High_Grade':'#dea13d', 'Low_Grade':'#3dde50', 'Intrusive':'#fea2fa'}
   
    return colors[Group]


def Gmarker(Group):
    '''
    create a color dictionary for scatter plot markers by unit
    
    returns
    str: named markers for matplotlib
    '''
    markers = {'Mafic':'s', 'High_Grade':'^', 'Low_Grade':'v', 'Intrusive':'o'}
    
    return markers[Group]



def geochem_area(df):
    # Requires
    # from scipy.spatial import ConvexHull
    # import sklearn.preprocessing
    # import sklearn.pipeline
    # import scipy.spatial
    # import scipy.interpolate as interpolate

    def calculate_hull(
            X, 
            scale=1.1, 
            padding="scale", 
            n_interpolate=100, 
            interpolation="quadratic_periodic", 
            return_hull_points=False):
        """
        Calculates a "smooth" hull around given points in `X`.
        The different settings have different drawbacks but the given defaults work reasonably well.
        Parameters
        ----------
        X : np.ndarray
            2d-array with 2 columns and `n` rows
        scale : float, optional
            padding strength, by default 1.1
        padding : str, optional
            padding mode, by default "scale"
        n_interpolate : int, optional
            number of interpolation points, by default 100
        interpolation : str or callable(ix,iy,x), optional
            interpolation mode, by default "quadratic_periodic"

        Inspired by: https://stackoverflow.com/a/17557853/991496
        """
        
        if padding == "scale":

            # scaling based padding
            scaler = sklearn.pipeline.make_pipeline(
                sklearn.preprocessing.StandardScaler(with_std=False),
                sklearn.preprocessing.MinMaxScaler(feature_range=(-1,1)))
            points_scaled = scaler.fit_transform(X) * scale
            hull_scaled = scipy.spatial.ConvexHull(points_scaled, incremental=True)
            hull_points_scaled = points_scaled[hull_scaled.vertices]
            hull_points = scaler.inverse_transform(hull_points_scaled)
            hull_points = np.concatenate([hull_points, hull_points[:1]])
        
        elif padding == "extend" or isinstance(padding, (float, int)):
            # extension based padding
            # TODO: remove?
            if padding == "extend":
                add = (scale - 1) * np.max([
                    X[:,0].max() - X[:,0].min(), 
                    X[:,1].max() - X[:,1].min()])
            else:
                add = padding
            points_added = np.concatenate([
                X + [0,add], 
                X - [0,add], 
                X + [add, 0], 
                X - [add, 0]])
            hull = scipy.spatial.ConvexHull(points_added)
            hull_points = points_added[hull.vertices]
            hull_points = np.concatenate([hull_points, hull_points[:1]])
        else:
            raise ValueError(f"Unknown padding mode: {padding}")
        
        # number of interpolated points
        nt = np.linspace(0, 1, n_interpolate)
        
        x, y = hull_points[:,0], hull_points[:,1]
        
        # ensures the same spacing of points between all hull points
        t = np.zeros(x.shape)
        t[1:] = np.sqrt((x[1:] - x[:-1])**2 + (y[1:] - y[:-1])**2)
        t = np.cumsum(t)
        t /= t[-1]

        # interpolation types
        if interpolation is None or interpolation == "linear":
            x2 = scipy.interpolate.interp1d(t, x, kind="linear")(nt)
            y2 = scipy.interpolate.interp1d(t, y, kind="linear")(nt)
        elif interpolation == "quadratic":
            x2 = scipy.interpolate.interp1d(t, x, kind="quadratic")(nt)
            y2 = scipy.interpolate.interp1d(t, y, kind="quadratic")(nt)

        elif interpolation == "quadratic_periodic":
            x2 = scipy.interpolate.splev(nt, scipy.interpolate.splrep(t, x, per=True, k=4))
            y2 = scipy.interpolate.splev(nt, scipy.interpolate.splrep(t, y, per=True, k=4))
        
        elif interpolation == "cubic":
            x2 = scipy.interpolate.CubicSpline(t, x, bc_type="periodic")(nt)
            y2 = scipy.interpolate.CubicSpline(t, y, bc_type="periodic")(nt)
        else:
            x2 = interpolation(t, x, nt)
            y2 = interpolation(t, y, nt)
        
        X_hull = np.concatenate([x2.reshape(-1,1), y2.reshape(-1,1)], axis=1)
        if return_hull_points:
            return X_hull, hull_points
        else:
            return X_hull


    def draw_hull(
            X, 
            scale=1.1, 
            padding="scale", 
            n_interpolate=100, 
            interpolation="quadratic_periodic",
            plot_kwargs=None, 
            ax=None,
            alpha=None,
            linewidth=None,
            label=None):
        """Uses `calculate_hull` to draw a hull around given points.

        Parameters
        ----------
        X : np.ndarray
            2d-array with 2 columns and `n` rows
        scale : float, optional
            padding strength, by default 1.1
        padding : str, optional
            padding mode, by default "scale"
        n_interpolate : int, optional
            number of interpolation points, by default 100
        interpolation : str or callable(ix,iy,x), optional
            interpolation mode, by default "quadratic_periodic"
        plot_kwargs : dict, optional
            `matplotlib.pyplot.plot` kwargs, by default None
        ax : `matplotlib.axes.Axes`, optional
            [description], by default None
        """

        if plot_kwargs is None:
            plot_kwargs = {}

        X_hull = calculate_hull(
            X, scale=scale, padding=padding, n_interpolate=n_interpolate, interpolation=interpolation)
        if ax is None:
            ax= plt.gca()
    #plt.fill(X_hull[:,0], X_hull[:,1], **plot_kwargs)
        plt.fill(X_hull[:,0], X_hull[:,1], facecolor='none', edgecolor=e, linewidth=linewidth, alpha=alpha, label=label, **plot_kwargs)


def MCS_Ratios(MCS, output_dict):
    """Calculation of ratios and normalization of some elements, iterating through entire consolidated MCS spreadsheet."""

    # Constants for normalization (replace with the actual values)
    NDy = 0.246
    NYb = 0.161
    NLa = 0.237
    NEu = 0.0563
    PmTh = 0.079
    PmNb = 0.66
    PmLa = 0.65

    # Get the sheet names from the Excel file
    sheet = pd.ExcelFile(MCS)  # Ensure MCS is defined in your calling scope
    sheet_names = sheet.sheet_names

    # Iterate over the sheet names and read each sheet into the provided DataFrame dictionary
    for sheet_name in sheet_names:
        output_dict[sheet_name] = pd.read_excel(MCS, sheet_name=sheet_name)

    # Perform calculations and clean up DataFrames
    for sheet_name, df in output_dict.items():
        # Drop rows with any missing values in the relevant columns
        df = df.dropna(subset=['Dy', 'Yb', 'La', 'Eu']).copy()

        # Perform calculations
        df['Dy(N)'] = df['Dy'] / NDy
        df['Yb(N)'] = df['Yb'] / NYb
        df['La(N)'] = df['La'] / NLa
        df['Eu(N)'] = df['Eu'] / NEu
        df['La(Pm)'] = df['La'] / PmLa
        df['Th(Pm)'] = df['Th'] / PmTh
        df['Nb(Pm)'] = df['Nb'] / PmNb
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

        # Update the cleaned and calculated DataFrame back to the output dictionary
        output_dict[sheet_name] = df

    return output_dict, sheet_names


def process_ratios(df, ratio_pairs):
    """Process the input DataFrame to calculate normalized values and ratios."""
    
    # Normalization constants
    NDy = 0.246
    NYb = 0.161
    NLa = 0.237
    NEu = 0.0563
    NSm = 0.148
    PmTh = 0.079
    PmNb = 0.66
    PmLa = 0.65
    Ti = 5995

    # Handle non-numeric data gracefully
    def normalize_element(df, output_col, input_col, factor):
        if input_col in df.columns:
            # Convert column to numeric, coerce errors to NaN
            df[input_col] = pd.to_numeric(df[input_col], errors='coerce')
            df[output_col] = df[input_col] / factor

    # Ensure the required column exists or otherwise create it with NaN
    def ensure_column(df, columns):
        for col in columns:
            if col not in df.columns:
                df[col] = np.nan

    # Make sure to not operate on None objects
    if df is None:
        return None

    # Clone the dataframe to avoid modifying the original 
    df = df.copy()

    # Ensure all required columns are present
    required_columns = ['Dy', 'Yb', 'La', 'Eu', 'Th', 'Zr', 'Nb', 'Sm']
    ensure_column(df, required_columns)

    # Create normalized columns
    normalize_element(df, 'Dy(N)', 'Dy', NDy)
    normalize_element(df, 'Yb(N)', 'Yb', NYb)
    normalize_element(df, 'La(N)', 'La', NLa)
    normalize_element(df, 'Eu(N)', 'Eu', NEu)
    normalize_element(df, 'Sm(N)', 'Sm', NSm)
    normalize_element(df, 'La(Pm)', 'La', PmLa)
    normalize_element(df, 'Th(Pm)', 'Th', PmTh)
    normalize_element(df, 'Nb(Pm)', 'Nb', PmNb)
    normalize_element(df, 'Ti', 'TiO2', Ti)

    # Function to ensure ratios are calculated given necessary columns
    def process_ratio(df, output_col, num_col=None, denom_col=None):
        if output_col == 'Dy/Dy*':
            if 'Dy(N)' in df and 'La(N)' in df and 'Yb(N)' in df:
                df[output_col] = df['Dy(N)'] / ((df['La(N)'] ** (4/13)) * (df['Yb(N)'] ** (9/13)))
        elif num_col in df.columns and denom_col in df.columns:
            num_col_numeric = pd.to_numeric(df[num_col], errors='coerce')
            denom_col_numeric = pd.to_numeric(df[denom_col], errors='coerce')

            mask = num_col_numeric.notna() & denom_col_numeric.notna()
            df.loc[mask, output_col] = num_col_numeric[mask] / denom_col_numeric[mask]

    # Calculate ratio columns specified in the ratio_pairs argument
    for output_col, num_col, denom_col in ratio_pairs:
        process_ratio(df, output_col, num_col, denom_col)

    return df  # Return the processed DataFrame


    import matplotlib.pyplot as plt

# Define a plotting function for specific datasets
def plot_dataset(dataset, dataset_name, axes, column_pairs, s, color, label, alpha=1, edgecolor='black', linewidth=1, marker='o'):
    """
    This function plots the specified column pairs from the dataset against 'Eu*' on the provided axes.
    
    Parameters:
    - dataset: The DataFrame containing the data to plot.
    - dataset_name: The name of the dataset (for debugging/notifications).
    - axes: The list of axes to plot on.
    - column_pairs: A list of tuples specifying column pairs for plotting.
    - s: Size of the scatter points.
    - color: Color of the points.
    - alpha: Transparency of the points.
    - marker: Marker type for the scatter plot.
    - label: Legend label for the first plot in each axis.
    """
    
    for i, (x_col, y_col) in enumerate(column_pairs):
        if i >= len(axes):
            break  # Stop if there are more pairs than axes available
            
        ax = axes[i]
        
        # Check if the required columns are in the dataset
        if x_col in dataset.columns and y_col in dataset.columns:
            ax.scatter(dataset[x_col], dataset[y_col], s=s, color=color, 
                       edgecolors=edgecolor, alpha=alpha, linewidth=1, 
                       marker=marker, label=label)
            ax.set_xlabel(x_col)  # Set x-axis label
            ax.set_ylabel(y_col)  # Set y-axis label
        else:
            print(f"Columns '{x_col}' or '{y_col}' missing in dataset '{dataset_name}'. Skipping plot for this column pair.")


def plot_MCS_model(dfs, cmap_name, ln2, a2, linestyle, axes, column_pairs):
    """
    Plot model data for the given datasets.

    Parameters:
    - dfs: A dictionary where keys are dataset names and values are DataFrames.
    - cmap_name: Name of the color map to use for plotting.
    - ln2: Line width for the plot.
    - a2: Alpha level for transparency.
    - linestyle: Style of the line for the plot.
    - axes: A list of matplotlib axes on which to plot.
    - column_pairs: A list of tuples defining the column pairs to plot.
    """
    datasets = len(dfs) + 1  # For colormap
    cmap = getattr(cmc, cmap_name)
    colors = cmap(np.linspace(0, 0.8, datasets))

    # Iterate through the datasets
    for index, (sheet_name, df) in enumerate(dfs.items(), start=1):
        color = colors[index]

        # Plot each column pair on the corresponding axes
        for i, (x_col, y_col) in enumerate(column_pairs):
            if i >= len(axes):
                break  # Stop if there are more pairs than axes available
            
            ax = axes[i]
            
            if x_col in df.columns and y_col in df.columns:
                # Plot the start point
                if not df.empty:  # Check if the DataFrame is not empty
                    ax.scatter(df[x_col].iloc[0], df[y_col].iloc[0], color=color, s=50, 
                               edgecolors='black', zorder=5, alpha=1.0)  # Add starting point

                # Plot the line
                ax.plot(df[x_col], df[y_col], color=color, alpha=a2, 
                        linewidth=ln2, linestyle=linestyle, label=sheet_name)
            else:
                print(f"Columns '{x_col}' or '{y_col}' missing in dataset '{sheet_name}'. Skipping plot for this column pair.")