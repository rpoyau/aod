// Native Typst port of cycle_shedding_summary.tex (verbatim scientific content).
#import "../preamble.typ": *

#aod-csv-table(
  "/manual/data/boundary_sadar/dec_field_tunnelling_live.csv",
  filter-col: "table_id",
  filter-values: ("cycle_90tick_summary",),
  columns: (auto, auto),
  align: (left, right),
  size: 9.5pt,
  headers: (),
  cells: (
    (kind: "plain", col: "col1"),
    (kind: "plain", col: "col2"),
  ),
)
