// Authored native Typst vector figure: native-closure-q4-dec-walk (Manual)
// Provenance: DATA_BACKED_VERIFIED (manual/data/boundary_sadar/native_closure_wave_dec_walk.csv, manual/data/boundary_sadar/contact_fusion_closure_control_dec.csv)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 12.8
#let y-off = 0.28

#let rows = csv("/manual/data/boundary_sadar/native_closure_wave_dec_walk.csv", row-type: dictionary)
#let cf-rows = csv("/manual/data/boundary_sadar/contact_fusion_closure_control_dec.csv", row-type: dictionary)
#let r-out = rows.at(0)
#let r-hinge = rows.at(1)
#let r-ret = rows.at(2)
#let r-asym = rows.at(3)
#let r-beat = rows.at(4)
#let r-swap = rows.at(6)

#let cf-l = cf-rows.at(0)
#let cf-r = cf-rows.at(1)
#let cf-ct = cf-rows.at(2)
#let cf-b1 = cf-rows.at(3)
#let cf-b2 = cf-rows.at(4)
#let cf-cn = cf-rows.at(6)
#let cf-hs = cf-rows.at(7)

// Shared linear cut scale k in [0, 24] for Panel (c) constituent & chain lanes
#let lx-lo = 2.86
#let lx-hi = 13.86
#let map-cf-x(k) = lx-lo + (float(k) / 24.0) * (lx-hi - lx-lo)

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Boundary-Feynman $Q_4$ closure, beat cadence, contact-to-fusion lanes & censored control],
    subtitle: [Active $Q_4$ subcomplex $R_(upright("cl")) = \{0000, 0001, 0011\}$ (RC-033) and constituent-to-chain closure vs nonclosure lanes on $(0, 24]$.],
    top-y: 0.25,
    pad-x: 0.35,
    title-size: 9.2pt,
    subtitle-size: 6.9pt,
    gap-cm: 0.10,
  )

  // Panel A (Top-Left): Symmetric (1+1=2) vs Asymmetric (1+3=4) Q4 closure walks
  #aod-box-tl(0.40, 1.30 + y-off, 6.95, 5.26, [], stroke: 0.85pt + aod-pal.navy, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(3.88, 1.54 + y-off, [*(a) $Q_4$ H1 closure witnesses (1 closure-phase cycle)*], size: 7.2pt, box-w: 6.75, box-h: 0.30)

  #aod-chiral-vertex(1.45, 3.12 + y-off, [$#r-out.vertex_v$], r: 0.34, fill: white, stroke: 1.1pt + aod-pal.navy, text-size: 6.9pt)
  #aod-chiral-vertex(4.10, 3.12 + y-off, [$#r-out.target_ve$ \ $0_H$], r: 0.36, fill: aod-pal.tint-amber, stroke: 1.1pt + aod-pal.gold, text-size: 6.8pt)
  #aod-chiral-vertex(6.35, 3.12 + y-off, [$0011$], r: 0.34, fill: white, stroke: 1.0pt + aod-pal.purple, text-size: 6.9pt)

  #aod-arrow(1.83, 2.94 + y-off, 3.70, 2.94 + y-off, stroke: 1.1pt + aod-pal.blue)
  #aod-text(2.76, 2.66 + y-off, [$e_0 (+1)$, $P = #r-out.prob_exact$], size: 6.7pt, weight: "bold", box-w: 2.3, box-h: 0.28)
  #aod-arrow(3.70, 3.30 + y-off, 1.83, 3.30 + y-off, stroke: 1.1pt + aod-pal.teal)
  #aod-text(2.76, 3.60 + y-off, [$e_0 (-1)$, $P = #r-ret.prob_exact$], size: 6.7pt, weight: "bold", box-w: 2.3, box-h: 0.28)

  #aod-arc-arrow(4.10, 2.48 + y-off, 0.27, -50, 230, stroke: (paint: aod-pal.crimson, thickness: 0.9pt, dash: "dashed"))
  #aod-text(4.10, 2.02 + y-off, [live $0_D^2 -> m = 0$ ($0_H$ kept)], size: 6.6pt, box-w: 3.3, box-h: 0.26)

  #aod-wavy-arrow(4.50, 2.98 + y-off, 5.97, 2.98 + y-off, amp: 0.05, waves: 2.0, stroke: 1.0pt + aod-pal.purple)
  #aod-wavy-arrow(5.97, 3.26 + y-off, 4.50, 3.26 + y-off, amp: 0.05, waves: 2.0, stroke: 1.0pt + aod-pal.orange)
  #aod-text(5.24, 2.66 + y-off, [$e_1 (+1)$], size: 6.6pt, box-w: 1.5, box-h: 0.26)
  #aod-text(5.24, 3.60 + y-off, [$e_1 (-1)$], size: 6.6pt, box-w: 1.5, box-h: 0.26)

  #aod-box-tl(
    0.62, 4.16 + y-off, 6.50, 2.22,
    [#text(size: 6.6pt)[
      *Reflected-leg & swap falsifiers:* \
      *(1)* Symmetric Monon: $(2, 1)$ edges/cycles ($2 h$). \
      *(2)* Asymmetric $1 + 3$ return: $(4, 1)$ edges/cycles ($4 h != 2 h, 6 h$; equal-leg factorization rejected). \
      *(3)* AFC swap memory $(#r-swap.prob_exact, 1 slash 4)$: flux $+1 slash 2$, exchanged $-1 slash 2$, equal $0$.
    ]],
    stroke: 0.8pt + aod-pal.navy,
    fill: white,
    align-mode: left + horizon,
    inset: 4pt,
    leading: 0.34em,
  )

  // Panel B (Top-Right): 3-Closure Recurrent Beat Cadence + Preassembled Fold & Z4 Harmonics
  #aod-box-tl(7.60, 1.30 + y-off, 7.00, 5.26, [], stroke: 0.85pt + aod-pal.teal, fill: aod-pal.tint-green, radius: 4pt)
  #aod-text(11.10, 1.54 + y-off, [*(b) Beat cadence, preassembled Fold & $bb(Z)_4$ DFT*], size: 6.9pt, box-w: 6.85, box-h: 0.30)

  #aod-box-tl(7.85, 1.92 + y-off, 6.50, 1.72, [], stroke: 0.8pt + aod-pal.teal, fill: white)
  #aod-chiral-vertex(8.65, 2.62 + y-off, [$C_1$], r: 0.25, fill: aod-pal.tint-blue, stroke: 0.95pt + aod-pal.blue, text-size: 6.8pt)
  #aod-arrow(8.95, 2.62 + y-off, 10.75, 2.62 + y-off, stroke: 1.0pt + aod-pal.teal)
  #aod-text(9.85, 2.32 + y-off, [beat $1$ ($Delta = 10$)], size: 6.6pt, weight: "bold", box-w: 2.0, box-h: 0.26)
  #aod-chiral-vertex(11.08, 2.62 + y-off, [$C_2$], r: 0.25, fill: aod-pal.tint-blue, stroke: 0.95pt + aod-pal.blue, text-size: 6.8pt)
  #aod-arrow(11.38, 2.62 + y-off, 13.18, 2.62 + y-off, stroke: 1.0pt + aod-pal.teal)
  #aod-text(12.28, 2.32 + y-off, [beat $2$ ($Delta = 10$)], size: 6.6pt, weight: "bold", box-w: 2.0, box-h: 0.26)
  #aod-chiral-vertex(13.50, 2.62 + y-off, [$C_3$], r: 0.25, fill: aod-pal.tint-blue, stroke: 0.95pt + aod-pal.blue, text-size: 6.8pt)
  #aod-text(11.10, 3.34 + y-off, [$#r-beat.weight_w$ closures $=>$ $2$ beats ($n_F = 1$; Disoma $n_F = 2$)], size: 6.7pt, box-w: 6.2, box-h: 0.26)

  #aod-boundary-wall(11.10, 3.84 + y-off, 11.10, 6.38 + y-off, stroke: 1.05pt + aod-pal.purple, hatch-side: 1, hatch-count: 6)
  #aod-box-tl(
    7.85, 3.92 + y-off, 3.05, 2.46,
    [#text(size: 6.6pt)[
      *M4 Preassembled Fold:* \
      $op("Fold")^arrow.t$: inner wave \
      committed prior to \
      outer $0000 -> 0100 -> 0000$ \
      ($1$ outer cycle; \
      inner cycle preserved)
    ]],
    stroke: 0.8pt + aod-pal.purple,
    fill: white,
    inset: 3.5pt,
    leading: 0.34em,
  )
  #aod-box-tl(
    11.32, 3.92 + y-off, 3.03, 2.46,
    [#text(size: 6.6pt)[
      *Downstream $bb(Z)_4$ DFT:* \
      Signal $(1, 0, -1, 0)$ \
      $hat(x) = (0, 2, 0, 2)$ \
      Exact inverse $bb(Z)[i]$ \
      residual $= 0 slash 1$ \
      *(never certifies $C$)*
    ]],
    stroke: 0.8pt + aod-pal.gold,
    fill: aod-pal.tint-amber,
    inset: 3.5pt,
    leading: 0.34em,
  )

  // Panel C (Bottom): Constituent Lineage Lanes — Contact + Outer Closure & Chain vs Censored Nonclosure
  #aod-box-tl(0.40, 6.72 + y-off, 14.20, 4.74, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-purple, radius: 4pt)
  #aod-text(7.50, 6.94 + y-off, [*(c) Constituent lineage lanes on $(0, 24]$: contact + outer closure & chain vs censored nonclosure*], size: 6.9pt, box-w: 13.9, box-h: 0.26)

  #{
    let y-l = 7.50 + y-off
    let y-r = 8.04 + y-off
    let y-pos = 8.74 + y-off
    let y-cen = 9.48 + y-off

    let x8 = map-cf-x(cf-l.cut)
    let x9 = map-cf-x(cf-r.cut)
    let x12 = map-cf-x(cf-ct.cut)
    let x16 = map-cf-x(cf-b1.cut)
    let x22 = map-cf-x(cf-b2.cut)
    let x23 = map-cf-x(cf-hs.cut)
    let x24 = map-cf-x(cf-cn.cut)

    // Lane 1: Constituent W_B0_left
    aod-text(0.54, y-l, [Lane $W_(B_0,upright("left"))$], size: 7.1pt, weight: "bold", anchor: "left", box-w: 2.28, box-h: 0.28)
    aod-line(lx-lo, y-l, lx-hi, y-l, stroke: 0.85pt + aod-pal.blue)
    aod-marker(x8, y-l, kind: "circle", r-pt: 2.5, color: aod-pal.blue)
    aod-text(x8 - 0.15, y-l - 0.23, [$k=#cf-l.cut$ Cert\_B0\_L], size: 6.3pt, box-w: 2.20, box-h: 0.20)

    // Lane 2: Constituent W_B0_right
    aod-text(0.54, y-r, [Lane $W_(B_0,upright("right"))$], size: 7.1pt, weight: "bold", anchor: "left", box-w: 2.28, box-h: 0.28)
    aod-line(lx-lo, y-r, lx-hi, y-r, stroke: 0.85pt + aod-pal.teal)
    aod-marker(x9, y-r, kind: "circle", r-pt: 2.5, color: aod-pal.teal)
    aod-text(x9 + 0.15, y-r + 0.23, [$k=#cf-r.cut$ Cert\_B0\_R], size: 6.3pt, box-w: 2.20, box-h: 0.20)

    // Contact & lifted-support admission vertical connector at k = 12
    aod-line(x12, y-l, x12, y-cen, stroke: (paint: aod-pal.gold, thickness: 1.05pt, dash: "dotted"))
    aod-marker(x12, y-pos, kind: "circle", r-pt: 2.3, color: aod-pal.gold)
    aod-marker(x12, y-cen, kind: "open-circle", r-pt: 2.3, color: aod-pal.gold)
    aod-text(x12 + 0.10, 7.76 + y-off, [$k=#cf-ct.cut$ contact + lift ($0$ outer)], size: 6.3pt, anchor: "left", box-w: 3.30, box-h: 0.22)

    // Lane 3: Positive outer closure F_B1_link1 (k=16) -> next-link chain F_B2_chain2 (k=22) + hostile M2-OCT-002 (k=23)
    aod-text(0.56, y-pos, [Positive $B_1 -> B_2$], size: 6.5pt, weight: "bold", anchor: "left", box-w: 2.20, box-h: 0.26)
    aod-line(x12, y-pos, lx-hi, y-pos, stroke: 1.1pt + aod-pal.purple)
    aod-marker(x16, y-pos, kind: "circle", r-pt: 2.7, color: aod-pal.purple)
    aod-text(x16 - 0.15, y-pos - 0.25, [$k=#cf-b1.cut$ #cf-b1.outer_cert ($1$)], size: 6.2pt, box-w: 3.60, box-h: 0.20)
    aod-arrow(x16 + 0.14, y-pos, x22 - 0.14, y-pos, stroke: 1.05pt + aod-pal.purple)
    aod-marker(x22, y-pos, kind: "circle", r-pt: 2.7, color: aod-pal.navy)
    aod-text(x22 - 1.05, y-pos + 0.26, [$k=#cf-b2.cut$ chain $B_2$ (cites #cf-b2.prev_link_id)], size: 6.2pt, box-w: 3.90, box-h: 0.20)
    aod-marker(x23, y-pos, kind: "cross", r-pt: 2.6, color: aod-pal.crimson)
    aod-text(x24 + 0.10, y-pos - 0.25, [$k=23$ same-scale REJ], size: 6.2pt, anchor: "right", box-w: 2.60, box-h: 0.20)

    // Lane 4: Matched contact WITHOUT outer closure — right-censored at k = 24 with inner certs preserved
    aod-text(0.56, y-cen, [Control (no close)], size: 6.5pt, weight: "bold", anchor: "left", box-w: 2.20, box-h: 0.26)
    aod-line(x12, y-cen, x24, y-cen, stroke: (paint: aod-pal.crimson, thickness: 1.0pt, dash: "dashed"))
    aod-marker(x24, y-cen, kind: "open-circle", r-pt: 2.7, color: aod-pal.crimson)
    aod-text(x24 + 0.12, y-cen + 0.25, [$k=#cf-cn.cut$ window-end censored: outer cert NONE ($0$ outer; both inner certs preserved)], size: 6.2pt, anchor: "right", box-w: 9.80, box-h: 0.22)

    // Shared cut ruler [0, 24]
    aod-line(lx-lo, 10.06 + y-off, lx-hi, 10.06 + y-off, stroke: 0.8pt + aod-pal.axis)
    for tk in (0, 4, 8, 12, 16, 22, 24) {
      let tx = map-cf-x(tk)
      aod-line(tx, 10.01 + y-off, tx, 10.11 + y-off, stroke: 0.75pt + aod-pal.axis)
      aod-text(tx, 10.25 + y-off, [$#tk$], size: 6.3pt, box-w: 0.44, box-h: 0.20)
    }
    aod-text(8.36, 10.58 + y-off, [Shared integer cut axis $k$ on $(0, 24]$ | M2-OCT-001 $B_3$ uses $7$ cells; M2-OCT-002 same-scale $B_2$ rejected], size: 6.4pt, box-w: 11.4, box-h: 0.22)
  }

  // Bottom invariant bar
  #aod-box-tl(
    0.40, 11.60 + y-off, 14.20, 0.74,
    [#text(size: 6.7pt, weight: "bold")[Engine vector RC-033 & contact-fusion control: H1 support, mandatory $0_H$, $(2,1)$ vs $(4,1)$ closures, beat cadence $Delta = 10$, independent outer closure + chain link citation vs window-end censored contact (inner certs preserved; Manual III handoff).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 3.5pt,
    leading: 0.34em,
  )
]
