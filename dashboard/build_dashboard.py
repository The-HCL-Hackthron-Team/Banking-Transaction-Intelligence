import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

t = pd.read_csv("output/cleaned_transactions.csv")
a = pd.read_csv("output/suspicious_report.csv")
acc = pd.read_csv("data/accounts.csv")
t = t.merge(acc[["account_id", "branch_name"]], on="account_id")
a = a.merge(t[["transaction_id", "transaction_date", "branch_name", "transaction_mode"]], on="transaction_id")
T = t[["transaction_id", "account_id", "transaction_date", "branch_name", "transaction_mode",
       "transaction_type", "transaction_amount", "transaction_status"]]

wb = Workbook(); d = wb.active; d.title = "Dashboard"
tx = wb.create_sheet("Transactions"); al = wb.create_sheet("Alerts")
n, m = len(T) + 1, len(a) + 1
tx.append(list(T.columns) + ["include"])
for i, r in enumerate(T.values.tolist(), 2):
    tx.append(r + [
        f'=IF(AND(C{i}>=Dashboard!$B$3,C{i}<=Dashboard!$D$3,OR(Dashboard!$F$3="All",D{i}=Dashboard!$F$3),'
        f'OR(Dashboard!$H$3="All",E{i}=Dashboard!$H$3),OR(Dashboard!$J$3="All",'
        f'COUNTIFS(Alerts!$A$2:$A${m},A{i},Alerts!$E$2:$E${m},Dashboard!$J$3)>0)),1,0)'])
al.append(list(a.columns) + ["include", "unique"])
for i, r in enumerate(a.values.tolist(), 2):
    al.append(r + [
        f'=IF(AND(COUNTIFS(Transactions!$A$2:$A${n},A{i},Transactions!$I$2:$I${n},1)>0,'
        f'OR(Dashboard!$J$3="All",E{i}=Dashboard!$J$3)),1,0)',
        f'=IF(AND(J{i}=1,COUNTIFS($A$1:A{i},A{i},$J$1:J{i},1)=1),1,0)'])

def rng(col): return f"Transactions!${col}$2:${col}${n}"
inc = rng("I") + ",1"
bold = Font(bold=True); shade = PatternFill("solid", fgColor="FFF2CC")
d["A1"] = "Banking Transaction Monitoring"; d["A1"].font = Font(bold=True, size=16)
d["A2"] = "Choose filters in the yellow cells. Alerts require investigation and are not proof of fraud."
dates = sorted(T.transaction_date.unique())
lists = {"B": dates, "D": dates, "F": ["All"] + sorted(acc.branch_name.unique()),
         "H": ["All"] + sorted(T.transaction_mode.unique()), "J": ["All", "Low", "Medium", "High"]}
for label, cell in zip(["From", "To", "Branch", "Mode", "Risk"], "ACEGI"):
    d[f"{cell}3"] = label; d[f"{cell}3"].font = bold
for k, (col, vals) in enumerate(lists.items()):
    letter = "RSTUV"[k]
    for i, v in enumerate(vals, 1): d[f"{letter}{i}"] = str(v)
    d.column_dimensions[letter].hidden = True
    dv = DataValidation(type="list", formula1=f"${letter}$1:${letter}${len(vals)}"); d.add_data_validation(dv); dv.add(f"{col}3")
    d[f"{col}3"] = str(dates[0] if col == "B" else dates[-1] if col == "D" else "All"); d[f"{col}3"].fill = shade
kpis = [("Transactions", f"=COUNTIFS({inc})"),
        ("Successful debit", f'=SUMIFS({rng("G")},{inc},{rng("F")},"Debit",{rng("H")},"Success")'),
        ("Successful credit", f'=SUMIFS({rng("G")},{inc},{rng("F")},"Credit",{rng("H")},"Success")'),
        ("Failed", f'=COUNTIFS({inc},{rng("H")},"Failed")'),
        ("Suspicious transactions", f"=SUM(Alerts!$K$2:$K${m})"),
        ("Alerts", f"=SUM(Alerts!$J$2:$J${m})")]
for c, (label, f) in zip("ABCDEF", kpis):
    d[f"{c}5"] = label; d[f"{c}5"].font = bold; d[f"{c}6"] = f; d[f"{c}6"].font = Font(size=16)

row = 8
def block(title, keys, formula, cls=BarChart):
    global row
    d[f"A{row}"] = title; d[f"B{row}"] = "Count"; d[f"A{row}"].font = d[f"B{row}"].font = bold
    for i, k in enumerate(keys, row + 1):
        d[f"A{i}"] = k; d[f"B{i}"] = formula(f"A{i}")
    ch = cls(); ch.title = title; ch.legend = None; ch.width, ch.height = 14, 6
    ch.add_data(Reference(d, min_col=2, min_row=row, max_row=row + len(keys)), titles_from_data=True)
    ch.set_categories(Reference(d, min_col=1, min_row=row + 1, max_row=row + len(keys)))
    ch.x_axis.delete = ch.y_axis.delete = False
    d.add_chart(ch, f"D{row}")
    row += max(len(keys) + 3, 14)

by = lambda col: (lambda c: f"=COUNTIFS({inc},{rng(col)},{c})")
block("Daily transactions", [str(x) for x in dates], by("C"), LineChart)
block("Monthly transactions", sorted({str(x)[:7] for x in dates}), lambda c: f'=COUNTIFS({inc},{rng("C")},{c}&"*")')
block("Top 10 accounts", list(T.account_id.value_counts().head(10).index), by("B"))
block("Transaction mode", sorted(T.transaction_mode.unique()), by("E"))
block("Risk category of alerts", ["Low", "Medium", "High"],
      lambda c: f"=COUNTIFS(Alerts!$E$2:$E${m},{c},Alerts!$J$2:$J${m},1)")
block("Branch activity", sorted(acc.branch_name.unique()), by("D"))
for c in "ABCDEFGHIJ": d.column_dimensions[c].width = 24 if c in "AE" else 16
for s in (tx, al):
    for c in "ABCDEFGHIJK": s.column_dimensions[c].width = 18
wb.save("dashboard/banking_dashboard.xlsx")
