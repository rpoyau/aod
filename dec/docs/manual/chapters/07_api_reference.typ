#import "/typst/lib/aod_schema.typ": *

= Canonical Reference Engine, Self-Hosted Toolchain, and Fixture Index <sec:api-reference>

#aod-paragraph("Setup.")
This chapter indexes the self-hosted compiler/JIT modules (`dec/src/dec.dec` and `dec/jit/*.dec`), the five
pure-`num` modules of the canonical `dec/engine/*.dec` reference engine, the eight standalone static libc-free
ELF64 toolchain executables under `dec/tools/*.dec`, and all twelve pure-`num` Manual fixtures under
`dec/examples/manual/01..12.dec` alongside the seven self-hosting witnesses under
`dec/examples/selfhost/01..07.dec` (`54` `.dec` files total: `47` positive + `7` `nc01..nc07`, #tabref("tab:api-module-index")). All eleven pure-`num` standard library
modules under `dec/stdlib/*.dec`---`chamber`, `cluster_sadar` (#secref("sec:num-api-2")), `csv`, `cyclotomic`,
`json`, `markov`, `net`, `q4`, `support`, `text`, and `wavelet`---are extracted verbatim with FIPS 180-4 SHA-256
source digests by self-hosted `dec_docgen` in #secref("sec:selfhost-num-api").

== Self-Hosted Engine, Toolchain, and Executable Manual Fixture Index <sec:api-tools-and-fixtures>

#figure(
  kind: table,
  caption: [Self-hosted `dec/src/`, `dec/jit/`, `dec/engine/`, `dec/tools/`, and `dec/examples/{selfhost,manual}/*.dec` pure-`num` artifacts verified by `dec`.],
  block(width: 100%)[
    #set text(size: 8.2pt)
    #show raw: set text(size: 8.2pt)
    #set par(justify: false)
    #table(
      columns: (35%, 65%),
      align: (left, left),
      table.header(toprule, [*Artifact*], [*Self-Hosted Role*], midrule),
      [`dec/src/dec.dec` + `dec/jit/*.dec`], [Self-hosted pure-`num` AOT/JIT compiler (`dec build`, `dec run`, `dec jit [-I ROOT] [--evidence PATH] FILE [-- ARG ...]`, `dec version`) and 3-module JIT session/witness harness (`harness.dec`, `q4_5bin_witness.dec`, `static_call_driver.dec`).],
      [`dec/engine/cli.dec` (`dec-engine`)], [Sole canonical A$Omega$D reference engine CLI (`--list-sectors`, `--verify-all`, `--sector`, `--verify-vectors`, `--check-zero-float`, `--report`) orchestrating `18` sectors (`166` data/trace files, including `47` `boundary_sadar` CSVs) and `60/60` golden vectors.],
      [`dec/engine/sectors.dec`], [Pure-`num` evaluators and provenance/zero-float dataset auditors for all `18` Manual I sectors (`native_closure_wave`, `awareness`, `cell_measures`, `mapping_error`, `temporal_observation`, `temporal_metrology`, `experimental_comparison`, `temporal_anchor`, `wavelet_si_alignment`, `dec_ledger`, `higgs_trace`, `phase_delta3_3d`, `cycle_shedding`, `lensing_tallies`, `sparc_five_galaxy`, `boundary_sadar`, `cluster_sadar_live_tables`, and `provenance_quarantine`).],
      [`dec/engine/vec_core.dec`], [Golden-vector evaluators for `RC-001..RC-024` and `SD-001..SD-008` (`dec/vectors/rational_core.jsonl` and `dec/vectors/symbolic_and_display.jsonl`).],
      [`dec/engine/vec_sadar_manual.dec`], [Golden-vector evaluators for `RC-025..RC-046` covering D.E.C. ledgers, 5-boundary stacks, rest-energy debris atlases, Solar O0 scopes, SPARC, and SWELLS.],
      [`dec/engine/vec_cluster_heavy.dec`], [Golden-vector evaluators for `RC-047..RC-052` covering scale-invariant two-channel packets, outward-normal `1:2` kicks, H/D/T ladders, `3:4 -> 3:3` decay, $r = 1..2$ shells, and heavy-metal FRG + Awareness.],
      [`dec/tools/dec_fmt.dec`], [Idempotent canonical formatter (`check` / `write`) verified across all `54` `.dec` files in `dec/` plus `manual/cicode/*/*.dec`.],
      [`dec/tools/dec_audit.dec`], [6-hook lexical `strict_num` (`54/54` files) and `pure_math` (`7/7` math stdlib modules) static auditor and FIPS 180-4 SHA-256 attestor.],
      [`dec/tools/dec_docgen.dec`], [Deterministic Typst API table generator (`check` / `write`) producing #secref("sec:selfhost-num-api") across all `11` `dec/stdlib/*.dec` modules.],
      [`dec/tools/dec_manual_data.dec`], [Live pure-`num` witness generator and drift checker (`check` / `write`) for `/dec/docs/manual/data/selfhost_num_witnesses.json` (chamber + $Q_4$ Markov + `RC-047..RC-052`).],
      [`dec/tools/dec_manual_verify.dec`], [End-to-end `dec` verifier (`7` self-hosting witnesses + `12` Manual fixtures + `21 + 7 + 31 = 59` fail-closed negative controls + `16` zero-raster Typst files).],
      [`dec/tools/dec_audit_pdf.dec`], [Deterministic double-build PDF SHA-256 matcher and zero-raster `/Subtype /Image` auditor across `main.pdf`, `manual.pdf`, and `dec.pdf`.],
      [`dec/tools/dec_net_daemon.dec`], [Pure-`num` `aod-net` stream daemon over `/net/bus` stdio and live `AF_UNIX` sockets.],
      [`dec/tools/test_sys_primitives.dec`], [Live `aod::sys` syscall, SHA-256 NIST vector, and framed socket verification suite.],
      [`dec/examples/selfhost/01..07.dec`], [Seven standalone self-hosting witnesses covering 2-to-1 `0_H` lanes, `BigNum` `3^90` spill/unbox, diamond `use` + `enum` dispatch, passive 4-sensor chambers, $Q_4$ Markov mixing, `10^6`-turn TCO / `>6`-arg ABI / bump-arena reclamation, and blinded `aod.markov.fixture.v1` reference parity (`07_markov_reference_parity.dec`).],
      [`dec/examples/manual/01..12.dec`], [All `12` pure-`num` Manual fixtures (`01` ledger, `02` wavelets/DFT, `03` double-slit/saddle, `04` 4-cube/disk/moments, `05` conditional SI/`Q_ext`, `06` chamber, `07` SPARC/MAP-21, `08` awareness/Stokes/octants, `09` Higgs/SWELLS, `10` live 90-tick CSV trace, `11` 4-sensor chamber + edge passivity, `12` `RC-047..RC-052` cluster SADAR & heavy-metal FRG).],
      bottomrule,
    )
  ],
)<tab:api-module-index>

#aod-paragraph("Derivation.")
Every binary in #tabref("tab:api-module-index") compiles directly from pure-`num` `.dec` source via the self-hosted
`stage2 == stage3` `dec` compiler into a standalone static libc-free Linux x86-64 ELF64 executable without Python
or Rust runtime dependencies.

#aod-paragraph("Falsification.")
Any signature change in any of the eleven `dec/stdlib/*.dec` modules alters its FIPS 180-4 SHA-256 and fails
`dec_docgen check` against #secref("sec:selfhost-num-api")\; any sector or golden-vector discrepancy fails
`dec-engine --verify-all --verify-vectors --check-zero-float`; and any broken witness in
`dec/examples/{selfhost,manual}/` or failure to trap in `dec/examples/manual/negative_controls/nc01..nc07.dec`
fails `dec_manual_verify`.
