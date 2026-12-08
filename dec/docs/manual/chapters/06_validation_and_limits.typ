#import "/typst/lib/aod_schema.typ": *

= Verification Contract, Audit Pipeline, and Declared Limits <sec:validation>

#aod-paragraph("Setup.")
Every artifact across #secref("sec:quickstart"), #secref("sec:types"), #secref("sec:firewalls"),
#secref("sec:stdlib"), #secref("sec:apparatus"), #secref("sec:llvm-learner"), #secref("sec:api-reference"),
and #secref("sec:selfhost-num-api") is verified by an automated, zero-dependency self-hosted toolchain.
`dec/` and the active `manual/` engine carry zero Rust (`crates/` retired) and zero Python (`manual/engine/`
and `manual/scripts/` retired), while standalone `markov/` houses the R06/R08 blinded reference Markov verifier.
The Stage-0 bootstrap crate lives exclusively in the upstream seed repository
`rpoyau/aod-dec`, pinned in `dec/BOOTSTRAP_SEED.json` purely to emit `stage1` from `dec/src/dec.dec`. From
`stage2 == stage3` onward, the compiler (`dec build`, `dec run`, `dec jit`, `dec version`), all three JIT harness
modules (`dec/jit/`), all eleven pure-`num` standard library modules (`dec/stdlib/`), all five
reference-engine modules (`dec/engine/`), all seven self-hosting witnesses (`dec/examples/selfhost/01..07`), all twelve Manual fixtures (`dec/examples/manual/01..12`), and every
verification/audit binary under `dec/tools/` compile directly to standalone static libc-free Linux x86-64 ELF64
executables and execute natively under `.github/workflows/build.yml`.

#figure(
  kind: table,
  caption: [Self-hosted verification matrix separating `dec` bootstrap/engine checks from Typst PDF and scientific provenance gates.],
  block(width: 100%)[
    #set text(size: 8.1pt)
    #show raw: set text(size: 8.1pt)
    #set par(justify: false)
    #table(
      columns: (30%, 13%, 57%),
      align: (left, left, left),
      table.header(toprule, [*Gate*], [*Env.*], [*Enforced Invariants*], midrule),
      [`dec/bootstrap.sh` (`stage1 -> stage2 == stage3`)], [Offline + CI], [Pinned external seed (`rpoyau/aod-dec`) compiles `dec/src/dec.dec` to `stage1`, proves `SHA256(stage2) == SHA256(stage3)`, and verifies static libc-free ELF64 isolation via `ldd`.],
      [`dec-engine` (`dec/engine/cli.dec`)], [Offline + CI], [Sole canonical A$Omega$D reference engine (`--verify-all --verify-vectors --check-zero-float`) verifies all `18` Manual I sectors (`166` data/trace files, including `47` `boundary_sadar` CSVs), all `60/60` golden vectors (`RC-001..RC-052`, `SD-001..SD-008`), and byte-identical deterministic JSON reports.],
      [`dec_fmt check` (`dec/tools/dec_fmt.dec`)], [Offline + CI], [Self-hosted `stage2` canonical formatter checks idempotent formatting across all `54` `.dec` files in `dec/` (`47` positive + `7` `nc01..nc07` across `dec/src/`, `dec/jit/`, `dec/stdlib/`, `dec/engine/`, `dec/examples/`, and `dec/tools/`) plus `manual/cicode/*/*.dec`.],
      [`dec_audit` (`strict_num` & `pure_math`)], [Offline + CI], [Self-hosted 6-hook lexical auditor enforces zero non-`num` primitive tokens (`bool`, `true`, `false`, `bytes`, `str`, `b"`, `trit`, `t1`, `trit_ratio`, `int`, `ratio`, `b8`, `b64`, `addr8`, `float`, `00_8`) across all `54` `.dec` files and `pure_math` across all `7` math stdlib modules.],
      [`dec_docgen check` (`dec_docgen.dec`)], [Offline + CI], [Self-hosted pure-`num` API extractor verifies zero drift for `08_selfhost_num_api.typ` across all `11` `dec/stdlib/*.dec` modules.],
      [`dec_manual_data check` (`dec_manual_data.dec`)], [Offline + CI], [Self-hosted pure-`num` engine executes live opposing `3:3:6` chambers with committed-edge passivity (`trace_on == trace_off`), live $Q_4$ Markov convergence, and live `RC-047..RC-052` cluster SADAR / heavy-metal FRG calculations against `selfhost_num_witnesses.json`.],
      [`dec_manual_verify` (`dec_manual_verify.dec`)], [Offline + CI], [Self-hosted verifier compiles and runs all `7` `dec/examples/selfhost/01..07` witnesses AND all `12` `dec/examples/manual/01..12` fixtures via `stage2`, confirms all `59` negative controls (`21 + 7 + 31`) fail closed, and checks zero rasters across all `16` Manual `.typ` files.],
      [`dec jit` + `dec/jit/*.dec`], [Offline + CI], [Self-hosted in-process Linux x86-64 `mmap`/`mprotect` JIT CLI (`dec jit [-I ROOT] [--evidence PATH] FILE [-- ARG ...]`), multi-call handle reuse (`harness.dec`), $Q_4$ 5-bin witness (`q4_5bin_witness.dec`), and static-ELF control (`static_call_driver.dec`).],
      [`dec_net_daemon` + `test_sys_primitives`], [Offline + CI], [Self-hosted `aod::sys` stream and syscall verification: FIPS 180-4 NIST SHA-256 vectors, all 4 tagged `num` formats, `exec_capture`/`exec_status`, `/net/bus` stdio protocol, and live `AF_UNIX` client-server line and framed streaming.],
      [`dec_audit_pdf` (`dec_audit_pdf.dec`)], [Offline + CI], [Self-hosted deterministic double-build SHA-256 matcher and zero-raster PDF auditor rejecting `/Subtype /Image`, truncated PDFs, and digest drift across `main.pdf`, `manual.pdf`, and `dec.pdf`; paired with `pdfimages` / shared inline-and-XObject raster verification.],
      [`audit_scientific_sources.py`], [Offline + CI], [Repository-wide Gate A--E scientific provenance, equation-registry, frozen-snapshot, and figure-inventory verifier in both normal and `-O` Python.],
      bottomrule,
    )
  ],
)<tab:verification-matrix>

