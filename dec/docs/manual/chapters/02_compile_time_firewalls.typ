#import "/typst/lib/aod_schema.typ": *

= Self-Hosted Firewalls and Fail-Closed Negative Controls <sec:firewalls>

#aod-paragraph("Setup.")
Ontology separation and exact-arithmetic hygiene are enforced by five independent self-hosted firewalls
running natively as static libc-free `stage2` ELF64 executables (#mainappendix("main:app:closure-role-separation"),
#mainappendix("main:app:path-complexity-quarantine")):
1. *6-Hook `dec_audit strict_num` & `pure_math` Static Firewalls:* every `.dec` file in `dec/`
   ---including `dec/src/dec.dec`, `dec/jit/*.dec`, `dec/stdlib/*.dec`, `dec/engine/*.dec`, `dec/examples/selfhost/*.dec`,
   `dec/tools/*.dec`, `dec/examples/manual/*.dec`, and `dec/examples/manual/negative_controls/*.dec` (`54` files
   total: `47` positive + `7` `nc01..nc07` negative controls)---passes all six hooks of `dec/tools/dec_audit.dec`
   (`strict_num`: spine presence, zero floats / zero imperative keywords, balanced cycle delimiters, zero non-`num`
   primitive tokens `bool`, `true`, `false`, `bytes`, `str`, `b"`, `trit`, `t1`, `trit_ratio`, `int`, `ratio`, `b8`,
   `b64`, `addr8`, `float`, `00_8`, zero tab indentation, and declared crossing count) with FIPS 180-4 SHA-256
   attestation; in addition, all seven mathematical stdlib modules (`q4`, `wavelet`, `support`, `chamber`, `markov`,
   `cluster_sadar`, `cyclotomic`) pass `pure_math` (`0` `aod::sys` and `0` `dec::stdlib::text` imports).
2. *2-to-1 `0_H` / `0_D`, Strict `{0, 1}` Indicator, & Compile-Time Grammar Firewalls:* `stage2` rejects malformed
   constant/enum declarations, constant type mismatches, and duplicate arm parameter names (`dec dup(x: num, x: num)`)
   at compile time, and traps every invalid runtime operation on the structural hinge `0_H`, duon zero `0_D`,
   non-`{0, 1}` indicator conditions (`not 2`, `assert 2`, `select(0_H, 1, 0)`), fractional floor-division,
   fractional indexing, or out-of-bounds `BigNum` indexing fail-closed (`exec_status != 0`).
3. *Zero Observer Back-Reaction Firewall:* passive concentric shell sensors in `dec/stdlib/chamber.dec` read
   immutable `ChamberState` values without mutating carrier state, verified by exact BigTrit state-digest
   identity across `0`, `1`, `2`, and `4` observers (`0` drift).
4. *`Q_ext` Quarantine and `HoldGate` Provenance Firewall:* external SI constants (`DELTA_NU_CS = 9192631770`,
   Hellwig 1970 Protium maser, Wineland & Ramsey 1972 H-referenced Deuterium maser, CMS/ATLAS LHC targets, and
   NIST-F2 budgets) stay strictly downstream in explicit one-way comparison sinks (#mainequation("main:eq:m3-observation-map"),
   #mainequation("main:eq:m3-conditional-si-anchor"), #mainequation("main:eq:m3-cs133-tau-interface")). Untranscribed
   Tritium hyperfine measurements remain behind `HoldGate::HoldPrimarySource`, uncalibrated spin-multiplet
   mappings behind `HoldGate::HoldSpinMultiplet`, and Solar O0 benchmarks behind `HoldGate::SolarO0Separate`.
5. *Canonical Formatting & Zero-Raster Document Firewall:* `dec_fmt check` enforces idempotent canonical source
   formatting across all `54` `.dec` files; `dec_manual_verify` and `dec_audit_pdf` enforce zero embedded rasters
   (no Typst raster image calls across all `16` Manual `.typ` files, zero `/Subtype /Image` XObjects, `pdfimages -list == 0`) and byte-identical
   deterministic Typst `0.15.1` PDF builds.

#aod-paragraph("Derivation.")
All `21` inline `stage2` core compile-time and runtime negative controls (`17` runtime traps + `4` compile-time
grammar/type/duplicate-parameter rejections), all `7` repository negative controls under
`dec/examples/manual/negative_controls/nc01..nc07.dec`, and all `31` `cluster_sadar` / `chamber` / `vec_cluster_heavy`
walk, shorthand, fusion, sensor, and trace-replay controls (`59` total) are compiled and executed live by
`dec/tools/dec_manual_verify.dec` (#tabref("tab:negative-controls")). Every control MUST fail closed (`exec_status != 0`
at compile time for the `4` compiler rejections and at runtime after clean compilation for the `55` execution traps);
any zero exit code immediately fails `dec_manual_verify` and aborts CI.

#figure(
  kind: table,
  caption: [Self-hosted `stage2` fail-closed negative control matrix (`59` controls: `21 + 7 + 31`) verified live by `dec/tools/dec_manual_verify.dec`.],
  block(width: 100%)[
    #set text(size: 8.2pt)
    #show raw: set text(size: 8.2pt)
    #set par(justify: false)
    #table(
      columns: (31%, 8%, 61%),
      align: (left, center, left),
      table.header(toprule, [*Control Group*], [*Count*], [*Fail-Closed Conditions Verified Live on `stage2` ELF64*], midrule),
      [Inline `0_H`, `0_D`, Fractional & `{0,1}` Indicator Traps], [`10`], [`1 / 0_H`, `1 / 0_D`, `1 + 0_H`, `0_H < 1`, `(1 / 2) // 1`, `xs[1 / 2]`, `xs[0_H]`, `not 2`, `assert 2`, and `select(0_H, 1, 0)` all trap with `exec_status != 0`.],
      [Inline `BigNum` ($3^(50)$) Spill Traps], [`7`], [`(1 / b) // 1`, `b / 0_D`, `b / 0_H`, `b + 0_H`, `b < 0_H`, `xs[b]` out-of-bounds, and `b % 0` all trap across multi-limb `BigNum` values.],
      [Compile-Time Grammar, Type & Duplicate-Param Traps], [`4`], [Trailing `const` tokens (`const C: num = 3 + 4 )`), `const` type mismatch (`const C: [num] = 5`), trailing `enum` variant tokens (`A B`), and duplicate parameter names within an arm (`dec dup(x: num, x: num) -> num`) all fail compilation nonzero.],
      [Repository `nc01..nc07` Fixtures], [`7`], [`nc01` (`1 / 0_H`), `nc02` (`1 / 0_D`), `nc03` (odd `Yro` $C_7$ claimed seated), `nc04` (reversed moving-boundary sweep sign), `nc05` (origin $j = 0$ counted as beat), `nc06` (`SeatedDuad` dropping `0_H` hinge), and `nc07` (off-resonant `1:2` up-kick mismatch).],
      [`cluster_sadar`, `chamber` & Replay Traps], [`31`], [Open-duon missing `0_D`, off-resonant reflect on resonant down-kick, mismatched walk pre-history / `q_sadar`, under-3-tick or unclosed sensor windows, fractional bip/crossing/`cs_gcd` inputs, broken `was_inside` continuity, unreflected or double-hinge-reverted loops claimed closed, forged `has_observed_after`, adjacent period-4 `BipVisit` cuts, `coord0` shorthand grammar/Yro/leading-zero violations, endothermic or unwitnessed fusion lift claims, closing-boundary sensor entry/exit bip claims, and `0_D` dwell advancing `leg_stage` in `vec_cluster_heavy`.],
      bottomrule,
    )
  ],
)<tab:negative-controls>

#aod-paragraph("Falsification.")
If any negative control in #tabref("tab:negative-controls") exits with status `0`, or if any `.dec` source file
introduces a floating-point literal, non-`num` primitive token, math-module I/O import, or formatting drift,
`dec_manual_verify`, `dec_audit`, or `dec_fmt` terminates nonzero inside `.github/workflows/build.yml`:

```dec
# Example from dec/examples/manual/negative_controls/nc07_display_quarantine_leak.dec
use dec::stdlib::cluster_sadar:
    eval_up_kick

dec main() -> num:
    let _bad = eval_up_kick(1, 2, 1 / 10, 1, 6, 1) # MUST fail: 1/10 != 3/4
    0
```
