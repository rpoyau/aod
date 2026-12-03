// Authored native Typst vector figure: heavy-metals-frg-awareness-atlas (Manual §10)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/heavy_metals_frg_awareness_shells.csv)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 10.8

#let _rat-float(s) = {
  let parts = s.split("/")
  if parts.len() == 2 {
    float(parts.at(0)) / float(parts.at(1))
  } else {
    float(s)
  }
}

#let hm-rows = csv("/manual/data/boundary_sadar/heavy_metals_frg_awareness_shells.csv", row-type: dictionary)
#let r-xe132 = hm-rows.find(r => r.record_id == "Xe_132")
#let r-yb174 = hm-rows.find(r => r.record_id == "Yb_174")
#let r-yb171 = hm-rows.find(r => r.record_id == "Yb_171")
#let r-yb176 = hm-rows.find(r => r.record_id == "Yb_176")
#let r-pb208 = hm-rows.find(r => r.record_id == "Pb_208")
#let r-pb207 = hm-rows.find(r => r.record_id == "Pb_207")
#let r-pb206 = hm-rows.find(r => r.record_id == "Pb_206")
#let r-po210 = hm-rows.find(r => r.record_id == "Po_210")

#let xs = (1.0, 2.0, 3.0, 4.0, 5.0)
#let gd-ys = (
  _rat-float(r-xe132.gate_density),
  _rat-float(r-yb174.gate_density),
  _rat-float(r-yb171.gate_density),
  _rat-float(r-pb208.gate_density),
  _rat-float(r-po210.gate_density),
)
#let cobeat-ys = (
  _rat-float(r-xe132.frg_co_beat),
  _rat-float(r-yb174.frg_co_beat),
  _rat-float(r-yb171.frg_co_beat),
  _rat-float(r-pb208.frg_co_beat),
  _rat-float(r-po210.frg_co_beat),
)
#let slope-ys = (
  _rat-float(r-xe132.radial_occ_slope),
  _rat-float(r-yb174.radial_occ_slope),
  _rat-float(r-yb171.radial_occ_slope),
  _rat-float(r-pb208.radial_occ_slope),
  _rat-float(r-po210.radial_occ_slope),
)

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Multi-$1":"2$ Fractal Field Ring Gate ($sans("C")_6 dots.h sans("C")_(18)$), REOS & Po-210 closure],
    subtitle: [Live RC-052 CSV: Xe-132 ($sans("C")_(16)$, $1404 slash 25$), Yb-174/171/176 ($4 slash 18$), Pb-208/207/206 ($16 slash 18$), Po-210 ($18 slash 18$)],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.7pt,
    subtitle-size: 6.8pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Panel A (Left): Outer gate density, FRG co-beat, & radial occupancy slope across Xe, Yb, Pb, Po
  #aod-box-tl(0.38, 1.44, 7.20, 7.84, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.56,
    w: 7.08,
    h: 7.60,
    pad: (left: 1.04, right: 0.36, top: 0.74, bottom: 1.30),
    title: [(a) Outer density, FRG beat & radial slope],
    title-size: 6.9pt,
    xlabel: [Coord-0 multi-$1":"2$ stack ($sans("C")_(16)$ & $sans("C")_(18)$)],
    ylabel: [Exact rational ratio],
    xlim: (0.35, 5.65),
    ylim: (0.0, 1.24),
    xticks: (
      (1.0, [Xe-132 \ $4 slash 16$]),
      (2.0, [Yb-174 \ $4 slash 18$]),
      (3.0, [Yb-171 \ $4 slash 18$]),
      (4.0, [Pb-208 \ $16 slash 18$]),
      (5.0, [Po-210 \ $18 slash 18$]),
    ),
    x-tick-dy: 0.38,
    xlabel-dy: 0.96,
    yticks: (0.0, 0.25, 0.50, 0.75, 1.00),
    x-tick-size: 6.1pt,
    y-tick-size: 6.7pt,
    ylabel-dx: 0.80,
    grid-y: true,
    layers: (
      (
        type: "grouped-bars",
        xs: xs,
        group-w: 0.72,
        base: 0.0,
        series: (
          (ys: gd-ys, fill: aod-pal.navy, stroke: 0.45pt + aod-pal.axis),
          (ys: cobeat-ys, fill: aod-pal.teal, stroke: 0.45pt + aod-pal.axis),
          (ys: slope-ys, fill: aod-pal.orange, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 3.15,
      size: 6.2pt,
      items: (
        (kind: "patch", color: aod-pal.navy, label: [Outer gate density $s slash L$]),
        (kind: "patch", color: aod-pal.teal, label: [FRG co-beat $cal(B)^(+)_(upright("FRG"))$]),
        (kind: "patch", color: aod-pal.orange, label: [Radial slope $(1 - s slash L) slash 2$]),
      ),
    ),
  )

  // Panel B (Right): Rational RG8 Screening, Single-Edge Op_e, Single-Control REOS, & Po-210 Stoichiometry
  #aod-box-tl(7.76, 1.44, 6.86, 7.84, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(11.19, 1.72, [*(b) Rational RG8, single-control REOS & Po-210 balance*], size: 7.0pt, box-w: 6.60, box-h: 0.34)

  #aod-box-tl(
    7.94, 2.00, 6.50, 2.62,
    [#text(size: 6.2pt)[
      *Rational $T^(times)_(upright("val")) in bb(Q)_(> 0)$ & $3":"4$ parity:* \
      • *Xe-132* ($sans("C")_(16)$): $T^0 arrow.r T^(times) = #r-xe132.T_val_0_to_x$ ($#r-xe132.frg_screening$), $S_1 arrow.r S_2 = #r-xe132.valence_S1_S2$ \
      • *Yb-174/176 vs 171*: $#r-yb174.T_val_0_to_x$ ($#r-yb174.frg_screening$); 174 & 176 contrast $#r-yb174.hyperfine_34_contrast$ ($Delta cal(B)^(+) = 102 slash 7129823$) vs 171 $#r-yb171.hyperfine_34_contrast$ \
      • *Pb-208/206 vs 207*: $#r-pb208.T_val_0_to_x$ ($#r-pb208.frg_screening$); contrast $#r-pb208.hyperfine_34_contrast$ vs $#r-pb207.hyperfine_34_contrast$
    ]],
    stroke: 0.8pt + aod-pal.blue,
    fill: white,
    align-mode: left + horizon,
    inset: 4.2pt,
    leading: 0.40em,
  )

  #aod-box-tl(
    7.94, 4.74, 6.50, 2.74,
    [#text(size: 6.1pt)[
      *Occupancy single-edge $op("Op")_e = 1$, REOS & ceiling gate:* \
      • *Fixed-species REOS ($L arrow.r L + 2$):* $lambda_a = + 1 slash 72$ (Xe), $+ 1 slash 90$ (Yb), $+ 2 slash 45$ (Pb), $+ 1 slash 20$ & $+ 171$ (Po); single peer weight $op("Op")_e = #r-yb174.single_edge_Op$ \
      • *Ceiling-only exposure:* Po-210 ($g_(upright("open")) = 0$, $X_(upright("sh")) = #r-po210.X_shedding$) sets rung $7$; open-ring overload $(82, 149, 82)$ holds exposure $= 0$ \
      • *Stoichiometry:* $(84, 126, 84) = (82, 124, 82) + (2, 2, 0) + (0, 0, 2)$
    ]],
    stroke: 0.8pt + aod-pal.teal,
    fill: aod-pal.tint-green,
    align-mode: left + horizon,
    inset: 4.2pt,
    leading: 0.40em,
  )

  #aod-box-tl(
    7.94, 7.60, 6.50, 1.52,
    [#text(size: 6.1pt)[
      *$sans("Q")_(upright("ext"))$ firewall & passivity:* Banerjee *EPL* 63 (2003) Yb, Moscatelli (1982) Pb, and Kondev *NDS* 201 (2025) Po-210 held at residual UNCOMPUTED until $lambda_(cal(Y))$ (RG12) is bound; trace-on $==$ trace-off edges byte-identical.
    ]],
    stroke: 0.8pt + aod-pal.purple,
    fill: aod-pal.tint-purple,
    align-mode: left + horizon,
    inset: 4.0pt,
    leading: 0.40em,
  )

  // Bottom invariant bar
  #aod-box-tl(
    0.38, 9.48, 14.24, 0.94,
    [#text(size: 6.4pt, weight: "bold")[Multi-$1":"2$ closure (RC-052): rational $T^(times)_(upright("val")) in bb(Q)_(> 0)$ ($1404 slash 25$ on Xe-132), occupancy single-edge $op("Op")_e = 1$, fixed-species REOS $lambda_a$, and Po-210 $(82, 124, 82) + (2, 2, 0) + (0, 0, 2)$ stoichiometry.]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
    leading: 0.36em,
  )
]
