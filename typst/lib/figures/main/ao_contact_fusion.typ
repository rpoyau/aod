// Conceptual schematic. All positions in centimetres.
#import "/typst/lib/aod_plots.typ": *
#let fig-width-cm = 14.8
#let fig-height-cm = 5.05
#aod-canvas(fig-width-cm, fig-height-cm)[
  #let p = aod-pal
  #aod-text(2.05, 0.3, [*Ternary relation*], size: 9.4pt)
  #aod-text(7.3, 0.3, [*One shared contact*], size: 9.4pt)
  #aod-text(12.65, 0.3, [*Shedding chord*], size: 9.4pt)
  #aod-line(0.1, 0.63, 14.7, 0.63, stroke: 0.6pt + p.slate)
  #aod-text(2.05, 1.12, [$Pi_alpha wide 0_H wide Pi_Omega$])
  #aod-arc-arrow(2.05, 2.49, 0.99, 170, 12, stroke: 1.5pt + p.blue)
  #aod-arc-arrow(2.05, 2.49, 0.99, -10, -168, stroke: 1.5pt + p.orange)
  #aod-text(2.05, 2.27, [$0_H$], size: 10pt)
  #aod-text(2.05, 2.79, [$(0_D)^m$])
  #aod-text(0.54, 2.49, [$+$], size: 12pt)
  #aod-text(3.56, 2.49, [$-$], size: 12pt)
  #aod-text(2.05, 3.96, [one turn, both banks])
  #aod-arrow(3.97, 2.49, 4.78, 2.49)
  #aod-text(7.3, 1.12, [$A, quad B, quad A union B$])
  #aod-box(6.24, 2.49, 2.12, 1.62, [], fill: p.tint-blue)
  #aod-box(8.36, 2.49, 2.12, 1.62, [], fill: p.tint-orange)
  #aod-arrow(7.21, 1.73, 7.21, 3.26, stroke: 1.1pt + p.blue)
  #aod-arrow(7.39, 3.26, 7.39, 1.73, stroke: 1.1pt + p.orange)
  #aod-arrow(6.27, 2.49, 8.32, 2.49, stroke: 1.3pt + p.navy)
  #aod-text(5.81, 2.49, [$A$], size: 10pt)
  #aod-text(8.79, 2.49, [$B$], size: 10pt)
  #aod-text(7.3, 3.78, [outward $(+1, -1, 0)$])
  #aod-text(7.3, 4.27, [xxyy is xy])
  #aod-text(7.3, 4.75, [outer return needs its own witness])
  #aod-arrow(9.65, 2.49, 10.27, 2.49)
  #aod-text(12.65, 1.12, [$X_"shed" > 0$])
  #aod-circle(11.11, 2.49, 0.53, fill: p.tint-green, stroke: 0.9pt + p.teal)
  #aod-text(11.11, 2.49, [$bold(chi)_"shed"$])
  #for (i, name) in ([endo], [exo], [redirected], [open]).enumerate() {
    let y = 1.63 + 0.58*i
    aod-arrow(11.68, 2.49, 12.65, y, stroke: 0.85pt + p.teal)
    aod-text(13.76, y, name)
  }
  #aod-text(12.65, 3.78, [only the chord needs surplus])
  #aod-text(12.65, 4.27, [one parent, boundary and window])
  #aod-text(12.65, 4.75, [$X_"shed" = 0$ gives four zeros])
]
