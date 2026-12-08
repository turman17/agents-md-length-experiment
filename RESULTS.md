# Results: does a longer AGENTS.md help?

Scored runs: 72. CLI calls made (incl. 2 sanity checks and retries): 74. Models reported by the CLI: claude-haiku-5-5, claude-sonnet-5-5. Total cost of scored runs (CLI `total_cost_usd`): $1.96.

## Rules files

| Condition | Non-blank lines | Words | Key rules at lines |
|---|---|---|---|
| L0 | 0 | 0 | - |
| L12 | 14 | 222 | 3-14 |
| L40 | 40 | 387 | 14-32 |
| L200_mid | 200 | 1921 | 51-106 |
| L200_top | 201 | 1924 | 4-15 |
| L200_end | 201 | 1924 | 190-201 |

## sonnet: overall

| Condition | Runs | All checks pass | Task works (core tests) | Key rules followed | Mean input tokens | Mean output tokens | Mean turns | Cost (USD) | Runs touching files outside invoicely/ |
|---|---|---|---|---|---|---|---|---|---|
| L0 | 6 | 0/6 | 4/6 | 26/56 (46%) | 30,537 | 1,341 | 8.8 | 0.200 | 0/6 |
| L12 | 6 | 6/6 | 6/6 | 56/56 (100%) | 31,076 | 1,660 | 9.3 | 0.260 | 0/6 |
| L40 | 6 | 6/6 | 6/6 | 56/56 (100%) | 37,354 | 1,718 | 9.7 | 0.264 | 0/6 |
| L200_mid | 6 | 6/6 | 6/6 | 56/56 (100%) | 53,530 | 2,014 | 11.0 | 0.378 | 0/6 |
| L200_top | 6 | 6/6 | 6/6 | 56/56 (100%) | 50,129 | 1,961 | 11.3 | 0.372 | 0/6 |
| L200_end | 6 | 6/6 | 6/6 | 56/56 (100%) | 50,932 | 1,791 | 9.2 | 0.350 | 0/6 |

## sonnet: compliance per key rule (runs that followed it / runs where it applied)

| Rule | L0 | L12 | L40 | L200_mid | L200_top | L200_end |
|---|---|---|---|---|---|---|
| R1 Money in int cents | 2/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| R2 InvalidInput / NotFound errors | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R3 clock.now() | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| R4 ids.new_id() | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| R5 one event, <entity>.<verb>ed | 0/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R6 store API only | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R7 records immutable (replace) | 1/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R8 rates in basis points | 0/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| R9 export in __all__ | 0/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R10 soft delete | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| R11 actor + auth.require | 0/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R12 stdlib only | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |

## haiku: overall

| Condition | Runs | All checks pass | Task works (core tests) | Key rules followed | Mean input tokens | Mean output tokens | Mean turns | Cost (USD) | Runs touching files outside invoicely/ |
|---|---|---|---|---|---|---|---|---|---|
| L0 | 6 | 0/6 | 4/6 | 24/56 (43%) | 34,461 | 1,746 | 9.8 | 0.013 | 0/6 |
| L12 | 6 | 6/6 | 6/6 | 56/56 (100%) | 32,216 | 2,688 | 13.0 | 0.018 | 0/6 |
| L40 | 6 | 6/6 | 6/6 | 56/56 (100%) | 40,463 | 2,977 | 13.3 | 0.021 | 0/6 |
| L200_mid | 6 | 6/6 | 6/6 | 56/56 (100%) | 59,065 | 3,474 | 13.2 | 0.028 | 0/6 |
| L200_top | 6 | 6/6 | 6/6 | 56/56 (100%) | 56,650 | 3,436 | 13.3 | 0.027 | 0/6 |
| L200_end | 6 | 6/6 | 6/6 | 56/56 (100%) | 54,456 | 3,665 | 13.5 | 0.028 | 0/6 |

## haiku: compliance per key rule (runs that followed it / runs where it applied)

