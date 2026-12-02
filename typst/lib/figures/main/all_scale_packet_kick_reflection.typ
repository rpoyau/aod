// Authored native Typst vector figure: all-scale-packet-kick-reflection (Main §5.7.6)
// Provenance: CONCEPTUAL_SCHEMATIC (pure built-in vector geometry; zero external empirical dataset)
#import "/typst/lib/aod_plots.typ": *

#let fig-width-cm = 15.0
#let fig-height-cm = 9.8

#aod-canvas(fig-width-cm, fig-height-cm)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-height-cm - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-width-cm,
    [All-scale shed duon wavelet packet recipient outcomes ($r gt.eq 0$)],
    subtitle: [Bound incoming packet $cal(P)_(upright("in"))$ hitting seated carrier on shell $S_m$: reflect, up-kick (absorb), down-kick (emit), or $0_H$ chiral flip],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 10.2pt,
    subtitle-size: 7.8pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Left: Seated Concentric Shell Carrier on S_m receiving P_in (x = 0.38 .. 5.18, y = 1.44 .. 8.38)
  #aod-box-tl(0.38, 1.44, 4.80, 6.94, [], stroke: 0.95pt + aod-pal.navy, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(2.78, 1.76, [*Recipient carrier on shell $S_m$*], size: 8.2pt, box-w: 4.5, box-h: 0.38)

  // Concentric shells S_m', S_m, S_n centered at (2.82, 4.70)
  #let cx = 2.82
  #let cy = 4.70
  #aod-circle(cx, cy, 1.82, fill: none, stroke: (paint: aod-pal.teal, thickness: 1.05pt, dash: "dashed"))
  #aod-circle(cx, cy, 1.24, fill: white, stroke: 1.35pt + aod-pal.blue)
  #aod-circle(cx, cy, 0.66, fill: aod-pal.tint-gray, stroke: (paint: aod-pal.purple, thickness: 1.0pt, dash: "dashed"))
  #aod-chiral-vertex(cx, cy, [$0_H$], r: 0.26, fill: aod-pal.tint-amber, stroke: 1.0pt + aod-pal.gold, text-size: 7.8pt)

  #aod-text(cx, cy - 1.54, [$S_n$ (upper)], size: 7.6pt, weight: "bold", box-w: 1.8, box-h: 0.30)
  #aod-text(cx, cy - 0.96, [$S_m$ (seated)], size: 7.6pt, weight: "bold", box-w: 1.9, box-h: 0.30)
  #aod-text(cx, cy + 0.92, [$S_(m')$ (lower)], size: 8.2pt, box-w: 2.0, box-h: 0.32)

  // Seated carrier badge on S_m
  #aod-circle(cx + 1.24, cy, 0.19, fill: aod-pal.tint-amber, stroke: 1.1pt + aod-pal.navy)
  #aod-text(cx + 1.24, cy, [$1":"2$], size: 6.8pt, weight: "bold", box-w: 0.55, box-h: 0.32)

  // Incoming wavy shed packet P_in from bottom-left into S_m
  #aod-wavy-arrow(0.62, 6.90, cx - 0.88, cy + 0.92, amp: 0.06, waves: 3.0, stroke: 1.25pt + aod-pal.orange, head-len: 4.4, head-half: 2.1)
  #aod-box-tl(0.58, 7.06, 4.40, 1.10, [
    #text(size: 7.4pt)[*Incoming shed packet* $cal(P)_(upright("in"))$ ($r gt.eq 0$): \ burden $P^D_(upright("in"))$, parity $chi_(upright("in"))$, non-empty $0_H$ witness]
  ], stroke: 0.85pt + aod-pal.orange, fill: aod-pal.tint-orange, radius: 3.5pt, inset: 4pt, leading: 0.36em)

  // Fan-out arrows from S_m boundary (x = 5.18) to 4 outcome cards (x = 5.76)
  #aod-arrow(5.18, 2.34, 5.74, 2.24, stroke: 1.05pt + aod-pal.slate)
  #aod-arrow(5.18, 4.10, 5.74, 4.02, stroke: 1.05pt + aod-pal.teal)
  #aod-arrow(5.18, 5.76, 5.74, 5.80, stroke: 1.05pt + aod-pal.orange)
  #aod-arrow(5.18, 7.36, 5.74, 7.56, stroke: 1.05pt + aod-pal.purple)

  // Outcome Card 1: Reflection (unaccepted_pass)
  #aod-box-tl(5.78, 1.44, 8.84, 1.56, [], stroke: 0.95pt + aod-pal.slate, fill: aod-pal.tint-gray, radius: 4pt)
  #aod-badge(6.12, 1.78, [1], r: 0.17, fill: white, stroke: 0.9pt + aod-pal.slate)
  #aod-text(6.42, 1.78, [*Reflection (unaccepted\_pass)* --- $P^D_(upright("in")) eq.not Delta P^D$ or $op("adm")(S_n) = 0$], size: 7.5pt, anchor: "left", box-w: 8.05, box-h: 0.38)
  #aod-text(6.42, 2.26, [$(S_m, cal(P)_(upright("in"))) -> (S_m, cal(P)_(upright("ref")))$ with reversed SADAR $frak(S)_B (C_(macron(e))) = -frak(S)_B (C_e)$], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 2.70, [Carrier stays on $S_m$; both incident & reflected histories retained.], size: 7.2pt, anchor: "left", box-w: 8.05, box-h: 0.32)

  // Outcome Card 2: Up-kick (Absorption)
  #aod-box-tl(5.78, 3.22, 8.84, 1.56, [], stroke: 0.95pt + aod-pal.teal, fill: aod-pal.tint-green, radius: 4pt)
  #aod-badge(6.12, 3.56, [2], r: 0.17, fill: white, stroke: 0.9pt + aod-pal.teal)
  #aod-text(6.42, 3.56, [*Upward Kick (Absorption)* --- $P^D_(upright("in")) = Delta P^D (m -> n)$ & $op("adm")(S_n) = 1$], size: 7.5pt, anchor: "left", box-w: 8.05, box-h: 0.38)
  #aod-text(6.42, 4.04, [$(S_m, cal(P)_(upright("in"))) -> (S_n, emptyset)$, exact conservation $P^D (S_m) + P^D_(upright("in")) = P^D (S_n)$], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.36)
  #aod-text(6.42, 4.48, [Incident packet binds into shell $S_n$ with zero residual ($Delta = 0$).], size: 7.2pt, anchor: "left", box-w: 8.05, box-h: 0.32)

  // Outcome Card 3: Down-kick (Emission / Stimulated Pair)
  #aod-box-tl(5.78, 5.00, 8.84, 1.56, [], stroke: 0.95pt + aod-pal.orange, fill: aod-pal.tint-orange, radius: 4pt)
  #aod-badge(6.12, 5.34, [3], r: 0.17, fill: white, stroke: 0.9pt + aod-pal.orange)
  #aod-text(6.42, 5.34, [*Downward Kick (Emission)* --- $m' < m$ & $Delta_(upright("close")) > 0$], size: 7.5pt, anchor: "left", box-w: 8.05, box-h: 0.38)
  #aod-text(6.42, 5.82, [$S_m -> (S_(m'), cal(P)_(upright("out")))$, $med P^D (S_m) = P^D (S_(m')) + P^D (cal(P)_(upright("out")))$], size: 8.2pt, anchor: "left", box-w: 8.15, box-h: 0.38)
  #aod-text(6.42, 6.26, [Spontaneous or stimulated resonant trigger: equivalent packet exits in phase.], size: 7.2pt, anchor: "left", box-w: 8.05, box-h: 0.32)

  // Outcome Card 4: Same-shell 0_H chiral-flip kick
  #aod-box-tl(5.78, 6.78, 8.84, 1.60, [], stroke: 0.95pt + aod-pal.purple, fill: aod-pal.tint-purple, radius: 4pt)
  #aod-badge(6.12, 7.12, [4], r: 0.17, fill: white, stroke: 0.9pt + aod-pal.purple)
  #aod-text(6.42, 7.12, [*Same-Shell $0_H$ Chiral-Flip Kick* --- $op("flip")_mu$ across mandatory hinge $0_H$], size: 7.5pt, anchor: "left", box-w: 8.05, box-h: 0.38)
  #aod-text(6.42, 7.62, [$cal(B)^(minus.plus)_(upright("chiral")) (cal(K)) = R D_(upright("core")) slash (R D_(upright("core")) minus.plus R D_(upright("shell")))$, $wide Delta_(upright("beat")) = cal(B)^(-) - cal(B)^(+)$], size: 7.4pt, anchor: "left", box-w: 8.05, box-h: 0.38)
  #aod-text(6.42, 8.08, [Exchanges counter- vs co-chiral beats while keeping $S_m$ seated.], size: 7.2pt, anchor: "left", box-w: 8.05, box-h: 0.32)

  // Bottom Conservation & Falsification Bar
  #aod-box-tl(
    0.38, 8.62, 14.24, 0.86,
    [#text(size: 7.6pt)[*Exact conservation & falsification guard:* Every boundary transition conserves $P^D_(upright("pre")) = P^D_(upright("post")) + P^D (cal(P)_(upright("shed")))$ with zero residual ($Delta = 0$) and zero history erasure; unseated jumps ($op("adm")(S_n) = 0$) are rejected.]],
    stroke: 0.9pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3.5pt,
    inset: 4.5pt,
    leading: 0.36em,
  )
]
