#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test cases for Time Series Calculator
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import pandas as pd
import sys
import io
from seqcalc import SeqCalc, TimeSeriesData, Variable


class TestSeqCalc(unittest.TestCase):
    """Test SeqCalc class"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
        self.calc = SeqCalc()
        
    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.test_dir)
    
    def create_csv(self, filename: str, data: dict):
        """Create test CSV file"""
        file_path = self.test_path / filename
        df = pd.DataFrame(data)
        df.to_csv(file_path, index=False)
        return str(file_path)
    
    def create_command_file(self, filename: str, content: str):
        """Create command file"""
        file_path = self.test_path / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return str(file_path)
    
    def test_load_csv(self):
        """Test CSV file loading"""
        csv_file = self.create_csv('test.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30],
            'seq1': [5, 10, 15]
        })
        
        self.calc.load_csv(csv_file, 'test')
        self.assertIn('test', self.calc.csv_files)
        self.assertEqual(self.calc.csv_files['test'].data.shape, (3, 3))
    
    def test_simple_addition(self):
        """Test simple addition"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        csv2 = self.create_csv('b.csv', {
            'time': [1, 2, 3],
            'seq0': [5, 10, 15]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
input {csv2} as b
output x
x.result = a.seq0 + b.seq0
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([15.0, 30.0, 45.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_multiple_addition(self):
        """Test multiple column addition"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        csv2 = self.create_csv('b.csv', {
            'time': [1, 2, 3],
            'seq0': [5, 10, 15]
        })
        
        csv3 = self.create_csv('c.csv', {
            'time': [1, 2, 3],
            'seq0': [2, 4, 6]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
input {csv2} as b
input {csv3} as c
output x
x.result = a.seq0 + b.seq0 + c.seq0
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([17.0, 34.0, 51.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_subtraction(self):
        """Test subtraction"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        csv2 = self.create_csv('b.csv', {
            'time': [1, 2, 3],
            'seq0': [5, 10, 15]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
input {csv2} as b
output x
x.result = a.seq0 - b.seq0
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([5.0, 10.0, 15.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_multiplication_with_constant(self):
        """Test multiplication with constant"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
output x
x.result = a.seq0 * 2
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([20.0, 40.0, 60.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected)
    
    def test_division_with_constant(self):
        """Test division with constant"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
output x
x.result = a.seq0 / 2
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([5.0, 10.0, 15.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected)
    
    def test_temporary_variable(self):
        """Test temporary variables"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        csv2 = self.create_csv('b.csv', {
            'time': [1, 2, 3],
            'seq0': [5, 10, 15]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
input {csv2} as b
output x
var tmp
tmp = a.seq0 + b.seq0
x.result = tmp * 2
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([30.0, 60.0, 90.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected)
    
    def test_moving_average(self):
        """Test moving average"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3, 4, 5],
            'seq0': [10, 20, 30, 40, 50]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
output x
var tmp
tmp = a.seq0
x.ma_result = ma(tmp, 3)
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['ma_result']
        expected = pd.Series([10.0, 15.0, 20.0, 30.0, 40.0], index=[1, 2, 3, 4, 5])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_missing_data_warning(self):
        """Test missing data warning"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3, 4],
            'seq0': [10, 20, 30, 40]
        })
        
        csv2 = self.create_csv('b.csv', {
            'time': [1, 2, 4],  # Missing time point 3
            'seq0': [5, 10, 20]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
input {csv2} as b
output x
x.result = a.seq0 + b.seq0
        """)
        
        # Capture stderr output
        old_stderr = sys.stderr
        sys.stderr = io.StringIO()
        
        self.calc.parse_command_file(cmd_file)
        
        stderr_output = sys.stderr.getvalue()
        sys.stderr = old_stderr
        
        # Check for warning
        self.assertIn('Warning', stderr_output)
        self.assertIn('3', stderr_output)
        
        # Check result (should only contain matching time points)
        result = self.calc.output_data['x']['result']
        self.assertEqual(len(result), 3)  # Only 3 matching points
    
    def test_duplicate_variable_error(self):
        """Test duplicate variable declaration error"""
        cmd_file = self.create_command_file('commands.txt', """
var tmp
var tmp
        """)
        
        with self.assertRaises(Exception) as context:
            self.calc.parse_command_file(cmd_file)
        
        self.assertIn('already declared', str(context.exception))
    
    def test_duplicate_output_error(self):
        """Test duplicate output declaration error"""
        cmd_file = self.create_command_file('commands.txt', """
output x
output x
        """)
        
        with self.assertRaises(Exception) as context:
            self.calc.parse_command_file(cmd_file)
        
        self.assertIn('already declared', str(context.exception))
    
    def test_variable_output_conflict(self):
        """Test variable-output name conflict"""
        cmd_file = self.create_command_file('commands.txt', """
output x
var x
        """)
        
        with self.assertRaises(Exception) as context:
            self.calc.parse_command_file(cmd_file)
        
        self.assertIn('conflicts', str(context.exception))
    
    def test_undefined_variable(self):
        """Test using undefined variable"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
output x
x.result = undefined_var * 2
        """)
        
        with self.assertRaises(Exception) as context:
            self.calc.parse_command_file(cmd_file)
        
        self.assertIn('not defined', str(context.exception))
    
    def test_complex_expression(self):
        """Test complex expression"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30],
            'seq1': [5, 10, 15]
        })
        
        csv2 = self.create_csv('b.csv', {
            'time': [1, 2, 3],
            'seq0': [2, 4, 6]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
input {csv2} as b
output x
var tmp
tmp = a.seq0 + b.seq0
x.seq0 = tmp * 10
x.seq1 = a.seq1 + 100
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result_seq0 = self.calc.output_data['x']['seq0']
        expected_seq0 = pd.Series([120.0, 240.0, 360.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result_seq0, expected_seq0)
        
        result_seq1 = self.calc.output_data['x']['seq1']
        expected_seq1 = pd.Series([105.0, 110.0, 115.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result_seq1, expected_seq1)
    
    def test_write_output(self):
        """Test output file writing"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
output x
x.result = a.seq0 * 2
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        self.calc.write_output()
        
        # Check if output file exists
        output_file = Path('x.csv')
        self.assertTrue(output_file.exists())
        
        # Read and verify output
        df = pd.read_csv(output_file)
        self.assertEqual(df.shape, (3, 2))  # 3 rows, 2 columns (time + result)
        self.assertListEqual(df['result'].tolist(), [20.0, 40.0, 60.0])
        
        # Clean up
        if output_file.exists():
            output_file.unlink()
    
    def test_input_statement(self):
        """Test input statement"""
        csv1 = self.create_csv('data1.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        csv2 = self.create_csv('data2.csv', {
            'time': [1, 2, 3],
            'value': [5, 10, 15]
        })
        
        # Test input statement with alias
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as file1
input {csv2} as file2
output x
x.result = file1.value + file2.value
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([15.0, 30.0, 45.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_input_without_alias(self):
        """Test input statement without alias"""
        csv1 = self.create_csv('sensor.csv', {
            'time': [1, 2, 3],
            'temperature': [20, 21, 22]
        })
        
        # No alias specified, should automatically use filename 'sensor'
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1}
output x
x.temp = sensor.temperature * 2
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['temp']
        expected = pd.Series([40.0, 42.0, 44.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_output_with_path(self):
        """Test output statement with specified path"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        output_path = self.test_path / 'results' / 'output.csv'
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
output {output_path} as result
result.doubled = a.value * 2
        """)
        
        self.calc.parse_command_file(cmd_file)
        self.calc.write_output()
        
        # Check if output file exists at specified path
        self.assertTrue(output_path.exists())
        
        # Read and verify output
        df = pd.read_csv(output_path)
        self.assertEqual(df.shape, (3, 2))
        self.assertListEqual(df['doubled'].tolist(), [20.0, 40.0, 60.0])
    
    def test_output_backward_compatibility(self):
        """Test output statement backward compatibility (without path)"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
input {csv1} as a
output x
x.result = a.value * 3
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        self.calc.write_output()
        
        # Check if output file exists in default location
        output_file = Path('x.csv')
        self.assertTrue(output_file.exists())
        
        # Read and verify output
        df = pd.read_csv(output_file)
        self.assertEqual(df.shape, (3, 2))
        self.assertListEqual(df['result'].tolist(), [30.0, 60.0, 90.0])
        
        # Clean up
        if output_file.exists():
            output_file.unlink()
    
    def test_execute_string(self):
        """Test executing commands from string"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        command_string = f"""
input {csv1} as a
output result
result.doubled = a.value * 2
result.tripled = a.value * 3
        """
        
        self.calc.parse_command_string(command_string)
        
        result_doubled = self.calc.output_data['result']['doubled']
        expected_doubled = pd.Series([20.0, 40.0, 60.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result_doubled, expected_doubled)
        
        result_tripled = self.calc.output_data['result']['tripled']
        expected_tripled = pd.Series([30.0, 60.0, 90.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result_tripled, expected_tripled)
    
    def test_execute_string_with_newlines(self):
        """Test executing multi-line command string"""
        csv1 = self.create_csv('data.csv', {
            'time': [1, 2, 3],
            'x': [5, 10, 15],
            'y': [2, 4, 6]
        })
        
        # Simulate command-line input with \n
        command_string = f"input {csv1} as data\\noutput calc\\nvar tmp\\ntmp = data.x + data.y\\ncalc.sum = tmp"
        # Replace \\n with actual newlines
        command_string = command_string.replace('\\n', '\n')
        
        self.calc.parse_command_string(command_string)
        
        result = self.calc.output_data['calc']['sum']
        expected = pd.Series([7.0, 14.0, 21.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_working_directory(self):
        """Test working directory functionality"""
        import tempfile
        import os
        
        # Create temporary directory structure
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create subdirectories
            data_dir = os.path.join(temp_dir, 'data')
            os.makedirs(data_dir, exist_ok=True)
            
            # Create test CSV in subdirectory
            csv_file = os.path.join(data_dir, 'test.csv')
            with open(csv_file, 'w') as f:
                f.write('time,value\n1,10\n2,20\n3,30\n')
            
            # Create calculator with input and output directories
            calc = SeqCalc(input_dir=temp_dir, output_dir=temp_dir)
            
            # Test relative path resolution for input
            calc.load_csv('data/test.csv', 'test')
            
            # Verify file was loaded
            self.assertIn('test', calc.csv_files)
            
            # Test output path resolution using _parse_output method
            calc._parse_output('output output/result.csv as result')
            
            # Check that output path is resolved relative to output directory
            expected_path = os.path.join(temp_dir, 'output', 'result.csv')
            self.assertEqual(calc.output_paths['result'], expected_path)
    
    def test_absolute_paths_unchanged(self):
        """Test that absolute paths are not modified"""
        import tempfile
        import os
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test file with absolute path
            csv_file = os.path.join(temp_dir, 'absolute.csv')
            with open(csv_file, 'w') as f:
                f.write('time,value\n1,10\n2,20\n')
            
            # Create calculator with different input directory
            calc = SeqCalc(input_dir='/some/other/dir', output_dir='/some/other/dir')
            
            # Load file with absolute path
            calc.load_csv(csv_file, 'absolute')
            
            # Verify file was loaded
            self.assertIn('absolute', calc.csv_files)
            
            # Test output with absolute path
            calc.output_vars.add('result')
            calc.output_data['result'] = {}
            calc.output_paths['result'] = csv_file  # Use absolute path
            
            # Check that absolute path is unchanged
            self.assertEqual(calc.output_paths['result'], csv_file)
    
    def test_semicolon_separator(self):
        """Test semicolon as statement separator"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        # Test multiple statements on one line
        command_string = f"input {csv1} as a; output result; var tmp; tmp = a.value * 2; result.doubled = tmp"
        
        self.calc.parse_command_string(command_string)
        
        # Verify all statements were processed
        self.assertIn('a', self.calc.csv_files)
        self.assertIn('result', self.calc.output_vars)
        self.assertIn('tmp', self.calc.variables)
        
        # Verify calculations
        result = self.calc.output_data['result']['doubled']
        expected = pd.Series([20.0, 40.0, 60.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_semicolon_with_comments(self):
        """Test semicolon separator with comments"""
        csv1 = self.create_csv('data.csv', {
            'time': [1, 2, 3],
            'x': [5, 10, 15],
            'y': [2, 4, 6]
        })
        
        # Test semicolon with inline comments - comment should be removed before semicolon split
        command_string = f"input {csv1} as data; output calc; var sum; sum = data.x + data.y; calc.total = sum // This is a comment"
        
        self.calc.parse_command_string(command_string)
        
        # Verify calculations
        result = self.calc.output_data['calc']['total']
        expected = pd.Series([7.0, 14.0, 21.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_semicolon_empty_statements(self):
        """Test semicolon separator with empty statements"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        # Test with empty statements (should be ignored)
        command_string = f"input {csv1} as a; ; output result; ; result.x2 = a.value * 2;"
        
        self.calc.parse_command_string(command_string)
        
        # Verify calculations
        result = self.calc.output_data['result']['x2']
        expected = pd.Series([20.0, 40.0, 60.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_semicolon_error_handling(self):
        """Test error handling with semicolon separator"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        # Test with error in one statement
        command_string = f"input {csv1} as a; output result; undefined_var = a.value"
        
        with self.assertRaises(SyntaxError) as context:
            self.calc.parse_command_string(command_string)
        
        # Verify error message contains the problematic statement
        self.assertIn("undefined_var", str(context.exception))
    
    def test_simplified_input_syntax(self):
        """Test simplified input syntax: input file.csv"""
        csv1 = self.create_csv('data.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        # Test simplified input syntax
        command_string = f"input {csv1}; output result; result.doubled = data.value * 2"
        
        self.calc.parse_command_string(command_string)
        
        # Verify file was loaded with filename as alias
        self.assertIn('data', self.calc.csv_files)
        
        # Verify calculations
        result = self.calc.output_data['result']['doubled']
        expected = pd.Series([20.0, 40.0, 60.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_simplified_output_syntax(self):
        """Test simplified output syntax: output file.csv"""
        csv1 = self.create_csv('input.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        
        # Test simplified output syntax
        command_string = f"input {csv1}; output result.csv; result.sum = input.value * 2"
        
        self.calc.parse_command_string(command_string)
        
        # Verify output variable was created with filename as alias
        self.assertIn('result', self.calc.output_vars)
        
        # Verify calculations
        result = self.calc.output_data['result']['sum']
        expected = pd.Series([20.0, 40.0, 60.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_simplified_syntax_with_paths(self):
        """Test simplified syntax with file paths"""
        import tempfile
        import os
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create subdirectory
            data_dir = os.path.join(temp_dir, 'data')
            os.makedirs(data_dir, exist_ok=True)
            
            # Create CSV file in subdirectory
            csv_file = os.path.join(data_dir, 'sensor.csv')
            with open(csv_file, 'w') as f:
                f.write('time,temperature\n1,25\n2,30\n3,35\n')
            
            # Test with file paths
            command_string = f"input {csv_file}; output results/analysis.csv; analysis.avg = sensor.temperature"
            
            self.calc.parse_command_string(command_string)
            
            # Verify file was loaded with filename as alias
            self.assertIn('sensor', self.calc.csv_files)
            
            # Verify output variable was created with filename as alias
            self.assertIn('analysis', self.calc.output_vars)
            
            # Verify calculations
            result = self.calc.output_data['analysis']['avg']
            expected = pd.Series([25.0, 30.0, 35.0], index=[1, 2, 3])
            expected.name = None  # Remove name for comparison
            pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_mixed_syntax(self):
        """Test mixing simplified and explicit syntax"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'value': [10, 20, 30]
        })
        csv2 = self.create_csv('b.csv', {
            'time': [1, 2, 3],
            'value': [5, 15, 25]
        })
        
        # Test mixing simplified and explicit syntax
        command_string = f"input {csv1}; input {csv2} as b_data; output result.csv; result.sum = a.value + b_data.value"
        
        self.calc.parse_command_string(command_string)
        
        # Verify both files were loaded
        self.assertIn('a', self.calc.csv_files)  # simplified syntax
        self.assertIn('b_data', self.calc.csv_files)  # explicit syntax
        
        # Verify calculations
        result = self.calc.output_data['result']['sum']
        expected = pd.Series([15.0, 35.0, 55.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected, check_dtype=False)
    
    def test_comments_in_command_file(self):
        """Test comments in command file"""
        csv1 = self.create_csv('a.csv', {
            'time': [1, 2, 3],
            'seq0': [10, 20, 30]
        })
        
        cmd_file = self.create_command_file('commands.txt', f"""
# This is a comment
input {csv1} as a
output x
var tmp  // This is an inline comment
tmp = a.seq0  # Another comment style
x.result = tmp * 2  // Multiply by 2
        """)
        
        self.calc.parse_command_file(cmd_file)
        
        result = self.calc.output_data['x']['result']
        expected = pd.Series([20.0, 40.0, 60.0], index=[1, 2, 3])
        pd.testing.assert_series_equal(result, expected)


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestSeqCalc)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return result
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(run_tests())
