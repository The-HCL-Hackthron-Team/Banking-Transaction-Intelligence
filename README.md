# Banking Transaction Intelligence

Transaction monitoring and suspicious activity investigation system. Model Hackathon, Day 02.

**A flagged transaction is an alert that requires investigation. It is not proof of fraud.**

## Team
| Member | Role |
|---|---|
| Anup | Person 1: Python ETL, data quality, rules R01, R03, R06 |
| Harshini | Person 2: MySQL, SQL investigation, rules R05, R07 |
| Naveen Kumar S | Person 3: rules R02, R04, alert consolidation, risk summary, dashboard |

## Workflow
Raw CSV → Python ETL → Cleaned data → MySQL → SQL analysis → Detection → Alert report → Dashboard

## How to run
Run all commands from the project root.

```
pip install -r requirements.txt
python person_1_etl/etl_pipeline.py
mysql --local-infile=1 -u root -p < sql/schema_and_load.sql
mysql -u root -p < person_2_database/r05_r07.sql
python person_3_analytics/detect_person3.py
python dashboard/build_dashboard.py
```

Each file in `sql/` named `q01` to `q15` answers one investigation query. Saved results are in `output/investigation_results/`.

## Folders
| Folder | Contents |
|---|---|
| `data/` | Four source datasets |
| `person_1_etl/` | ETL pipeline |
| `person_2_database/` | SQL, reports, screenshots |
| `person_3_analytics/` | R02, R04 and consolidation |
| `sql/` | Schema, loading and investigation queries |
| `output/` | Cleaned data, exceptions, alerts, risk summary |
| `dashboard/` | Excel dashboard and its builder |
| `docs/` | Incident and question answers |

## Detection rules and thresholds
These are configurable demonstration values, not bank policy.

| Rule | Condition | Risk | Alerts |
|---|---|---|---|
| R01 | Amount above INR 100000 | High | 2 |
| R02 | Same account within 10 minutes; later transaction flagged | Medium | 11 |
| R03 | More than 10 transactions in a day | High | 12 |
| R04 | More than 100 km apart within 30 minutes | High | 0 |
| R05 | Success after at least 3 failures in 24 hours | High | 0 |
| R06 | Inactive or blocked account | High | 2 |
| R07 | Debit above 3 times the account average | Medium | 0 |

R04 uses straight-line distance between approximate city centres. An account's risk is the highest risk among its alerts.

## Results
- 31 source records: 24 valid, 4 invalid, 1 incomplete, 1 exact duplicate, 1 missing account.
- 27 alerts across 17 unique transactions.
- Accounts A001 to A005 are High risk.

## Known limitations
- No rule currently produces a Low risk alert.
- R07 includes the current transaction in its average, so it is not a purely historical baseline.
- The ETL has no restart checkpoint and does not validate customer or branch consistency.
- R02 and R03 count all statuses, including Failed and Pending.
- Harshini's original screenshots and reports may show 23 transactions. The current load has 24.
