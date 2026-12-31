// Audited S1b native Typst vector figure: solar-percent-error (Manual)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/solar_o0_display_live.csv)
// Historical raster retained byte-for-byte: manual/figures/solar_percent_error.png
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 14.4
#let fig-height-cm = 8.2

// Live exact absolute percent errors [%] from S2/S4 reference engine CSV (RC-040)
#let sol-rows = csv("/manual/data/boundary_sadar/solar_o0_display_live.csv", row-type: dictionary)
#let xs = range(sol-rows.len()).map(i => float(i))
#let errs = sol-rows.map(r => float(r.abs_pct_error_7dp))
#let xticks-live = range(sol-rows.len()).map(i => (float(i), [#sol-rows.at(i).record_label]))

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, fig-width-cm - 0.30, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-xy-plot(
    x0: 0.20, y0: 0.22, w: fig-width-cm - 0.40, h: fig-height-cm - 0.44,
    pad: (left: 2.15, right: 0.45, top: 0.78, bottom: 1.48),
    title: [Solar-system O0 field tests: absolute percent error (live RC-040 CSV)],
    title-size: 9.8pt,
    ylabel: [$abs("percent error")$ [%], log scale],
    ylabel-dx: 1.65,
    xlim: (-0.54, 2.54),
    ylim: (2.08e-4, 2.20e-3),
    ylog: true,
    xticks: xticks-live,
    yticks: (
      (3e-4, [$3 times 10^(-4)$]),
      (4e-4, [$4 times 10^(-4)$]),
      (6e-4, [$6 times 10^(-4)$]),
      (1e-3, [$10^(-3)$]),
      (2e-3, [$2 times 10^(-3)$]),
    ),
    x-tick-angle: -18deg,
    x-tick-size: 7.6pt,
    y-tick-size: 7.4pt,
    x-tick-dy: 0.56,
    grid-y: true,
    layers: (
      (type: "bars", xs: xs, ys: errs, bar-w: 0.74, base: 2.08e-4, fills: aod-pal.blue, stroke: 0.5pt + aod-pal.axis),
    ),
  )
]
