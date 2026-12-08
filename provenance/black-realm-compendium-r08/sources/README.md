# AERA Black Realm Compendium — accumulated r08

**Ready for the next AERA Codex update.** This package contains the complete prior r07 material plus the adopted Resolution architecture system, rank progression, individual ranks and energy-basin assignments.

## Read first

1. [Executable.md](Executable.md) — the repository-integration instructions.
2. [Author decisions](AUTHOR_DECISIONS_r08.md) — what is approved, what this update supersedes and how assignment authority is recorded.
3. [Resolution architectures and rank progression](RESOLUTION_ARCHITECTURES_AND_RANKS.md) — all twelve families and all sixty descriptions.
4. [Ranked Shapings](RANKED_SHAPINGS_r08.md) — all 43 accepted independent abilities, functions, ranks, basin sets and reasons.
5. [Basin assignment method](BASIN_ASSIGNMENT_METHOD.md) — concrete working recipes informed by current catalogue precedents.

## Package scope

| Content | Count or result |
|---|---:|
| Resolution architectures | 12 |
| Progression descriptions | 60 |
| Accepted independent Shapings added | 43 |
| Original r07 records accounted for | 134 |
| Original r07 files preserved unchanged | 43 |
| Verified existing master | 328 |
| Expected master after supplied additions | 371 |
| Resulting Individual / Summon / Prime rows | 261 / 106 / 4 |

The additions use proposed IDs **AERA-S-0329–AERA-S-0371** against commit `c03277066d8a202c9fd2edeb6d6f20915c43e7d1`. Codex must reconcile any newer upstream additions rather than overwrite them. Existing master rows are unchanged in the preview. New basin sets are marked **Proposed basins**, while the existence and selected functions of the accepted abilities remain authoritative. Numeric ranks 1–5 are the only rank names.

## Data and integration

- [Master additions](Data/Master_Catalogue_Additions_r08.csv) and [complete master preview](Data/SHAPINGS_MASTER_preview.csv).
- [Detailed ranked JSON](Data/Ranked_Shapings_r08.json) and [CSV](Data/Ranked_Shapings_r08.csv).
- [Architecture data](Data/Resolution_Architecture_Progressions_r08.json) and [CSV](Data/Resolution_Architecture_Progressions_r08.csv).
- [Full source-disposition ledger](Source_Dispositions_r08.md), [JSON](Data/Source_Dispositions_r08.json) and [source-to-master crosswalk](Data/Source_to_Master_Crosswalk_r08.csv).
- [Repository integration map](Repository_Integration_Map.md), [source verification](SOURCE_REGISTER.md) and [counts](Data/CATALOGUE_COUNTS_r08.json).
- [Changes in r08](CHANGELOG_r08.md) and [later unapproved name queue](Post_r07_Candidate_Queue.md).

The prior framework, flora/fauna, magical identities, earlier compendia and supplied source material are under `Baseline_r07/`. All source bytes were preserved. Pinned AERA source snapshots are under `Source_Snapshots/AERA/`; these are dated evidence, not competing active instructions.

## Validate

Run `python validate_package.py .` from this package directory. The validator checks payload hashes, baseline preservation, the master prefix, IDs/counts, all twelve architecture progressions, all 43 basin configurations, protected ranks, source crosswalks and relevant terminology. [VALIDATION.json](VALIDATION.json) records the build-time result. It does not claim to have run repository integration checks.

This package is for **AERA**. Preparing it has not modified or pushed AERA, MK163 or MK-ULTRA. The next step is to give Codex the ZIP and `Executable.md`.
