// Alpha-Omega Dynamics (AOD) — Self-Hosted Pure-`num` `dec` Compiler, Standard Library, & Reference Engine Manual
// Compile from repository root via:
//   typst compile --root . --creation-timestamp 0 dec/docs/manual/main.typ _build/dec.pdf

#import "/typst/lib/aod_schema.typ": *

#show: aod-document.with(
  title: "DEC: Self-Hosted Pure-num Compiler, Standard Library, and Canonical Reference Engine Manual",
  author: AODDocumentAuthor,
  subject: "Self-hosted pure-num 2-to-1 balanced-ternary dec compiler, frozen Stage-0 seed provenance, static libc-free ELF64 codegen, 18-sector and 60-vector canonical AOD reference engine, and zero-hardcoding verification manual",
  keywords: ("AOD", "dec", "D.E.C.", "AFC", "exact arithmetic", "balanced ternary", "self-hosting", "ELF64", "Typst"),
  bib-path: "/dec/docs/manual/refs.bib",
  is-manual: true,
  main-registry-path: "/typst/lib/main_registry.json",
  expected-main-digest: sys.inputs.at("expected_main_digest", default: "0d1bd7b1f1849c4c8bc511b2284c2fcf0e4dcef585cd316d0df1d147de18dcd9"),
)

#let _tm(s) = text(font: ("Latin Modern Mono", "DejaVu Sans Mono"), size: 0.88em, s)

#align(center)[
  #text(size: 17pt, weight: "bold")[#_tm("dec") Self-Hosted Pure-#_tm("num") Compiler and Reference Engine Manual] \
  #v(0.35em)
  #text(size: 11.5pt)[Sole-Primitive 2-to-1 Balanced-Ternary #_tm("num") Surface, 3-Stage Fixed Point (#_tm("stage2 == stage3")), 18-Sector / 60-Vector Canonical Reference Engine, and Live Verification Suite] \
  #v(0.4em)
  #text(size: 10.5pt)[#AODDocumentAuthor --- Self-Hosted Pure-#_tm("num") Line (#_tm("dec/") in #_tm("rpoyau/aod"))]
]

#v(0.5em)

#aod-noteblock("Scope")[
  This manual documents `dec/` inside `rpoyau/aod`: the self-hosted `dec` compiler (`dec/src/dec.dec`), standard
  library (`dec/stdlib/*.dec`), and sole canonical executable reference engine (`dec/engine/*.dec`) for
  Alpha$arrow.l.r$Omega Dynamics (#aod-cite("aod-main-v41, aod-manual-v41, aod-dev-p9, aod-dev-p10, aod-dev-p11, aod-dev-p12, aod-dev-p13, aod-dev-p14, aod-dev-p15, aod-dev-p16, afc-foundation, general-mechanics-style")).
  Whereas *D.E.C.* (*Declared Edge Computation*) denotes the 9-column mathematical ledger of Manual I, `dec`
  denotes the executable language, self-hosted compiler, and CLI runner (`dec build`, `dec run`, `dec jit`, `dec version`).
  Under the pure-`num` foundational surface law, `dec` exposes *one sole scalar primitive*: `num`, backed by exact
  2-to-1 balanced-ternary lanes (`00 = 0_D`, `01 = +1`, `10 = -1`, `11 = 0_H` carry-barrier firewall) and lowered
  across four 64-bit word tags (`00` inline 31-trit integer, `01` `0_H`-bearing structural word, `10` reduced
  rational, `11` arbitrary-precision `BigNum` rational), composed exclusively via `[T]`, `struct`, and `enum`.
  `dec` eliminates *all* binary or secondary scalar primitives (`bool`, `true`, `false`, `bytes`, `str`, `trit`,
  `t1`, `trit_ratio`, `int`, `ratio`, `b8`, `b64`, `addr8`, `float`) across every active `.dec` source---including
  `dec/src/dec.dec` itself. Indicator predicates return strict `{0, 1}` `num` values; text and stream buffers are
  `[num]` sequences, with all host OS octet, ELF64, and `AF_UNIX` encoding/decoding isolated strictly inside
  `aod::sys`. Zero Rust exists in `dec/` or the active `manual/` engine (standalone `markov/` houses the R06/R08
  blinded reference Markov verifier): the frozen, zero-dependency `#![forbid(unsafe_code)]` Stage-0
  seed resides externally in `rpoyau/aod-dec` (pinned in `dec/BOOTSTRAP_SEED.json`), and `dec/bootstrap.sh`
  compiles `dec/src/dec.dec` through `stage1 -> stage2 -> stage3` proving `SHA256(stage2) == SHA256(stage3)`.
  From `stage2` onward, the compiler, all eleven pure-`num` standard library modules (`dec/stdlib/`), the unified
  `dec-engine` verifier (`18` Manual I sectors, `164` `manual/data/` files including `47` `boundary_sadar` CSVs + `2` root traces = `166` covered files, `60/60` golden
  vectors `RC-001..RC-052` + `SD-001..SD-008`), all `7` self-hosting witnesses (`dec/examples/selfhost/01..07.dec`),
  all `3` JIT harness modules (`dec/jit/*.dec`), twelve Manual fixtures (`dec/examples/manual/01..12.dec`),
  `59` fail-closed negative controls (`21 + 7 + 31`), and
  all eight self-hosted verification/audit tools (`dec/tools/*.dec`) compile and run as standalone static
  libc-free Linux x86-64 ELF64 binaries with zero Python and zero Rust. All chamber apparatus models remain
  explicitly tagged `DECLARED_SANDBOX_DEC_MODEL_NOT_S3_AUTHENTICATED`, and compiler optimization policies remain
  explicitly tagged `COMPILER_EXECUTION_POLICY_NOT_PHYSICAL_AOD_LAW`.
]

#aod-provenance[
  #set par(justify: false)
  Live in-tree Main registry verified directly against `/typst/lib/main_registry.json` (`479` registered Main
  entries, `main_sources_sha256` `0d1bd7b1f1849c4c8bc511b2284c2fcf0e4dcef585cd316d0df1d147de18dcd9`). External
  Stage-0 bootstrap seed provenance pinned in `dec/BOOTSTRAP_SEED.json` (`rpoyau/aod-dec@f8a01dd9e990ddb3d8339914828467b16ff2b46f`,
  `dec-seed-linux-x86_64` SHA-256 `24521063f6fb419df52ae6f80c5cd07de86b9658361ef5c4ae344a1849e2a9c4`), establishing
  the self-hosted fixed point `SHA256(stage2) == SHA256(stage3)` (`cefad4cd8ccae8cb06f1cc6f1777e8eaf5397b670e46a50272458f9552e6a401`).
  `typst/main.typ` (with `typst/sections/` and `typst/appendices/`) remains pure mathematics; all executable verification of Manual I (`18` sectors across `166` covered data/trace files and `60` golden
  vectors across `dec/vectors/rational_core.jsonl` and `dec/vectors/symbolic_and_display.jsonl`) executes
  exclusively through self-hosted `dec`.
]

#outline(title: "Contents", depth: 2)
#pagebreak()

#include "chapters/00_quickstart.typ"
#include "chapters/01_language_and_types.typ"
#include "chapters/02_compile_time_firewalls.typ"
#include "chapters/03_aod_stdlib_and_manual_fixtures.typ"
#include "chapters/04_unbiased_apparatus.typ"
#include "chapters/05_llvm_and_hw_learner.typ"
#include "chapters/06_validation_and_limits.typ"
#include "chapters/07_api_reference.typ"
#include "chapters/08_selfhost_num_api.typ"

#pagebreak()
#aod-render-bibliography(title: "References")
