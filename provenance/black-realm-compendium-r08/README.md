# AERA Black Realm compendium r08 — integration evidence

The author requested the accumulated r08 integration into xApologies/AERA. The [execution source](sources/Executable.md) and [author decisions](sources/AUTHOR_DECISIONS_r08.md) govern its stated scope; historical chat/document instructions remain source evidence where superseded.

- [Integration result](INTEGRATION_REPORT.md)
- [Reverse semantic audit](REVERSE_SEMANTIC_AUDIT.md)
- [Unresolved dependencies](OPEN_ITEMS.md)
- [Source map for all 92 package members](SOURCE_MAP.json), [pinned baseline audit](BASELINE_AUDIT.json) and [read-only repositories](READ_ONLY_REPOSITORIES.json)
- [Supplied package validation](PACKAGE_VALIDATION.json), [integrated repository validation](VALIDATION.json) and [current release validator](validate.py)
- [Reviewed changed-file scope](EXPECTED_CHANGES.json)

All 49 new r08 files are preserved byte-for-byte under `sources/`. The 43 `Baseline_r07/` members are mapped to the identical existing r07 originals, including prior ZIPs, documents and biological records. They are not copied again. Source-map paths are relative to the repository root. To run the supplied package validator, materialize every mapped file under its `package_path` in a temporary directory; the current release validator does this automatically. Original package links and logical JSON selectors retain their original paths; use the source map for local recovery. Source snapshots are pinned historical comparisons, not alternate active owners.

Run `python provenance/black-realm-compendium-r08/validate.py --repo .` for the current release gate; use `--staged` to check index bytes. Historical validators remain unchanged and describe their pinned releases, not the 371-row catalogue.
