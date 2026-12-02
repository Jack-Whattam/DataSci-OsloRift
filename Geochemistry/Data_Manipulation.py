import pandas as pd
import numpy as np
import re
from scipy.interpolate import interp1d
import math


#Function to calculate the element ratios for Alteration plots
def Alteration_Ratios(df):
    if df is None:
        return None

    # Clone the dataframe to avoid modifying the original 
    df = df.copy()

    # Define necessary constants
    ree_columns = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
    required_columns = ['Al2O3', 'CaO', 'Na2O', 'K2O', 'MgO', 'Fe2O3(T)' 'Zr'] + ree_columns

    def ensure_column(df, columns):
        """Ensure all required columns are present or create them with NaN."""
        for col in columns:
            if col not in df.columns:
                df[col] = np.nan

    def REE_to_Num(df):
        """Convert REE string values to numeric values."""
        for col in ree_columns:
            if col in df.columns:
                def extract_numeric(value):
                    """Extract numeric value from string."""
                    if isinstance(value, str) and value.startswith('<'):
                        try:
                            return float(re.sub('[^0-9.]', '', value))
                        except ValueError:
                            return np.nan
                    return value

                df[col] = df[col].apply(extract_numeric)
                df[col] = pd.to_numeric(df[col], errors='coerce')
        return df

    def calculate_moles(df, oxide_col, molar_mass_col, moles_col):
        """Calculate moles from weight percent for each oxide."""
        if oxide_col in df.columns:
            df[oxide_col] = pd.to_numeric(df[oxide_col], errors='coerce')
            if molar_mass_col in df:
                df[moles_col] = df[oxide_col] / df[molar_mass_col]

    def process_ratios(df):
        """Calculate ratio columns based on available data."""
        ratios = {
            'Alk': lambda x: x['K2O'] + x['Na2O'],
            'KdN': lambda x: (x['K2O'] * 100) / (x['K2O'] + x['Na2O']),
            'KpN': lambda x: x['K2O'] + x['Na2O'],
            'CIA': lambda x: x['Al2O3_Moles'] / (x['Al2O3_Moles'] + x['CaO_Moles'] + x['Na2O_Moles'] + x['K2O']) * 100,
            'REEs': lambda x: x[ree_columns].sum(axis=1),
            'N_Al': lambda x: x['Na2O'] / x['Al2O3'],
            'Al': lambda x: 100 * (x['MgO'] + x['Fe2O3(T)']) / (x['K2O'] + x['MgO'] + x['Na2O'] + x['CaO']),
            'CCPI': lambda x: 100 * (x['MgO'] + x['Fe2O3(T)']) / (x['MgO'] + x['Fe2O3(T)'] + x['Na2O'] + x['K2O'])
        }
        for ratio, calc in ratios.items():
            if all(col in df.columns for col in ['K2O', 'Na2O', 'Al2O3_Moles', 'CaO_Moles', 'Na2O_Moles']):
                df[ratio] = calc(df)

    # Ensure all required columns are present
    ensure_column(df, required_columns)

    # Convert REEs from string to numbers
    df = REE_to_Num(df)

    # Define molar masses for the oxides in g/mol
    molar_masses = {
        'Al2O3': 101.96,
        'CaO': 56.08,
        'Na2O': 61.98,
        'K2O': 94.20,
        # Add more if needed
    }

    # Add molar mass columns and calculate moles
    for oxide, molar_mass in molar_masses.items():
        molar_mass_col = f'{oxide}_MolarMass'
        df[molar_mass_col] = molar_mass
        calculate_moles(df, oxide, molar_mass_col, f'{oxide}_Moles')

    # Calculate ratio columns
    process_ratios(df)
    
    return df


