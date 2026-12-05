// Authored native Typst vector figure: scale-invariant-concentric-shells-r0-to-r3 (Main §5.7.6)
// Provenance: CONCEPTUAL_SCHEMATIC (pure built-in vector geometry; zero external empirical dataset)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 9.5

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Scale-invariant concentric shell seating versus Yro gap-clearing ($r = 0..3$)],
    subtitle: [Seated even $sans("C")_(2 m)$ ($X_(upright("shed")) = 0$) versus unstable odd Yro ($X_(upright("shed")) = 3$) & radical-free cadence lock],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 10.0pt,
    subtitle-size: 7.7pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Four rank panels side by side: x0 = 0.38, 3.96, 7.54, 11.12; w = 3.44, h = 6.24
  #let panels = (
    (
      0.38, [Rank $r = 0$], [*Coord-$0$ Shells*], aod-pal.blue, aod-pal.tint-blue,
      [$(n_(33), n_(34), n_(12))$, $Gamma_m$],
      [Seated $S_n$ stack \ ($P^(D,upright("stand")) > 0$)],
      [$E_2^(plus.minus)$ kick $S_m arrow.l.r S_n$ \ or $E_2^0$ unseated pass],
    ),
    (
      3.96, [Rank $r = 1$], [*Ring Enclosures*], aod-pal.teal, aod-pal.tint-green,
      [$op("Fold")^(arrow.t)$ ring bands],
      [Even $sans("C")_6, sans("C")_8, dots$ \ commensurable locks],
      [Odd Yro kicks clear \ unstable ring gaps],
    ),
    (
      7.54, [Rank $r = 2$], [*Orbital Clusters*], aod-pal.purple, aod-pal.tint-purple,
      [Macro-folded shells],
      [Discrete seated \ orbital shells ($X=0$)],
      [Surplus shedding \ clears gap zones],
    ),
    (
      11.12, [Rank $r = 3$], [*Super-Field Layers*], aod-pal.navy, aod-pal.tint-gray,
      [$R_0 subset dots.h subset R_m$],
      [Concentric radial \ boundary retention],
      [Inter-layer Stokes \ & radial transport],
    ),
  )

  #for i in range(panels.len()) {
    let (px, rtag, ptitle, col, bg, psub, seated, yro) = panels.at(i)
    let pcx = px + 1.72
    aod-box-tl(px, 1.48, 3.44, 6.26, [], stroke: 0.9pt + col, fill: bg, radius: 4pt)
    aod-box(pcx, 1.82, 2.24, 0.42, [#text(size: 7.6pt, weight: "bold")[#rtag]], stroke: 0.8pt + col, fill: white, radius: 3pt, inset: 2pt)
    aod-text(pcx, 2.30, ptitle, size: 8.2pt, box-w: 3.25, box-h: 0.34)
    aod-text(pcx, 2.66, psub, size: 7.2pt, box-w: 3.25, box-h: 0.32)

    // Concentric shell schematic inside each rank panel (centered at pcx, 4.12)
    // Outer seated even shell C_{2m+2} (solid)
    aod-circle(pcx, 4.12, 1.16, fill: none, stroke: 1.15pt + col)
    // Middle unstable odd Yro gap zone (dashed orange)
    aod-circle(pcx, 4.12, 0.82, fill: none, stroke: (paint: aod-pal.orange, thickness: 1.05pt, dash: "dashed"))
    // Inner seated even shell C_{2m} (solid)
    aod-circle(pcx, 4.12, 0.48, fill: white, stroke: 1.15pt + col)
    // Core 0_H anchor
    aod-circle(pcx, 4.12, 0.16, fill: aod-pal.tint-amber, stroke: 0.9pt + aod-pal.gold)
    // Outward Yro kick arrow from dashed orange zone to outer seated shell
    aod-arrow(pcx + 0.60, 3.54, pcx + 0.90, 3.24, stroke: 1.0pt + aod-pal.orange, head-len: 3.6, head-half: 1.7)
    // Small seated carriers on even rings
    aod-marker(pcx - 0.48, 4.12, kind: "circle", r-pt: 2.0, color: col)
    aod-marker(pcx + 1.16, 4.12, kind: "circle", r-pt: 2.0, color: col)

    // Seated vs Yro text cards inside panel
    aod-box-tl(px + 0.16, 5.46, 3.12, 1.00, [#text(size: 7.0pt)[*Seated ($X=0$):* \ #seated]], stroke: 0.75pt + col, fill: white, radius: 3pt, inset: 3pt, leading: 0.34em)
    aod-box-tl(px + 0.16, 6.58, 3.12, 1.00, [#text(size: 7.0pt)[*Yro ($X>0$):* \ #yro]], stroke: 0.75pt + aod-pal.orange, fill: aod-pal.tint-orange, radius: 3pt, inset: 3pt, leading: 0.34em)

    if i < 3 {
      aod-arrow(px + 3.46, 4.12, px + 3.56, 4.12, stroke: 1.0pt + aod-pal.navy, head-len: 3.2, head-half: 1.6)
    }
  }

  // Bottom Scale-Invariant Law Bar (exact radical-free rational powers)
  #aod-box-tl(
    0.38, 7.94, 14.18, 1.20,
    [
      #text(size: 8.0pt, weight: "bold")[Conditional scale-invariant shell & cadence-lock law ($r gt.eq 0$, exact $bb(Z) slash bb(Q)$):] \
      #v(2pt)
      #text(size: 8.6pt)[$X_(upright("shed")) (sans("C")_L) = 3 L - 6 floor.l L slash 2 floor.r in {0, 3} wide | wide frac(r_n, r_1) = n^2 wide | wide (frac(r_(upright("out")), r_(upright("in"))))^3 = (op("biz")^(T F)_(upright("in") bar.v upright("out")))^2 = (frac(p, q))^2$]
    ],
    stroke: 0.95pt + aod-pal.navy,
    fill: aod-pal.tint-blue,
    radius: 4pt,
    inset: 4pt,
  )
]
