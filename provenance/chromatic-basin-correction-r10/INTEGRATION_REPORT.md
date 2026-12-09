# Revised r10 chromatic basin correction — integration report

Integrated into **xApologies/AERA**, branch `main`, against fetched baseline `d8c89eeac26f6f73553c77367f52607a70ef5ef0`. The initial checkout was clean. No earlier r10 integration was present. This is the revised package, whose dynamic decisions supersede earlier r10 mandatory-six wording in their stated scope.

## Actual catalogue result

**423 named rows: 313 Individual, 106 Summon, 4 Prime.** Resolution has **94 named rows**. The explicit Motes/Swarm equivalence yields **422 declared functional groups** overall and 93 within Resolution; this accounting does not prove every other pair is mathematically nonoverlapping.

| Requirement | Rows | Meaning |
| --- | ---: | --- |
| fixed | 408 | Exact existing set and count |
| full-spectrum | 9 | All six R–V basins: five Individuals and four unchanged Primes |
| dynamic | 6 | Any of 63 nonempty subsets of R–V; one through six selected basins |

The nine existing corrections and two additions are exhaustively recorded in [CHANGED_ROWS.json](CHANGED_ROWS.json). Existing IDs, names, functions, disciplines, architectures and ranks are preserved. All original fields of the other 412 rows are unchanged; all 421 gain explicit mode and bounds metadata. The master now has fourteen columns, with `Dynamic` in legacy `basin_count` for dynamic rows. Their `basins` field is an allowed universe, not fixed occupancy.

Dynamic: Genesis Fall, Motes, Butterflies, River, Swarm and Veil. Mandatory full spectrum: Genesis Garden, Aegis Garden, Restoration Garden, Genesis Bloom and Genesis Bloom — Eruption, plus the unchanged four Primes. Swarm is `AERA-S-0422`, Resolution / Individual / Collective / rank 2, sharing Motes' definition and GR-024 provenance. Veil is `AERA-S-0423`, Resolution / Individual / Fluidic / rank 3 working classification, preserving GR-006's flowing curtain and River/Plane relationships. Existing `Veiling` (`AERA-S-0340`, the optical operation) remains unchanged. River retains Genesis Expression / Field / rank 3.

## Current owners and source reconciliation

Updated the active master, 94 Resolution rich records and views, stable-ID-keyed basin assignments, the 50-record r09 operation view, current named and biological crosswalks, research registers, interface guidance, schema guidance, indexes and reader. The 134 named sources now reconcile as 71 canonical, 25 applications, 12 modifiers, nine aliases, seven rejected, eight explicitly deferred and two non-Shaping systems. GR-024 remains one source with two explicit destinations; GR-006 becomes Veil. Saturation and retired Moths inherit dynamic Butterflies; Eruption Garden inherits full-spectrum Genesis Garden. No rows were invented for these applications or aliases.

The [related audit](RELATED_MANIFESTATION_AUDIT.md) records changed and unchanged decisions with source evidence. Neither an evocative name nor an old recipe comparison establishes automatic spectrum inheritance. [Reverse semantic audit](REVERSE_SEMANTIC_AUDIT.md) records preservation and scoped supersession.

## Provenance and validation

Both supplied files are preserved byte-for-byte under [sources](sources/Executable.md). [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json) records archive SHA-256, original member sizes/hashes and passed ZIP CRC. The archive supplied no manifest or validator; the current [acceptance validator](validate.py) implements the explicit acceptance requirements. All earlier provenance and historical validators remain unchanged. Constitution sections A–H, architecture progression data, legacy IDs and magical-identity data are preserved.

[VALIDATION.json](VALIDATION.json) records the acceptance outcome: master identities and functions, every dynamic subset, invalid/empty/seventh inputs, mandatory full-spectrum requirements, current consumer consistency, source preservation, links, scope and read-only external repositories. The same gate is run against staged bytes before commit. Historical validators remain release-pinned rather than rewritten for the new schema.

## Remaining limits and delivery

No unresolved canon conflict blocks this correction. [OPEN_ITEMS.md](OPEN_ITEMS.md) preserves working classification and engineering limits, existing deferrals and unrelated dependencies. No new mathematical proof, fatigue quantity, price, manufacture permission or human-casting availability is asserted. Fireball remains an informal nickname only; standalone Chirality restrictions remain. MK163 and MK-ULTRA are unchanged.

Publication uses the containing Git commit, a normal push to `origin/main`, then a fresh fetch and independent GitHub commit lookup. The final delivery response reports the actual remote SHA; this pre-publication report does not assert that a push has already succeeded.
