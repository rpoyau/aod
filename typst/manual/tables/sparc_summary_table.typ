// Native Typst port of manual/data/derived/sparc_summary_table.tex (live CSV bound; policy columns: [G0], [obs-only]).
#import "../preamble.typ": *

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/sparc_five_galaxy_summary_live.csv",
  columns: (auto, auto, auto, auto, auto, auto, auto, auto),
  align: (left, center, center, right, right, right, right, right),
  size: 8.5pt,
  headers: (
    [$G$], [Class], [$sigma$ policy], [$N$], [$chi^2_U$], [$M A E_U$], [$M S E_U$], [$M A P E_U$ [%]],
  ),
  cells: (
    (kind: "plain", col: "galaxy"),
    (kind: "plain", col: "support_class"),
    (kind: "plain", col: "sigma_policy"),
    (kind: "plain", col: "N_bins"),
    (kind: "plain", col: "chi2_U_2dp"),
    (kind: "plain", col: "MAE_U_1dp"),
    (kind: "plain", col: "MSE_U_1dp"),
    (kind: "plain", col: "MAPE_U_2dp"),
  ),
)
  ],
  caption: [SPARC five-galaxy scored records. Data-support class is G0 for this radial shell projection lane; the uncertainty policy is observation-only in this release.],
) <tab:manual-sparc-five-galaxy-scores>
