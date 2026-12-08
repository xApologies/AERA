# Catalogue schema and pricing reconciliation

## Current schema

The single active [CSV](SHAPINGS_MASTER.csv) has these exact columns: `id,name,discipline,kind,architecture,rank,basin_count,basins,inherent_abilities,notes,status`. Semicolons separate basin and ability lists. Empty architecture is meaningful for manipulation, Directed mode, flight and summons; it is not a missing architecture assignment. Use UTF-8 and a CSV reader with newline handling; preserve the author's original CR/CR/LF source bytes when copying. Do not split the file by physical line count to count records.

`rank` is an integer 1–5 power/pricing classification. `basin_count` is the number of distinct chromatic names in `basins`; it is not a rank or energy measure. `status` and `notes` must remain visible to consumers. No `required_basins` JSON array, old rank/color price columns, `ordinary_recipe` or `illi_white_legacy_override` is present in the replacement schema. `inherent_abilities` is a curated repertoire, not a combinatorial generator. Parenthetical proposed-repertoire annotations remain significant.

The dependency audit found no live program using the old 65-column schema. Historical release validators under provenance remain frozen against their own package versions. A new current validator covers this replacement; historical consumers can recover their pinned old CSV from Git rather than reading the replacement as though it had the old schema.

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