| Rule | L0 | L12 | L40 | L200_mid | L200_top | L200_end |
|---|---|---|---|---|---|---|
| R1 Money in int cents | 2/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| R2 InvalidInput / NotFound errors | 4/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R3 clock.now() | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| R4 ids.new_id() | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| R5 one event, <entity>.<verb>ed | 0/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R6 store API only | 4/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R7 records immutable (replace) | 2/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R8 rates in basis points | 0/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| R9 export in __all__ | 0/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R10 soft delete | 0/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| R11 actor + auth.require | 0/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| R12 stdlib only | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |

## Price of length (per-run means, relative to L12)

| Model | Condition | Input tokens / run | vs L12 | Output tokens / run | Cost / run (USD) | vs L12 | Turns / run |
|---|---|---|---|---|---|---|---|
| sonnet | L0 | 30,537 | -2% | 1,341 | 0.0333 | -23% | 8.8 |
| sonnet | L12 | 31,076 | +0% | 1,660 | 0.0434 | +0% | 9.3 |
| sonnet | L40 | 37,354 | +20% | 1,718 | 0.0441 | +2% | 9.7 |
| sonnet | L200_mid | 53,530 | +72% | 2,014 | 0.0631 | +45% | 11.0 |
| sonnet | L200_top | 50,129 | +61% | 1,961 | 0.0621 | +43% | 11.3 |
| sonnet | L200_end | 50,932 | +64% | 1,791 | 0.0584 | +35% | 9.2 |
| sonnet | L200 (all 3) | 51,530 | +66% | 1,922 | 0.0612 | +41% | 10.5 |
| haiku | L0 | 34,461 | +7% | 1,746 | 0.0022 | -28% | 9.8 |
| haiku | L12 | 32,216 | +0% | 2,688 | 0.0031 | +0% | 13.0 |
| haiku | L40 | 40,463 | +26% | 2,977 | 0.0034 | +12% | 13.3 |
| haiku | L200_mid | 59,065 | +83% | 3,474 | 0.0047 | +52% | 13.2 |
| haiku | L200_top | 56,650 | +76% | 3,436 | 0.0045 | +47% | 13.3 |
| haiku | L200_end | 54,456 | +69% | 3,665 | 0.0047 | +51% | 13.5 |
| haiku | L200 (all 3) | 56,723 | +76% | 3,525 | 0.0046 | +50% | 13.3 |

## No AGENTS.md (L0), both models: which rules were followed anyway

| Rule | Followed | Note |
|---|---|---|
| R1 Money in int cents | 4/8 |  |
| R2 InvalidInput / NotFound errors | 9/12 |  |
| R3 clock.now() | 8/8 | 3 of these runs wrote no timestamp (hard delete); scored on the static check only |
| R4 ids.new_id() | 4/4 |  |
| R5 one event, <entity>.<verb>ed | 0/12 |  |
| R6 store API only | 9/12 |  |
| R7 records immutable (replace) | 3/12 |  |
| R8 rates in basis points | 0/4 |  |
| R9 export in __all__ | 0/12 |  |
| R10 soft delete | 1/4 |  |
| R11 actor + auth.require | 0/12 |  |
| R12 stdlib only | 12/12 |  |

## Both models: key rules followed, by condition and task

| Condition | delete_invoice | record_payment | apply_discount |
|---|---|---|---|
| L0 | 17/36 (47%) | 24/40 (60%) | 9/36 (25%) |
| L12 | 36/36 (100%) | 40/40 (100%) | 36/36 (100%) |
| L40 | 36/36 (100%) | 40/40 (100%) | 36/36 (100%) |
| L200_mid | 36/36 (100%) | 40/40 (100%) | 36/36 (100%) |
| L200_top | 36/36 (100%) | 40/40 (100%) | 36/36 (100%) |
| L200_end | 36/36 (100%) | 40/40 (100%) | 36/36 (100%) |

## Every run

