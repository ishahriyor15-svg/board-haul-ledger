# Proposal: Duty-free haul calculator for board-haul-ledger
Author: Shaxriyor Islamov
Project: board-haul-ledger (MIT), issue #1

## Problem
Buyers ordering tabletop games and parcels internationally struggle to track total cost, currency conversion, and duty-free limits across items and shipping. Manual spreadsheets often miss edge cases or cause unexpected customs overages.

## Objective (SMART)
By December 25, 2026, deliver a tested CLI haul calculator (`ledger.py`) linked to a GitHub issue, with README setup/usage docs and at least 5 passing `pytest` tests in a single pull request.

## Scope
- IN: `ledger.py` CLI & calculation logic, `PROPOSAL.md`, `LICENSE` (MIT), `README.md` with runnable example, 5+ `pytest` tests.
- OUT: Web UI, live exchange-rate API scraping, multi-user accounts, mobile app.

## Milestones
- Dec 7: Choose project & draft proposal
- Dec 11: Proposal approved
- Dec 14: Issue + feature branch + draft PR (A)
- Dec 18: Tests (C) + docs (B) added
- Dec 21: Review written on classmate's PR (D)
- Dec 25: Address feedback & final submission

## Risks & Plan B
- Missing classmate PR for review -> coordinate with instructor/group chat early; keep own PR ready.
- Scope creep (e.g., CSV/JSON export) -> move to follow-up issues (#2, #3) instead of blocking the PR.
