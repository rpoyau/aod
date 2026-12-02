// Audited S1b native Typst vector figure: cycle-disturbance-shedding (Main)
// Provenance: CONCEPTUAL_SCHEMATIC (visually audited; zero empirical dataset)
// Historical raster retained byte-for-byte: figures_jpg/cycle_disturbance_shedding.png
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 8.4

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [Temporal-cycle disturbance and all-scale sheddic packet routing ($r gt.eq 0$)],
    subtitle: [duon current $->$ lead-lag span $->$ temporal SADAR burden $->$ shedding $cal(P)_(upright("shed"))$ $->$ declared sheddic path],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 10.2pt,
    subtitle-size: 7.8pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Five numbered stage boxes (badges cleanly offset from titles)
  #let stages = (
    (0.38, "1", [*Temporal cycle group*], [segment of duon current]),
    (3.28, "2", [*Lead-lag span*], [asymmetric return extent]),
    (6.18, "3", [*Temporal SADAR burden*], [duration & chiral mismatch]),
    (9.08, "4", [*All-scale shedding*], [bound $cal(P)^(plus.minus), cal(P)^0$ ($r gt.eq 0$)]),
    (11.98, "5", [*Sheddic path*], [endo / exo / reflect / kick]),
  )
  #for i in range(stages.len()) {
    let (sx, snum, stitle, ssub) = stages.at(i)
    aod-box-tl(sx, 1.38, 2.64, 1.66, [], stroke: 0.95pt + aod-pal.navy, fill: aod-pal.tint-gray, radius: 3.5pt)
    aod-badge(sx + 0.25, 1.63, snum, r: 0.16, fill: aod-pal.tint-blue, stroke: 0.85pt + aod-pal.navy)
    aod-text(sx + 1.48, 1.88, stitle, size: 7.4pt, box-w: 2.04, box-h: 0.60)
    aod-text(sx + 1.32, 2.62, ssub, size: 7.0pt, box-w: 2.48, box-h: 0.56)
    if i < 4 {
      aod-arrow(sx + 2.68, 2.21, sx + 2.86, 2.21, stroke: 0.95pt + aod-pal.slate, head-len: 4.0, head-half: 1.9)
    }
  }

  // Row 2: Five visual motif icons cleanly aligned beneath stages 1-5
  // 1. Duon current wave/helix
  #let wpts = range(61).map(k => {
    let t = k / 60.0
    let ang = t * 5.0 * 360.0 * 1deg
    (0.98 + t * 1.44 + 0.08 * calc.cos(ang), 4.44 - 0.17 * calc.sin(ang))
  })
  #let wsegs = (curve.move((wpts.at(0).at(0) * 1cm, wpts.at(0).at(1) * 1cm)),)
  #for k in range(1, wpts.len()) {
    wsegs.push(curve.line((wpts.at(k).at(0) * 1cm, wpts.at(k).at(1) * 1cm)))
  }
  #place(top + left, curve(stroke: 1.15pt + aod-pal.blue, ..wsegs))
  #aod-text(1.70, 5.06, [duon lineage], size: 7.2pt, box-w: 2.2, box-h: 0.34)

  // 2. Lead-lag span opposing arrows
  #aod-arrow(4.00, 4.30, 5.14, 4.30, stroke: 1.2pt + aod-pal.orange)
  #aod-arrow(5.20, 4.58, 4.06, 4.58, stroke: 1.2pt + aod-pal.purple)
  #aod-text(4.60, 5.06, [lead / lag span], size: 7.2pt, box-w: 2.2, box-h: 0.34)

  // 3. Concentric dashed temporal SADAR burden + arrow
  #for rr in (0.18, 0.35, 0.52, 0.68) {
    aod-circle(7.24, 4.44, rr, fill: none, stroke: (paint: aod-pal.slate, thickness: 0.78pt, dash: "dashed"))
  }
  #aod-text(7.24, 5.34, [$P_W^(frak(S))$], size: 8.2pt, box-w: 1.2, box-h: 0.38)
  #aod-arrow(8.06, 4.44, 8.76, 4.44, stroke: 1.05pt + aod-pal.slate)

  // 4. All-scale shedding bifurcation (bound packet exo / reclose)
  #aod-circle(9.78, 4.44, 0.25, fill: aod-pal.tint-amber, stroke: 1.15pt + aod-pal.purple)
  #aod-text(9.78, 4.44, [$0_H$], size: 7.2pt, box-w: 0.5, box-h: 0.4)
  #aod-wavy-arrow(10.02, 4.32, 10.86, 3.84, amp: 0.045, waves: 2.0, stroke: 1.15pt + aod-pal.orange)
  #aod-arrow(10.02, 4.56, 10.86, 5.00, stroke: 1.15pt + aod-pal.blue)
  #aod-text(10.92, 3.74, [exo $cal(P)^(plus.minus), cal(P)^0$], size: 7.2pt, anchor: "left", box-w: 1.45, box-h: 0.36)
  #aod-text(10.92, 5.06, [reclose], size: 7.2pt, anchor: "left", box-w: 1.35, box-h: 0.36)

  // 5. Sheddic path chain
  #for k in range(4) {
    aod-circle(12.64 + k * 0.38, 4.18, 0.11, fill: white, stroke: 1.05pt + aod-pal.purple)
  }
  #aod-arrow(12.48, 4.60, 14.20, 4.60, stroke: (paint: aod-pal.slate, thickness: 1.0pt, dash: "dashed"))
  #aod-text(13.34, 5.06, [sheddic path], size: 7.2pt, box-w: 2.3, box-h: 0.36)

  // Bottom formula card (preserves canonical Figure 9 superscript attachment)
  #aod-box-tl(
    0.45, 5.92, 14.10, 2.02,
    [
      #text(size: 8.6pt)[$P_W^(frak(S)) (partial F, omega) = sum_(e in W) C_(3,e) rho_(omega,e)^D (partial F, omega) abs(Delta_e^(chi upright("lag")))$]
      #v(4pt)
      #text(size: 7.5pt)[$X_upright("shedding") = P^D (cal(P)^(plus.minus)) + P^D (cal(P)^0) = max(0, P_W^(frak(S)) - C_W^upright("close")) med | med upright("SheddicPath")(X_upright("shedding")) med | med X_W^upright("out") = (1 - lambda_upright("reclose")) X_upright("shedding")$]
    ],
    stroke: 0.9pt + aod-pal.navy,
    fill: aod-pal.tint-blue,
    radius: 4pt,
    inset: 4pt,
  )
]