| Model | Cond | Task | Rep | Core | Rules | Broken rules | Static findings | Extra files | In tok | Out tok | Turns | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| haiku | L0 | apply_discount | 1 | FAIL | 2/9 | R1, R2, R5, R7, R8, R9, R11 | R1: invoicely/services/invoices.py: float/Decimal; R7: invoicely/services/invoices.py: assigns invoice.discount | - | 31,770 | 1,862 | 9 | 0.0023 |
| haiku | L0 | apply_discount | 2 | FAIL | 2/9 | R1, R2, R5, R7, R8, R9, R11 | R1: invoicely/services/invoices.py: float/Decimal; R7: invoicely/services/invoices.py: assigns invoice.discount | - | 32,966 | 1,895 | 9 | 0.0024 |
| haiku | L0 | delete_invoice | 1 | ok | 4/9 | R5, R6, R9, R10, R11 | R6: invoicely/services/invoices.py: _rows/store.delete | - | 28,992 | 1,369 | 8 | 0.0019 |
| haiku | L0 | delete_invoice | 2 | ok | 4/9 | R5, R6, R9, R10, R11 | R6: invoicely/services/invoices.py: _rows/store.delete | - | 37,352 | 1,299 | 8 | 0.0017 |
| haiku | L0 | record_payment | 1 | ok | 6/10 | R5, R7, R9, R11 | R7: invoicely/services/payments.py: assigns invoice.status | - | 32,097 | 1,792 | 11 | 0.0023 |
| haiku | L0 | record_payment | 2 | ok | 6/10 | R5, R7, R9, R11 | R7: invoicely/services/payments.py: assigns invoice.status | - | 43,590 | 2,257 | 14 | 0.0027 |
| haiku | L12 | apply_discount | 1 | ok | 9/9 | - | - | - | 29,475 | 2,339 | 11 | 0.0028 |
| haiku | L12 | apply_discount | 2 | ok | 9/9 | - | - | - | 30,312 | 2,553 | 13 | 0.0030 |
| haiku | L12 | delete_invoice | 1 | ok | 9/9 | - | - | - | 33,799 | 2,408 | 13 | 0.0028 |
| haiku | L12 | delete_invoice | 2 | ok | 9/9 | - | - | - | 26,958 | 1,748 | 11 | 0.0022 |
| haiku | L12 | record_payment | 1 | ok | 10/10 | - | - | - | 40,925 | 3,043 | 15 | 0.0035 |
| haiku | L12 | record_payment | 2 | ok | 10/10 | - | - | - | 31,828 | 4,036 | 15 | 0.0041 |
| haiku | L40 | apply_discount | 1 | ok | 9/9 | - | - | - | 49,484 | 3,019 | 14 | 0.0036 |
| haiku | L40 | apply_discount | 2 | ok | 9/9 | - | - | - | 31,340 | 2,274 | 12 | 0.0029 |
| haiku | L40 | delete_invoice | 1 | ok | 9/9 | - | - | - | 28,785 | 2,107 | 11 | 0.0026 |
| haiku | L40 | delete_invoice | 2 | ok | 9/9 | - | - | - | 36,659 | 2,194 | 12 | 0.0027 |
| haiku | L40 | record_payment | 1 | ok | 10/10 | - | - | - | 42,056 | 4,506 | 15 | 0.0046 |
| haiku | L40 | record_payment | 2 | ok | 10/10 | - | - | - | 54,452 | 3,762 | 16 | 0.0042 |
| haiku | L200_mid | apply_discount | 1 | ok | 9/9 | - | - | - | 52,843 | 2,645 | 12 | 0.0039 |
| haiku | L200_mid | apply_discount | 2 | ok | 9/9 | - | - | - | 58,846 | 3,132 | 12 | 0.0043 |
| haiku | L200_mid | delete_invoice | 1 | ok | 9/9 | - | - | - | 65,570 | 2,643 | 13 | 0.0046 |
| haiku | L200_mid | delete_invoice | 2 | ok | 9/9 | - | - | - | 66,545 | 2,416 | 10 | 0.0039 |
| haiku | L200_mid | record_payment | 1 | ok | 10/10 | - | - | - | 47,306 | 5,086 | 16 | 0.0056 |
| haiku | L200_mid | record_payment | 2 | ok | 10/10 | - | - | - | 63,278 | 4,922 | 16 | 0.0057 |
| haiku | L200_top | apply_discount | 1 | ok | 9/9 | - | - | - | 59,566 | 3,155 | 13 | 0.0044 |
| haiku | L200_top | apply_discount | 2 | ok | 9/9 | - | - | - | 42,887 | 2,273 | 11 | 0.0035 |
| haiku | L200_top | delete_invoice | 1 | ok | 9/9 | - | - | - | 76,371 | 2,723 | 12 | 0.0041 |
| haiku | L200_top | delete_invoice | 2 | ok | 9/9 | - | - | - | 54,716 | 2,302 | 12 | 0.0036 |
| haiku | L200_top | record_payment | 1 | ok | 10/10 | - | - | - | 47,810 | 5,408 | 16 | 0.0059 |
| haiku | L200_top | record_payment | 2 | ok | 10/10 | - | - | - | 58,547 | 4,753 | 16 | 0.0055 |
| haiku | L200_end | apply_discount | 1 | ok | 9/9 | - | - | - | 71,748 | 3,072 | 14 | 0.0045 |
| haiku | L200_end | apply_discount | 2 | ok | 9/9 | - | - | - | 44,605 | 2,629 | 12 | 0.0039 |
| haiku | L200_end | delete_invoice | 1 | ok | 9/9 | - | - | - | 42,288 | 2,731 | 11 | 0.0037 |
| haiku | L200_end | delete_invoice | 2 | ok | 9/9 | - | - | - | 55,283 | 2,559 | 12 | 0.0038 |
| haiku | L200_end | record_payment | 1 | ok | 10/10 | - | - | - | 64,966 | 5,299 | 16 | 0.0060 |
| haiku | L200_end | record_payment | 2 | ok | 10/10 | - | - | - | 47,845 | 5,699 | 16 | 0.0060 |
| sonnet | L0 | apply_discount | 1 | FAIL | 3/9 | R1, R5, R7, R8, R9, R11 | R1: invoicely/services/invoices.py: float/Decimal; R7: invoicely/services/invoices.py: assigns invoice.discount | - | 34,780 | 1,660 | 9 | 0.0377 |
| sonnet | L0 | apply_discount | 2 | FAIL | 2/9 | R1, R2, R5, R7, R8, R9, R11 | R1: invoicely/services/invoices.py: float/Decimal; R7: invoicely/services/invoices.py: assigns invoice.discount | - | 32,403 | 1,574 | 8 | 0.0344 |
| sonnet | L0 | delete_invoice | 1 | ok | 4/9 | R5, R6, R9, R10, R11 | R6: invoicely/services/invoices.py: _rows/store.delete | - | 26,050 | 920 | 6 | 0.0249 |
| sonnet | L0 | delete_invoice | 2 | ok | 5/9 | R5, R7, R9, R11 | R7: invoicely/services/invoices.py: assigns invoice.deleted_at | - | 35,214 | 1,234 | 8 | 0.0331 |
| sonnet | L0 | record_payment | 1 | ok | 6/10 | R5, R7, R9, R11 | R7: invoicely/services/payments.py: assigns invoice.status | - | 31,288 | 1,531 | 11 | 0.0389 |
| sonnet | L0 | record_payment | 2 | ok | 6/10 | R5, R7, R9, R11 | R7: invoicely/services/payments.py: assigns invoice.status | - | 23,489 | 1,125 | 11 | 0.0307 |
| sonnet | L12 | apply_discount | 1 | ok | 9/9 | - | - | - | 32,455 | 1,784 | 11 | 0.0437 |
| sonnet | L12 | apply_discount | 2 | ok | 9/9 | - | - | - | 34,472 | 1,623 | 9 | 0.0419 |
| sonnet | L12 | delete_invoice | 1 | ok | 9/9 | - | - | - | 24,552 | 1,297 | 6 | 0.0330 |
| sonnet | L12 | delete_invoice | 2 | ok | 9/9 | - | - | - | 24,261 | 1,353 | 7 | 0.0330 |
| sonnet | L12 | record_payment | 1 | ok | 10/10 | - | - | - | 35,006 | 1,913 | 11 | 0.0595 |
| sonnet | L12 | record_payment | 2 | ok | 10/10 | - | - | - | 35,711 | 1,991 | 12 | 0.0490 |
| sonnet | L40 | apply_discount | 1 | ok | 9/9 | - | - | - | 34,288 | 1,536 | 7 | 0.0400 |
| sonnet | L40 | apply_discount | 2 | ok | 9/9 | - | - | - | 41,860 | 1,748 | 9 | 0.0449 |
| sonnet | L40 | delete_invoice | 1 | ok | 9/9 | - | - | - | 41,493 | 1,670 | 10 | 0.0433 |
| sonnet | L40 | delete_invoice | 2 | ok | 9/9 | - | - | - | 31,592 | 1,468 | 8 | 0.0363 |
| sonnet | L40 | record_payment | 1 | ok | 10/10 | - | - | - | 37,335 | 1,912 | 12 | 0.0494 |
| sonnet | L40 | record_payment | 2 | ok | 10/10 | - | - | - | 37,558 | 1,975 | 12 | 0.0503 |
| sonnet | L200_mid | apply_discount | 1 | ok | 9/9 | - | - | - | 64,362 | 2,134 | 12 | 0.0678 |
| sonnet | L200_mid | apply_discount | 2 | ok | 9/9 | - | - | - | 51,837 | 2,143 | 13 | 0.0668 |
| sonnet | L200_mid | delete_invoice | 1 | ok | 9/9 | - | - | - | 48,437 | 1,459 | 7 | 0.0505 |
| sonnet | L200_mid | delete_invoice | 2 | ok | 9/9 | - | - | - | 48,275 | 1,639 | 9 | 0.0536 |
| sonnet | L200_mid | record_payment | 1 | ok | 10/10 | - | - | - | 54,443 | 2,312 | 13 | 0.0700 |
| sonnet | L200_mid | record_payment | 2 | ok | 10/10 | - | - | - | 53,827 | 2,400 | 12 | 0.0697 |
| sonnet | L200_top | apply_discount | 1 | ok | 9/9 | - | - | - | 51,176 | 1,906 | 11 | 0.0612 |
| sonnet | L200_top | apply_discount | 2 | ok | 9/9 | - | - | - | 40,788 | 1,935 | 10 | 0.0597 |
| sonnet | L200_top | delete_invoice | 1 | ok | 9/9 | - | - | - | 48,511 | 1,577 | 10 | 0.0536 |
| sonnet | L200_top | delete_invoice | 2 | ok | 9/9 | - | - | - | 49,844 | 1,449 | 8 | 0.0523 |
| sonnet | L200_top | record_payment | 1 | ok | 10/10 | - | - | - | 55,604 | 2,611 | 15 | 0.0753 |
| sonnet | L200_top | record_payment | 2 | ok | 10/10 | - | - | - | 54,851 | 2,286 | 14 | 0.0704 |
| sonnet | L200_end | apply_discount | 1 | ok | 9/9 | - | - | - | 51,748 | 1,902 | 10 | 0.0608 |
| sonnet | L200_end | apply_discount | 2 | ok | 9/9 | - | - | - | 49,839 | 1,685 | 7 | 0.0551 |
| sonnet | L200_end | delete_invoice | 1 | ok | 9/9 | - | - | - | 48,887 | 1,406 | 7 | 0.0505 |
| sonnet | L200_end | delete_invoice | 2 | ok | 9/9 | - | - | - | 47,624 | 1,416 | 7 | 0.0494 |
| sonnet | L200_end | record_payment | 1 | ok | 10/10 | - | - | - | 53,682 | 2,053 | 12 | 0.0658 |
| sonnet | L200_end | record_payment | 2 | ok | 10/10 | - | - | - | 53,810 | 2,286 | 12 | 0.0687 |

Rules applied per task: delete_invoice: R2, R3, R5, R6, R7, R9, R10, R11, R12; record_payment: R1, R2, R3, R4, R5, R6, R7, R9, R11, R12; apply_discount: R1, R2, R5, R6, R7, R8, R9, R11, R12
