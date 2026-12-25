"""Build the Excel report: data sheet, formula-based summaries and charts."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/clean/sales_clean.csv")
n = len(df) + 1

wb = Workbook()
data = wb.active
data.title = "Data"
data.append(list(df.columns) + ["month"])
for r, row in enumerate(df.itertuples(index=False, name=None), start=2):
    values = list(row)
    values[-1] = f"=G{r}*H{r}"          # revenue = quantity * unit_price
    data.append(values + [row[1][:7]])

def style(ws, width=18):
    for cell in ws[1]:
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    for col in "ABCDEFGHIJ":
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"

style(data)

def summary(title, header, keys, key_col, chart):
    ws = wb.create_sheet(title)
    ws.append([header, "Orders", "Units", "Revenue (INR)"])
    rng = f"Data!${key_col}$2:${key_col}${n}"
    for r, key in enumerate(keys, start=2):
        ws.append([key, f"=COUNTIFS({rng},A{r})", f"=SUMIFS(Data!$G$2:$G${n},{rng},A{r})",
                   f"=SUMIFS(Data!$I$2:$I${n},{rng},A{r})"])
        ws.cell(r, 4).number_format = "#,##0"
    last = len(keys) + 1
    ws.append(["Total"] + [f"=SUM({c}2:{c}{last})" for c in "BCD"])
    ws.cell(last + 1, 4).number_format = "#,##0"
    for cell in ws[last + 1]:
        cell.font = Font(name="Arial", bold=True)
    style(ws)
    chart.title = f"Revenue by {header}"
    chart.add_data(Reference(ws, min_col=4, min_row=1, max_row=last), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last))
    chart.legend = None
    chart.roundedCorners = False
    chart.title.overlay = False
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    chart.width, chart.height = 22, 10
    ws.add_chart(chart, "F2")

def ranked(col):
    return df.groupby(col)["revenue"].sum().sort_values(ascending=False).index.tolist()

summary("Monthly Sales", "Month", sorted(df["order_date"].str[:7].unique()), "J", LineChart())
summary("Products", "Product", ranked("product"), "E", BarChart())
summary("Categories", "Category", ranked("category"), "F", BarChart())
summary("Cities", "City", ranked("city"), "D", BarChart())
wb.save(ROOT / "reports/sales_report.xlsx")
print("Saved reports/sales_report.xlsx")
