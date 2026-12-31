// Native Typst port of manual/data/run_tumble/run_tumble_trace_table.tex (verbatim scientific content).
#import "../preamble.typ": *

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/run_tumble_q4_dec_walk.csv",
  columns: (auto, auto, auto, auto, auto, auto, auto, auto, auto, auto),
  align: (right, left, left, right, left, left, right, right, right, right),
  size: 8.5pt,
  headers: (
    [$t$], [mode], [edge], [$sigma$], [$h_t$], [$pi_3 (h_t )$], [$Q^2_(3 D)$], [$Q^2_4$], [$theta$], [oct.],
  ),
  cells: (
    (kind: "plain", col: "t"),
    (kind: "plain", col: "mode"),
    (kind: "plain", col: "edge"),
    (kind: "when", col: "edge", eq: "-", then: (kind: "plain", col: "edge"), otherwise: (kind: "signed", col: "sigma")),
    (kind: "tuple", cols: ("h1", "h2", "h3", "h4")),
    (kind: "tuple", cols: ("h1", "h2", "h3")),
    (kind: "plain", col: "Q3"),
    (kind: "plain", col: "Q4"),
    (kind: "plain", col: "theta"),
    (kind: "plain", col: "octant"),
  ),
)
  ],
  caption: [Run-tumble tracer-current 20-tick exact trace.],
) <tab:run-tumble-tracer-current-20tick>
