# Finite `Q₄` Ternary Boundary and Retained-Memory Worked Check

`q4_ternary_trace.dec` executes the Manual I `TERNARY_STOCHASTICS` worked check on the named reference `manual/data/markov/setups/r05_q4_3d_cubic.json` across the oriented bit-0 half-cube boundary (`b_0(u) = 0`, outward normal `+1` vs reversed normal `-1`) over the four-cut window `0..4`.

## Verified Scope and Controls

1. **Seed-7 raw 4-cut trajectory (`observer_commit_match = 1`):** Runs `dec::stdlib::markov::q4_walker_step` with passive boundary readout enabled and disabled on identical seed `7`, reproducing vertices `[0, 1, 9, 13, 12]`, move axes `[0, 3, 2, 0]`, outward trits `[+1, 0, 0, -1]`, normal-reversed trits `[-1, 0, 0, +1]`, and retained zero-crossing move axes `[3, 2]`.
2. **Exact 4-cut ternary crossing spectra:** Enumerates all `108` non-reversing histories (`432` step crossings), verifying `(24, 324, 84)/432 = (1/18, 3/4, 7/36)` from fixed initial vertex `0`, `(84, 324, 24)/432` under normal reversal (`-1`), and `(108, 648, 108)/864 = (1/8, 3/4, 1/8)` under equal-weight bit-0 preparation symmetrization on `{0, 1}`.
3. **Retained-memory conditioning at cut 2:** Over all `108` histories, cut-2 move axes are uniform `(27, 27, 27, 27)/108`; restricting to the `27` histories with incoming axis `0` yields `(0, 9, 9, 9)/27`, preserving `S_3` symmetry on `{1, 2, 3}` while breaking swaps with axis `0`.
4. **Cut-4 shell comparison:** Verifies exact total variation distance `37/288` between the remembered 5-shell law `(12, 0, 72, 0, 24)/108` (`s_0 = 1/9`) and the unrestricted 4-axis control `(40, 0, 192, 0, 24)/256` (`s_0 = 5/32`).

## Native Compile, Audit, and Independent Reference Cross-Check

```sh
workdir="$(mktemp -d)"
dec run dec/tools/dec_fmt.dec -- check manual/cicode/q4_ternary/q4_ternary_trace.dec
dec run dec/tools/dec_audit.dec -- manual/cicode/q4_ternary/q4_ternary_trace.dec strict_num
dec build -I "$PWD" manual/cicode/q4_ternary/q4_ternary_trace.dec -o "$workdir/q4_ternary_trace"
"$workdir/q4_ternary_trace" | cmp - manual/cicode/q4_ternary/expected.stdout
cargo run --release --manifest-path markov/Cargo.toml --offline -- ternary-boundary --output "$workdir/ternary_ref.json"
```
