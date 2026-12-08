#import "/typst/lib/aod_schema.typ": *
#import "/dec/docs/manual/figures/fig_architecture_firewalls.typ": fig-architecture-firewalls

= Quickstart and Self-Hosted System Architecture <sec:quickstart>

#aod-paragraph("Setup.")
The `dec/` subsystem of `rpoyau/aod` implements the self-hosted, pure-`num` balanced-ternary compiler, standard
library, and sole canonical executable reference engine for Alpha$arrow.l.r$Omega Dynamics
(#mainsection("main:sec:introduction"), #aod-cite("aod-main-v41, afc-foundation")). Under the pure-`num`
foundational surface contract, the architecture enforces four permanent boundaries:
1. *External Frozen Stage-0 Seed Only:* zero Rust and zero active Python exist inside `dec/` and the active
   `manual/` engine (outside preserved read-only historical baseline archives under
   `manual/data/{historical_metrology,temporal_anchor/source}/`, while standalone `markov/` houses the R06/R08
   reference Markov verifier). The frozen, zero-dependency, `#![forbid(unsafe_code)]`
   bootstrap crate `stage0_bootstrap/` resides solely in `rpoyau/aod-dec` (pinned via `dec/BOOTSTRAP_SEED.json`), whose
   sole function is emitting the seed binary that compiles `dec/src/dec.dec` to `stage1`.
2. *3-Stage Self-Hosting Fixed Point:* `dec/bootstrap.sh` compiles `dec/src/dec.dec` via `stage1` to `stage2`, and
   `stage2` compiles `dec/src/dec.dec` to `stage3`, proving `SHA256(stage2) == SHA256(stage3)` as standalone
   static libc-free Linux x86-64 ELF64 executables (`ldd`: not a dynamic executable).
3. *Sole Scalar Primitive `num` (Zero `bool`, Zero `bytes`, Zero Mixing):* `dec` exposes a single scalar primitive
   `num` (`00` inline 31-trit integer / `0_D`, `01` structural `0_H`-bearing word, `10` inline reduced rational,
   `11` arbitrary-precision `BigNum` heap spill) structured exclusively via `[T]`, `struct`, and `enum`, with
   host OS octet/ELF/stream encoding and decoding confined strictly inside `aod::sys`.
4. *Sole Canonical Reference Engine & Zero Hardcoding:* live self-hosted binaries (`dec-engine`, `dec_manual_data`,
   `dec_docgen`, `dec_manual_verify`) verify all `18` Manual I sectors (`164` `manual/data/` files including `47` `boundary_sadar` CSVs + `2` root
   traces = `166` covered files), all `60/60` golden vectors (`RC-001..RC-052` + `SD-001..SD-008`), `/dec/docs/manual/data/selfhost_num_witnesses.json`,
   every API chapter, all `7` self-hosting witnesses (`dec/examples/selfhost/01..07.dec`), and all `12` executable Manual fixtures (`dec/examples/manual/01..12.dec`) directly without
   Python or Rust runtime execution.

#figure(
  kind: table,
  caption: [Self-hosted `dec/` tiers (`54` `.dec` files: `47` positive + `7` negative controls) and permanent safety boundaries inside `rpoyau/aod`.],
  block(width: 100%)[
    #set text(size: 8.6pt)
    #show raw: set text(size: 8.6pt)
    #set par(justify: false)
    #table(
      columns: (27%, 27%, 46%),
      align: (left, left, left),
      table.header(toprule, [*Subsystem Tier*], [*Execution & Safety Policy*], [*Declared Role*], midrule),
      [`dec/BOOTSTRAP_SEED.json`], [External frozen seed (`rpoyau/aod-dec`)], [Pins the SHA-256 of `dec-seed-linux-x86_64` emitted by `rpoyau/aod-dec`'s `std`-only `#![forbid(unsafe_code)]` Stage-0 bootstrap.],
      [`dec/src/dec.dec` + `dec/jit/*.dec`], [Static libc-free ELF64 (`stage2 == stage3`, `strict_num`)], [Self-hosted pure-`num` `dec` compiler, AOT/JIT runner (`dec build`, `dec run`, `dec jit [-I ROOT] [--evidence PATH] FILE [-- ARG ...]`, `dec version`), and 3-module JIT session/witness harness (`harness.dec`, `q4_5bin_witness.dec`, `static_call_driver.dec`).],
      [`dec/stdlib/*.dec` (11 modules)], [Pure `num` (`strict_num` 11/11, `pure_math` 7/7)], [Exact $Q_4$ geometry (`q4`), shell wavelets (`wavelet`), support forms (`support`), cyclotomics $QQ(i)$ & $QQ(zeta_(12))$ (`cyclotomic`), chamber (`chamber`), Markovian convergence (`markov`), `[num]` text (`text`), zero-float JSON/JSONL (`json`), RFC-4180/SPARC CSV (`csv`), `aod-net` (`net`), and cluster SADAR + heavy-metal FRG (`cluster_sadar`).],
      [`dec/engine/*.dec` (`dec-engine`)], [Static libc-free ELF64 (`strict_num` 5/5)], [Sole canonical A$Omega$D reference engine verifying all `18` Manual I sectors (`166` data/trace files, including `47` `boundary_sadar` CSVs) and all `60/60` golden vectors (`dec/vectors/*.jsonl`).],
      [`dec/tools/*.dec` (8 tools)], [Static libc-free ELF64 (`dec` compiled)], [Zero-Rust self-hosted formatter (`dec_fmt`), 6-hook lexical auditor (`dec_audit`), Typst API docgen (`dec_docgen`), live witness generator (`dec_manual_data`), end-to-end verifier (`dec_manual_verify`), stream daemon (`dec_net_daemon`), syscall tester (`test_sys_primitives`), and PDF zero-raster auditor (`dec_audit_pdf`).],
      bottomrule,
    )
  ],
)<tab:crate-boundaries>

