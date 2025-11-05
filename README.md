## Screenshot
![Example output](chart.png)

## Quickstart
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
## Examples
```powershell
python analyzer.py --file sample.csv
python analyzer.py --file sample.csv --group-by Department --agg-col Salary --agg mean --plot-out chart.png
python analyzer.py --file sample.csv --save-report report.md