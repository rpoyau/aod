// Audited S1b native Typst vector figure: solar-calculated-vs-target (Manual)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/solar_o0_display_live.csv)
// Historical raster retained byte-for-byte: manual/figures/solar_calculated_vs_target.png
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 14.4
#let fig-height-cm = 8.2

// Live O0 records from S2/S4 reference engine CSV (RC-040; HOLD_MISSING_NATIVE_SOLAR_PRODUCER)
#let sol-rows = csv("/manual/data/boundary_sadar/solar_o0_display_live.csv", row-type: dictionary)
#let xs = range(sol-rows.len()).map(i => float(i))
#let ao-vals = sol-rows.map(r => float(r.ao_display))
#let tgt-vals = sol-rows.map(r => float(r.target_display))
#let xticks-live = range(sol-rows.len()).map(i => (float(i), [#sol-rows.at(i).record_label]))

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, fig-width-cm - 0.30, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-xy-plot(
    x0: 0.20, y0: 0.22, w: fig-width-cm - 0.40, h: fig-height-cm - 0.44,
    pad: (left: 1.75, right: 0.45, top: 0.78, bottom: 1.48),
    title: [Solar-system O0 field tests: A$arrow.l.r Omega$ value vs target (live RC-040 CSV)],
    title-size: 9.8pt,
    ylabel: [value (log scale)],
    ylabel-dx: 1.25,
    xlim: (-0.50, 2.50),
    ylim: (1e-6, 95.0),
    ylog: true,
    xticks: xticks-live,
    yticks: (
      (1e-6, [$10^(-6)$]),
      (1e-5, [$10^(-5)$]),
      (1e-4, [$10^(-4)$]),
      (1e-3, [$10^(-3)$]),
      (1e-2, [$10^(-2)$]),
      (1e-1, [$10^(-1)$]),
      (1.0, [$10^0$]),
      (10.0, [$10^1$]),
    ),
    x-tick-angle: -18deg,
    x-tick-size: 7.6pt,
    y-tick-size: 7.4pt,
    x-tick-dy: 0.56,
    grid-y: true,
    layers: (
      (
        type: "grouped-bars",
        xs: xs,
        group-w: 0.72,
        base: 1e-6,
        series: (
          (ys: ao-vals, fill: aod-pal.blue),
          (ys: tgt-vals, fill: aod-pal.orange),
        ),
      ),
    ),
    legend: (
      pos: "top-right",
      col-w: 2.70,
      size: 7.6pt,
      items: (
        (kind: "patch", color: aod-pal.blue, label: [A$arrow.l.r Omega$ value]),
        (kind: "patch", color: aod-pal.orange, label: [Target]),
      ),
    ),
  )
]
