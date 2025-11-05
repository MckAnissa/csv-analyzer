# CSV Analyzer Report
## Head
| Name   |   Age | Department   |   Salary |
|:-------|------:|:-------------|---------:|
| Anissa |    31 | IT           |    70000 |
| Jamie  |    28 | Design       |    62000 |
| Eli    |    42 | HR           |    80000 |
| Nina   |    35 | Marketing    |    75000 |
| Ravi   |    29 | IT           |    71000 |
## Info
```
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 5 entries, 0 to 4
Data columns (total 4 columns):
 #   Column      Non-Null Count  Dtype 
---  ------      --------------  ----- 
 0   Name        5 non-null      object
 1   Age         5 non-null      int64 
 2   Department  5 non-null      object
 3   Salary      5 non-null      int64 
dtypes: int64(2), object(2)
memory usage: 292.0+ bytes

```
## Summary Stats
|       |      Age |   Salary |
|:------|---------:|---------:|
| count |  5       |     5    |
| mean  | 33       | 71600    |
| std   |  5.70088 |  6655.82 |
| min   | 28       | 62000    |
| 25%   | 29       | 70000    |
| 50%   | 31       | 71000    |
| 75%   | 35       | 75000    |
| max   | 42       | 80000    |