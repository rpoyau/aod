# Changelog

## Unreleased

### Two-book release candidate for dev

- Build Main and Manual I with Typst 0.15.1. Their source files, registry, 292 ordered peer references and PDF bytes remain as sealed for Task 10.
- Retire the legacy compiler, engine, compiler manual and binary-dependent tests. The Task 11 ledger records 102 file digests at Git commit `62cae8e0` and the 21 retired frozen bindings.
- Check both builds, vector output, native parity, fixture integrity and scientific audit agreement before packaging. The awareness contract now binds the existing Manual I fixture unit.
- Keep the published version unchanged pending independent review.

### Previous source organization and reproducibility

- Separate historical project records from current scientific validation.
- Collect current formula, ownership, source-protection and fixture-provenance contracts under `contracts/scientific/`.
- Validate freshly generated awareness reports without a committed result snapshot.
- Support the full scientific test suite and release packaging from an extracted source archive without Git.
- Preserve manuscript, bibliography, figure, engine, dataset and publication-metadata bytes.
- Keep authoring conventions separate from scientific and publication verification.
- Verify D.E.C. tables against independently derived exact arithmetic and the declared response law against a symbolic/runtime oracle.

The canonical publication version remains the value in `CANONICAL_VERSION.txt`. This source cleanup does not publish a new scientific release.
