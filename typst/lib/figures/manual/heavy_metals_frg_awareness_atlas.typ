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
#let r-yb174 = hm-rows.at(0)
#let r-yb171 = hm-rows.at(1)
#let r-pb208 = hm-rows.at(2)
#let r-pb207 = hm-rows.at(3)
#let r-po210 = hm-rows.at(4)

#let xs = (1.0, 2.0, 3.0, 4.0, 5.0)
#let gd-ys = (
  _rat-float(r-yb174.gate_density),
  _rat-float(r-yb171.gate_density),
  _rat-float(r-pb208.gate_density),
  _rat-float(r-pb207.gate_density),
  _rat-float(r-po210.gate_density),
)
#let cobeat-ys = (
  _rat-float(r-yb174.frg_co_beat),
  _rat-float(r-yb171.frg_co_beat),
  _rat-float(r-pb208.frg_co_beat),
  _rat-float(r-pb207.frg_co_beat),
  _rat-float(r-po210.frg_co_beat),
)
#let reos-ys = (
  _rat-float(r-yb174.reos_lambda),
  _rat-float(r-yb171.reos_lambda),
  _rat-float(r-pb208.reos_lambda),
  _rat-float(r-pb207.reos_lambda),
  _rat-float(r-po210.reos_lambda),
)

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Multi-$1":"2$ heavy-metal Fractal Field Ring Gate ($sans("C")_6 dots.h sans("C")_(18)$) & Awareness shells],
    subtitle: [Live RC-052 CSV outputs: Yb-174/171 ($Z = 70$, $s = 4 slash 18$), Pb-208/207 ($Z = 82$, $s = 16 slash 18$), & Po-210 ($Z = 84 = Gamma_9$, $s = 18 slash 18$)],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.8pt,
    subtitle-size: 6.9pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Panel A (Left): Outer C_18 gate density, FRG co-beat, & REOS shadow price across Yb, Pb, Po
  #aod-box-tl(0.38, 1.44, 7.20, 7.84, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.56,
    w: 7.08,
    h: 7.60,
    pad: (left: 1.04, right: 0.36, top: 0.74, bottom: 1.30),
    title: [(a) Outer $sans("C")_(18)$ density, FRG beat & REOS $lambda_(kappa)$],
    title-size: 6.9pt,
    xlabel: [Heavy-metal Coord-0 stack ($Gamma_8 = 66$ inner gates)],
    ylabel: [Exact rational ratio],
    xlim: (0.35, 5.65),
    ylim: (0.0, 1.22),
    xticks: (
      (1.0, [Yb-174 \ $4 slash 18$]),
      (2.0, [Yb-171 \ $4 slash 18$]),
      (3.0, [Pb-208 \ $16 slash 18$]),
      (4.0, [Pb-207 \ $16 slash 18$]),
      (5.0, [Po-210 \ $18 slash 18$]),
    ),
    x-tick-dy: 0.38,
    xlabel-dy: 0.98,
    yticks: (0.0, 0.25, 0.50, 0.75, 1.00),
    x-tick-size: 6.2pt,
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
          (ys: reos-ys, fill: aod-pal.orange, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 3.15,
      size: 6.3pt,
      items: (
        (kind: "patch", color: aod-pal.navy, label: [Outer $sans("C")_(18)$ density $rho_(upright("gate"))$]),
        (kind: "patch", color: aod-pal.teal, label: [FRG co-beat $cal(B)^(+)_(upright("FRG"))$]),
        (kind: "patch", color: aod-pal.orange, label: [REOS shadow $lambda_(kappa)$]),
      ),
    ),
  )

  // Panel B (Right): RG8 Screening, Unpaired 3:4 Hyperfine Contrast, & Awareness Op / Expose_top
  #aod-box-tl(7.76, 1.44, 6.86, 7.84, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(11.19, 1.72, [*(b) FRG screening, $3":"4$ parity & Awareness ledger*], size: 7.2pt, box-w: 6.60, box-h: 0.34)

  #aod-box-tl(
    7.94, 2.00, 6.50, 2.66,
    [#text(size: 6.3pt)[
      *RG8 valence screening & unpaired $3":"4$ contrast ($m = 9$, $L = 18$):* \
      • *Yb-174 / 171* ($Z = 70$): $T^0 arrow.r T^(times) = #r-yb174.T_val_0_to_x$ ($#r-yb174.frg_screening$), $S_1 arrow.r S_2 = #r-yb174.valence_S1_S2$, contrast $#r-yb174.hyperfine_34_contrast$ vs $#r-yb171.hyperfine_34_contrast$ \
      • *Pb-208 / 207* ($Z = 82$): $T^0 arrow.r T^(times) = #r-pb208.T_val_0_to_x$ ($#r-pb208.frg_screening$), $S_1 arrow.r S_2 = #r-pb208.valence_S1_S2$, contrast $#r-pb208.hyperfine_34_contrast$ vs $#r-pb207.hyperfine_34_contrast$
    ]],
    stroke: 0.8pt + aod-pal.blue,
    fill: white,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.36em,
  )

  #aod-box-tl(
    7.94, 4.78, 6.50, 2.70,
    [#text(size: 6.3pt)[
      *Awareness operativity ($op("Op")_e = 1$), $sans("C")_(16)$ seat block & $op("Expose")^(arrow.b)_(upright("top"))$:* \
      • *Inner $sans("C")_(16)$ ($16 slash 16$):* $op("adm") = 0$ (Pauli reflection); $S_k^(+)$ vs $S_k^(+ , - upright("FRG"))$ certifies $op("Op")_(upright("FRG")) = #r-yb174.frg_Op$ \
      • *Yb & Pb ($g_(upright("open")) in brace.l 14, 2 brace.r$):* $Delta_(upright("close"))^(upright("FRG")) = #r-yb174.delta_close_FRG, #r-pb208.delta_close_FRG lt.eq 0$, $X_(upright("shed")) = 0$ \
      • *Po-210 ($Z = 84 = Gamma_9$, $18 slash 18$):* outer dwell blocked, $X_(upright("shed")) = #r-po210.X_shedding > 0$ triggers $op("Expose")^(arrow.b)_(upright("top"))$ on rung $7$ ($sans("C")_(18)$) only
    ]],
    stroke: 0.8pt + aod-pal.teal,
    fill: aod-pal.tint-green,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.36em,
  )

  #aod-box-tl(
    7.94, 7.60, 6.50, 1.52,
    [#text(size: 6.2pt)[
      *Scope & passivity firewall:* Declared D0 multi-shell FRG/Awareness model; full nuclear chain witness held for Volume II (*Matter I*); trace-on $==$ trace-off committed edges byte-identical.
    ]],
    stroke: 0.8pt + aod-pal.purple,
    fill: aod-pal.tint-purple,
    align-mode: left + horizon,
    inset: 4.2pt,
    leading: 0.36em,
  )

  // Bottom invariant bar
  #aod-box-tl(
    0.38, 9.48, 14.24, 0.94,
    [#text(size: 6.8pt, weight: "bold")[Multi-$1":"2$ closure (RC-052): cooperative $sans("C")_6 dots.h sans("C")_(16)$ FRG cross-return stabilizes Yb ($2 slash 9$, $lambda_(kappa) = 7 slash 18$) and Pb ($8 slash 9$, $lambda_(kappa) = 1 slash 18$), while $Gamma_9 = 84$ saturation triggers top-down exposure on $sans("C")_(18)$ alone.]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
    leading: 0.35em,
  )
]
