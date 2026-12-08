# Canonical Shaping terminology correction — 2026-12-08

Baseline: AERA `13c2b3671eb593a2d7d05a7ca89d4483ae2312b8`. [Direct author lock](AUTHOR_DIRECTIVE.md). Target: `xApologies/AERA`, `main`; MK163 and MK-ULTRA remain unchanged. Working branch: `codex/fireball-terminology-2026-12-08`.

The master CSV already contained no Fireball/Fire Ball occurrence, so it remains byte-identical at 328 entries, SHA-256 `6c26f926c5caaf3bab8dee82891060d2cf200c6741a9f918ff2480c402b07832`. Fire Orb **AERA-S-0034** remains rank 2, Orb, ROB, Locked. Fire Projectile **AERA-S-0035** remains rank 5, Projectile, ROYB, Proposed basins. Every original master field and all unrelated Shapings are preserved.

Removed formal/exclusive Orb alias wording from catalogue README/rules, legacy crosswalk commentary, research dispositions and Resolution prose. The old Binding-supply example now explicitly uses a historical informal nickname. The two cultural/card identity examples now name Fire Orb/Fire Projectile. Generic negative examples and biological comparisons remain valid colloquial prose and are unchanged. [Complete occurrence audit](OCCURRENCE_AUDIT.json).

GR-085 is now INACTIVE_HISTORY. Its exact four original source fields, nested r06 evidence and prior reading block are retained in [the supersession record](GR_085_SUPERSESSION.json) and original provenance. Its current candidate block is removed; no replacement name or exclusive Orb/Projectile mapping is invented. All other 133 research rows and the complete 96 predecessor records are unchanged. Current counts: 134 retained source records; 121 active reading entries, including 73 candidate entries; 75 candidate/proposal dispositions, 8 inactive history entries, 5 alias/existing-operation dispositions, 34 selected concepts and 12 reviewed concepts. Historical r07 reports retain their release-time counts.

The [terminology owner](../../L1/SHAPINGS/TERMINOLOGY.md) explicitly forbids Fireball/Fire Ball as a formal name, architecture, catalogue alias or independent ability. Either nickname may describe either distinct canonical Shaping in informal prose. No ID, rank, basin assignment, mathematical specification or unrelated narrative is changed. All prior source/provenance bytes are preserved except the append-only current decision ledger.

[Validation](VALIDATION.json) checks exact master preservation, current aliases, the single research-record supersession, unchanged unrelated content, links, external-repository boundaries and change scope. [Changed files](EXPECTED_CHANGES.json). The frozen r07 release validator's prior counts and exact scope remain historical; this focused validator governs the later correction. The existing current catalogue validator is also run unchanged. The user explicitly authorizes commit and push after validation; publication is reported only after independent remote SHA verification.

## Modified existing files

- `AGENTS.md`
- `L1/INTERFACES/05_BINDING_CARD_BASIN_SUPPLY_AND_CSR.md`
- `L1/RESOLUTION.md`
- `L1/SHAPINGS/CATALOGUE_RULES.md`
- `L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv`
- `L1/SHAPINGS/README.md`
- `L1/SHAPINGS/RESEARCH/ALIASES_AND_DISPOSITIONS.csv`
- `L1/SHAPINGS/RESEARCH/ALIASES_AND_DISPOSITIONS.md`
- `L1/SHAPINGS/RESEARCH/CANDIDATE_RESEARCH.md`
- `L1/SHAPINGS/RESEARCH/COUNT_RECONCILIATION.json`
- `L1/SHAPINGS/RESEARCH/README.md`
- `L1/SHAPINGS/RESEARCH/WORKING_REGISTER_R07.json`
- `L2/CULTURE_AND_GAMES.md`
- `L2/GENESIS_TECHNOLOGY.md`
- `provenance/DECISION_LEDGER.md`

New files are the terminology owner and this scoped audit directory; the exact list is in `EXPECTED_CHANGES.json`.

## Validation result

PASS: 3,145 existing catalogue checks and 1,707 focused integration checks; all 110 inspected authored links resolve. Independent semantic review agrees. The master contains zero Fireball/Fire Ball occurrences, and no active research name or formal alias remains. Exactly 15 existing files are modified, 10 files are added, and none are deleted. The 10 additions are the terminology owner and scoped directive/audit/validation evidence.
