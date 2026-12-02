// Native Typst port of manual/data/lensing/sparc5_medium_diagnostic_summary_table.tex (verbatim scientific content).
#import "../preamble.typ": *

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/lensing_toy1_and_sparc5_live.csv",
  filter-col: "table_id",
  filter-values: ("sparc5_medium",),
  columns: (10.00fr, 5.00fr, 5.00fr, 6.00fr, 6.00fr, 10.00fr, 9.00fr, 18.00fr, 15.00fr),
  align: (left, left, left, left, left, left, left, left, left),
  size: 8.5pt,
  headers: (
    [Galaxy], [Bins], [Gates], [Events], [Caustic], [Median $bar.v Delta A_(gamma) bar.v$], [Max $bar.v Delta A_(gamma) bar.v$], [Dominant class], [Status],
  ),
  cells: (
    (kind: "plain", col: "col1"),
    (kind: "plain", col: "col2"),
    (kind: "plain", col: "col3"),
    (kind: "plain", col: "col4"),
    (kind: "plain", col: "col5"),
    (kind: "plain", col: "col6"),
    (kind: "plain", col: "col7"),
    (kind: "plain", col: "col8"),
    (kind: "plain", col: "col9"),
  ),
)
  ],
  caption: [SPARC5 lens-medium summary.],
) <tab:manual-lensing-sparc5-summary>