#Function to calculate stokes settling velocities for MCS phase data based on radius and density
def calculate_settling(df, phase_name, radius, density_col):
    def convert_log10_poise_to_pa_s(log10_poise):
        """
        Convert log10 poise viscosity to Pa.s.
        
        Parameters:
        log10_poise (float): Log10 poise viscosity.
        
        Returns:
        float: Viscosity in Pa.s.
        """
        poise = 10**log10_poise
        pa_s = poise * 0.1
        return pa_s

    def convert_g_per_cc_to_kg_per_m3(density_g_per_cc):
        """
        Convert density from g/cm³ to kg/m³.
        
        Parameters:
        density_g_per_cc (float): Density in grams per cubic centimeter.
        
        Returns:
        float: Density in kilograms per cubic meter.
        """
        density_kg_per_m3 = density_g_per_cc * 1000
        return density_kg_per_m3

    def stokes_settling_velocity(particle_radius, particle_density, fluid_density, fluid_viscosity):
        """
        Calculate the settling velocity using Stokes' Law.
        
        Parameters:
        particle_radius (float): Radius of the particle in meters.
        particle_density (float): Density of the particle in kg/m³.
        fluid_density (float): Density of the fluid in kg/m³.
        fluid_viscosity (float): Dynamic viscosity of the fluid in Pa·s (kg/(m·s)).
        
        Returns:
        float: Settling velocity in meters per second.
        """
        g = 9.8  # Acceleration due to gravity in m/s²
        velocity = (2 / 9) * ((particle_radius ** 2) * (particle_density - fluid_density) * g) / fluid_viscosity
        return velocity


    def convert_m_per_s_to_cm_per_h(velocity_m_per_s):
        """
        Convert velocity from meters per second (m/s) to centimeters per hour (cm/h).
        
        Parameters:
        velocity_m_per_s (float): Velocity in meters per second.
        
        Returns:
        float: Velocity in centimeters per hour.
        """
        velocity_cm_per_h = velocity_m_per_s * 100 * 3600
        return velocity_cm_per_h

    def calculate_stokes_settling():
        data = []
        for index, row in df.iterrows():
            temp = row['Temp']
            phase_density_g_per_cc = row[density_col]
            fluid_density_g_per_cc = row['Melt_D']
            fluid_log_viscosity = row['Melt_Viscosity']
            
            phase_density = convert_g_per_cc_to_kg_per_m3(phase_density_g_per_cc)
            fluid_density = convert_g_per_cc_to_kg_per_m3(fluid_density_g_per_cc)
            fluid_viscosity = convert_log10_poise_to_pa_s(fluid_log_viscosity)
            settling_velocity_m_per_s = stokes_settling_velocity(radius, phase_density, fluid_density, fluid_viscosity)
            settling_velocity_cm_per_h = convert_m_per_s_to_cm_per_h(settling_velocity_m_per_s)
            
            data.append([temp, settling_velocity_cm_per_h])
        
        return pd.DataFrame(data, columns=['Temp', f'{phase_name}_settling'])

    #Calculations for CPX, Plag, and Apa
    return calculate_stokes_settling()


