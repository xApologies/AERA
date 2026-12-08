# Catalogue schema and pricing reconciliation

## Current schema

The single active [CSV](SHAPINGS_MASTER.csv) now contains **421 rows**, preserving the full 371-row r08 master and appending 50 Individual operations. It retains these exact columns: `id,name,discipline,kind,architecture,rank,basin_count,basins,inherent_abilities,notes,status`. Semicolons separate basin and ability lists. Empty architecture remains meaningful for earlier manipulation, Directed mode, flight and summon entries. Use UTF-8 and a CSV reader with newline handling; preserve the exact inherited bytes and line endings rather than rewriting the entire table. Count parsed records, not physical lines.

`rank` is an integer 1–5 power/pricing classification. `basin_count` is the number of distinct chromatic names in `basins`; it is not a rank or energy measure. `status` and `notes` must remain visible to consumers. No `required_basins` JSON array, old rank/color price columns, `ordinary_recipe` or `illi_white_legacy_override` is present in the replacement schema. `inherent_abilities` is a curated repertoire, not a combinatorial generator. Parenthetical proposed-repertoire annotations remain significant.

The dependency audit found no live program using the old 65-column schema. Historical release validators under provenance remain frozen against their own package versions. The current r09 validation covers the cumulative extension; historical consumers can recover their pinned old CSV from Git rather than reading the replacement as though it had the old schema.

## Architecture extension, source identity and status fields

The twelve Resolution architecture values and sixty numeric-rank descriptions remain unchanged: Botanical, Collective, Precipitation, Pyric, Nebular, Fluidic, Optical, Constructive, Relational, Biological, Morphic and Interference. [Architecture definitions](RESOLUTION/ARCHITECTURES_AND_RANKS.md) govern the **92 Resolution rows**. The conventional architecture-to-rank map remains scoped to conventional entries. Genesis River uses Genesis Expression / Field / rank 3 / proposed OGBV rather than being forced into a Green family.

R08 IDs AERA-S-0329–0371 remain untouched. R09 appends AERA-S-0372–0421, with `Proposed basins` and visible source notes. Each new row has one primary architecture, one numeric rank and a complete ordered set of two to five distinct basins; count equals the actual number listed. All prior 371 rows and four six-basin Primes are unchanged. No new master column, summon, Prime, fivefold rank variant, price field or fatigue quantity is introduced.

The [Resolution rich register](RESOLUTION/data/Ranked_Shapings.json) and [completeness owner](COMPLETENESS/README.md) provide definitions and provenance linked to the sole master. [Named](COMPLETENESS/NAMED_SOURCE_RECONCILIATION.md) and [biological](COMPLETENESS/BIOLOGICAL_CAPABILITY_CROSSWALK.md) crosswalks distinguish source records from unique operations. Preserve the authoritative approval of all 97 biological capabilities; legacy candidate strings are source history. A current working classification or recipe is not a claim of human availability, manufacture, numerical fatigue or unique mathematical derivation.

Fire Orb and Fire Projectile remain distinct. Fireball is not a formal name or alias. Existing family rank descriptions and all r08 ranks/recipes remain unchanged. Shared functional applications receive crosswalk links rather than duplicate master identities.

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
