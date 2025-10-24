# 时间序列计算器

一个用于处理CSV文件时间序列数据的Python工具，支持算术运算、移动平均和灵活的命令语法。

## 功能特性

- **多种输入格式**: 灵活命名加载多个CSV文件
- **算术运算**: 与常数和序列进行加法、减法、乘法、除法运算
- **移动平均**: 内置可配置窗口大小的移动平均函数
- **灵活语法**: 支持多行、单行和简化语法
- **输入输出目录**: 为相对路径指定输入和输出目录
- **命令行执行**: 直接从命令行执行命令
- **时间对齐**: 自动对齐时间序列数据

## 安装

```bash
pip install -r requirements.txt
```

## 快速开始

### 基本用法

**从命令文件:**
```bash
python seqcalc.py -c commands.txt
```

**从命令行:**
```bash
python seqcalc.py -e "input a.csv; output result.csv; result.sum = a.value * 2"
```

**指定输入和输出目录:**
```bash
python seqcalc.py -c commands.txt -i /path/to/input -o /path/to/output
```

### 参数说明

- `-c, --command`: 命令文件路径
- `-e, --execute`: 直接从命令行执行命令
- `-i, --input-dir`: 输入文件相对路径的目录（默认：当前目录）
- `-o, --output-dir`: 输出文件相对路径的目录（默认：当前目录）

**注意:** `-c` 和 `-e` 必须指定其中一个（互斥）。

## 命令语法

### 语法选项

**多行格式:**
```
input a.csv as a
input b.csv as b
output result.csv as result
result.sum = a.value + b.value
```

**单行格式（使用分号分隔符）:**
```
input a.csv as a; input b.csv as b; output result.csv as result; result.sum = a.value + b.value
```

**简化语法:**
```
input a.csv; input b.csv; output result.csv; result.sum = a.value + b.value
```

### 命令参考

#### 加载输入文件
```
input a.csv as a        # 加载a.csv并命名为'a'
input b.csv as b        # 加载b.csv并命名为'b'
input a.csv             # 简化语法：等同于'input a.csv as a'
```

#### 声明输出文件
```
output output/result.csv as result   # 指定输出路径和别名
output result.csv                    # 简化语法：等同于'output result.csv as result'
output x                             # 使用默认路径（当前目录下的x.csv）
```

#### 声明变量
```
var tmp                     # 声明临时变量tmp
```

#### 赋值运算
```
# 基本运算
tmp = a.col1 + b.col1        # 加法
tmp = a.col1 - b.col1        # 减法
tmp = a.col1 * b.col1        # 乘法
tmp = a.col1 / b.col1        # 除法

# 与常数运算
result.value = a.col1 + 100  # 加常数
result.value = a.col1 * 2    # 乘常数
result.value = a.col1 / 2    # 除常数

# 多列运算
tmp = a.col1 + b.col1 + c.col1   # 多列加法

# 输出赋值
result.output_col = tmp       # 将tmp赋值给result的output_col列
```

#### 移动平均
```
var ma_result
ma_result = ma(a.col1, 5)    # 计算a.col1的移动平均，窗口大小为5
```

#### 注释
```
# 这是单行注释
var tmp  // 这也是注释
result.value = a.col1 + b.col1  # 行尾注释
```

## 使用示例

### 示例1: 基本计算
```bash
python seqcalc.py -e "input a.csv; input b.csv; output result.csv; result.sum = a.value + b.value"
```

### 示例2: 复杂处理
```bash
python seqcalc.py -e "input sensor1.csv; input sensor2.csv; output analysis.csv; var avg; avg = sensor1.temperature + sensor2.temperature; analysis.avg_temp = avg / 2; analysis.diff = sensor1.temperature - sensor2.temperature"
```

### 示例3: 输入和输出目录
```bash
# 从/data/input读取输入文件，输出到/data/output
python seqcalc.py -c commands.txt -i /data/input -o /data/output

# 命令行指定不同的输入和输出目录
python seqcalc.py -e "input sensors/temp.csv; output results/analysis.csv; analysis.avg = temp.value" -i /data/input -o /data/output
```

### 示例4: 命令文件
创建 `commands.txt`:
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

运行:
```bash
python seqcalc.py -c commands.txt
```

## 路径解析

**输入目录 (`-i`):**
- `input data/file.csv` → `/data/input/data/file.csv` (当使用 `-i /data/input` 时)
- 绝对路径（如 `/absolute/path.csv`）不会被修改

**输出目录 (`-o`):**
- `output results/out.csv as result` → `/data/output/results/out.csv` (当使用 `-o /data/output` 时)
- 默认输出（如 `output result`）→ `/data/output/result.csv` (当使用 `-o /data/output` 时)
- 绝对路径（如 `/absolute/path.csv`）不会被修改

**分号分隔符:**
- 使用 `;` 在同一行分隔多个语句
- 空语句（如 `;;`）会被忽略
- 注释在分号分割之前处理

## 错误处理

脚本会检测并报告以下错误：
- 文件未找到
- CSV格式错误
- 变量未声明
- 变量重复声明
- 变量名冲突
- 列不存在
- 语法错误

错误消息会指出具体的行号和错误原因。

## 重要注意事项

1. **时间对齐**: 当对多个序列进行运算时，只有所有序列中都存在的时间点才参与计算
2. **缺失值警告**: 如果某个时间点在任一序列中缺失，该点会被跳过并发出警告
3. **变量命名规则**:
   - 变量名不能重复声明
   - 输出变量名不能与临时变量名冲突
   - 必须在使用前声明
4. **CSV列引用**: 使用格式 `文件名.列名`，如 `a.temperature`
5. **运算优先级**: 从左到右计算，不支持括号（移动平均函数除外）

## 运行测试

```bash
python test_seq_calc.py
```

测试覆盖：
- CSV文件加载
- 基本运算（加法、减法、乘法、除法）
- 多列运算
- 临时变量
- 移动平均
- 简化语法
- 分号分隔符
- 输入输出目录功能
- 错误处理

## 许可证

MIT License