#aod-paragraph("Derivation.")
Execution flows top-down as shown in #figref("fig:arch-firewalls") and #tabref("tab:crate-boundaries").
Running `./dec/bootstrap.sh <dec-seed-elf64> <output-dec-bin>` proves the `stage1 -> stage2 == stage3` compiler fixed
point and emits the standalone `_build/bin/dec` binary; `dec build dec/engine/cli.dec -o _build/bin/dec-engine` and
`dec-engine --verify-all --verify-vectors --check-zero-float` then verify all `18/18` Manual I sectors (`166` covered files) and `60/60`
golden vectors with zero floats, while `dec_fmt` and `dec_audit` check canonical formatting, 6-hook `strict_num`
compliance across all `54` `.dec` files (`47` positive + `7` `nc01..nc07`), and `pure_math` isolation across all `7` math stdlib modules, `dec_manual_data`
checks live JSON witness parity, and `dec run dec/tools/dec_manual_verify.dec -- _build/bin/dec _build/mv_work`
executes all seven self-hosting witnesses (`dec/examples/selfhost/01..07.dec`), all twelve Manual fixtures (`dec/examples/manual/01..12.dec`), all
fifty-nine fail-closed negative controls (`21 + 7 + 31`), and the `16`-file zero-raster `.typ` audit natively on `dec`.

#figure(
  kind: image,
  supplement: [Figure],
  fig-architecture-firewalls(),
  caption: [Self-hosted pipeline from pure-`num` `.dec` source and `dec/stdlib/*.dec` through `dec/bootstrap.sh` (`stage2 == stage3`) static libc-free ELF64 compilation to live verified Manual I & `dec.pdf` outputs.],
)<fig:arch-firewalls>

The pure-`num` quickstart program below compiles directly with `dec build` (or runs via `dec run`) as a static
libc-free ELF64 executable, exercising exact rational reduction and transparent 31-trit-to-`BigNum` spill arithmetic:

```dec
dec main() -> num:
    let big = 926510094425920 + 1
    let r = (6 / 8) + (1 / 4)
    assert big == 926510094425921 and r == 1
    emit big
    emit r
    0
```

#aod-paragraph("Falsification.")
Any Rust or active Python file inside `dec/` or `manual/`, any non-`num` scalar primitive token (`bool`, `true`, `false`,
`bytes`, `trit`, `int`, `float`), any mismatch between `SHA256(stage2)` and `SHA256(stage3)`, any sector or
golden-vector parity failure in `dec-engine`, or any dynamic library link (`libc.so`, `libLLVM`, `libgmp`) causes
`dec/bootstrap.sh`, `dec-engine --verify-all --verify-vectors --check-zero-float`, and `dec_manual_verify` to fail
immediately (#mainappendix("main:app:glossary")).
