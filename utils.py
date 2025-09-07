import pandas as pd
import numpy as np


def validate_csv_matrix(df):
    """
    Validate that the CSV contains a 10x30 matrix with values 0-100
    
    Args:
        df: pandas DataFrame
    
    Returns:
        dict: {'valid': bool, 'error': str}
    """
    try:
        # Check dimensions
        if df.shape != (30, 10):
            return {
                'valid': False,
                'error': f'Matrix must be 30 rows x 10 columns. Found {df.shape[0]} rows x {df.shape[1]} columns.'
            }
        
        # Check for missing values
        if df.isnull().any().any():
            return {
                'valid': False,
                'error': 'Matrix contains missing values. All cells must have a value.'
            }
        
        # Check data types and range
        for i in range(df.shape[0]):
            for j in range(df.shape[1]):
                value = df.iloc[i, j]
                
                # Check if value is numeric
                try:
                    value = float(value)
                    # Check if it's an integer
                    if not value.is_integer():
                        return {
                            'valid': False,
                            'error': f'All values must be integers. Found decimal value {value} at row {i+1}, column {j+1}.'
                        }
                    
                    value = int(value)
                    
                    # Check range
                    if value < 0 or value > 100:
                        return {
                            'valid': False,
                            'error': f'All values must be between 0 and 100. Found {value} at row {i+1}, column {j+1}.'
                        }
                        
                except (ValueError, TypeError):
                    return {
                        'valid': False,
                        'error': f'All values must be numeric. Found "{value}" at row {i+1}, column {j+1}.'
                    }
        
        return {'valid': True, 'error': None}
        
    except Exception as e:
        return {
            'valid': False,
            'error': f'Error validating matrix: {str(e)}'
        }


def calculate_frequency_analysis(df):
    """
    Calculate frequency analysis for each number (0-100) in each row and column
    
    Args:
        df: pandas DataFrame with the matrix data
    
    Returns:
        dict: {
            'row_frequencies': list of dicts with frequency counts per row,
            'column_frequencies': list of dicts with frequency counts per column,
            'total_frequencies': dict with overall frequency counts
        }
    """
    # Initialize frequency analysis structure
    row_frequencies = []
    column_frequencies = []
    
    # Get all unique values in the matrix to initialize frequency counters
    all_values = set()
    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            all_values.add(int(df.iloc[i, j]))
    
    # Sort values for consistent ordering
    sorted_values = sorted(all_values)
    
    # Calculate row frequencies
    for i in range(df.shape[0]):
        row = df.iloc[i, :]
        freq_count = {str(num): 0 for num in sorted_values}
        
        for value in row:
            freq_count[str(int(value))] += 1
        
        # Remove zero frequencies to keep display clean
        freq_count = {k: v for k, v in freq_count.items() if v > 0}
        
        row_frequencies.append({
            'row_number': i + 1,
            'frequencies': freq_count
        })
    
    # Calculate column frequencies
    for j in range(df.shape[1]):
        col = df.iloc[:, j]
        freq_count = {str(num): 0 for num in sorted_values}
        
        for value in col:
            freq_count[str(int(value))] += 1
        
        # Remove zero frequencies to keep display clean
        freq_count = {k: v for k, v in freq_count.items() if v > 0}
        
        column_frequencies.append({
            'column_number': j + 1,
            'frequencies': freq_count
        })
    
    # Calculate total frequencies
    total_frequencies = {str(num): 0 for num in sorted_values}
    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            value = int(df.iloc[i, j])
            total_frequencies[str(value)] += 1
    
    # Remove zero frequencies to keep display clean
    total_frequencies = {k: v for k, v in total_frequencies.items() if v > 0}
    
    return {
        'row_frequencies': row_frequencies,
        'column_frequencies': column_frequencies,
        'total_frequencies': total_frequencies
    }
