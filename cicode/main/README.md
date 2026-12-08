# Canonical Main CICode Declarations (`cicode/main/`)

`relational_cadence.ci` defines the canonical Main relational-cadence declaration `aod.main.cadence_ratio` (`version 1`), bound directly to `typst/sections/06_wave_state_relational_time.typ` (`eq:coupling-trace`, `eq:wavelet-overlap-dedup`, `eq:cadence-ratio`, `eq:wavelet-reference-timing`).

## Checked Signature and Open Roles

- **Semantic ID:** `aod.main.cadence_ratio` (`version 1`)
- **Declaration SHA-256:** `ecfa278a6b40717014dd172db7a2d135a9780517d1634687eda81a6921bbba88`
- **Action signature:** `evaluate_cadence compared_lineage relative_to reference_lineage at boundary over window with bound_contacts under profile -> cadence_outcome`
- **Open roles:** `compared_lineage`, `reference_lineage`, `boundary`, `window`, `bound_contacts`, `compared_returns`, `reference_returns`, `profile`

## Export and Consumer Verification

```sh
cicode declare-export cicode/main/relational_cadence.ci > cicode/main/relational_cadence.declaration.json
cicode check --strict manual/cicode/cadence/cadence_import.ci
```

Downstream manuals (Manual I in `manual/cicode/cadence/cadence_import.ci` and Manual II in `rpoyau/aod-manual-volume-2`) import `aod.main.cadence_ratio` by exact `declaration_sha256` and supply concrete return and pair-contact witnesses at application time. Mutating any premise label, source digest, open role, or guard condition invalidates `declaration_sha256` and rejects stale consumer imports.
