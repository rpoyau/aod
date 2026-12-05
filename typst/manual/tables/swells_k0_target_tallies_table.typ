// Native Typst port of manual/data/lensing/swells_k0_target_tallies_table.tex (verbatim scientific content).
#import "../preamble.typ": *

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/lensing_swells_and_k4_live.csv",
  filter-col: "table_id",
  filter-values: ("swells_k0",),
  columns: (34.00fr, 34.00fr, 16.00fr),
  align: (left, left, left),
  size: 8.5pt,
  headers: (
    [Target family], [Class $k$], [$O$ tally],
  ),
  cells: (
    (kind: "plain", col: "col1"),
    (kind: "plain", col: "col2"),
    (kind: "plain", col: "col3"),
  ),
)
  ],
  caption: [SWELLS K0 target-side acquisition fields.],
) <tab:manual-lensing-swells-k0>
