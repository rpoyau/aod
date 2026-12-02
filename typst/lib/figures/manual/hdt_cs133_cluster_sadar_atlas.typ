// Authored native Typst vector figure: hdt-cs133-cluster-sadar-atlas (Manual §10)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv, manual/data/boundary_sadar/heavy_enclosure_cs133_cluster_sadar.csv)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 10.0

#let _rat-float(s) = {
  let parts = s.split("/")
  if parts.len() == 2 {
    float(parts.at(0)) / float(parts.at(1))
  } else {
    float(s)
  }
}

#let hdt-all = csv("/manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv", row-type: dictionary)
#let hdt-iso = hdt-all.filter(r => r.row_kind == "isotope")
#let cs-all = csv("/manual/data/boundary_sadar/heavy_enclosure_cs133_cluster_sadar.csv", row-type: dictionary)
#let cs-full = cs-all.at(0)
#let cs-outer = cs-all.at(1)

#let r-h = hdt-iso.at(0)
#let r-d = hdt-iso.at(1)
#let r-t1 = hdt-iso.at(2)
#let r-t2 = hdt-iso.at(3)

#let xs = (1.0, 2.0, 3.0, 4.0, 5.0)
#let counter-ys = (
  _rat-float(r-h.counter_beat),
  _rat-float(r-d.counter_beat),
  _rat-float(r-t1.counter_beat),
  _rat-float(r-t2.counter_beat),
  _rat-float(cs-outer.counter_beat),
)
#let co-ys = (
  _rat-float(r-h.co_beat),
  _rat-float(r-d.co_beat),
  _rat-float(r-t1.co_beat),
  _rat-float(r-t2.co_beat),
  _rat-float(cs-outer.co_beat),
)

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Coord-$0$ H/D/T & Cs-$133$ cluster SADAR chiral-beat contrast and rotor-capacity reduction],
    subtitle: [Live RC-049 & RC-050 CSV outputs: counter- vs co-chiral core-shell beats $cal(B)^(minus.plus)_(upright("chiral"))$ across $L = 6$ and $L = 16$ enclosures],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.9pt,
    subtitle-size: 7.2pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Panel A (Left): Counter- vs Co-Chiral Beat Ratios across H, D, T(1h), T(2h), Cs-133 outer
  #aod-box-tl(0.38, 1.42, 7.64, 7.16, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.54,
    w: 7.52,
    h: 6.92,
    pad: (left: 1.08, right: 0.30, top: 0.72, bottom: 1.24),
    title: [(a) Counter- vs co-chiral beats $cal(B)^(-), cal(B)^(+)$],
    title-size: 7.4pt,
    xlabel: [Native cluster declaration ($a":"b":"c"::"L$)],
    ylabel: [Exact beat ratio $cal(B)^(minus.plus)_(upright("chiral"))$],
    xlim: (0.35, 5.65),
    ylim: (0.78, 1.28),
    xticks: (
      (1.0, [H \ 1:0:1::6]),
      (2.0, [D \ 1:1:1::6]),
      (3.0, [T (1h) \ 1:2:1::6]),
      (4.0, [T (2h) \ 1:2:1::6]),
      (5.0, [Cs outer \ 3:2:1::16]),
    ),
    x-tick-dy: 0.38,
    xlabel-dy: 0.96,
    yticks: (0.80, 0.90, 1.00, 1.10, 1.20),
    x-tick-size: 6.5pt,
    y-tick-size: 6.8pt,
    ylabel-dx: 0.82,
    grid-y: true,
    layers: (
      (type: "hline", y: 1.0, stroke: (paint: aod-pal.slate, thickness: 0.85pt, dash: "dashed")),
      (
        type: "grouped-bars",
        xs: xs,
        group-w: 0.68,
        base: 0.78,
        series: (
          (ys: counter-ys, fill: aod-pal.blue, stroke: 0.45pt + aod-pal.axis),
          (ys: co-ys, fill: aod-pal.teal, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-right",
      col-w: 3.10,
      size: 6.8pt,
      items: (
        (kind: "patch", color: aod-pal.blue, label: [counter-chiral $cal(B)^(-)$]),
        (kind: "patch", color: aod-pal.teal, label: [co-chiral $cal(B)^(+)$]),
      ),
    ),
  )

  // Panel B (Right): Live Exact Rational Ledger, Parity, & L=6 <-> L=16 Rotor Reduction
  #aod-box-tl(8.20, 1.42, 6.42, 7.16, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(11.41, 1.72, [*(b) Live parity, contrast & $L = 16$ reduction*], size: 7.4pt, box-w: 6.20, box-h: 0.34)

  #aod-box-tl(
    8.38, 2.02, 6.06, 2.84,
    [#text(size: 6.7pt)[
      *Exact Coord-$0$ H/D/T beats ($L = 6$, RC-049):* \
      • *H* (#r-h.spec): $R D = #r-h.RD_core$, parity #r-h.unpaired_parity, $#r-h.counter_beat$ vs $#r-h.co_beat$ ($Delta = #r-h.beat_contrast$) \
      • *D* (#r-d.spec): $R D = #r-d.RD_core$, parity #r-d.unpaired_parity, $#r-d.counter_beat$ vs $#r-d.co_beat$ ($Delta = #r-d.beat_contrast$) \
      • *T (1h)* (#r-t1.spec): $R D = #r-t1.RD_core$, parity #r-t1.unpaired_parity, $#r-t1.counter_beat$ vs $#r-t1.co_beat$ ($Delta = #r-t1.beat_contrast$) \
      • *T (2h)* (#r-t2.spec): $R D = #r-t2.RD_core$, parity #r-t2.unpaired_parity, $#r-t2.counter_beat$ vs $#r-t2.co_beat$ ($Delta = #r-t2.beat_contrast$)
    ]],
    stroke: 0.8pt + aod-pal.blue,
    fill: white,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.38em,
  )

  #aod-box-tl(
    8.38, 5.00, 6.06, 2.12,
    [#text(size: 6.7pt)[
      *Cs-$133$ heavy enclosure ($L = #cs-full.enclosure_L$, $k = 6$, RC-050):* \
      • *Full:* $R D = #cs-full.RD_fuse$, parity #cs-full.unpaired_parity, cap $= #cs-full.cap_4d$, rotor #cs-full.rotor_endo_exo \
      • *Outer* (3:2:1::16): $R D = #cs-outer.RD_fuse$, $#cs-outer.counter_beat$ vs $#cs-outer.co_beat$, cap $= #cs-outer.cap_4d$, rotor #cs-outer.rotor_endo_exo \
      • *Scale reduction:* $200 k^2, 200 k arrow.r 200$ identically at $L = 6$ ($k = 1$).
    ]],
    stroke: 0.8pt + aod-pal.teal,
    fill: aod-pal.tint-green,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.38em,
  )

  #aod-box-tl(
    8.38, 7.26, 6.06, 1.14,
    [#text(size: 6.6pt)[
      *$sans("Q")_(upright("ext"))$ quarantine lock:* H/D/Cs Hz values stay downstream (HOLD\_UNCALIBRATED\_Q4\_SPIN\_MULTIPLET\_MAP); Tritium stays behind HOLD\_PRIMARY\_SOURCE\_TRANSCRIPTION.
    ]],
    stroke: 0.8pt + aod-pal.purple,
    fill: aod-pal.tint-purple,
    align-mode: left + horizon,
    inset: 4pt,
    leading: 0.36em,
  )

  // Bottom invariant bar
  #aod-box-tl(
    0.38, 8.78, 14.24, 0.86,
    [#text(size: 7.1pt, weight: "bold")[Engine vectors RC-049 & RC-050: identical unpaired chiral parity (1,0,1) links Protium, Tritium, and Cs-$133$ outer-group 3:2:1::16, while scale factor $k = (L - 4) slash 2$ reduces heavy-enclosure rotor capacities exactly to canonical $L = 6$ (cap $= 200$).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
    leading: 0.35em,
  )
]
