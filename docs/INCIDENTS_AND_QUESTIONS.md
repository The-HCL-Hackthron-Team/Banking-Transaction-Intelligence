# Live incidents
1. **Duplicate ID:** exact copies are removed and logged. Same ID with different values is quarantined as a conflict. The primary key blocks duplicates in MySQL.
2. **Missing account:** not deleted. It goes to `missing_account_records.csv` and is counted in the quality report.
3. **Negative amount:** not necessarily invalid, it may be a reversal. We mark it invalid for review until a linked original transaction proves the reversal.
4. **25 transactions in a day:** R03 flags it. R07 and a comparison with the account's usual daily count would add context.
5. **ETL failure:** the current pipeline is rerun from the start and overwrites its outputs, and the load script recreates the tables. For large data we would add batch checkpoints and upserts.
6. **Count mismatch:** compare filters, statuses and date range, then find IDs present in the database but not the dashboard. Here, Excel must be rebuilt after data changes.
7. **Too many High alerts:** R03 marks every transaction of a busy day as High. We would lower it to Medium unless another strong signal exists, and tune with reviewed cases.

# Investigation questions
46. Match on transaction ID and all fields, never on amount and time alone.
47. A reversal should refer to an original transaction with the same account and amount. Otherwise treat the negative value as invalid.
48. `LAG(transaction_timestamp) OVER (PARTITION BY account_id ORDER BY transaction_timestamp)` gives the previous time; flag gaps of 10 minutes or less.
49. `AVG(transaction_amount)` grouped by `account_id`.
50. They give a normal level for each account, so sudden jumps stand out.
51. Order by account and time, then check for failures before a success. See `r05_r07.sql`.
52. Join account status and raise R06.
53. An alert is a signal to check. Fraud is confirmed only after investigation.
54. Read in chunks, bulk load, index, process only new records and keep checkpoints.
55. Reconcile source, cleaned, database and dashboard counts, and check sample alerts by hand.

# Two minute demo
- **Anup:** raw files, ETL, quality report, cleaned data.
- **Harshini:** tables, record counts, queries, R05 and R07.
- **Naveen:** R02 and R04, consolidated report, account risk, dashboard filters.

Naveen's lines: "I check rapid and distant transactions. R02 raised 11 alerts. R04 raised none because no account changed city within 30 minutes. Merged with my teammates' rules we have 27 alerts on 17 transactions. The dashboard filters by date, branch, mode and risk. Every alert requires investigation."
