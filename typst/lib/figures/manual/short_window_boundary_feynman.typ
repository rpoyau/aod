// Authored native Typst vector figure: short-window-boundary-feynman (Manual)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/short_window_rcd_dec_ledger.csv, manual/data/boundary_sadar/packet_two_boundary_route_dec.csv)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 13.4
#let y-off = 0.62

#let rows = csv("/manual/data/boundary_sadar/short_window_rcd_dec_ledger.csv", row-type: dictionary)
#let rt-rows = csv("/manual/data/boundary_sadar/packet_two_boundary_route_dec.csv", row-type: dictionary)
#let xs = range(rows.len()).map(i => float(i + 1))
#let ys-p = rows.map(r => float(r.p_D))
#let ys-q = rows.map(r => float(r.Q_D))
#let r-yro = rows.at(3)
#let r-t4 = rows.at(7)

#let rt-pos = rt-rows.filter(r => r.arm_id == "route_seated_01")
#let rt-ref = rt-rows.filter(r => r.arm_id == "ctrl_reflected_02")
#let rt-trn = rt-rows.at(6)
#let rt-pos-fin = rt-pos.at(3)
#let rt-ref-fin = rt-ref.at(1)

// Linear cut scale for Panel (c) two-boundary routed packet timeline k in [0, 12]
#let rx-lo = 1.68
#let rx-hi = 7.74
#let map-rt-x(k) = rx-lo + (float(k) / 12.0) * (rx-hi - rx-lo)

