// Authored native Typst vector figure: all-scale-packet-kick-reflection (Main §5.7.6)
// Provenance: CONCEPTUAL_SCHEMATIC (pure built-in vector geometry; zero external empirical dataset)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 11.2

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [All-scale shed duad ($E_2^(plus.minus)$) & open-duon ($E_2^0$) wavelet packet outcomes ($r gt.eq 0$)],
    subtitle: [Seated-duad ($E_2^(plus.minus)$) reflect, shell kick, or $0_H$ chiral flip versus unseated open-duon ($E_2^0$) pass across $B_(upright("sensor"))$],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 10.0pt,
    subtitle-size: 7.6pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Left: Seated Concentric Shell Carrier on S_m receiving P_in (x = 0.38 .. 5.18, y = 1.44 .. 9.74)
  #aod-box-tl(0.38, 1.44, 4.80, 8.30, [], stroke: 0.95pt + aod-pal.navy, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(2.78, 1.80, [*Recipient carrier on shell $S_m$*], size: 8.2pt, box-w: 4.5, box-h: 0.38)

  // Concentric shells S_m', S_m, S_n centered at (2.82, 4.76)
  #let cx = 2.82
  #let cy = 4.76
  #aod-circle(cx, cy, 1.82, fill: none, stroke: (paint: aod-pal.teal, thickness: 1.05pt, dash: "dashed"))
  #aod-circle(cx, cy, 1.24, fill: white, stroke: 1.35pt + aod-pal.blue)
  #aod-circle(cx, cy, 0.66, fill: aod-pal.tint-gray, stroke: (paint: aod-pal.purple, thickness: 1.0pt, dash: "dashed"))
  #aod-chiral-vertex(cx, cy, [$0_H$], r: 0.26, fill: aod-pal.tint-amber, stroke: 1.0pt + aod-pal.gold, text-size: 7.8pt)

  #aod-text(cx, cy - 1.54, [$S_n$ (upper)], size: 7.6pt, weight: "bold", box-w: 1.8, box-h: 0.30)
  #aod-text(cx, cy - 0.96, [$S_m$ (seated)], size: 7.6pt, weight: "bold", box-w: 1.9, box-h: 0.30)
  #aod-text(cx, cy + 0.92, [$S_(m')$ (lower)], size: 8.0pt, box-w: 2.0, box-h: 0.32)

  // Seated carrier badge on S_m
  #aod-circle(cx + 1.24, cy, 0.19, fill: aod-pal.tint-amber, stroke: 1.1pt + aod-pal.navy)
  #aod-text(cx + 1.24, cy, [$1":"2$], size: 6.8pt, weight: "bold", box-w: 0.55, box-h: 0.32)

  // Incoming wavy shed packet P_in from bottom-left into S_m
  #aod-wavy-arrow(0.72, 7.42, cx - 0.88, cy + 0.92, amp: 0.06, waves: 3.0, stroke: 1.25pt + aod-pal.orange, head-len: 4.4, head-half: 2.1)
  #aod-box-tl(0.56, 7.62, 4.44, 1.88, [
    #text(size: 8.0pt)[*Incoming packet* $cal(P)_(upright("in"))$ ($r gt.eq 0$): \
    seat $sigma_(upright("seat")) in {E_2^(plus.minus), E_2^0}$, \
    burden $P^D_(upright("in"))$, parity $chi_(upright("in"))$, \
    preserved $0_H$ hinge]
  ], stroke: 0.85pt + aod-pal.orange, fill: aod-pal.tint-orange, radius: 3.5pt, inset: 4.5pt, leading: 0.34em)

  // Fan-out arrows from S_m boundary (x = 5.18) to 5 outcome cards (x = 5.76)
  #aod-arrow(5.18, 2.30, 5.74, 2.18, stroke: 1.05pt + aod-pal.slate)
  #aod-arrow(5.18, 3.88, 5.74, 3.88, stroke: 1.05pt + aod-pal.teal)
  #aod-arrow(5.18, 5.58, 5.74, 5.58, stroke: 1.05pt + aod-pal.orange)
  #aod-arrow(5.18, 7.28, 5.74, 7.28, stroke: 1.05pt + aod-pal.purple)
  #aod-arrow(5.18, 8.92, 5.74, 8.98, stroke: (paint: aod-pal.navy, thickness: 1.05pt, dash: "dashed"))

  // Outcome Card 1: Seated-Duad Reflection
  #aod-box-tl(5.78, 1.44, 8.84, 1.50, [], stroke: 0.95pt + aod-pal.slate, fill: aod-pal.tint-gray, radius: 4pt)
  #aod-badge(6.12, 1.76, [1], r: 0.16, fill: white, stroke: 0.9pt + aod-pal.slate)
  #aod-text(6.42, 1.76, [*Seated-Duad Reflection ($E_2^(plus.minus)$):* $P^D_(upright("in")) eq.not Delta P^D$ or $op("adm")(S_n) = 0$], size: 8.0pt, anchor: "left", box-w: 8.12, box-h: 0.36)
  #aod-text(6.42, 2.22, [$(S_m, cal(P)^(plus.minus)_(upright("in"))) -> (S_m, cal(P)^(plus.minus)_(upright("ref")))$, $frak(S)_B (macron(C)) = -frak(S)_B (C)$], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 2.66, [Carrier remains on $S_m$; incident and reflected traces retained.], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.30)

  // Outcome Card 2: Seated-Duad Up-kick (Absorption)
  #aod-box-tl(5.78, 3.14, 8.84, 1.50, [], stroke: 0.95pt + aod-pal.teal, fill: aod-pal.tint-green, radius: 4pt)
  #aod-badge(6.12, 3.46, [2], r: 0.16, fill: white, stroke: 0.9pt + aod-pal.teal)
  #aod-text(6.42, 3.46, [*Seated-Duad Up-Kick ($E_2^(plus.minus)$)* --- $P^D_(upright("in")) = Delta P^D$, $op("adm")(S_n) = 1$], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 3.92, [$(S_m, cal(P)^(plus.minus)_(upright("in"))) -> (S_n, emptyset)$, $P^D (S_m) + P^D_(upright("in")) = P^D (S_n)$], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 4.36, [Incident seated-duad packet binds into $S_n$ ($N_(upright("em")) = 0$, $Delta = 0$).], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.30)

  // Outcome Card 3: Seated-Duad Down-kick (Emission / Stimulated Pair)
  #aod-box-tl(5.78, 4.84, 8.84, 1.50, [], stroke: 0.95pt + aod-pal.orange, fill: aod-pal.tint-orange, radius: 4pt)
  #aod-badge(6.12, 5.16, [3], r: 0.16, fill: white, stroke: 0.9pt + aod-pal.orange)
  #aod-text(6.42, 5.16, [*Seated-Duad Down-Kick ($E_2^(plus.minus)$)* --- $m' < m$ & $Delta_(upright("close")) > 0$], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 5.62, [$S_m -> (S_(m'), N_(upright("em")) cal(P)^(plus.minus)_(upright("out")))$: spont ($1$) or stim ($2$)], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 6.06, [Shell drop sheds paired duad packet; core species stay invariant.], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.30)

  // Outcome Card 4: Same-shell 0_H chiral-flip kick
  #aod-box-tl(5.78, 6.54, 8.84, 1.50, [], stroke: 0.95pt + aod-pal.purple, fill: aod-pal.tint-purple, radius: 4pt)
  #aod-badge(6.12, 6.86, [4], r: 0.16, fill: white, stroke: 0.9pt + aod-pal.purple)
  #aod-text(6.42, 6.86, [*Same-Shell $0_H$ Chiral-Flip ($E_2^(plus.minus)$)* --- $op("flip")_mu$ across $0_H$], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 7.32, [$Delta_(upright("beat")) = cal(B)^(-) - cal(B)^(+)$: absorb ($0$), spont ($1$), maser ($2$)], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 7.76, [Exchanges counter- vs co-chiral core-shell beat while $S_m$ stays seated.], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.30)

  // Outcome Card 5: Open-duon unseated pass
  #aod-box-tl(5.78, 8.24, 8.84, 1.50, [], stroke: (paint: aod-pal.navy, thickness: 0.95pt, dash: "dashed"), fill: aod-pal.tint-blue, radius: 4pt)
  #aod-badge(6.12, 8.56, [5], r: 0.16, fill: white, stroke: 0.9pt + aod-pal.navy)
  #aod-text(6.42, 8.56, [*Open-Duon Unseated Pass ($E_2^0$)* --- chiral duon at $B_(upright("sensor"))$], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 9.02, [$(S_m, cal(P)^0_(upright("in"))) -> (S_m, cal(P)^0_(upright("pass")))$, $"delivered" -> "unaccepted_pass"$], size: 8.0pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 9.46, [Lacks duad seat closure; traverses closed-shell wall with zero kick.], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.30)

  // Bottom Conservation & Falsification Bar
  #aod-box-tl(
    0.38, 9.96, 14.24, 0.90,
    [#text(size: 7.5pt)[*Two-channel conservation & falsification guard:* Every boundary event conserves $P^D_(upright("pre")) = P^D_(upright("post")) + P^D (cal(P)^(plus.minus)) + P^D (cal(P)^0)$ with zero residual ($Delta = 0$); off-resonant chiral-flip inputs and unseated jumps ($op("adm")(S_n) = 0$) are rejected.]],
    stroke: 0.9pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3.5pt,
    inset: 4.5pt,
    leading: 0.36em,
  )
]