#Function to calculate stokes settling velocities for MCS phase data based on drag coefficient
def drag_coefficient_settling(df, phase_name, radius, density_col):
    def drag_coefficient(re):
        """
        Calculate the drag coefficient based on the Reynolds number.
        
        Parameters:
        re (float): Reynolds number.
        
        Returns:
        float: Drag coefficient.
        """
        if re == 0:
            return float('inf')
        if re < 0.01:
            return 24 / re
        elif re < 1:
            return 24 / re * (1 + 0.14 * re**0.65)
        elif re < 1000:
            return 0.4  # Approx. for 1 <= Re < 1000
        else:
            return 0.19  # For higher Re, use constant approximation

    def convert_log10_poise_to_pa_s(log10_poise):
        """
        Convert log10 poise viscosity to Pa.s.
        
        Parameters:
        log10_poise (float): Log10 poise viscosity.
        
        Returns:
        float: Viscosity in Pa.s.
        """
        poise = 10**log10_poise
        pa_s = poise * 0.1
        return pa_s

    def convert_g_per_cc_to_kg_per_m3(density_g_per_cc):
        """
        Convert density from g/cm³ to kg/m³.
        
        Parameters:
        density_g_per_cc (float): Density in grams per cubic centimeter.
        
        Returns:
        float: Density in kilograms per cubic meter.
        """
        density_kg_per_m3 = density_g_per_cc * 1000
        return density_kg_per_m3


    def convert_m_per_s_to_cm_per_h(velocity_m_per_s):
        """
        Convert velocity from meters per second (m/s) to centimeters per hour (cm/h).
        
        Parameters:
        velocity_m_per_s (float): Velocity in meters per second.
        
        Returns:
        float: Velocity in centimeters per hour.
        """
        velocity_cm_per_h = velocity_m_per_s * 100 * 3600
        return velocity_cm_per_h

    def settling_velocity_dc(particle_radius, particle_density, fluid_density, fluid_viscosity):
        """
        Calculate the settling velocity using the drag coefficient approach.
        
        Parameters:
        particle_radius (float): Radius of the particle in meters.
        particle_density (float): Density of the particle in kg/m³.
        fluid_density (float): Density of the fluid in kg/m³.
        fluid_viscosity (float): Dynamic viscosity of the fluid in Pa·s.
        
        Returns:
        float: Settling velocity in meters per second.
        """
        if any(param == 0 for param in [particle_density, fluid_density, fluid_viscosity]):
            return 0  # Handle the case where a phase is not present
        
        g = 9.8  # Acceleration due to gravity in m/s²
        
        # Initially assume a small velocity, then iterate to refine
        v = 0.01
        for i in range(10):  # Iterate to refine the solution
            re = (2 * particle_radius * fluid_density * v) / fluid_viscosity
            cd = drag_coefficient(abs(re))
            term = (4 * (particle_density - fluid_density) * g * particle_radius) / (3 * cd * fluid_density)
            if term < 0:
                term = 0  # Avoid math domain error by ensuring non-negative term
            v = math.sqrt(term)
        
        return v if (particle_density > fluid_density) else -v

    def calculate_settling():
        data = []
        for index, row in df.iterrows():
            temp = row['Temp']
            phase_density_g_per_cc = row[density_col]
            fluid_density_g_per_cc = row['Melt_D']
            fluid_log_viscosity = row['Melt_Viscosity']
            
            #Convert the melt viscosity from log10 poise to Pa·s
            fluid_viscosity = convert_log10_poise_to_pa_s(fluid_log_viscosity)
            phase_density = convert_g_per_cc_to_kg_per_m3(phase_density_g_per_cc)
            fluid_density = convert_g_per_cc_to_kg_per_m3(fluid_density_g_per_cc)
            settling_velocity = settling_velocity_dc(radius, phase_density, fluid_density, fluid_viscosity)
            data.append([temp, settling_velocity])
        
        return pd.DataFrame(data, columns=['Temp', f'{phase_name}_settling'])

    return calculate_settling()


#Function to interpolate stokes settling data in plot
def interpolate_data(df, x_col, y_col, num_points=5, kind='cubic'):
    """
    Interpolates a DataFrame using a limited number of data points selected from x_col and y_col.
    This function handles duplicate x-values by averaging the corresponding y-values.
    """
    df = df.dropna(subset=[x_col, y_col])
    
    # Remove duplicates by computing the mean of y values for duplicate x values
    df_grouped = df.groupby(x_col).mean().reset_index()
    
    if len(df_grouped) < num_points:
        print(f"Insufficient data points in {x_col} to select {num_points} points")
        return df_grouped[x_col].values, df_grouped[y_col].values
    
    # Select data points evenly spaced throughout the dataset
    idx = np.round(np.linspace(0, len(df_grouped) - 1, num_points)).astype(int)
    df_sampled = df_grouped.iloc[idx]
    
    f = interp1d(df_sampled[x_col], df_sampled[y_col], kind=kind)
    x_new = np.linspace(df_grouped[x_col].min(), df_grouped[x_col].max(), 10)  # 500 points for smooth curve
    y_new = f(x_new)
    
    return x_new, y_new