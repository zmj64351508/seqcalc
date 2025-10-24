#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Time Series Calculator
Process time series data from multiple CSV files with support for
arithmetic operations and moving averages.
"""

import argparse
import csv
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Set
import pandas as pd
import numpy as np


class TimeSeriesData:
    """Container for time series data"""
    
    def __init__(self, data: pd.DataFrame, name: str):
        self.data = data
        self.name = name
        self.time_column = data.columns[0]
    
    def get_column(self, col_name: str) -> pd.Series:
        """Get specified column"""
        if col_name not in self.data.columns:
            raise ValueError(f"Column '{col_name}' does not exist in {self.name}")
        
        # Check for duplicate time values
        if self.data[self.time_column].duplicated().any():
            # Keep first occurrence of duplicate time points
            df_unique = self.data.drop_duplicates(subset=[self.time_column], keep='first')
            series = df_unique.set_index(self.time_column)[col_name]
            duplicate_count = len(self.data) - len(df_unique)
            print(f"Warning: Found {duplicate_count} duplicate time points in {self.name}, keeping first occurrence", file=sys.stderr)
        else:
            series = self.data.set_index(self.time_column)[col_name]
        
        series.index.name = None  # Remove index name for comparison
        return series


class Variable:
    """Variable container for storing time series data"""
    
    def __init__(self, name: str):
        self.name = name
        self.series = None  # pd.Series with time index
    
    def set_data(self, series: pd.Series):
        """Set data"""
        self.series = series


class SeqCalc:
    """Main time series calculator class"""
    
    def __init__(self, input_dir: str = '.', output_dir: str = '.'):
        self.csv_files: Dict[str, TimeSeriesData] = {}
        self.variables: Dict[str, Variable] = {}
        self.output_vars: Set[str] = set()
        self.output_data: Dict[str, Dict[str, pd.Series]] = {}
        self.output_paths: Dict[str, str] = {}  # Map output alias to file path
        self.input_dir = Path(input_dir).resolve()
        self.output_dir = Path(output_dir).resolve()
    
    def load_csv(self, file_path: str, alias: str = None):
        """Load CSV file"""
        # Convert to absolute path based on input directory
        if not Path(file_path).is_absolute():
            path = self.input_dir / file_path
        else:
            path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        if alias is None:
            alias = path.stem
        
        df = pd.read_csv(path)
        if df.shape[1] < 2:
            raise ValueError(f"CSV file must have at least 2 columns (time and data): {path}")
        
        self.csv_files[alias] = TimeSeriesData(df, alias)
        print(f"Loaded: {path} -> {alias}")
    
    def parse_command_file(self, command_file: str):
        """Parse command file"""
        with open(command_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        self._parse_lines(lines)
    
    def parse_command_string(self, command_string: str):
        """Parse command string"""
        lines = command_string.split('\n')
        self._parse_lines(lines)
    
    def _parse_lines(self, lines: List[str]):
        """Parse list of command lines"""
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            # Remove inline comments (support both // and #)
            if '//' in line:
                line = line.split('//')[0].strip()
            if '#' in line:
                line = line.split('#')[0].strip()
            
            # Split by semicolon to support multiple statements per line
            statements = [stmt.strip() for stmt in line.split(';') if stmt.strip()]
            
            for stmt in statements:
                try:
                    self._parse_line(stmt, line_num)
                except Exception as e:
                    raise SyntaxError(f"Error at line {line_num}: {stmt}\nError: {str(e)}")
    
    def _parse_line(self, line: str, line_num: int):
        """Parse single command line"""
        # input declaration
        if line.startswith('input '):
            self._parse_input(line)
            return
        
        # output declaration
        if line.startswith('output '):
            self._parse_output(line)
            return
        
        # var declaration
        if line.startswith('var '):
            var_name = line.split()[1]
            if var_name in self.variables:
                raise ValueError(f"Variable '{var_name}' is already declared")
            if var_name in self.output_vars:
                raise ValueError(f"Variable name '{var_name}' conflicts with output variable")
            self.variables[var_name] = Variable(var_name)
            return
        
        # assignment statement
        if '=' in line:
            self._parse_assignment(line)
            return
        
        raise SyntaxError(f"Unrecognized command: {line}")
    
    def _parse_input(self, line: str):
        """Parse input statement: input file.csv as alias or input file.csv"""
        # Support two formats:
        # input file.csv as alias
        # input file.csv (alias = filename without extension)
        parts = line.split()
        if len(parts) < 2:
            raise SyntaxError(f"Invalid input statement format: {line}")
        
        file_path = parts[1]
        
        # Check for 'as' keyword
        if len(parts) >= 4 and parts[2].lower() == 'as':
            alias = parts[3]
        else:
            # No alias specified, use filename without extension
            alias = Path(file_path).stem
        
        # Load CSV file
        self.load_csv(file_path, alias)
    
    def _parse_output(self, line: str):
        """Parse output statement: output file.csv as alias or output file.csv"""
        # Support three formats:
        # output path/file.csv as alias
        # output file.csv (alias = filename without extension)
        # output alias (will use alias.csv in output directory)
        parts = line.split()
        if len(parts) < 2:
            raise SyntaxError(f"Invalid output statement format: {line}")
        
        # Check for 'as' keyword
        if len(parts) >= 4 and parts[2].lower() == 'as':
            # Format: output path/file.csv as alias
            file_path = parts[1]
            alias = parts[3]
            # Convert to absolute path based on output directory
            if not Path(file_path).is_absolute():
                file_path = str(self.output_dir / file_path)
            self.output_paths[alias] = file_path
        else:
            # Check if it's a file path (contains .csv) or just an alias
            if parts[1].endswith('.csv'):
                # Format: output file.csv (alias = filename without extension)
                file_path = parts[1]
                alias = Path(file_path).stem
                # Convert to absolute path based on output directory
                if not Path(file_path).is_absolute():
                    file_path = str(self.output_dir / file_path)
                self.output_paths[alias] = file_path
            else:
                # Format: output alias (old style, backward compatible)
                alias = parts[1]
                # Will use default path (alias.csv)
                self.output_paths[alias] = None
        
        if alias in self.output_vars:
            raise ValueError(f"Output variable '{alias}' is already declared")
        
        self.output_vars.add(alias)
        self.output_data[alias] = {}
    
    def _parse_assignment(self, line: str):
        """Parse assignment statement"""
        parts = line.split('=', 1)
        if len(parts) != 2:
            raise SyntaxError(f"Invalid assignment statement format: {line}")
        
        left = parts[0].strip()
        right = parts[1].strip()
        
        # Evaluate right side expression
        result = self._evaluate_expression(right)
        
        # Process left side
        if '.' in left:
            # Output variable assignment (e.g., x.seq0)
            output_name, col_name = left.split('.', 1)
            if output_name not in self.output_vars:
                raise ValueError(f"Output variable '{output_name}' is not declared")
            self.output_data[output_name][col_name] = result
        else:
            # Temporary variable assignment
            if left not in self.variables:
                raise ValueError(f"Variable '{left}' is not declared")
            self.variables[left].set_data(result)
    
    def _evaluate_expression(self, expr: str) -> pd.Series:
        """Evaluate expression"""
        # Handle moving average function
        ma_pattern = r'ma\(([^,]+),\s*(\d+)\)'
        if 'ma(' in expr:
            match = re.search(ma_pattern, expr)
            if match:
                var_ref = match.group(1).strip()
                window = int(match.group(2))
                base_series = self._get_variable_data(var_ref)
                result = base_series.rolling(window=window, min_periods=1).mean()
                result.name = None
                return result
        
        # Parse expression into tokens
        tokens = self._tokenize_expression(expr)
        
        if len(tokens) == 1:
            # Single variable or constant
            return self._get_value(tokens[0])
        
        # Handle binary operations
        result = self._get_value(tokens[0])
        
        i = 1
        while i < len(tokens):
            if i + 1 >= len(tokens):
                raise SyntaxError(f"Incomplete expression: {expr}")
            
            operator = tokens[i]
            operand = self._get_value(tokens[i + 1])
            
            if operator == '+':
                result = self._add_series(result, operand)
            elif operator == '-':
                result = self._subtract_series(result, operand)
            elif operator == '*':
                result = self._multiply_series(result, operand)
            elif operator == '/':
                result = self._divide_series(result, operand)
            else:
                raise SyntaxError(f"Unknown operator: {operator}")
            
            i += 2
        
        return result
    
    def _tokenize_expression(self, expr: str) -> List[str]:
        """Tokenize expression"""
        # Handle moving average function
        if 'ma(' in expr:
            return [expr]
        
        # Split using regex
        pattern = r'(\+|-|\*|/)'
        tokens = re.split(pattern, expr)
        tokens = [t.strip() for t in tokens if t.strip()]
        return tokens
    
    def _get_value(self, token: str):
        """Get value of token (variable or constant)"""
        # Try to parse as number
        try:
            return float(token)
        except ValueError:
            pass
        
        # Try to parse as variable reference
        return self._get_variable_data(token)
    
    def _get_variable_data(self, ref: str) -> pd.Series:
        """Get variable data"""
        if '.' in ref:
            # CSV column reference (e.g., a.seq0)
            parts = ref.split('.', 1)
            csv_name = parts[0]
            col_name = parts[1]
            
            if csv_name not in self.csv_files:
                raise ValueError(f"CSV file '{csv_name}' is not loaded")
            
            series = self.csv_files[csv_name].get_column(col_name)
            series.name = None  # Remove name for consistency
            return series
        else:
            # Temporary variable reference
            if ref not in self.variables:
                raise ValueError(f"Variable '{ref}' is not defined")
            if self.variables[ref].series is None:
                raise ValueError(f"Variable '{ref}' has not been assigned")
            return self.variables[ref].series
    
    def _add_series(self, s1, s2):
        """Addition operation"""
        if isinstance(s1, (int, float)):
            result = s2 + s1
            result.name = None
            return result
        if isinstance(s2, (int, float)):
            result = s1 + s2
            result.name = None
            return result
        
        # Add two Series, need to align by time
        result = s1.add(s2, fill_value=None)
        result.name = None
        
        # Check for missing values
        missing = result.isna()
        if missing.any():
            missing_times = result[missing].index.tolist()
            print(f"Warning: Missing data at time points {missing_times}, these points have been removed", file=sys.stderr)
            result = result.dropna()
        
        return result
    
    def _subtract_series(self, s1, s2):
        """Subtraction operation"""
        if isinstance(s1, (int, float)):
            result = s1 - s2
            result.name = None
            return result
        if isinstance(s2, (int, float)):
            result = s1 - s2
            result.name = None
            return result
        
        result = s1.sub(s2, fill_value=None)
        result.name = None
        
        missing = result.isna()
        if missing.any():
            missing_times = result[missing].index.tolist()
            print(f"Warning: Missing data at time points {missing_times}, these points have been removed", file=sys.stderr)
            result = result.dropna()
        
        return result
    
    def _multiply_series(self, s1, s2):
        """Multiplication operation"""
        if isinstance(s1, (int, float)):
            result = s2 * s1
            result.name = None
            return result
        if isinstance(s2, (int, float)):
            result = s1 * s2
            result.name = None
            return result
        
        result = s1.mul(s2, fill_value=None)
        result.name = None
        
        missing = result.isna()
        if missing.any():
            missing_times = result[missing].index.tolist()
            print(f"Warning: Missing data at time points {missing_times}, these points have been removed", file=sys.stderr)
            result = result.dropna()
        
        return result
    
    def _divide_series(self, s1, s2):
        """Division operation"""
        if isinstance(s1, (int, float)):
            result = s1 / s2
            result.name = None
            return result
        if isinstance(s2, (int, float)):
            result = s1 / s2
            result.name = None
            return result
        
        result = s1.div(s2, fill_value=None)
        result.name = None
        
        missing = result.isna()
        if missing.any():
            missing_times = result[missing].index.tolist()
            print(f"Warning: Missing data at time points {missing_times}, these points have been removed", file=sys.stderr)
            result = result.dropna()
        
        return result
    
    def write_output(self):
        """Write output files"""
        for output_name, columns in self.output_data.items():
            if not columns:
                print(f"Warning: Output variable '{output_name}' has no data", file=sys.stderr)
                continue
            
            # Merge all columns
            df_dict = {}
            all_indices = set()
            
            for col_name, series in columns.items():
                df_dict[col_name] = series
                all_indices.update(series.index)
            
            # Create DataFrame
            all_indices = sorted(all_indices)
            result_df = pd.DataFrame(index=all_indices)
            
            for col_name, series in df_dict.items():
                result_df[col_name] = series
            
            # Add time column
            result_df.insert(0, 'time', result_df.index)
            result_df = result_df.reset_index(drop=True)
            
            # Determine output file path
            if self.output_paths.get(output_name):
                # Use specified path from output statement
                output_file = Path(self.output_paths[output_name])
                # Create parent directories if they don't exist
                output_file.parent.mkdir(parents=True, exist_ok=True)
            else:
                # Use default path (output directory/alias.csv)
                output_file = self.output_dir / f"{output_name}.csv"
                # Create output directory if it doesn't exist
                self.output_dir.mkdir(parents=True, exist_ok=True)
            
            # Write file
            result_df.to_csv(output_file, index=False)
            print(f"Generated output file: {output_file}")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Time Series Calculator - Process time series data from CSV files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  %(prog)s -c commands.txt
  %(prog)s -c commands.txt -i /path/to/input -o /path/to/output
  %(prog)s -e "input a.csv as a\\noutput result\\nresult.sum = a.value * 2"
  
Command file example:
  input a.csv as a
  input b.csv as b
  output output/result.csv as result
  result.sum = a.value + b.value
        """
    )
    
    # Make -c and -e mutually exclusive
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-c', '--command',
                       help='Command file path')
    group.add_argument('-e', '--execute',
                       help='Execute commands directly from command line')
    
    parser.add_argument('-i', '--input-dir', default='.',
                        help='Input directory for relative input file paths (default: current directory)')
    parser.add_argument('-o', '--output-dir', default='.',
                        help='Output directory for relative output file paths (default: current directory)')
    
    args = parser.parse_args()
    
    try:
        # Create calculator with input and output directories
        calc = SeqCalc(args.input_dir, args.output_dir)
        
        # Parse commands (from file or string)
        if args.command:
            # Command file path is always relative to current directory, not working directory
            command_file = Path(args.command)
            if not command_file.is_absolute():
                command_file = command_file.resolve()
            print(f"Parsing command file: {command_file}")
            calc.parse_command_file(str(command_file))
        elif args.execute:
            print("Executing commands from command line")
            calc.parse_command_string(args.execute)
        
        # Check if any input files were loaded
        if not calc.csv_files:
            print("Warning: No input files loaded", file=sys.stderr)
        
        # Generate output
        print(f"\nGenerating output files...")
        calc.write_output()
        
        print("\nDone!")
        return 0
        
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        #import traceback
        #traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
