// Conceptual schematic. All positions in centimetres.
#import "/typst/lib/aod_plots.typ": *
#let fig-width-cm = 14.8
#let fig-height-cm = 5.56
#aod-canvas(fig-width-cm, fig-height-cm)[
  #let p = aod-pal
  #aod-text(3.14, 0.33, [*Ordered contacts at fixed inventory*], size: 9.1pt)
  #aod-text(10.71, 0.33, [*One positive surplus, four outcomes*], size: 9.1pt, box-w: 7.3)
  #aod-line(0.09, 0.69, 14.71, 0.69, stroke: 0.6pt + p.slate)
  #for (j, order) in (("P","N","D"), ("N","P","D")).enumerate() {
    let y = 1.57 + 2.14*j
    let col = if j == 0 {p.blue} else {p.orange}
    for i in range(4) {
      let x = 0.52 + 1.53*i
      if i == 0 or i == 3 or (i == 1 and j == 0) {
        aod-line(x, y, x, y+0.81, stroke: 1.35pt + if i == 1 {p.teal} else {col})
      }
      for lane in range(2) {
        let b = y+0.81*lane
        aod-circle(x, b, 0.081, fill: col, stroke: none)
        if i < 3 {
          let d = if lane == j {1} else {-1}
          aod-arrow(x+0.765 - d*0.67, b, x+0.765 + d*0.67, b, stroke: 1pt + col)
        }
      }
      if i < 3 { aod-text(x+0.765, y - 0.34, [*#order.at(i)*]) }
    }
    aod-text(2.82, y+1.21, if j == 0 {[internal rung · positive turn]} else {[perimeter · negative turn]})
  }
  #aod-arrow(5.48, 2.99, 6.25, 2.99)
  #aod-box(7.51, 2.99, 2.23, 1.68, [*Capture* \ admitted \ outer return], fill: p.tint-blue)
  #aod-text(7.51, 4.32, [then $Delta > 0$])
  #for (i, label) in (
    [$X_"endo"$   internal change],
    [$X_"exo"$   emitted daughter],
    [$X_"redir"$   peer transfer],
    [$X_"open"$   missing partner],
  ).enumerate() {
    let y = 1.34 + 1.10*i
    aod-arrow(8.73, 2.99, 9.8, y)
    aod-box(12.29, y, 4.72, 0.87, label, fill: if i == 3 {p.tint-orange} else {p.tint-green})
  }
  #aod-text(10.68, 5.3, [Each contribution has one route at this cut.], box-w: 7.6)
]
