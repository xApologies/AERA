# Catalogue schema and pricing reconciliation

## Current schema

The single active [CSV](SHAPINGS_MASTER.csv) now contains 371 rows, including 43 accepted r08 Resolution additions, and has these exact columns: `id,name,discipline,kind,architecture,rank,basin_count,basins,inherent_abilities,notes,status`. Semicolons separate basin and ability lists. Empty architecture is meaningful for manipulation, Directed mode, flight and summons; it is not a missing architecture assignment. Use UTF-8 and a CSV reader with newline handling; preserve the author's original 328-row CR/CR/LF source prefix when copying. The appended r08 rows retain their supplied CSV encoding and line endings. Do not split the file by physical line count to count records.

`rank` is an integer 1–5 power/pricing classification. `basin_count` is the number of distinct chromatic names in `basins`; it is not a rank or energy measure. `status` and `notes` must remain visible to consumers. No `required_basins` JSON array, old rank/color price columns, `ordinary_recipe` or `illi_white_legacy_override` is present in the replacement schema. `inherent_abilities` is a curated repertoire, not a combinatorial generator. Parenthetical proposed-repertoire annotations remain significant.

The dependency audit found no live program using the old 65-column schema. Historical release validators under provenance remain frozen against their own package versions. The current r08 validation covers the extension; historical consumers can recover their pinned old CSV from Git rather than reading the replacement as though it had the old schema.

## Resolution architecture extension and status fields

The twelve additional architecture values are Botanical, Collective, Precipitation, Pyric, Nebular, Fluidic, Optical, Constructive, Relational, Biological, Morphic and Interference. Use them for the accepted `Resolution` rows, with one primary family per row. The old conventional architecture-to-rank map remains valid for its own entries; do not apply it as a universal rank rule to these families. [All sixty numeric progression descriptions](RESOLUTION/ARCHITECTURES_AND_RANKS.md) explain the new section.

The 43 additions occupy AERA-S-0329 through AERA-S-0371 without ID remapping. Their master `status` remains `Proposed basins`; their notes and the [rich register](RESOLUTION/data/Ranked_Shapings.json) separately record author-approved function, individual rank authority, basin rationale, exact precedents and engineering limits. A proposed basin configuration does not make the ability unapproved. No extra master columns, fivefold rank variants, summon/Prime rows or inferred recipes are introduced. `rank` and `basin_count` are independent: all additions have ranks 1–5 and two to five ordered distinct basins. The existing four rank-five, six-basin Primes are unchanged.

The rich JSON/CSV are definition/provenance views linked to the sole master, not additional catalogues. Source-ID aliases and applications are reconciled before counting accepted identities. Both existing Fire Orb and Fire Projectile stay distinct; no Fireball formal name or alias is valid. Human reproduction, manufacturing availability, numerical fatigue and energy quantities are not implied by the author-side schema.

## Historical price evidence, not a new price schedule

The old CSV is preserved in [commit dfdc851](https://github.com/xApologies/AERA/blob/dfdc85142fa673691bcb8a93f38d9f5a8e44eb3b/L1/SHAPINGS/SHAPINGS_MASTER.csv), SHA-256 `4e7d13925b024f679aca369a08a8ca2b064b4794cde3654431e28bee531edab3`. All 65 fields, including every original numerical price and its qualifications, remain recoverable. Its five source classes include:

| Historical class | Source Red Card base (eln) | Source Red Binding base (eln) |
|---|---:|---:|
| FOUNDATIONAL | 1700 | 700 |
| COMMON_SPECIALIZATION | 3100 | 1200 |
| ADVANCED | 5700 | 2200 |
| POWERFUL | 11000 | 3700 |
| EXCEPTIONAL | 17000 | 5700 |

Those amounts retain their original economy and status. Red Binding bases were approved in that source; higher-color Binding figures were proposed, and summon Binding prices OPEN. Retaining these figures neither assigns a new price to the replacement rows nor requires every AERA setting to use eln.

The new numerical ranks do not automatically correspond to these five classes or the seven historical Red–White columns. Rank, interface quality, basin count and actual draw are independent. No new rank-to-price multiplier, quality multiplier, basin surcharge, Prime price or character discount is supplied. Future pricing requires an explicit selection. The original source values are unchanged evidence; obsolete mechanisms and rows are not restored to make pricing tables fit.
