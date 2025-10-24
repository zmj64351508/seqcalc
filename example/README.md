# Example Files

This directory contains example files for the Time Series Calculator.

## Files

- `a.csv`, `b.csv`, `c.csv`: Example CSV data files
- `commands.txt`: Example command file

## Run Example

From the project root directory, run:

```bash
python seqcalc.py -c example/commands.txt -o example/output
```

The command file specifies the input files:
- example/a.csv
- example/b.csv
- example/c.csv

Note: Since c.csv is missing data at time point 4, when calculating expressions involving c.csv, time point 4 will be skipped with a warning.

## Expected Output

Two files will be generated:
- `example/output/x.csv`: Contains seq0, seq1, seq2 columns
- `example/output/y.csv`: Contains seq0, seq1, ma_seq0 columns
