// Authored native Typst vector figure: temporal-si-bridge-feynman (Manual)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/temporal_si_bridge_dec_ledger.csv, manual/data/boundary_sadar/temporal_coupled_lineages_events_dec.csv)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 11.2
#let y-off = 0.56

#let rows = csv("/manual/data/boundary_sadar/temporal_si_bridge_dec_ledger.csv", row-type: dictionary)
#let ev-rows = csv("/manual/data/boundary_sadar/temporal_coupled_lineages_events_dec.csv", row-type: dictionary)
#let r-pair = rows.at(0)
#let r-lag = rows.at(1)
#let r-cs = rows.at(2)
#let r-trA = rows.at(3)
#let r-trB = rows.at(4)
#let r-cut = rows.at(5)
#let r-rcd = rows.at(6)
#let r-adv = rows.at(7)
#let r-hos = rows.at(8)

// Shared linear numeric cut scale x(k) = x0 + alpha * k over half-open window (0, 30]
#let x-cut-lo = 0.78
#let x-cut-hi = 5.46
#let map-cut-x(k) = x-cut-lo + (float(k) / 30.0) * (x-cut-hi - x-cut-lo)

#let ev-i = ev-rows.filter(r => r.lineage_id == "W_i_compared")
#let ev-j = ev-rows.filter(r => r.lineage_id == "W_j_reference")
#let ev-x = ev-rows.filter(r => r.record_kind == "bound_pair_contact")
#let ev-s = ev-rows.filter(r => r.record_kind == "single_return_control")

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.14, 0.14, 14.72, fig-height-cm - 0.28, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Relational closure-beat time, conditional SI bridge $B_(upright("bridge"))$ & transfer audit],
    subtitle: [Active $5$-boundary spine $B_(upright("pair"))(0, 30] -> B_(upright("lag")) -> B_(upright("bridge")) -> B_(upright("val")) -> B_(upright("ext"))$: shared numeric cut axis $k in (0, 30]$; zero background clock $t$.],
    top-y: 0.26,
    pad-x: 0.35,
    title-size: 9.2pt,
    subtitle-size: 6.9pt,
    gap-cm: 0.12,
  )

  // Left Zone: Native coupled lineages on ONE shared linear numeric cut scale (0, 30]
  #aod-box-tl(0.36, 1.34 + y-off, 5.44, 7.96, [], stroke: 0.85pt + aod-pal.navy, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(3.08, 1.56 + y-off, [*(a) Shared linear cut scale on $B_(upright("pair"))(0, 30]$*], size: 7.1pt, box-w: 5.25, box-h: 0.26)

  // Compared lineage i: closures at true numeric cuts (2, 10, 18, 26) -> Delta bip = 3
  #aod-text(3.08, 1.84 + y-off, [Compared $i$: cuts $(2, 10, 18, 26)$, $Delta op("bip")_i = 3$], size: 6.3pt, weight: "bold", box-w: 5.20, box-h: 0.22)
  #aod-line(x-cut-lo, 2.36 + y-off, x-cut-hi, 2.36 + y-off, stroke: 1.0pt + aod-pal.blue)
  #aod-marker(x-cut-lo, 2.36 + y-off, kind: "open-circle", r-pt: 2.0, color: aod-pal.axis)
  #for r in ev-i {
    let cx = map-cut-x(r.cut)
    aod-chiral-vertex(cx, 2.36 + y-off, [$C$], r: 0.155, fill: white, stroke: 0.95pt + aod-pal.blue, text-size: 6.3pt)
    aod-text(cx, 2.09 + y-off, [$#r.cut$], size: 6.2pt, box-w: 0.44, box-h: 0.18)
  }

  // Bound pair contact events from S_I_B_pair at true numeric cuts k = 2 and k = 22 (NOT 26!)
  #for r in ev-x {
    let kx = map-cut-x(r.cut)
    aod-wavy-arrow(kx, 2.54 + y-off, kx, 3.08 + y-off, amp: 0.035, waves: 1.5, stroke: 0.90pt + aod-pal.gold)
    aod-marker(kx, 2.81 + y-off, kind: "cross", r-pt: 2.2, color: aod-pal.crimson)
  }
  #aod-text(2.68, 2.81 + y-off, [$S_(I,B)^times$: contacts $k = 2, 22$], size: 6.3pt, style: "italic", box-w: 2.65, box-h: 0.22)

  // Reference lineage j: closures at true numeric cuts (2, 12, 22) -> cut 22 strictly left of cut 26!
  #aod-line(x-cut-lo, 3.26 + y-off, x-cut-hi, 3.26 + y-off, stroke: 1.0pt + aod-pal.teal)
  #aod-marker(x-cut-lo, 3.26 + y-off, kind: "open-circle", r-pt: 2.0, color: aod-pal.axis)
  #for r in ev-j {
    let rx = map-cut-x(r.cut)
    aod-chiral-vertex(rx, 3.26 + y-off, [$R$], r: 0.155, fill: white, stroke: 0.95pt + aod-pal.teal, text-size: 6.3pt)
    aod-text(rx, 3.53 + y-off, [$#r.cut$], size: 6.2pt, box-w: 0.44, box-h: 0.18)
  }
  #aod-text(3.08, 3.79 + y-off, [Ref. $j$: cuts $(2, 12, 22)$, $Delta op("bip")_j = 2$ ($22 < 26$)], size: 6.3pt, weight: "bold", box-w: 5.20, box-h: 0.22)

  // Single-return control W_k at cut 14: 1 closure => 0 bips => UNDEFINED cadence
  #aod-line(x-cut-lo, 4.10 + y-off, x-cut-hi, 4.10 + y-off, stroke: (paint: aod-pal.crimson, thickness: 0.85pt, dash: "dashed"))
  #for r in ev-s {
    let sx = map-cut-x(r.cut)
    aod-marker(sx, 4.10 + y-off, kind: "open-circle", r-pt: 2.4, color: aod-pal.crimson)
    aod-text(3.16, 4.33 + y-off, [Control $k = #r.cut$ ($1$ return $=>$ UNDEFINED cadence)], size: 6.1pt, box-w: 4.95, box-h: 0.20)
  }

  // Shared linear numeric cut ruler (0, 30]
  #aod-line(x-cut-lo, 4.60 + y-off, x-cut-hi, 4.60 + y-off, stroke: 0.80pt + aod-pal.axis)
  #for tk in (0, 6, 12, 18, 24, 30) {
    let tx = map-cut-x(tk)
    aod-line(tx, 4.55 + y-off, tx, 4.65 + y-off, stroke: 0.75pt + aod-pal.axis)
    aod-text(tx, 4.80 + y-off, [$#tk$], size: 6.3pt, box-w: 0.45, box-h: 0.18)
  }
  #aod-text(3.08, 5.03 + y-off, [Shared integer cut axis $k$ on half-open $(0, 30]$ (cut)], size: 6.2pt, box-w: 5.10, box-h: 0.20)

  // Sub-box 1: T1, T2, T7, T8 native observables & viewpoint reversal
  #aod-box-tl(
    0.52, 5.24 + y-off, 5.12, 1.92,
    [#text(size: 6.4pt)[
      *Native observables & viewpoint flip (T1, T2, T7, T8):* \
      $op("biz")_(i bar.v j) = #r-pair.exact_quantity$, rev $#r-pair.reverse_or_resid$; M1 lag $#r-lag.exact_quantity$ (rev $#r-lag.reverse_or_resid$). \
      Directional RCD ($R D = 3$): $#r-rcd.exact_quantity$ vs $#r-rcd.reverse_or_resid$ (history frozen). \
      Advance ($7 slash 2$ vs $17 slash 2$): $#r-adv.exact_quantity$, signed $#r-adv.reverse_or_resid$ (split $7 slash 2$, clip $0$).
    ]],
    stroke: 0.8pt + aod-pal.navy,
    fill: white,
    inset: 3.2pt,
    align-mode: left + horizon,
    leading: 0.32em,
  )

  // Sub-box 2: T6, T9 causal cut-40 intervention & hostile disconnect control
  #aod-box-tl(
    0.52, 7.26 + y-off, 5.12, 1.90,
    [#text(size: 6.4pt)[
      *Causal cut-$40$ control (T6, T9):* \
      Prefix $k <= 39$ invariant; drop queued at $k = 40$. \
      Cut-$41$ shift: #r-cut.delta_bip ($#r-cut.exact_quantity -> #r-cut.reverse_or_resid$). \
      Hostile disconnect #r-hos.delta_bip ($#r-hos.exact_quantity$): \
      rejected by replay validation at T9.
    ]],
    stroke: 0.8pt + aod-pal.navy,
    fill: white,
    inset: 3.2pt,
    align-mode: left + horizon,
    leading: 0.32em,
  )

  // Boundary Wall B_bridge
  #aod-boundary-wall(6.02, 1.34 + y-off, 6.02, 9.30 + y-off, stroke: 1.2pt + aod-pal.purple, hatch-side: 1, hatch-count: 12, double-line: true)
  #aod-text(6.02, 1.14 + y-off, [$B_(upright("bridge"))$], size: 7.0pt, weight: "bold", box-w: 1.2, box-h: 0.24)

  // Middle Zone: Conditional SI Cesium vs Hydrogen Hyperfine Bridge Chains
  #aod-box-tl(6.24, 1.34 + y-off, 4.06, 7.96, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-purple, radius: 4pt)
  #aod-text(8.27, 1.58 + y-off, [*(b) Stipulated SI chains (S3)*], size: 7.3pt, box-w: 3.90, box-h: 0.28)

  #aod-box-tl(
    6.42, 1.96 + y-off, 3.70, 3.20,
    [#text(size: 6.8pt)[
      *Cesium-$133$ chain (T3):* \
      $Delta nu_(upright("Cs")) =$ 9,192,631,770 Hz \
      Stipulated gain $a_c = a_r = 1$ \
      ($N_r = 2, N_c = 3$): \
      $Delta t_(upright("SI")) = #r-cs.exact_quantity$ s \
      $macron(nu)_c = #r-cs.reverse_or_resid$ Hz
    ]],
    stroke: 0.8pt + aod-pal.purple,
    fill: white,
    inset: 4pt,
    leading: 0.36em,
  )
  #aod-box-tl(
    6.42, 5.44 + y-off, 3.70, 3.60,
    [#text(size: 6.7pt)[
      *Hydrogen hyperfine chain:* \
      *1420.4 MHz* (Hellwig 1970) \
      21 cm maser heterodyne: \
      $284 nu_R + nu_S + nu_B + delta$. \
      Separate residual budget \
      $(u_(upright("bridge")), u_(upright("cal")))$; never fused into \
      Cs without declared adapter.
    ]],
    stroke: 0.8pt + aod-pal.gold,
    fill: aod-pal.tint-amber,
    inset: 4pt,
    leading: 0.36em,
  )

  #aod-wavy-arrow(5.80, 3.18 + y-off, 6.40, 3.18 + y-off, amp: 0.05, waves: 1.5, stroke: 0.95pt + aod-pal.purple)

  // Boundary Wall B_val (Held-out cross-field transfer gate)
  #aod-boundary-wall(10.54, 1.34 + y-off, 10.54, 9.30 + y-off, stroke: 1.2pt + aod-pal.crimson, hatch-side: 1, hatch-count: 12)
  #aod-text(10.54, 1.14 + y-off, [$B_(upright("val"))$], size: 7.0pt, weight: "bold", box-w: 1.1, box-h: 0.24)

  // Right Zone: Held-out cross-field transfer falsifier
  #aod-box-tl(10.78, 1.34 + y-off, 3.86, 7.96, [], stroke: 0.85pt + aod-pal.crimson, fill: aod-pal.tint-orange, radius: 4pt)
  #aod-text(12.71, 1.58 + y-off, [*(c) Held-out transfer audit*], size: 7.3pt, box-w: 3.76, box-h: 0.28)

  #aod-box-tl(
    10.96, 1.96 + y-off, 3.50, 3.20,
    [#text(size: 6.8pt)[
      *Field A ($3":"3":"6$ vs $1":"2":"6$, T4):* \
      Counts: #r-trA.delta_bip \
      Held-out ref $N_(0,upright("val")) = 32$ \
      Calibrated pred $= #r-trA.exact_quantity$ \
      Residual $= #r-trA.reverse_or_resid != 0$ \
      *Constant gain rejected*
    ]],
    stroke: 0.8pt + aod-pal.crimson,
    fill: white,
    inset: 4pt,
    leading: 0.36em,
  )
  #aod-box-tl(
    10.96, 5.44 + y-off, 3.50, 3.60,
    [#text(size: 6.8pt)[
      *Field B ($3":"2":"6$ vs $3":"3":"6$, T5):* \
      Counts: #r-trB.delta_bip \
      Held-out ref $N_(0,upright("val")) = 32$ \
      Calibrated pred $= #r-trB.exact_quantity$ \
      Residual $= #r-trB.reverse_or_resid != 0$ \
      *Universal SI clock blocked*
    ]],
    stroke: 0.8pt + aod-pal.crimson,
    fill: white,
    inset: 4pt,
    leading: 0.36em,
  )

  // Bottom invariant bar
  #aod-box-tl(
    0.36, 9.46 + y-off, 14.28, 0.78,
    [#text(size: 6.7pt, weight: "bold")[Engine vector RC-037 (T1–T9): shared linear cut axis $(0, 30]$ ($22 < 26$, bound contacts $S_(I,B)^times$ at $2, 22$; $1$-return cadence UNDEFINED), conditional SI stipulation at $B_(upright("bridge"))$, held-out residuals $(#r-trA.reverse_or_resid, #r-trB.reverse_or_resid)$, and cut-$40 -> 41$ causal audit.]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 3.5pt,
    leading: 0.34em,
  )
]
