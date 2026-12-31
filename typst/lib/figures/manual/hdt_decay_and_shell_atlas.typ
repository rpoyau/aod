// Authored native Typst vector figure: hdt-decay-and-shell-atlas (Manual §10)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv, manual/data/boundary_sadar/tetratrion_decay_and_hdt_shells.csv)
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

#let hdt-all = csv("/manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv", row-type: dictionary)
#let hdt-iso = hdt-all.filter(r => r.row_kind == "isotope")
#let dec-all = csv("/manual/data/boundary_sadar/tetratrion_decay_and_hdt_shells.csv", row-type: dictionary)
#let dec-row = dec-all.at(0)
#let sys-n = dec-all.at(1)
#let sys-h = dec-all.at(2)
#let sys-d = dec-all.at(3)
#let sys-t = dec-all.at(4)

#let r-h = hdt-iso.at(0)
#let r-d = hdt-iso.at(1)
#let r-t1 = hdt-iso.at(2)
#let r-t2 = hdt-iso.at(3)

#let xs = (1.0, 2.0, 3.0, 4.0)
#let cobeat-ys = (
  _rat-float(r-h.co_beat),
  _rat-float(r-d.co_beat),
  _rat-float(r-t1.co_beat),
  _rat-float(r-t2.co_beat),
)
#let lyman-ys = (
  _rat-float(r-h.lyman_alpha_duad),
  _rat-float(r-d.lyman_alpha_duad),
  _rat-float(r-t1.lyman_alpha_duad),
  _rat-float(r-t2.lyman_alpha_duad),
)
#let balmer-ys = (
  _rat-float(r-h.balmer_alpha_duad),
  _rat-float(r-d.balmer_alpha_duad),
  _rat-float(r-t1.balmer_alpha_duad),
  _rat-float(r-t2.balmer_alpha_duad),
)

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Protium / Deuterium / Tritium seated-duad photon shells & $3":"4 arrow.r 3":"3$ open-duon decay],
    subtitle: [Live RC-049 & RC-050 CSV outputs: core-dressed $E_2^(plus.minus)$ shell transitions ($cal(B)^(+)$, Ly-$alpha$, Ba-$alpha$) vs $19 slash 50$ seated & $31 slash 50$ $E_2^0$ partition],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.8pt,
    subtitle-size: 7.0pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Panel A (Left): Core-Dressed Shell Co-Beat, Lyman-alpha, & Balmer-alpha across H, D, T(1h), T(2h)
  #aod-box-tl(0.38, 1.44, 7.20, 7.84, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.56,
    w: 7.08,
    h: 7.60,
    pad: (left: 1.06, right: 0.30, top: 0.74, bottom: 1.28),
    title: [(a) Core-dressed $E_2^(plus.minus)$ photon ladder (RC-049)],
    title-size: 7.3pt,
    xlabel: [Neutral hydrogen isotope species $(n_(33), n_(34), n_(12))$],
    ylabel: [Exact shell burden fraction],
    xlim: (0.35, 4.65),
    ylim: (0.0, 1.18),
    xticks: (
      (1.0, [H \ (1,0,1)]),
      (2.0, [D \ (1,1,1)]),
      (3.0, [T ($H_mu = 1$) \ (1,2,1)]),
      (4.0, [T ($H_mu = 2$) \ (1,2,1)]),
    ),
    x-tick-dy: 0.38,
    xlabel-dy: 0.98,
    yticks: (0.0, 0.25, 0.50, 0.75, 1.00),
    x-tick-size: 6.4pt,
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
          (ys: cobeat-ys, fill: aod-pal.navy, stroke: 0.45pt + aod-pal.axis),
          (ys: lyman-ys, fill: aod-pal.teal, stroke: 0.45pt + aod-pal.axis),
          (ys: balmer-ys, fill: aod-pal.orange, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 2.95,
      size: 6.4pt,
      items: (
        (kind: "patch", color: aod-pal.navy, label: [$cal(B)^(+)_(upright("chiral"))$ ($S_1$ scale)]),
        (kind: "patch", color: aod-pal.teal, label: [Ly-$alpha$ ($3 slash 4 dot.op cal(B)^(+)$)]),
        (kind: "patch", color: aod-pal.orange, label: [Ba-$alpha$ ($5 slash 36 dot.op cal(B)^(+)$)]),
      ),
    ),
  )

  // Panel B (Right): Live Two-Channel Decay & Stability Ledger (RC-049 & RC-050)
  #aod-box-tl(7.76, 1.44, 6.86, 7.84, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(11.19, 1.72, [*(b) Two-channel $E_2^(plus.minus)$ / $E_2^0$ ledger & stability*], size: 7.3pt, box-w: 6.60, box-h: 0.34)

  #aod-box-tl(
    7.94, 2.00, 6.50, 2.74,
    [#text(size: 6.3pt)[
      *Seated-duad ($E_2^(plus.minus)$, photon) shell shifts ($L = 6$, RC-049):* \
      • *H* #r-h.species_tuple: $R D = #r-h.RD_core$, $cal(B)^(+) = #r-h.co_beat$, Ly-$alpha = #r-h.lyman_alpha_duad$, Ba-$alpha = #r-h.balmer_alpha_duad$ \
      • *D* #r-d.species_tuple: $R D = #r-d.RD_core$, $cal(B)^(+) = #r-d.co_beat$, Ly-$alpha = #r-d.lyman_alpha_duad$ ($D slash H = 385 slash 366$) \
      • *T ($H_mu = 1$)* #r-t1.species_tuple: $R D = #r-t1.RD_core$, Ly-$alpha = #r-t1.lyman_alpha_duad$ ($T_1 slash H = 5845 slash 5368$) \
      • *T ($H_mu = 2$)* #r-t2.species_tuple: $R D = #r-t2.RD_core$, Ly-$alpha = #r-t2.lyman_alpha_duad$; intra $H_beta slash H_alpha = 27 slash 20$
    ]],
    stroke: 0.8pt + aod-pal.blue,
    fill: white,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.36em,
  )

  #aod-box-tl(
    7.94, 4.86, 6.50, 2.66,
    [#text(size: 6.3pt)[
      *Core $3":"4 arrow.r 3":"3$ decay & open-duon ($E_2^0$, $overline(nu)_e$) partition (RC-050):* \
      • *Decay:* $#dec-row.RD_or_budget$, rotor $#dec-row.seated_duad_channel$ seated vs $#dec-row.open_duon_channel$ open-duon \
      • *Free $n$* #sys-n.species_or_transition: $#sys-n.RD_or_budget$, sheds $E_2^0$, no closed photon shell \
      • *D* #sys-d.species_or_transition: $#sys-d.RD_or_budget < 137$ (fusion-stabilized; photon active) \
      • *T* #sys-t.species_or_transition: $#sys-t.RD_or_budget > 137$ (both $E_2^(plus.minus)$ & $E_2^0$ active)
    ]],
    stroke: 0.8pt + aod-pal.teal,
    fill: aod-pal.tint-green,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.36em,
  )

  #aod-box-tl(
    7.94, 7.64, 6.50, 1.48,
    [#text(size: 6.2pt)[
      *$sans("Q")_(upright("ext"))$ quarantine lock:* Maser Hz gated by HOLD\_UNCALIBRATED\_Q4\_SPIN\_MULTIPLET\_MAP; T Hz gated by HOLD\_PRIMARY\_SOURCE\_TRANSCRIPTION; #dec-row.regime_or_gate downstream.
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
    [#text(size: 6.9pt, weight: "bold")[Two-channel closure (RC-049 & RC-050): shell kicks exchange seated duads ($E_2^(plus.minus)$, photon) with exact $27 slash 20$ intra-isotope invariance, whereas $3":"4 arrow.r 3":"3$ core decay sheds unseated open duons ($E_2^0$, $31 slash 50$ missing burden, matching Tau Stage 2 RC-027).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
    leading: 0.35em,
  )
]
