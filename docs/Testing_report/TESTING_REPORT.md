# Testing Report: Banking Transaction Intelligence

**Test date:** 22 December 2026
**Test script:** [`tests/run_tests.py`](../tests/run_tests.py)

## 1. Summary

| Total | Passed | Failed | Known defects | Skipped |
|---|---|---|---|---|
| 33 | 31 | 0 | 2 | 0 |

The tested rules behave as described for the cases below. Two defects were found (section 5). A *known defect* is a case where the program does not do what the test expects and the cause is understood.

## 2. Scope and method

Each case runs the project's own scripts on a temporary copy of the project, usually with a small crafted `transactions.csv`, and compares the output with an expected value. This covers rules R04, R05 and R07, which raise no alerts on the sample data.

| Area | Cases |
|---|---|
| Data quality | 7 |
| Detection rules R01 to R07 | 16 |
| Consolidation and repeatability | 3 |
| Database constraints | 3 |
| Dashboard totals and filters | 4 |
| **Total** | **33** |

## 3. Environment

| Component | Version |
|---|---|
| Python | 3.13.18 |
| pandas | 3.0.5 |
| openpyxl | 3.1.5 |
| Database | MariaDB 10.11.14 (MySQL-compatible) |
| Spreadsheet engine | LibreOffice 24.2 |

## 4. Test results

| ID | Area | Test case | Expected | Actual | Result |
|---|---|---|---|---|---|
| DQ01 | Data quality | Sample data: valid, invalid, incomplete, duplicate, unknown | [24, 4, 1, 1, 1] | [24, 4, 1, 1, 1] | PASS |
| DQ02 | Data quality | Every source row is accounted for | 31 | 31 | PASS |
| DQ03 | Data quality | Same ID with different values is quarantined | [2, 0] | [2, 0] | PASS |
| DQ04 | Data quality | Zero and negative amounts are invalid | 2 | 2 | PASS |
| DQ05 | Data quality | Mixed case and extra spaces are normalised | 1 | 1 | PASS |
| DQ06 | Data quality | Blank account ID is held back | 1 | 1 | PASS |
| DQ07 | Data quality | Blank-ID rows counted as [incomplete, conflicting duplicate] | [2, 0] | [0, 2] | KNOWN DEFECT |
| R01a | R01 | Exactly 100,000 is not flagged; above it is | ['T2'] | ['T2'] | PASS |
| R02a | R02 | Gap of exactly 10 minutes is flagged | ['T2'] | ['T2'] | PASS |
| R02b | R02 | Gap of 10 min 1 s is not flagged | [] | [] | PASS |
| R02c | R02 | Different accounts are not compared | [] | [] | PASS |
| R03a | R03 | 10 transactions in a day: no alert | 0 | 0 | PASS |
| R03b | R03 | 11 transactions in a day: all flagged | 11 | 11 | PASS |
| R04a | R04 | Bengaluru to Chennai in 20 minutes | ['T2'] | ['T2'] | PASS |
| R04b | R04 | Nearby city (Hosur) is not flagged | [] | [] | PASS |
| R04c | R04 | Distant city after 31 minutes is not flagged | [] | [] | PASS |
| R04d | R04 | Unknown city is reported as not evaluated | True | True | PASS |
| R06a | R06 | Inactive and blocked accounts flagged; active is not | ['T1', 'T2'] | ['T1', 'T2'] | PASS |
| CN01 | Consolidation | No repeated (transaction, rule) pair | 0 | 0 | PASS |
| CN02 | Consolidation | Sample data totals: alerts, unique transactions | [27, 17] | [27, 17] | PASS |
| CN03 | Repeatability | Second run gives an identical alert report | True | True | PASS |
| R05a | R05 | 3 failures then success | ['S1'] | ['S1'] | PASS |
| R05b | R05 | Only 2 failures | [] | [] | PASS |
| R05c | R05 | Failures older than 24 hours | [] | [] | PASS |
| R07a | R07 | Large debit after 4 small debits | ['BIG'] | ['BIG'] | PASS |
| R07b | R07 | Large debit after 2 small debits (100x their average) | ['BIG'] | [] | KNOWN DEFECT |
| DB01 | Database | Duplicate primary key rejected | True | True | PASS |
| DB02 | Database | Unknown account rejected | True | True | PASS |
| DB03 | Database | Negative amount rejected | True | True | PASS |
| UI01 | Dashboard | No filter (transactions, suspicious, alerts) | [24, 17, 27] | [24, 17, 27] | PASS |
| UI02 | Dashboard | Branch = MG Road (transactions, suspicious, alerts) | [17, 12, 22] | [17, 12, 22] | PASS |
| UI03 | Dashboard | Risk = Medium (transactions, suspicious, alerts) | [11, 11, 11] | [11, 11, 11] | PASS |
| UI04 | Dashboard | Mode = NEFT (transactions, suspicious, alerts) | [3, 1, 1] | [3, 1, 1] | PASS |

## 5. Defects

### D1. Blank transaction IDs are reported as conflicting duplicates (DQ07)

- **Severity:** Low. The rows are still excluded from the clean data, but under the wrong category.
- **Cause:** the duplicate check runs before the required-field check, and two empty IDs count as the same ID.
- **Suggested fix:** in `etl_pipeline.py`, apply the duplicate-ID check only to rows that have an ID.

### D2. R07 misses large debits on accounts with little history (R07b)

- **Severity:** High. An unusual debit can pass without an alert.
- **Example:** two debits of 100, then one of 10,000. No alert is raised.
- **Cause:** the average includes the debit being tested. With three or fewer successful debits, no amount can exceed three times that average.
- **Suggested fix:** compute the average from earlier successful debits only.

Neither defect was fixed; the project code is unchanged.

## 6. Not covered

- Performance and large data volumes.
- MySQL 8 itself (MariaDB was used).
- Opening the dashboard in Microsoft Excel, and checking the charts and drop-downs by eye.
- Security and access control.
- R01, R02, R03 and R06 with every transaction type and status combination.

## 7. How to run

```bash
pip install -r requirements.txt
python tests/run_tests.py
```

SQL cases need the `mysql` client; set `MYSQL_CMD` to pass a user and password, for example `MYSQL_CMD="mysql -u root -pYOURPASSWORD"`. On Windows PowerShell use `$env:MYSQL_CMD="mysql -u root -pYOURPASSWORD"`. They create and drop a separate `BTI_Test` database. The dashboard cases need LibreOffice (`soffice` on the PATH). Cases whose tool is missing are reported as `SKIP`.
