// Native Typst port of manual/data/lensing/swells_k1_k2_k3_comparison_table.tex (verbatim scientific content).
#import "../preamble.typ": *

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/lensing_swells_and_k4_live.csv",
  filter-col: "table_id",
  filter-values: ("swells_k123",),
  columns: (auto, 28.0%, auto, auto, auto, auto),
  align: (left, left, center, center, center, left),
  size: 8.5pt,
  headers: (
    [Run], [Input basis], [$theta_E$ $delta_3$ $m_(upright("tot"))$], [$theta_E$ match [%]], [$sigma$ $delta_3$ $m_(upright("tot"))$], [Decision],
  ),
  cells: (
    (kind: "plain", col: "col1"),
    (kind: "plain", col: "col2"),
    (kind: "plain", col: "col3"),
    (kind: "plain", col: "col4"),
    (kind: "plain", col: "col5"),
    (kind: "plain", col: "col6"),
  ),
)
  ],
  caption: [SWELLS K1/K2/K3 diagnostic comparison.],
) <tab:manual-lensing-swells-k123>



#v(0.4em)

#emph[K1 reason.] Lowest retained $delta_3$ residual. \

#emph[K2 reason.] Over-amplified high-$theta_E$ class. \

#emph[K3 reason.] Under-resolved observable map with current medium data.
