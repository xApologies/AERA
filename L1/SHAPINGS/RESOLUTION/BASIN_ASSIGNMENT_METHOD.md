# Current basin requirements — revised r10

The current Resolution dataset has **94 named rows** with stable-ID assignment keys and explicit mode/minimum/maximum fields. All original functions, ranks and twelve architecture progressions remain. The retained r08 methodology below is historical design rationale where the revised r10 instruction supersedes a recipe. It is not an active requirement that every Individual use two to five basins.

## Current schema and scoped requirements

- **fixed:** `basin_count` is the integer number of distinct required names; minimum and maximum equal that count.
- **full-spectrum:** all six R–V names are mandatory, and count/minimum/maximum are six. The five specified Individual rows are not Primes. Four existing Primes retain their full-spectrum requirements and all old metadata.
- **dynamic:** `basin_count` is the explicit string `Dynamic`; `basins` lists the allowed R–V universe; minimum is one and maximum six. Any nonempty subset is allowed, including every singleton and the full set. Selected active basins determine expressed colors and Card occupancy under existing interface rules.

The source requires full-spectrum Genesis Bloom, Eruption Bloom, Genesis Garden, Aegis Garden and Restoration Garden. Fall, Motes, Swarm, Butterflies, River and Veil are dynamic. The related source audit supports no other mode changes. Saturation and retired Moths follow Butterflies; Eruption Garden follows Genesis Garden without additional rows. Both Orbits, Constellation, Arbor, Fountain, Rain, Cascade, Cultivation, Collective and Migration retain their existing fixed recipes. Comparisons to a prior Fall/Motes/Garden recipe do not themselves prove spectrum inheritance. No new energy law, engineered reduction, automatic human ability or architecture-wide rule follows.

[Exact author instruction](../../../provenance/chromatic-basin-correction-r10/sources/Executable.md) · [Required changes](../../../provenance/chromatic-basin-correction-r10/sources/changes.csv) · [Related audit](../../../provenance/chromatic-basin-correction-r10/RELATED_MANIFESTATION_AUDIT.md).

`Basin_Assignments.json` is keyed by master ID, with original source IDs inside. Motes and Swarm both retain GR-024; the 134-source universe is not enlarged by a new source identifier. Historical r09 assignments and all old validators remain immutable in provenance.

---

# Historical r08 assignment method — retained rationale, superseded recipes labeled

## What is assigned

Every accepted independent Shaping in this update has a concrete working basin configuration: a list drawn from **Red, Orange, Yellow, Green, Blue and Violet**, together with its actual basin count. There are **43 assignments**, matching the 43 independent accepted entries in the r08 disposition audit. Aliases, modifiers and unapproved candidates do not create additional independent recipes.

For the historical r08 revision, the listed set was the proposed required active-basin configuration of the stated ordinary realization. Use the current mode fields above for present requirements. It is suitable for the master catalogue's existing `basins`, `basin_count` and `status` fields. The status is **Proposed basins**, the status already used by most current standard entries. These are complete working assignments rather than empty placeholders. They are open to deliberate later revision; they are not claimed to be the only physically or mathematically admissible implementations.

The existence and selected function of an approved Shaping remain canonical. The proposed status qualifies its newly chosen basin configuration; it does not send the accepted ability back into a research-only catalogue. The author's latest request explicitly authorizes making these assignments now.

## Source of the assignments

