// Authored native Typst vector figure: rings-and-star-orbits-shell-seating (Manual §12)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/scale_invariant_rings_and_star_orbits.csv)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 10.0

#let all-rows = csv("/manual/data/boundary_sadar/scale_invariant_rings_and_star_orbits.csv", row-type: dictionary)
#let enc-rows = all-rows.filter(r => r.section == "enclosure_sweep")
#let cad-rows = all-rows.filter(r => r.section == "cadence_shell")

// Parse enclosure sweep live: L, P_D, C_close, X_shed
#let enc-xs = range(enc-rows.len()).map(i => float(i + 1))
#let enc-pd = enc-rows.map(r => {
  let kv = r.metric_exact.split(";").at(0)
  float(kv.split("=").at(1))
})
#let enc-cclose = enc-rows.map(r => {
  let kv = r.metric_exact.split(";").at(1)
  float(kv.split("=").at(1))
})
#let enc-xshed = enc-rows.map(r => int(r.value_or_X.split("=").at(1)))
#let enc-fills = enc-xshed.map(x => if x > 0 { aod-pal.orange } else { aod-pal.blue })
#let enc-xticks = range(enc-rows.len()).map(i => {
  let lbl = enc-rows.at(i).record_id.slice(2)
  (float(i + 1), [$sans("C")_#lbl$])
})