#aod-paragraph("Derivation.")
In `.github/workflows/build.yml`, `dec-reference-engine` verifies the pinned `rpoyau/aod-dec` Stage-0 seed,
proves `SHA256(stage2) == SHA256(stage3)` via `dec/bootstrap.sh`, builds static `_build/bin/dec-engine` via
`_build/bin/dec`, runs double-execution `18`-sector (`166`-file) and `60/60`-vector verification with `cmp` determinism,
and runs `dec_fmt check` (`54` `dec/` files + `manual/cicode/*/*.dec`), `dec_audit` (`strict_num` across all `54` files + `pure_math` across all
`7` math stdlib modules), `dec_docgen check` (`11` stdlib modules), `dec_manual_data check`, `dec_manual_verify` (`59` negative controls),
and `test_sys_primitives` natively without Rust or Python engine involvement, plus `dec_audit_pdf` on
double-built `dec.pdf`. The `publication-and-audit` job installs SHA-256-verified Typst `0.15.1`
(`a6d077d0a95eed5a2eba715b2dae06be954f624ccbf85758a03f389ded33118c`), `fonts-lmodern`, `fonts-dejavu-core`, and `poppler-utils`,
builds deterministic `main.pdf`, `manual.pdf`, and double-built `dec.pdf` (`--root . --creation-timestamp 0`),
and runs `dec_audit_pdf` across `main.pdf`, `manual.pdf`, and `dec.pdf` alongside `audit_scientific_sources.py`
in both normal and `-O` Python.

#aod-paragraph("Falsification and Declared Limits.")
Five explicit limits remain permanently enforced and auditable (#tabref("tab:verification-matrix")):
1. *No Universal Seconds-Per-Bip Constant or Unbound Residual:* native AOD cadence ratios stay dimensionless exact rationals;
   all SI frequencies, post-freeze Higgs energy maps, and external maser/optical/decay comparators remain permanently quarantined
   behind `Q_ext` (`R01`/`R02`, #aod-cite("banerjee-yb-2003, moscatelli-pb-1982, kondev-nds-2025, basunia-nds-2014")), with Tritium held behind
   `HOLD_PRIMARY_SOURCE_TRANSCRIPTION`, spin-multiplet maps behind `HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP`, and heavy-metal
   observations behind `HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS`, `HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION`,
   `HOLD_UNFOLDED_CORE_SHELL_MASS_OCTAVE`, and `QEXT_OBS_RECORDED_RESIDUAL_UNCOMPUTED`.
2. *No Unauthenticated Physical Inference:* sandbox chamber models carry `DECLARED_SANDBOX_DEC_MODEL_NOT_S3_AUTHENTICATED`,
   and compiler execution policies carry `COMPILER_EXECUTION_POLICY_NOT_PHYSICAL_AOD_LAW`.
3. *Explicit Live & Historical Provenance Preservation:* `dec/docs/manual/` imports live `/typst/lib/aod_schema.typ`
   and `/typst/lib/main_registry.json` directly inside `rpoyau/aod`, preserving `UNRESOLVED_PROVENANCE_QUARANTINED`
   on `RC-020` and `PRESERVED_SEPARATE_IN_RC040` on Solar O0 benchmarks.
4. *Deterministic Zero-Raster Publication Discipline:* `main.pdf`, `manual.pdf`, and `dec.pdf` are double-built
   with `--creation-timestamp 0` and audited by `dec_audit_pdf` and `pdfimages -list == 0`.
5. *Zero Rust and Zero Python Inside `dec/` and the Active `manual/` Engine:* `crates/`, `manual/engine/`, and `manual/scripts/`
   are retired (standalone `markov/` houses the R06/R08 blinded reference Markov verifier, and Stage-0 seed Rust lives
   in upstream `rpoyau/aod-dec`), while all compiler, JIT, stdlib, reference-engine, and verification binaries in `dec/`
   compile and execute natively as static libc-free `stage2` ELF64 binaries.
