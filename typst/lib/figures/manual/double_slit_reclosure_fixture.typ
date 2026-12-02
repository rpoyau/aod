// Audited S1b native Typst vector figure: double-slit-reclosure-fixture (Manual)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/dimonhexon_double_slit_ring_paths.csv)
// Historical raster retained byte-for-byte: manual/figures/double_slit_reclosure_fixture.png
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 14.4
#let fig-height-cm = 8.6

// Live exact integer fixture bins from S2/S4 reference engine CSV (RC-030)
#let ds-rows = csv("/manual/data/boundary_sadar/dimonhexon_double_slit_ring_paths.csv", row-type: dictionary)
#let ks = ds-rows.map(r => int(r.k_bin))
#let s-single = ds-rows.map(r => int(r.S_k))
#let t-no-cross = ds-rows.map(r => int(r.T0_k))
#let t-cross = ds-rows.map(r => int(r.T_cross_k))
#let o-comp = ds-rows.map(r => int(r.O_k))

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, fig-width-cm - 0.30, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-xy-plot(
    x0: 0.20, y0: 0.22, w: fig-width-cm - 0.40, h: fig-height-cm - 0.44,
    pad: (left: 1.45, right: 0.45, top: 0.78, bottom: 1.05),
    title: [Dimonhexon double-slit reclosure fixture (live RC-030 CSV)],
    title-size: 10.0pt,
    xlabel: [bin $k$],
    ylabel: [counts],
    ylabel-dx: 1.00,
    xlim: (-5.5, 5.5),
    ylim: (-0.8, 102.0),
    xticks: (-4, -2, 0, 2, 4),
    yticks: (0, 20, 40, 60, 80, 100),
    grid-y: true,
    layers: (
      (type: "line", xs: ks, ys: s-single, stroke: 1.25pt + aod-pal.blue, marker: "circle", marker-r: 2.3),
      (type: "line", xs: ks, ys: t-no-cross, stroke: 1.25pt + aod-pal.orange, marker: "circle", marker-r: 2.3),
      (type: "line", xs: ks, ys: t-cross, stroke: 1.25pt + aod-pal.teal, marker: "circle", marker-r: 2.3),
      (type: "line", xs: ks, ys: o-comp, stroke: (paint: aod-pal.crimson, thickness: 1.2pt, dash: "dashed"), marker: "cross", marker-r: 2.7),
    ),
    legend: (
      pos: "top-right",
      col-w: 3.15,
      size: 7.4pt,
      items: (
        (kind: "line", color: aod-pal.blue, marker: "circle", label: [single $S_k$]),
        (kind: "line", color: aod-pal.orange, marker: "circle", label: [two/no cross $T^0_k$]),
        (kind: "line", color: aod-pal.teal, marker: "circle", label: [two/cross calc $T^(times)_k$]),
        (kind: "line", color: aod-pal.crimson, dash: "dashed", marker: "cross", label: [fixture comparator $O_k$]),
      ),
    ),
  )
]
