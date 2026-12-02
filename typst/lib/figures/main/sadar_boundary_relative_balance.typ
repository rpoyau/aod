// Native Typst vector figure: sadar-boundary-relative-balance (Main §5)
// Provenance: CONCEPTUAL_SCHEMATIC (pure built-in vector geometry)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 9.9

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Scale-invariant SADAR boundary-relative & cluster balance ($r gt.eq 0$)],
    subtitle: [Coexisting fields or clusters ($F_1, F_2$ / $cal(K) = (K_1 parallel dots.h parallel K_m)$ on $a":"b":"c"::"L$), causal update ($k -> k+1$), and shed packets],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 10.2pt,
    subtitle-size: 7.8pt,
    gap-cm: 0.12,
    rule: true,
  )

  // --- Left: Nested Scope & Cluster Geometry (x = 0.36 .. 8.80, y = 1.38 .. 8.42) ---
  #aod-box-tl(0.36, 1.38, 8.44, 7.04, [], stroke: 1.2pt + aod-pal.navy, fill: aod-pal.tint-blue, radius: 22pt)
  #aod-box(4.58, 1.72, 7.36, 0.48, [
    #text(size: 7.9pt)[*Enclosing cluster scope* $cal(B)_(12) = (partial F_(12), omega_(12))$ ($a":"b":"c"::"L$, $r gt.eq 0$)]
  ], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt, inset: 2pt)

  // Component Field F_1 on B_1
  #let x1 = 2.42
  #let cy = 4.56
  #aod-circle(x1, cy, 1.58, fill: white, stroke: 1.1pt + aod-pal.blue)
  #aod-text(x1, cy - 0.90, [*Field / Cluster $F_1$* ($B_1$)], size: 7.4pt, box-w: 2.35, box-h: 0.38)
  #aod-arc-arrow(x1, cy - 0.04, 0.48, 25, 325, stroke: 0.95pt + aod-pal.blue, head-len: 3.6, head-half: 1.7)
  #aod-chiral-vertex(x1, cy - 0.04, [$0_H$], r: 0.26, text-size: 8.2pt)
  #aod-text(x1, cy + 0.68, [$upright("ADAR")_(1 arrow.l 1)$], size: 8.2pt, box-w: 2.2, box-h: 0.38)
  #aod-text(x1, cy + 1.14, [$bold(upright(A))_(F_#text(size: 11.6pt)[1]) (B_1)$], size: 8.6pt, box-w: 2.2, box-h: 0.42)

  // Component Field F_2 on B_2
  #let x2 = 6.72
  #aod-circle(x2, cy, 1.58, fill: white, stroke: 1.1pt + aod-pal.teal)
  #aod-text(x2, cy - 0.90, [*Field / Cluster $F_2$* ($B_2$)], size: 7.4pt, box-w: 2.35, box-h: 0.38)
  #aod-arc-arrow(x2, cy - 0.04, 0.48, 205, 505, stroke: 0.95pt + aod-pal.teal, head-len: 3.6, head-half: 1.7)
  #aod-chiral-vertex(x2, cy - 0.04, [$0_H$], r: 0.26, text-size: 8.2pt)
  #aod-text(x2, cy + 0.68, [$upright("ADAR")_(2 arrow.l 2)$], size: 8.2pt, box-w: 2.2, box-h: 0.38)
  #aod-text(x2, cy + 1.14, [$bold(upright(A))_(F_#text(size: 11.6pt)[2]) (B_2)$], size: 8.6pt, box-w: 2.2, box-h: 0.42)

  // Purple Cross-Return Arrows between F_1 and F_2
  #aod-curve-arrow(3.64, 3.46, 4.57, 2.62, 5.50, 3.46, stroke: 1.1pt + aod-pal.purple, head-len: 4.0, head-half: 1.9)
  #aod-box(4.57, 2.58, 2.18, 0.46, [#text(size: 8.4pt)[$upright("ADAR")_(2 arrow.l 1)$]], stroke: 0.75pt + aod-pal.purple, fill: aod-pal.tint-purple, radius: 3pt, inset: 2pt)
  #aod-curve-arrow(5.50, 5.66, 4.57, 6.50, 3.64, 5.66, stroke: 1.1pt + aod-pal.purple, head-len: 4.0, head-half: 1.9)
  #aod-box(4.57, 6.54, 2.18, 0.46, [#text(size: 8.4pt)[$upright("ADAR")_(1 arrow.l 2)$]], stroke: 0.75pt + aod-pal.purple, fill: aod-pal.tint-purple, radius: 3pt, inset: 2pt)

  // Enclosing Resultant Pill
  #aod-box-tl(0.84, 7.12, 7.48, 1.06, [
    #text(size: 8.6pt)[*Folded cluster resultant:* $bold(upright(A))_(cal(K)) (cal(B)_(12)) = bold(upright(A))_(F_1 parallel F_2) (cal(B)_(12))$] \
    #v(2pt)
    #text(size: 8.0pt)[evaluated on $partial F_(12)$ after membership & chiral parity resolve]
  ], stroke: 0.9pt + aod-pal.navy, fill: white, radius: 4pt, inset: 4pt)

  // Connector arrow from Left Scopes -> Right Causal Stack
  #aod-arrow(8.84, 4.56, 9.24, 4.56, stroke: 1.15pt + aod-pal.navy)

  // --- Right: Causal Update & Sheddic Excess Stack (x = 9.28 .. 14.64) ---
  #let rx = 9.28
  #let rw = 5.36
  #let rcx = rx + rw / 2

  // Stage 1: Committed Attention (<= k)
  #aod-box-tl(rx, 1.38, rw, 2.14, [], stroke: 0.9pt + aod-pal.navy, fill: aod-pal.tint-gray, radius: 4pt)
  #aod-circle(rx + 0.34, 1.70, 0.18, fill: aod-pal.tint-blue, stroke: 0.85pt + aod-pal.navy)
  #aod-text(rx + 0.34, 1.70, [*1*], size: 7.4pt, box-w: 0.4, box-h: 0.4)
  #aod-text(rx + 0.62, 1.70, [*Committed Attention ($lt.eq k$)*], size: 8.4pt, anchor: "left", box-w: 4.5, box-h: 0.42)
  #aod-text(rcx, 2.48, [$bold(upright(A))_(F, k) (B) = sum_(e in F(B)) C_(3, e) rho^D_(omega, e) Delta chi^(upright("lag"))_(e, k) i_(e, k)$], size: 8.4pt, box-w: 5.1, box-h: 0.56)
  #aod-text(rcx, 3.16, [pressure, lag & duration ($lt.eq k$)], size: 8.2pt, box-w: 5.0, box-h: 0.40)

  // Causal Transition Arrow (k -> k+1)
  #let tax = 11.38
  #aod-arrow(tax, 3.55, tax, 4.10, stroke: 1.15pt + aod-pal.green, head-len: 4.4, head-half: 2.1)
  #aod-text(tax + 0.26, 3.82, [cut $k -> k+1$], size: 8.2pt, anchor: "left", box-w: 2.6, box-h: 0.38)

  // Stage 2: Causal Motion (k -> k+1)
  #aod-box-tl(rx, 4.14, rw, 1.98, [], stroke: 0.95pt + aod-pal.green, fill: aod-pal.tint-green, radius: 4pt)
  #aod-circle(rx + 0.34, 4.46, 0.18, fill: white, stroke: 0.85pt + aod-pal.green)
  #aod-text(rx + 0.34, 4.46, [*2*], size: 7.4pt, box-w: 0.4, box-h: 0.4)
  #aod-text(rx + 0.62, 4.46, [*Realized Causal Motion*], size: 8.3pt, anchor: "left", box-w: 4.5, box-h: 0.42)
  #aod-text(rcx, 5.16, [$S^W_(F, k+1) = cal(U)^(upright("SADAR"))_B (S^W_(lt.eq k), S^(times)_(lt.eq k), bold(upright(A))_(F, lt.eq k))$], size: 8.4pt, box-w: 5.1, box-h: 0.50)
  #aod-text(rcx, 5.78, [realized motion; no same-step feedback], size: 7.5pt, box-w: 5.0, box-h: 0.38)

  // Wavy Orange Shedding Excess Arrow
  #aod-wavy-arrow(tax, 6.15, tax, 6.74, amp: 0.065, waves: 2.5, stroke: 1.15pt + aod-pal.orange, head-len: 4.2, head-half: 2.0)
  #aod-text(tax + 0.26, 6.44, [excess $X_(upright("shedding")) > 0$], size: 8.2pt, anchor: "left", box-w: 2.95, box-h: 0.40)

  // Stage 3: Declared Sheddic Path & Bound Packet
  #aod-box-tl(rx, 6.78, rw, 1.64, [], stroke: 0.95pt + aod-pal.orange, fill: aod-pal.tint-orange, radius: 4pt)
  #aod-circle(rx + 0.34, 7.10, 0.18, fill: white, stroke: 0.85pt + aod-pal.orange)
  #aod-text(rx + 0.34, 7.10, [*3*], size: 7.4pt, box-w: 0.4, box-h: 0.4)
  #aod-text(rx + 0.62, 7.10, [*Declared Sheddic Packet*], size: 8.1pt, anchor: "left", box-w: 3.6, box-h: 0.40)
  #aod-text(rx + 2.20, 7.66, [$cal(P)_(upright("shed")) -> {E_2, sans("C")_6, sans("C")_8, dots}$], size: 8.2pt, box-w: 4.1, box-h: 0.42)
  #aod-text(rx + 2.20, 8.10, [seat-compatible outer routing], size: 7.5pt, box-w: 4.0, box-h: 0.34)
  // Mini C_6 seat-ring glyph on right inside card
  #aod-seat-ring(rx + 4.70, 7.60, 0.34, 6, ring-stroke: 1.05pt + aod-pal.gold, seat-r: 0.048)
  #aod-text(rx + 4.70, 7.60, [$sans("C")_6$], size: 8.4pt, box-w: 0.6, box-h: 0.38)

  // --- Bottom Projection Guard Bar ---
  #aod-box-tl(
    0.36, 8.66, 14.28, 0.88,
    [#text(size: 8.0pt)[*Scale-invariant projection guard:* Component projections select declared components of the already-fixed cluster SADAR attention vector at any rank $r gt.eq 0$; they never introduce a separate motion law.]],
    stroke: 0.9pt + aod-pal.navy,
    fill: aod-pal.tint-blue,
    radius: 3.5pt,
    inset: 4.5pt,
  )
]