// Parse cadence shell records live (Rank r=1 & r=2)
#let cad-xs = range(cad-rows.len()).map(i => float(i + 1))
#let cad-ys = cad-rows.map(r => float(r.value_or_X))
#let cad-fills = cad-rows.map(r => {
  if r.regime == "YRO_GAP_CLEARING_LOCATOR" or r.regime == "YRO_GAP_CLEARING_KICK" {
    aod-pal.orange
  } else if r.regime == "BOUNDARY_CADENCE_STEP" or r.regime == "BOUNDARY_STEP" {
    aod-pal.slate
  } else if r.rank == "1" {
    aod-pal.teal
  } else {
    aod-pal.blue
  }
})
#let short-cad-lbl(r) = {
  let id = r.record_id
  if id == "saturn_cassini_mimas_2_1" { [Sat 2:1] }
  else if id == "saturn_cb_boundary_3_1" { [Sat 3:1] }
  else if id == "saturn_outer_a_7_6" { [Sat 7:6] }
  else if id == "galilean_io_europa_2_1" { [Io-Eu] }
  else if id == "galilean_europa_ganymede_2_1" { [Eu-Ga] }
  else if id == "galilean_io_ganymede_4_1" { [Io-Ga] }
  else if id == "kirkwood_3_1_gap" { [K 3:1] }
  else if id == "kirkwood_5_2_gap" { [K 5:2] }
  else if id == "kirkwood_7_3_gap" { [K 7:3] }
  else if id == "kirkwood_2_1_gap" { [K 2:1] }
  else if id == "jupiter_saturn_5_2_shell" { [J-S 5:2] }
  else if id == "neptune_pluto_3_2_shell" { [N-P 3:2] }
  else { [E-V 13:8] }
}
#let cad-xticks = range(cad-rows.len()).map(i => (float(i + 1), short-cad-lbl(cad-rows.at(i))))

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Conditional D0 cadence-shell fixture: Rank $r = 1$ rings/moons & $r = 2$ star-system orbits],
    subtitle: [Live RC-051 CSV outputs: Ditrion ($R D = 21$) sweep $sans("C")_6 dots.h sans("C")_(12)$ & conditional law $(r_(upright("out")) slash r_(upright("in")))^3 = (op("biz")^(T F)_(upright("in") bar.v upright("out")))^2$],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.6pt,
    subtitle-size: 7.0pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Panel A (Left): Enclosure Parity Sweep C_6..C_12 (P_D vs C_close & X_shed in {0, 3})
  #aod-box-tl(0.38, 1.42, 5.46, 7.16, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.54,
    w: 5.34,
    h: 6.92,
    pad: (left: 1.02, right: 0.28, top: 0.72, bottom: 1.24),
    title: [(a) Ditrion ($R D = 21$) $P_D$ vs $C_(upright("close"))$],
    title-size: 7.2pt,
    xlabel: [Enclosure $sans("C")_L$ ($X_(upright("shed")) in {0, 3}$)],
    ylabel: [Cycle load $P_D$ & capacity $C_(upright("close"))$],
    xlim: (0.35, 7.65),
    ylim: (0.0, 52.0),
    xticks: enc-xticks,
    x-tick-dy: 0.34,
    xlabel-dy: 0.92,
    yticks: (0, 12, 24, 36, 48),
    x-tick-size: 6.7pt,
    y-tick-size: 6.8pt,
    ylabel-dx: 0.76,
    grid-y: true,
    layers: (
      (
        type: "bars",
        xs: enc-xs,
        ys: enc-pd,
        bar-w: 0.62,
        fills: enc-fills,
        stroke: 0.45pt + aod-pal.axis,
      ),
      (
        type: "line",
        xs: enc-xs,
        ys: enc-cclose,
        stroke: 1.25pt + aod-pal.navy,
        marker: "circle",
        marker-r: 2.1,
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 2.80,
      size: 6.5pt,
      items: (
        (kind: "patch", color: aod-pal.blue, label: [even seated ($X=0$)]),
        (kind: "patch", color: aod-pal.orange, label: [odd Yro ($X=3$)]),
        (kind: "line", color: aod-pal.navy, marker: "circle", label: [cap $C_(upright("close"))$]),
      ),
    ),
  )

  // Panel B (Right): Rank r=1 Ring/Moon & Rank r=2 Kirkwood/Orbital Cadence-Shell Law (log-y)
  #aod-box-tl(6.02, 1.42, 8.60, 7.16, [], stroke: 0.85pt + aod-pal.teal, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 6.08,
    y0: 1.54,
    w: 8.48,
    h: 6.92,
    pad: (left: 1.08, right: 0.58, top: 0.72, bottom: 1.44),
    title: [(b) Conditional $(r_(upright("out")) slash r_(upright("in")))^3 = (op("biz")^(T F)_(upright("in") bar.v upright("out")))^2$ ($r = 1, 2$)],
    title-size: 7.2pt,
    xlabel: [Rank $r = 1$ rings/moons (1--6)  |  Rank $r = 2$ gaps/orbits (7--13)],
    ylabel: [Exact $(r_(upright("out")) slash r_(upright("in")))^3$ (log)],
    xlim: (0.25, 13.85),
    ylim: (1.0, 56.0),
    ylog: true,
    xticks: cad-xticks,
    x-tick-angle: -38deg,
    x-tick-dy: 0.56,
    xlabel-dy: 1.18,
    yticks: ((1.0, [$1$]), (2.0, [$2$]), (4.0, [$4$]), (9.0, [$9$]), (16.0, [$16$]), (36.0, [$36$])),
    x-tick-size: 6.2pt,
    y-tick-size: 6.8pt,
    ylabel-dx: 0.82,
    grid-y: true,
    layers: (
      (
        type: "bars",
        xs: cad-xs,
        ys: cad-ys,
        bar-w: 0.58,
        fills: cad-fills,
        stroke: 0.45pt + aod-pal.axis,
      ),
    ),
    legend: (
      pos: "top-right",
      col-w: 2.95,
      size: 6.4pt,
      items: (
        (kind: "patch", color: aod-pal.orange, label: [Yro gap-clearing locator]),
        (kind: "patch", color: aod-pal.teal, label: [Rank $1$ seated shell]),
        (kind: "patch", color: aod-pal.blue, label: [Rank $2$ seated orbit]),
        (kind: "patch", color: aod-pal.slate, label: [boundary cadence step]),
      ),
    ),
  )

  // Bottom Boundary-Separation Invariant Bar
  #aod-box-tl(
    0.38, 8.78, 14.24, 0.86,
    [#text(size: 6.9pt, weight: "bold")[D0 vs O0 separation lock (RC-051 vs RC-040): All $20$ Ditrion ($R D = 21$) enclosure & declared-cadence rows evaluate with exact residual $0$; O0 solar records (Mercury, Light bending, Redshift) remain gated under HOLD\_MISSING\_NATIVE\_SOLAR\_PRODUCER.]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
    leading: 0.35em,
  )
]