The checked source is `xApologies/AERA` at commit `c03277066d8a202c9fd2edeb6d6f20915c43e7d1`. The [master catalogue](https://github.com/xApologies/AERA/blob/c03277066d8a202c9fd2edeb6d6f20915c43e7d1/L1/SHAPINGS/SHAPINGS_MASTER.csv) supplies existing configurations and their source statuses. The [catalogue rules](https://github.com/xApologies/AERA/blob/c03277066d8a202c9fd2edeb6d6f20915c43e7d1/L1/SHAPINGS/CATALOGUE_RULES.md) establish the separation between rank, basin count, interface quality and energy draw, and the normal two-to-five-basin scope. The [operations definitions](https://github.com/xApologies/AERA/blob/c03277066d8a202c9fd2edeb6d6f20915c43e7d1/L1/OPERATIONS.md) distinguish the six chromatic energy structures from operational domains.

The sources do **not** provide a general algorithm that derives a unique basin set from a spell description or from one of the twelve Resolution architecture names. This update therefore makes explicit editorial configuration choices. Each assignment records the current catalogue IDs used as precedents, the exact source configuration of each precedent, and the reason for the choice.

Those precedents guide comparison of organized nodes, maintained volumes, restraints, restoration, connected structures and other relevant behavior. They do not establish that two spells with similar outcomes have the same operator. For example, using a Coherence configuration as a precedent for Renewal does not make Resolution healing identical to Orange Coherence. Giving a moving optical reflection a configuration comparable to Genesis Link does not create a traversable dimensional connection.

## What a color in a recipe means

A basin name specifies an energy organization. It is not a miniature spell-school label. This document does not invent rules such as Red always means heat, Blue means cold, Green means healing, or Violet means targeting. An authored function can require a basin combination even when its appearance, realm association or native species would suggest a different color to a reader.

Resolution is associated with the Green Realm in the selected world realization; that does not impose Green on every Resolution recipe. White and Black are not extra personal basins. The r08 method treated Fall as a four-basin working configuration. That historical recipe is superseded: revised r10 makes Fall dynamic 1–6, with expressed colors corresponding to selected basins. The six-basin range is allowed, not compulsory. No equilibrium reference decimals or Neon-state values are recalculated by this update.

## Rank and basin count stay separate

The user's numerical ranks describe the selected Shaping's overall architectural and functional sophistication. A rank increase does not automatically add a basin. A new behavior does not automatically require a unique recipe. Different Shapings can share a set and still require different manifold structures, knowledge and execution.

The existing protected examples illustrate the separation: Genesis Beam is rank 5 with Yellow and Green; Genesis Shield is rank 4 with Orange, Yellow, Green and Blue. These exact source rows are preserved. The new list similarly includes two-, three-, four- and five-basin configurations at differing ranks. Its count distribution is 4 entries with two basins, 13 with three, 17 with four and 9 with five.

### Reflection Shield

Genesis Shield is currently **rank 4**, with the locked set **Orange, Yellow, Green and Blue**. Reflection Shield is assigned **rank 5**, implementing the author's instruction that absorption plus reflection should rank above the baseline Shield. It retains **the same four-basin configuration** as the working recipe. The additional organization lies in the manifold's selected absorption-and-return behavior; another basin is not added merely because its rank increased.

The protected Shield row remains unchanged. Reflection Shield is a separate catalogue entry under Resolution's Interference architecture, consolidated from the accepted Genesis Reflection direction. Its return geometry and limits remain matters for implementation; assigning a recipe does not make reflection universal or infallible.

## Comparison is not a composition law

Some new configurations can be described as the set union of two useful current precedents. Others reuse one existing set, and others select a nearby configuration. All are recorded as deliberate choices for the new realization. **There is no universal rule that composite functions require the union of all component recipes.** Such a rule would overcount basins, imply unsupported prerequisites and confuse functional comparison with a proved construction.

The same restraint applies to adding a basin: when the proposed set contains an additional color compared with a simpler precedent, the reason is the chosen overall configuration. This document does not assign that color a newly invented universal role.

## Historical r08 schema and current migration

The historical r08 assignment data used the then-current eleven-column schema: semicolon-separated basin names in Red-to-Violet order, integer `basin_count`, and `status=Proposed basins`. Revised r10 extends the master to fourteen fields with `basin_mode`, `basin_min` and `basin_max`; its current rules above supersede that fixed-only convention for selected entries. Put approval of the function, source IDs, the rank authority and the working-assignment qualification in the detailed register and the master notes. Preserve the four existing locked basin sets and all other pre-existing catalogue recipes.

The basin configuration is not a Card manufacturing schematic. It does not decide human availability, native mastery, cost, prices, throughput, numerical fatigue, concurrent use or the anatomy of a natural organism. A Shaping can exist as a Green Realm or Black-portal phenomenon while its human reproduction remains unknown. Ordinary interface rules, existing energy-source distinctions and explicitly retained restrictions remain in force.

The r08 register does not claim mathematical closure, a universal minimal set or an exhaustive set of alternate recipes. Those unresolved implementation questions are carried in each assignment's note so later research can refine the recipe without losing the approved function or the author's selected rank.

## Source-package validation record

The assignment file was checked against the independent r08 disposition audit: all 43 accepted source IDs have exactly one assignment, no other source ID was assigned a recipe, all basin names are valid and ordered, each name is unique within its set, and every count is between two and five. Each referenced catalogue ID exists in the pinned source, and its stored source rank, basin list and status were copied from that catalogue. Reflection Shield uses the exact locked Shield set.


## Current catalogue navigation

[Full ranked definitions and rationale](RANKED_SHAPINGS.md) · [All 94 current detailed basin assignments](data/Basin_Assignments.json) · [Current master](../SHAPINGS_MASTER.csv) · [Repository integration and validation](../../../provenance/black-realm-compendium-r08/INTEGRATION_REPORT.md). Source-package checks above describe the supplied preparation record; current repository checks are recorded separately.
