# AERA catalogue replacement — integration 2026-12-05

Target: `https://github.com/xApologies/AERA`, branch `main`. Initial clean HEAD and freshly fetched remote both `dfdc85142fa673691bcb8a93f38d9f5a8e44eb3b`. The user supplied AERA_Catalogue_Replacement_2026-12-05.zip and requested execution of its root executable. Its instructions apply to AERA only; quoted historical instructions remain source data.

## Integration

The sole active master now contains the exact supplied 328 records (218 Individual,106 Summon,4 Prime), replacing 1,245 old rows. Five source files are preserved under `sources/`. Archive SHA-256 `a3fa60025a5e5e2e0c436bbe8113c9a34b2241896e53e142c5f51d8132a9d774`; installed CSV SHA-256 `6c26f926c5caaf3bab8dee82891060d2cf200c6741a9f918ff2480c402b07832`. The old CSV remains in the baseline commit, SHA-256 `4e7d13925b024f679aca369a08a8ca2b064b4794cde3654431e28bee531edab3`. See [INTEGRITY.json](INTEGRITY.json). This archive contains no publisher manifest; all five entries have locally computed hashes and ZIP CRC verification.

Native specialization owners, catalogue descriptions, interfaces and navigation are reconciled. Fifteen supported mappings include explicit Fire Orb/Shield supersessions, compatible functions and three Prime identity-only mappings. The remaining 1,230 IDs are explicitly retired without an invented equivalent. Historical references and original pricing survive; neither old recipes nor character-specific reductions are restored. New basin defaults, curated variants and proposed Prime repertoires retain their status. Four protected standard configurations validate. Resolution and unrelated framework/story history are unchanged.

## Validation and limitations

The [current catalogue validator](validate_catalogue.py) checks 3,151 source, schema, rank, basin, architecture, repertoire and prohibition assertions against the active CSV. [Results](INDEPENDENT_CATALOGUE_VALIDATION.json). The [integration validator](validate_integration.py) checks source bytes, prior blobs, crosswalk, complete rules preservation, links, protected owners and expected changed paths; [results](VALIDATION.json). Independent semantic review supplements structural checks. [Reverse semantic audit](REVERSE_SEMANTIC_AUDIT.md).

There is no general application/test suite or live old-schema consumer in this documentation repository. The existing upstream-reconciliation package validator is rerun on a temporary reconstructed **historical** payload recovered from its original Git blobs; this tests preservation, not the new schema. The chromatic-denizens validator is frozen to a 2026 release's exact file scope and payload hashes; its general link-check routine is reused for current checks, while its obsolete release assertions are not applied to the new authorized changes. Neither old validator is edited. [Historical test result](HISTORICAL_TEST_RESULT.json).

The dependency crawl covers tracked AERA text/CSV/structured references, including retired catalogue internal references. It does not rewrite binary originals or external repositories. [Reference inventory and dispositions](HISTORICAL_REFERENCES.json); [complete crosswalk](../../L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv). No new active unresolved ID is promoted as a valid row. Source-only historical references without equivalents remain intentionally unresolved.

## Remaining OPEN matters

No blocking internal catalogue conflict was found. [Authority and OPEN owner](../../L1/SHAPINGS/AUTHORITY_AND_OPEN.md) retains provisional basin colors, metal classifications/material compatibility, Magma Shard/Ring/Wave, Spatial Lock, Coherence/Decoherence Prime repertoires, summon supply/costs, Dragon third specialization, native Chirality enforcement/composite Resonance legality and the unselected relationship between new ranks and historical pricing. Proposals are current working defaults, not fabricated historical author decisions.

## Publication boundary

Only the files in [EXPECTED_CHANGES.json](EXPECTED_CHANGES.json) are staged. Both constitutions, L0, protected Resolution, original source history, visuals and narrative examples are preserved. `_inbox` and temporary test reconstruction are excluded; MK163, MK-ULTRA and all other repositories are unchanged. A normal non-force push follows successful staged validation. The actual final commit and fresh remote SHA are reported after execution; this document does not claim its own future commit identifier.
