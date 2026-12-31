// Conceptual schematic. All positions in centimetres.
#import "/typst/lib/aod_plots.typ": *
#let fig-width-cm = 14.8
#let fig-height-cm = 6.68
#aod-canvas(fig-width-cm, fig-height-cm)[
  #let p = aod-pal
  #let sig = ([$Sigma_4$], [$Gamma_3$], [$P_2$], [$C_1^"fr"$], [$V_r$])
  #let reads = ([bulk], [both banks], [sided seam], [order and turns], [gate fluxes])
  #for (i, s) in sig.enumerate() {
    let x = 1.32 + 3.04*i
    aod-box(x, 0.98, 2.36, 1.73, [], fill: if calc.even(i) {p.tint-blue} else {p.tint-green})
    let dimension = str(4 - i)+"D"
    aod-text(x, 0.46, [*#dimension*])
    aod-text(x, 0.98, s, size: 11pt)
    aod-text(x, 1.54, reads.at(i))
    if i < 4 { aod-arrow(x+1.24, 0.98, x+1.8, 0.98, both: true) }
  }
  #aod-arrow(1.32, 1.93, 1.32, 2.27)
  #aod-text(2.45, 2.6, [*4D spacetime projection*])
  #aod-text(2.45, 3.05, [position and recurrence])
  #aod-line(4.78, 2.18, 4.78, 3.31, stroke: 0.8pt + p.slate)
  #aod-text(9.8, 2.28, [*Relational time as a side-relation*], box-w: 9)
  #aod-text(9.8, 2.78, [beats · octaves · cadences · music-theory cuts $C_6$ / ×], box-w: 9)
  #aod-text(9.8, 3.21, [frames · fluxes $Phi^D$ · windows $L$], box-w: 9)
  #aod-line(0.13, 3.65, 14.67, 3.65, stroke: 0.6pt + p.slate)
  #aod-text(3.49, 4.1, [*Linear lead–lag*], size: 9.4pt)
  #aod-text(11.31, 4.1, [*Rotational moment*], size: 9.4pt)
  #for i in range(4) {
    let x = 0.47 + 0.89*i
    aod-circle(x, 5.39, 0.12, fill: p.blue)
    if i < 3 { aod-arrow(x+0.16, 5.39, x+0.73, 5.39, stroke: 1pt + p.navy) }
  }
  #aod-text(1.8, 4.87, [axial])
  #aod-text(1.8, 5.94, [open path])
  #aod-text(5.18, 5.15, [$B_1 J(k) eq.not 0$])
  #aod-text(5.18, 5.72, [$J(omega) eq.not 0$])
  #aod-line(7.4, 4.58, 7.4, 6.38, stroke: 0.6pt + p.slate)
  #for i in range(4) {
    aod-arc-arrow(9.04, 5.49, 0.91, 90*i, 90*i+78, stroke: 1.25pt + p.orange)
  }
  #aod-line(9.66, 5.49, 10.2, 5.49, stroke: 1.2pt + p.navy)
  #aod-text(9.04, 5.49, [$W$], size: 10pt)
  #aod-text(12.47, 4.91, [$B_1 J(k)=0$])
  #aod-text(12.47, 5.49, [$beta_1 gt.eq 1, quad W eq.not 0$])
  #aod-text(12.47, 6.07, [$T_k^times-T_k^0 eq.not 0$])
]