// Matched-window arm summary series for Panel (d)
#let arm-xs = (1.0, 2.0, 3.0)
#let arm-act = (float(rt-pos-fin.active_pD), float(rt-ref-fin.active_pD), float(rt-trn.active_pD))
#let arm-pnd = (float(rt-pos-fin.pending_QD), float(rt-ref-fin.pending_QD), float(rt-trn.pending_QD))
#let arm-ret = (float(rt-pos-fin.retained_rec_burden), float(rt-ref-fin.retained_rec_burden), float(rt-trn.retained_rec_burden))

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Short-window RCD gate $bar.v omega bar.v$, $p^D + Q^D = 3 R D$ & two-boundary routed packet audit],
    subtitle: [Scoped window clipping (RC-038) kept distinct from two-boundary routed emission-to-reception (packet_two_boundary_route_dec.csv).],
    top-y: 0.25,
    pad-x: 0.35,
    title-size: 9.0pt,
    subtitle-size: 6.8pt,
    gap-cm: 0.10,
  )

  // Panel A (Top-Left): Boundary-Feynman Window-Gate Clipping Schematic (RC-038)
  #aod-box-tl(0.36, 1.28 + y-off, 6.46, 5.06, [], stroke: 0.85pt + aod-pal.navy, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(3.59, 1.52 + y-off, [*(a) Window gate $B_(omega)$ & shedding split (RC-038)*], size: 7.3pt, box-w: 6.2, box-h: 0.28)

  #aod-chiral-vertex(1.26, 2.86 + y-off, [$R D$ \ $9,61,137$], r: 0.46, fill: white, stroke: 1.05pt + aod-pal.navy, text-size: 6.4pt)
  #aod-arrow(1.76, 2.86 + y-off, 2.98, 2.86 + y-off, stroke: 1.15pt + aod-pal.blue)
  #aod-text(2.37, 2.56 + y-off, [$3 R D$], size: 6.7pt, weight: "bold", box-w: 1.1, box-h: 0.24)

  #aod-boundary-wall(3.08, 1.98 + y-off, 3.08, 3.82 + y-off, stroke: 1.15pt + aod-pal.purple, hatch-side: 1, hatch-count: 6, double-line: true)
  #aod-text(3.08, 1.80 + y-off, [$B_(omega)$], size: 6.7pt, weight: "bold", box-w: 0.9, box-h: 0.24)

  #aod-arrow(3.22, 2.48 + y-off, 4.58, 2.26 + y-off, stroke: 1.1pt + aod-pal.teal)
  #aod-box-tl(4.62, 1.94 + y-off, 1.94, 0.64, [$p^D = 3 rho^D_(omega)$], stroke: 0.9pt + aod-pal.teal, fill: white)

  #aod-wavy-arrow(3.22, 3.24 + y-off, 4.58, 3.48 + y-off, amp: 0.045, waves: 2.0, stroke: 1.0pt + aod-pal.amber)
  #aod-box-tl(4.62, 3.16 + y-off, 1.94, 0.64, [$Q^D$ overhang], stroke: 0.9pt + aod-pal.gold, fill: aod-pal.tint-amber)

  #aod-box-tl(
    0.54, 4.02 + y-off, 6.10, 2.16,
    [#text(size: 6.5pt)[
      *Exact conservation & yro trigger (RC-038):* \
      *(1)* All $8$ rows satisfy $p^D + Q^D = 3 R D$ ($27, 183, 411$). \
      *(2)* Short/even windows ($bar.v omega bar.v in \{2, 4, 6\}$) keep $p^D <= C_(upright("close"))$, $X_(upright("shedding")) = 0$ ($3":"4, 6$: $p^D = #r-t4.p_D$, $Q^D = #r-t4.Q_D$). \
      *(3)* Odd $(1":"2, 9)$ exhausts $Q^D = #r-yro.Q_D$, exceeds $sans("C")_8 = #r-yro.C_close$ ($X_(upright("shedding")) = #r-yro.X_shedding$).
    ]],
    stroke: 0.8pt + aod-pal.navy,
    fill: white,
    align-mode: left + horizon,
    inset: 3.5pt,
    leading: 0.34em,
  )

  // Panel B (Top-Right): Grouped Bar Chart of p^D and Q^D across all 8 rows
  #aod-box-tl(7.00, 1.28 + y-off, 7.64, 5.06, [], stroke: 0.85pt + aod-pal.teal, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 7.08,
    y0: 1.36 + y-off,
    w: 7.46,
    h: 4.90,
    pad: (left: 1.10, right: 0.32, top: 0.62, bottom: 1.08),
    title: [(b) Clipped pressure $p^D$ vs pending $Q^D$ (8 rows)],
    title-size: 7.1pt,
    xlabel: [Support : window $(p":"q, bar.v omega bar.v)$],
    ylabel: [Channel counts ($C_3 = 3$)],
    xlim: (0.3, 8.7),
    ylim: (0.0, 440.0),
    xticks: (
      (1, [$1":"2,2$]),
      (2, [$1":"2,4$]),
      (3, [$1":"2,6$]),
      (4, [$1":"2,9$]),
      (5, [$3":"3,4$]),
      (6, [$3":"3,6$]),
      (7, [$3":"4,4$]),
      (8, [$3":"4,6$]),
    ),
    x-tick-angle: -26deg,
    x-tick-dy: 0.38,
    xlabel-dy: 0.88,
    yticks: (0, 100, 200, 300, 400),
    x-tick-size: 6.6pt,
    y-tick-size: 6.6pt,
    ylabel-dx: 0.86,
    layers: (
      (
        type: "grouped-bars",
        xs: xs,
        group-w: 0.72,
        series: (
          (ys: ys-p, fill: aod-pal.teal, stroke: 0.45pt + aod-pal.axis),
          (ys: ys-q, fill: aod-pal.amber, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-left",
      cols: 1,
      col-w: 3.10,
      size: 6.6pt,
      items: (
        (kind: "patch", color: aod-pal.teal, label: [Active $p^D = 3 rho^D_(omega)$]),
        (kind: "patch", color: aod-pal.amber, label: [Pending $Q^D$]),
      ),
    ),
  )

  // Panel C (Bottom-Left): End-to-End Two-Boundary Routed Packet Timeline (separate D0 fixture)
  #aod-box-tl(0.36, 6.50 + y-off, 7.82, 4.92, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-purple, radius: 4pt)
  #aod-text(4.27, 6.72 + y-off, [*(c) Two-boundary packet route vs controls*], size: 7.0pt, box-w: 7.55, box-h: 0.26)
  #aod-text(4.27, 6.99 + y-off, [Origin #rt-pos-fin.prior_origin | #rt-pos-fin.packet_id | outward $hat(n)_(upright("out"))$], size: 6.1pt, box-w: 7.62, box-h: 0.22)

  // Sender lane dT_R_emit
  #aod-text(0.48, 7.56 + y-off, [$partial_T R_(upright("emit"))$], size: 6.5pt, weight: "bold", anchor: "left", box-w: 1.12, box-h: 0.26)
  #aod-line(rx-lo, 7.56 + y-off, rx-hi, 7.56 + y-off, stroke: 0.95pt + aod-pal.blue)
  // Cut 4 origin, Cut 6 truncated control, Cut 9 committed exit (+1)
  #{
    let x4 = map-rt-x(rt-pos.at(0).cut)
    let x6 = map-rt-x(rt-trn.cut)
    let x9 = map-rt-x(rt-pos.at(1).cut)
    let x10 = map-rt-x(rt-pos.at(2).cut)
    let x12 = map-rt-x(rt-pos.at(3).cut)

    aod-marker(x4, 7.56 + y-off, kind: "circle", r-pt: 2.4, color: aod-pal.blue)
    aod-text(x4, 7.31 + y-off, [$k=4$ cert], size: 6.2pt, box-w: 1.15, box-h: 0.20)

    aod-marker(x6, 7.56 + y-off, kind: "open-circle", r-pt: 2.6, color: aod-pal.gold)
    aod-text(x6, 7.82 + y-off, [$(0,6]$ clip $Q^D=9$], size: 6.2pt, box-w: 2.20, box-h: 0.20)

    aod-marker(x9, 7.56 + y-off, kind: "circle", r-pt: 2.6, color: aod-pal.teal)
    aod-text(x9 - 0.06, 7.31 + y-off, [$k=9$ exit $+1$ ($+5$)], size: 6.2pt, box-w: 2.25, box-h: 0.20)

    // Route arrow gamma_shed from sender exit (k=9) to receiver entry (k=10)
    aod-arrow(x9, 7.64 + y-off, x10, 8.44 + y-off, stroke: 1.15pt + aod-pal.purple)
    aod-text(x10 + 0.42, 8.02 + y-off, [$gamma_(upright("shed"))$], size: 6.3pt, weight: "bold", box-w: 0.90, box-h: 0.20)

    // Receiver lane dT_R_rec (positive seated route)
    aod-text(0.48, 8.52 + y-off, [$partial_T R_(upright("rec"))$ \ (seated)], size: 6.3pt, weight: "bold", anchor: "left", box-w: 1.12, box-h: 0.44)
    aod-line(rx-lo, 8.52 + y-off, rx-hi, 8.52 + y-off, stroke: 0.95pt + aod-pal.teal)
    aod-marker(x10, 8.52 + y-off, kind: "circle", r-pt: 2.5, color: aod-pal.teal)
    aod-text(x10 - 1.18, 8.28 + y-off, [$k=10$ in $-1$ ($-5$)], size: 6.2pt, box-w: 2.10, box-h: 0.20)
    aod-marker(x12, 8.52 + y-off, kind: "circle", r-pt: 2.7, color: aod-pal.purple)
    aod-text(x12 + 0.10, 8.78 + y-off, [$k=12$ seated ($Delta=+5$)], size: 6.2pt, anchor: "right", box-w: 2.55, box-h: 0.20)

    // Receiver reflected control lane (dashed crimson + cross markers)
    aod-text(0.48, 9.32 + y-off, [$partial_T R_(upright("rec"))$ \ (reflect)], size: 6.3pt, anchor: "left", box-w: 1.12, box-h: 0.44)
    aod-line(rx-lo, 9.32 + y-off, rx-hi, 9.32 + y-off, stroke: (paint: aod-pal.crimson, thickness: 0.90pt, dash: "dashed"))
    aod-marker(x10, 9.32 + y-off, kind: "cross", r-pt: 2.5, color: aod-pal.crimson)
    aod-marker(x12, 9.32 + y-off, kind: "cross", r-pt: 2.5, color: aod-pal.crimson)
    aod-text(x12 + 0.12, 9.58 + y-off, [blocked: $-1$ at $10$, $+1$ at $12$ (net $0$, ret $0$, certs NONE)], size: 6.0pt, anchor: "right", box-w: 6.15, box-h: 0.20)
  }

  // Shared cut axis [0, 12] for Panel (c)
  #aod-line(rx-lo, 9.94 + y-off, rx-hi, 9.94 + y-off, stroke: 0.8pt + aod-pal.axis)
  #for tk in (0, 4, 6, 9, 10, 12) {
    let tx = map-rt-x(tk)
    aod-line(tx, 9.89 + y-off, tx, 9.99 + y-off, stroke: 0.75pt + aod-pal.axis)
    aod-text(tx, 10.14 + y-off, [$#tk$], size: 6.2pt, box-w: 0.42, box-h: 0.18)
  }
  #aod-text(4.71, 10.44 + y-off, [Ordered cut $k$ on matched $(0, 12]$ vs clipped $(0, 6]$], size: 6.2pt, box-w: 6.20, box-h: 0.20)
  #aod-text(4.27, 11.14 + y-off, [Certs: emit cert_emit\@k2;k4; rec cert_rec\@k11;k12 (distinct from RC-047/048/038)], size: 6.0pt, box-w: 7.62, box-h: 0.20)

  // Panel D (Bottom-Right): Matched-Window Active, Pending & Receiver-Retained Burden
  #aod-box-tl(8.34, 6.50 + y-off, 6.30, 4.92, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 8.42,
    y0: 6.58 + y-off,
    w: 6.14,
    h: 4.74,
    pad: (left: 0.98, right: 0.28, top: 0.64, bottom: 1.00),
    title: [(d) Matched-window burden & retention],
    title-size: 7.0pt,
    xlabel: [Routed arm & cutoff window],
    ylabel: [Burden (trit-step)],
    xlim: (0.4, 3.6),
    ylim: (0.0, 32.0),
    xticks: (
      (1, [Seated $(0,12]$]),
      (2, [Reflect $(0,12]$]),
      (3, [Trunc $(0,6]$]),
    ),
    x-tick-dy: 0.24,
    xlabel-dy: 0.74,
    yticks: (0, 9, 18, 27),
    x-tick-size: 6.4pt,
    y-tick-size: 6.4pt,
    ylabel-dx: 0.74,
    layers: (
      (
        type: "grouped-bars",
        xs: arm-xs,
        group-w: 0.72,
        series: (
          (ys: arm-act, fill: aod-pal.teal, stroke: 0.45pt + aod-pal.axis),
          (ys: arm-pnd, fill: aod-pal.amber, stroke: 0.45pt + aod-pal.axis),
          (ys: arm-ret, fill: aod-pal.purple, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-right",
      cols: 1,
      col-w: 2.35,
      size: 6.3pt,
      items: (
        (kind: "patch", color: aod-pal.teal, label: [Active $p^D$]),
        (kind: "patch", color: aod-pal.amber, label: [Pending $Q^D$]),
        (kind: "patch", color: aod-pal.purple, label: [Rec. retained]),
      ),
    ),
  )

  // Bottom invariant bar
  #aod-box-tl(
    0.36, 12.18, 14.28, 0.88,
    [#text(size: 6.7pt, weight: "bold")[Engine vectors RC-030 & RC-038 ($sum T_0 = 410$, $sum T^times = 448$; $p^D + Q^D = 3 R D$, $X_(upright("shedding")) = #r-yro.X_shedding$ at $1":"2, 9$) plus dedicated D0 two-boundary routed packet fixture (pkt_route_E2_01 vs reflected pkt_ctrl_refl_02 & $(0,6]$ truncated $Q^D = 9$; distinct declarations from RC-047/048).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 3.5pt,
    leading: 0.34em,
  )
]
