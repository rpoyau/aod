# Manual I Shared Main Cadence Import (`aod.main.cadence_ratio`)

`cadence_import.ci` imports the canonical Main relational-cadence declaration `aod.main.cadence_ratio` (`version 1`) from `cicode/main/relational_cadence.ci` by exact `declaration_sha256` (`ecfa278a6b40717014dd172db7a2d135a9780517d1634687eda81a6921bbba88`) and binds all eight open roles (`compared_lineage`, `reference_lineage`, `boundary`, `window`, `bound_contacts`, `compared_returns`, `reference_returns`, `profile`) onto the pure-`num` fixture adapter `manual_one_cadence_adapter.dec`.

## Fixture Scope and Verified Rows

- **Fixture status:** Authored finite D0 demonstration fixture (`B_12`, lineages `1` and `2`).
- **Ordered event IDs:** Admission origins `100` (lineage `1` at cut `0`, `is_origin=1`) and `200` (lineage `2` at cut `0`, `is_origin=1`), certified reclosures `[101@14, 102@30, 103@50]` and `[201@10, 202@20]`, and paired bound contacts `[7001@8 (rcd 2/3), 7002@16 (rcd 3/4)]`.
- **RC-007 algebra and witness check (`(0, 100]`):** Counts `(3, 2)` yield `3/2` forward (`rcd 5`) and `2/3` swapped (`rcd 7`).
- **Clipped `(0, 20]` window:** Forward `1/2` (`rcd 5`) and reversed `2` (`rcd 7`).
- **Endpoint, deduplication, and partner controls:** Duplicating return ID `101` preserves `3/2`; half-open `(10, 20]` admits right-endpoint return `20` while excluding left-endpoint return `10`; replacing contact `7002` with wrong partner `99` drops distinct bound contacts to `1` (`stage_only`).
- **Four `coupled_wavelet_reference` conformance vectors:** `3/5` (`positive`), `0` (`witnessed_zero` on `(0, 10)`), `stage_only` (`one_delivered_contact`), and `unavailable` (`zero_reference`).

## Native Compile, AOT, and JIT Replay

```sh
workdir="$(mktemp -d)"
cicode check --strict manual/cicode/cadence/cadence_import.ci
cicode compile manual/cicode/cadence/cadence_import.ci --target dec-cadence -o "$workdir/cadence_import.dec"
cmp manual/cicode/cadence/cadence_import.dec "$workdir/cadence_import.dec"
cicode run --backend dec-aot -I "$PWD" manual/cicode/cadence/cadence_import.ci | cmp - manual/cicode/cadence/expected.stdout
cicode jit --target dec-cadence -I "$PWD" --evidence "$workdir/jit_events.jsonl" \
  manual/cicode/cadence/cadence_import.ci | cmp - manual/cicode/cadence/expected.stdout
```
