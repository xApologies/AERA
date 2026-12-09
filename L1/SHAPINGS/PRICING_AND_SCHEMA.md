# Catalogue schema and pricing reconciliation

## Current schema

The single active [CSV](SHAPINGS_MASTER.csv) contains **423 named rows**. Its exact fourteen-column order is:

`id,name,discipline,kind,architecture,rank,basin_count,basins,inherent_abilities,notes,status,basin_mode,basin_min,basin_max`

The original eleven columns retain their order; the three mode fields are appended. Use the current [basin parser](basin_schema.py), UTF-8 and a CSV reader with newline handling. Semicolons separate basin and ability lists; count parsed records, not physical lines. Empty architecture remains meaningful for inherited manipulation, Directed mode, flight and summon entries. Original IDs and all unrelated fields remain preserved, but the r10 schema extension and scoped author-required recipe corrections mean the current file is not a byte-identical r09 prefix. Original r09 source artifacts and historical validators remain byte-identical at their pinned scope.

| Field | Current meaning |
|---|---|
| `rank` | Integer 1–5 power/pricing classification; not a basin count. |
| `basin_mode` | Exactly `fixed`, `full-spectrum` or `dynamic`. |
| `basin_count` | Numeric exact count for fixed/full-spectrum rows; literal case-sensitive `Dynamic` for dynamic rows. Never parse every row unconditionally as an integer. |
| `basins` | Ordered distinct R/O/Y/G/B/V names. Fixed: exact required set. Full-spectrum: all six required. Dynamic: all six allowed, not all six necessarily occupied. |
| `basin_min`, `basin_max` | Integer bounds. Fixed: both equal the exact count. Full-spectrum: both 6. Dynamic: 1 and 6. |
| `status`, `notes` | Preserve approved function, rank authority, working assignment, source lineage and the r10 author-required configuration distinctions. |
| `inherent_abilities` | Curated repertoire, not a combinatorial generator; proposed-repertoire annotations remain significant. |

The 423 named rows comprise **408 fixed, 9 full-spectrum and 6 dynamic configurations**. Fixed rows retain their exact required sets and counts. Full-spectrum rows require all six distinct Red, Orange, Yellow, Green, Blue and Violet basins; the five selected Garden/Bloom Individuals and four Primes have this mode. Full-spectrum Individuals are not Primes. Dynamic rows permit any nonempty subset of the same six basins: 1–6 selected basins and 63 possible subsets, including singletons and the full set, excluding the empty set and any seventh basin.

Validation of a dynamic activation uses the selected set: it must be nonempty, distinct and contained within the allowed universe. Singleton and full-six selections are valid. A row's allowed universe and maximum six are not an actual occupancy count. Dynamic Cards exclusively occupy the selected set, subject to existing interface rules; fabrication and controls remain OPEN where unspecified.

There is no `required_basins` JSON array, old rank/color price column, `ordinary_recipe` or `illi_white_legacy_override` in the master schema. Historical 65-column and eleven-column readers must use pinned historical files or migrate to the current parser; unchanged historical validation scripts are not current-schema consumers.

## Architecture extension, source identity and status fields

The twelve Resolution architecture values and sixty numeric-rank descriptions remain unchanged: Botanical, Collective, Precipitation, Pyric, Nebular, Fluidic, Optical, Constructive, Relational, Biological, Morphic and Interference. [Architecture definitions](RESOLUTION/ARCHITECTURES_AND_RANKS.md) govern the **94 Resolution named rows**. Conventional architecture-to-rank rules remain scoped to conventional entries. Genesis River retains Genesis Expression / Field / rank 3, now with dynamic inputs rather than OGBV.

The six dynamic named rows are Genesis Fall, Genesis Motes, Genesis Swarm, Genesis Butterflies, Genesis River and Genesis Veil. Their expressed colors correspond to the selected active basins. Saturation and the retired Moths name inherit the dynamic Butterflies configuration without new rows. This correspondence is scoped to these manifestations, not a universal rule inferred from visual appearance. Genesis Garden, Aegis Garden, Restoration Garden and both Genesis Blooms require all six; Eruption Garden remains the contact-cascade Genesis Garden identity.

**Genesis Swarm (AERA-S-0422)** is an explicit, independently searchable Resolution / Individual / Collective / rank-2 row sharing the existing caster-controlled Motes function and GR-024 provenance with **Genesis Motes (AERA-S-0334)**. No functional difference is invented: 423 named rows represent 422 functional identity groups when this explicit pair is counted once. **Genesis Veil (AERA-S-0423)** is a distinct flowing-curtain operation, with working Resolution / Individual / Fluidic / rank-3 classification and GR-006 River/Plane source relationships; it is not Optical Veiling and is not constrained by the old Plane recipe. Genesis River retains Genesis Expression / Field / rank 3.

All original IDs and ranks remain; AERA-S-0422 and AERA-S-0423 are the two named additions. No new summon, Prime, fivefold rank variant, price field or fatigue quantity is introduced. The [rich Resolution register](RESOLUTION/data/Ranked_Shapings.json) and [completeness owner](COMPLETENESS/README.md) provide full definitions and provenance linked to the sole master. [Named](COMPLETENESS/NAMED_SOURCE_RECONCILIATION.md) and [biological](COMPLETENESS/BIOLOGICAL_CAPABILITY_CROSSWALK.md) crosswalks distinguish source counts, named rows and functional groups. All 97 biological capabilities remain approved; legacy candidate labels remain history. A working classification or recipe is not human availability, manufacture, numerical fatigue or unique mathematical derivation.

Fire Orb and Fire Projectile remain distinct and fixed. Fireball is not a formal name or alias. Family rank descriptions and existing rank locks remain unchanged; the specified r10 input requirements supersede only their affected recipes. Other overlapping applications remain crosswalks, with the explicit Swarm/Motes named pair documented rather than assigned an invented functional difference. [Revised source and integration](../../provenance/chromatic-basin-correction-r10/INTEGRATION_REPORT.md).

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
