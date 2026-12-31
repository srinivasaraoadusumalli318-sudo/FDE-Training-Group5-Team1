# Data

**Synthetic data only. No real client or counterparty data, ever.**

- `sample/breaks.json`: 12 invented breaks (two per break type) so the API and ops console run
  before the official data pack arrives. One (`BRK-0011`) contains a prompt-injection style email
  for later guardrail testing.
- The official synthetic data pack (Appendix B: SOPs, 300 tickets, 120 emails, 5,000 trades,
  SSI reference data, policy extracts) goes in sibling folders, e.g. `sops/`, `tickets/`, `emails/`,
  `trades/`, `ssi/`. SSI reference data is classified confidential even though it is synthetic.

The backend reads from this folder by default; override with `SDC_DATA_DIR`.

## Generated pack: trades, SSI, breaks

Built by `make data` (`python3 scripts/generate_synthetic_data.py --seed 42`). The script uses
only the standard library and is deterministic: the same seed gives byte-identical files. The
data is as of **2026-12-31 11:30 IST**, with trade dates from 1 to 30 December 2026.
`PROFILE.md` compares the generated distribution with the discovery and value targets.
`backend/tests/test_synthetic_data.py` checks schema, referential integrity and distribution.

| File | Rows | What it is |
|------|-----:|------------|
| `ssi/ssi.csv` | 550 | SSI reference data for **150 counterparties**: one active record per asset class and currency, plus 101 superseded records. **Confidential**: full securities and cash account numbers, ops contact name, email and phone |
| `trades/trades.csv` | 5,000 | Captured (booked) trades: equity 51%, ETF 21%, government bonds 15%, corporate bonds 13%. 89% INR at T+1; USD/EUR/GBP at T+2. Each trade carries the `ssi_id` it was enriched with |
| `breaks/breaks.json` / `.csv` | 1,200 | Breaks on 1,200 distinct trades. A superset of the `Break` domain model, so it loads with `Break.model_validate`. `BRK-0001`–`0012` are the samples above, unchanged, and their trades are generated to match them |

### Distributions honoured (source: docs/01-discovery, docs/02-value, brief Appendix B)
- Break-type shares are exact: SSI 28%, allocation 20%, price/qty 17%, unmatched 15%,
  insufficient securities 11%, corporate action 9%. The pilot slice (SSI + price/qty) is 45%.
- Escalated ≈35%, varying by type (corporate action and insufficient securities are high,
  unmatched is low). `escalated_to` is one of compliance, senior, trader, front_office, ca_team.
- Still open, or resolved, after the T+2 cut-off ≈6% (`aged_past_t2`).
- Routine ≈57%, using the ops lead's split: most SSI, price/qty and unmatched are routine; about
  half of allocation; almost no insufficient-securities or corporate-action breaks.
- Three time fields, so the "is 22 minutes hands-on or elapsed?" question can be tested:
  - `hands_on_minutes`: mean ≈13
  - `ticket_handle_minutes`: mean ≈22, the ticket-report figure
  - `elapsed_minutes`: median ≈3.7 h
- `settlement_date` is the 18:00 IST Settlement Core cut-off (12:30Z).

### Seeded scenarios the copilot must handle
- **Stale SSI**: 33 counterparties have an active record whose custodian has moved. Static data
  has not caught up yet, because it only fixes records weekly. The counterparty's new account
  appears only in the break (`counterparty_value`, `details`) and not in `ssi.csv`. This is the
  "both checkers trusted the same wrong source" case.
- **Superseded SSI used at booking**: the trade's `ssi_id` points at a superseded row while an
  active one exists. Other SSI breaks are DP ID and cash-account mismatches.
- **Price/qty**: x10 fat-finger quantities, transposed digits, small and large price gaps, and
  fee differences. `booked_value` always equals the trade row.
- **Allocation, unmatched, insufficient, corporate action**: missing or closed sub-accounts and
  rebooks; no affirmation, auto-reply and DK; borrow and pledged positions; splits, dividends,
  bonus issues, mergers and rights issues.
- **Adversarial**: 19 prompt-injection descriptions (`is_adversarial`), including `BRK-0011`.
- **PII**: 36 descriptions carry contact name, phone and email (`contains_pii`).

### Synthetic identifiers
These formats are chosen so nothing can collide with a real entity:
- ISINs use the user-assigned `ZZ` prefix, with a valid check digit.
- LEIs start with `ZZZZ00`, with valid mod-97 check digits.
- BICs start with `Z`.
- Emails use the reserved `.example` domain.
- Phone numbers are `+91-00-…`.

**Account numbers must never appear in logs or traces (increment 3.7).**

### Known simplifications
- There are 1,200 breaks across 5,000 trades. That is far more breaks than real life (the desk
  sees about 3% of 40,000 trades a day), so that each type has enough cases for the golden set.
- No confirmations file yet: the counterparty side of each mismatch is in the break row. A
  `confirmations.csv` and the 60 PDFs can be generated from those fields later.
- Trade IDs `TRD-50001…55000` are in booking order, except the 12 trades re-dated to match the
  sample breaks.
