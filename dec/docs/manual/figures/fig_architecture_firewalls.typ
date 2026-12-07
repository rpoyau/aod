// Pure-vector schematic of the Phase S1-S4 self-hosted pure-num dec/ architecture and firewalls.
#import "/typst/lib/aod_schema.typ": *

#let fig-architecture-firewalls() = {
  set text(size: 7.4pt)
  show raw: set text(size: 7.4pt)
  set par(justify: false, leading: 0.45em)
  align(center)[
    #box(width: 14.7cm, height: 8.45cm)[
      #aod-flowchart(
        (
          (id: "src", x: 7.35cm, y: 0.8cm, w: 10.8cm, h: 1.35cm, dy-in: 0.675cm, dy-out: 0.675cm, body: [*Pure-`num` `.dec` Source + `dec/stdlib/*.dec` (11 modules)* \ Unified 2-to-1 balanced-ternary `num` (`0_D`, `+1`, `-1`, `0_H`); zero lower primitives]),
          (id: "boot", x: 3.35cm, y: 2.95cm, w: 6.2cm, h: 1.55cm, dy-in: 0.775cm, dy-out: 0.775cm, body: [*Pinned `BOOTSTRAP_SEED.json`* \ External `rpoyau/aod-dec` Stage-0 seed \ Compiles `dec/src/dec.dec` $->$ `stage1`]),
          (id: "self", x: 11.35cm, y: 2.95cm, w: 6.5cm, h: 1.55cm, dy-in: 0.775cm, dy-out: 0.775cm, body: [*3-Stage Fixed Point (`dec/src/dec.dec`)* \ `stage1` $->$ `stage2` $==$ `stage3` (SHA-256) \ Static libc-free Linux x86-64 ELF64]),
          (id: "aud", x: 3.35cm, y: 5.3cm, w: 6.2cm, h: 1.55cm, dy-in: 0.775cm, dy-out: 0.775cm, body: [*Self-Hosted Firewalls (`dec/tools/`)* \ `dec_fmt` | `dec_audit strict_num` \ `dec_docgen` | `dec_audit_pdf`]),
          (id: "sim", x: 11.35cm, y: 5.3cm, w: 6.5cm, h: 1.55cm, dy-in: 0.775cm, dy-out: 0.775cm, body: [*Canonical Reference Engine #box[(`dec-engine`)]* \ `18` Manual I sectors (`166` data files) \ `60/60` golden vectors + `12` fixtures]),
          (id: "out", x: 7.35cm, y: 7.55cm, w: 11.6cm, h: 1.35cm, dy-in: 0.675cm, dy-out: 0.675cm, body: [*Deterministic Typst `dec.pdf` + Live `dec` JSON Witnesses* \ `selfhost_num_witnesses.json` | Zero rasters (`pdfimages == 0`) | Zero Python / Rust]),
        ),
        (
          (from: "src", to: "boot"),
          (from: "src", to: "self"),
          (from: "self", to: "aud"),
          (from: "self", to: "sim"),
          (from: "aud", to: "out"),
          (from: "sim", to: "out"),
        ),
        width: 14.7cm,
        height: 8.45cm,
      )
      // Horizontal edge from right border of `boot` (3.35 + 3.10 = 6.45cm) to left border of `self` (11.35 - 3.25 = 8.10cm)
      #place(top + left, line(start: (6.45cm, 2.95cm), end: (8.10cm - 5.5pt, 2.95cm), stroke: 0.75pt + black))
      #place(top + left, polygon(fill: black, (8.10cm, 2.95cm), (8.10cm - 5.5pt, 2.95cm - 2.6pt), (8.10cm - 5.5pt, 2.95cm + 2.6pt)))
    ]
  ]
}
