# Time Series Calculator

A Python tool for processing time series data from CSV files with support for arithmetic operations, moving averages, and flexible command syntax.

## Features

- **Multiple Input Formats**: Load multiple CSV files with flexible naming
- **Arithmetic Operations**: Addition, subtraction, multiplication, division with constants and series
- **Moving Averages**: Built-in moving average function with configurable window size
- **Flexible Syntax**: Support for multi-line, single-line, and simplified syntax
- **Working Directory**: Specify working directory for relative paths
- **Command Line Execution**: Execute commands directly from command line
- **Time Alignment**: Automatic alignment of time series data

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

**From command file:**
```bash
python seqcalc.py -c commands.txt
```

**From command line:**
```bash
python seqcalc.py -e "input a.csv; output result.csv; result.sum = a.value * 2"
```

**With input and output directories:**
```bash
python seqcalc.py -c commands.txt -i /path/to/input -o /path/to/output
```

### Arguments

- `-c, --command`: Command file path
- `-e, --execute`: Execute commands directly from command line
- `-i, --input-dir`: Input directory for relative input file paths (default: current directory)
- `-o, --output-dir`: Output directory for relative output file paths (default: current directory)

**Note:** Either `-c` or `-e` must be specified (mutually exclusive).

## Command Syntax

### Syntax Options

**Multi-line format:**
```
input a.csv as a
input b.csv as b
output result.csv as result
result.sum = a.value + b.value
```

**Single-line format (with semicolon separators):**
```
input a.csv as a; input b.csv as b; output result.csv as result; result.sum = a.value + b.value
```

**Simplified syntax:**
```
input a.csv; input b.csv; output result.csv; result.sum = a.value + b.value
```

### Command Reference

#### Load Input Files
```
input a.csv as a        # Load a.csv and name it as 'a'
input b.csv as b        # Load b.csv and name it as 'b'
input a.csv             # Simplified syntax: equivalent to 'input a.csv as a'
```

#### Declare Output Files
```
output output/result.csv as result   # Specify output path and alias
output result.csv                    # Simplified syntax: equivalent to 'output result.csv as result'
output x                             # Use default path (x.csv in current directory)
```

#### Declare Variables
```
var tmp                     # Declare temporary variable tmp
```

#### Assignment Operations
```
# Basic operations
tmp = a.col1 + b.col1        # Addition
tmp = a.col1 - b.col1        # Subtraction
tmp = a.col1 * b.col1        # Multiplication
tmp = a.col1 / b.col1        # Division

# Operations with constants
result.value = a.col1 + 100  # Add constant
result.value = a.col1 * 2    # Multiply by constant
result.value = a.col1 / 2    # Divide by constant

# Multi-column operations
tmp = a.col1 + b.col1 + c.col1   # Multi-column addition

# Output assignment
result.output_col = tmp       # Assign tmp to output_col column of result
```

#### Moving Average
```
var ma_result
ma_result = ma(a.col1, 5)    # Calculate moving average of a.col1 with window size 5
```

#### Comments
```
# This is a single-line comment
var tmp  // This is also a comment
result.value = a.col1 + b.col1  # End-of-line comment
```

## Examples

### Example 1: Basic Calculation
```bash
python seqcalc.py -e "input a.csv; input b.csv; output result.csv; result.sum = a.value + b.value"
```

### Example 2: Complex Processing
```bash
python seqcalc.py -e "input sensor1.csv; input sensor2.csv; output analysis.csv; var avg; avg = sensor1.temperature + sensor2.temperature; analysis.avg_temp = avg / 2; analysis.diff = sensor1.temperature - sensor2.temperature"
```

### Example 3: Input and Output Directories
```bash
# Input files from /data/input, output files to /data/output
python seqcalc.py -c commands.txt -i /data/input -o /data/output

# Command line with separate input and output directories
python seqcalc.py -e "input sensors/temp.csv; output results/analysis.csv; analysis.avg = temp.value" -i /data/input -o /data/output
```

### Example 4: Command File
Create `commands.txt`:
```
input a.csv
input b.csv
output result.csv
var temp
temp = a.value + b.value
result.sum = temp
result.avg = temp / 2
result.ma = ma(temp, 3)
```

Run:
```bash
python seqcalc.py -c commands.txt
```

## Path Resolution

**Input Directory (`-i`):**
- `input data/file.csv` → `/data/input/data/file.csv` (when `-i /data/input`)
- Absolute paths (e.g., `/absolute/path.csv`) are never modified

**Output Directory (`-o`):**
- `output results/out.csv as result` → `/data/output/results/out.csv` (when `-o /data/output`)
- Default output (e.g., `output result`) → `/data/output/result.csv` (when `-o /data/output`)
- Absolute paths (e.g., `/absolute/path.csv`) are never modified

**Semicolon Separators:**
- Use `;` to separate multiple statements on the same line
- Empty statements (e.g., `;;`) are ignored
- Comments are processed before semicolon splitting

## Error Handling

The script detects and reports the following errors:
- File not found
- CSV format error
- Variable not declared
- Variable declared multiple times
- Variable name conflict
- Column does not exist
- Syntax error

Error messages will indicate the specific line number and error cause.

## Important Notes

1. **Time Alignment**: When multiple series are operated on, only time points existing in all series participate in calculation
2. **Missing Value Warning**: If a time point is missing in any series, that point is skipped with a warning
3. **Variable Naming Rules**:
   - Variable names cannot be declared multiple times
   - Output variable names cannot conflict with temporary variable names
   - Must be declared before use
4. **CSV Column Reference**: Use format `filename.columnname`, e.g., `a.temperature`
5. **Operation Priority**: Calculated from left to right, parentheses not supported (except for moving average function)

## Running Tests

```bash
python test_seq_calc.py
```

Test coverage:
- CSV file loading
- Basic operations (addition, subtraction, multiplication, division)
- Multi-column operations
- Temporary variables
- Moving average
- Simplified syntax
- Semicolon separators
- Working directory functionality
- Error handling

## License

MIT License