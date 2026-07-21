import os
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

def load_unified_data(file_path):
    """
    Safely load the unified dataset handling either CSV or Excel formats.
    Includes basic error handling for missing files and sheet names.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found at: {file_path}")
        
    try:
        if file_path.endswith('.xlsx'):
            xls = pd.ExcelFile(file_path)
            sheets = xls.sheet_names
            dfs = []
            for sheet in sheets:
                df_sheet = pd.read_excel(file_path, sheet_name=sheet)
                dfs.append(df_sheet)
            return pd.concat(dfs, ignore_index=True)
        elif file_path.endswith('.csv'):
            return pd.read_csv(file_path)
        else:
            raise ValueError("Unsupported file format. Must be .csv or .xlsx")
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None

def load_reference_codes(file_path):
    """Safely load reference codes."""
    if not os.path.exists(file_path):
        print(f"Warning: Reference file not found at {file_path}")
        return None
    try:
        if file_path.endswith('.xlsx'):
            return pd.read_excel(file_path)
        return pd.read_csv(file_path)
    except Exception as e:
        print(f"Error loading reference codes: {e}")
        return None

def filter_by_record_type(df, record_type):
    """Filter dataset by record type."""
    return df[df['record_type'] == record_type].copy()

def calculate_growth_rate(df, value_col, time_col):
    """Calculate absolute and percentage growth rates."""
    df_sorted = df.sort_values(by=time_col).copy()
    df_sorted['pp_change'] = df_sorted[value_col].diff()
    df_sorted['pct_growth'] = df_sorted[value_col].pct_change() * 100
    return df_sorted