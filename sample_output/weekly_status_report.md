# Weekly PMO Status Report — 08 Dec 2026

## Executive summary (rule-based)

As of 2026-12-08: 1 project(s) Green, 1 Amber, 1 Red. ERP Migration is the main concern (SPI 0.69, 2 overdue task(s), 1 blocked). Most overdue item: Build integration layer in ERP Migration (13d, owner Meera). 3 high-severity dependency issue(s), e.g. Predecessor E3 (Build integration layer) is 13d overdue. Top risk: Legacy data quality worse than expected (ERP Migration, score 20); mitigation: Add a cleansing sprint before dry run 2. Next milestone: Security review (Customer Portal) due 2026-12-12. Recommended actions: hold a recovery review for Red projects; unblock predecessor tasks before starting dependents; confirm owners for every overdue item.

## Portfolio health

| project | status | actual_pct | planned_pct | spi | overdue_tasks | blocked | high_risks |
|---|---|---|---|---|---|---|---|
| ERP Migration | 🔴 Red | 42.9 | 61.9 | 0.69 | 2 | 1 | 1 |
| Customer Portal | 🟠 Amber | 57.9 | 64.2 | 0.9 | 1 | 0 | 1 |
| Data Platform | 🟢 Green | 54.3 | 56.1 | 0.97 | 0 | 0 | 0 |

## Overdue tasks

| project | task_id | task | owner | due_date | days_overdue | status |
|---|---|---|---|---|---|---|
| ERP Migration | E3 | Build integration layer | Meera | 2026-11-25 | 13 | In Progress |
| Customer Portal | C2 | Frontend build | Ishaan | 2026-11-30 | 8 | In Progress |
| ERP Migration | E4 | Migration dry run 1 | Ravi | 2026-12-01 | 7 | Blocked |

## Dependency issues

| project | task_id | task | severity | issue |
|---|---|---|---|---|
| ERP Migration | E4 | Migration dry run 1 | High | Predecessor E3 (Build integration layer) is 13d overdue |
| ERP Migration | E5 | User acceptance testing | High | Predecessor E4 (Migration dry run 1) is blocked |
| Customer Portal | C5 | Beta release | High | Predecessor C2 (Frontend build) is 8d overdue |
| Customer Portal | C5 | Beta release | Medium | Started while predecessor C4 is only 40% done |

## Top risks (open)

| project | description | score | rating | owner | status | mitigation |
|---|---|---|---|---|---|---|
| ERP Migration | Legacy data quality worse than expected | 20 | High | Ravi | Mitigating | Add a cleansing sprint before dry run 2 |
| Customer Portal | Security review finds critical issues | 15 | High | Vikram | Open | Pre-scan with automated tooling |
| ERP Migration | Integration vendor delivers late | 12 | Medium | Meera | Open | Escalate through executive sponsor |
| ERP Migration | Go-live clashes with fiscal year-end freeze | 9 | Medium | Asha | Open | Agree freeze exception with Finance |
| Data Platform | Cloud cost overrun | 9 | Medium | Rohit | Mitigating | Budget alerts and quarterly review |
| Customer Portal | Launch plan depends on beta feedback | 6 | Low | Neha | Open | Stage launch content in two waves |
| Data Platform | Skills gap in data quality tooling | 6 | Low | Tanvi | Open | Pair with platform team; targeted training |

## Milestones due in the next 14 days

| project | task | owner | due_date | status |
|---|---|---|---|---|
| Customer Portal | Security review | Vikram | 2026-12-12 | In Progress |
| Customer Portal | Beta release | Ishaan | 2026-12-18 | In Progress |

_SPI = actual progress ÷ planned progress. Risk score = probability × impact (High ≥ 15)._
