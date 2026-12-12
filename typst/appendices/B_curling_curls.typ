// Native Typst port of appendices/B_curling_curls.tex (verbatim scientific content).
#import "../preamble.typ": *

= Curling-curls <app:curling-curls>



== Curl-closure names <app:cc-naming-conventions>
#aod-anchor(<app:cc-hinge-triad>)
#aod-anchor(<app:cc-curl>)
#aod-anchor(<app:cc-nested-curl>)
#aod-anchor(<app:cc-pin-curl>)
#aod-anchor(<app:cc-curling-curls>)
#aod-anchor(<app:cc-monon>)
#aod-anchor(<app:cc-dion>)
#aod-anchor(<app:cc-duon-duad-cycle>)
#aod-anchor(<app:cc-duad>)

The primitive support relation #eqref("eq:hinge-grammar"), crown triad #eqref("eq:hinge-triad"),
monon #eqref("eq:monon-cycle"), curl family (#secref("subsec:curl")–#secref("subsec:curling-curls")),
dion #secref("subsec:dion"), twelve-variant duon #eqref("eq:duon-current")
(#secref("subsec:duon-current-cell")), and seated duad (#secref("subsec:duad"),
#secref("subsec:e2-duon")–#secref("subsec:e2-duad")) are owned in #secref("sec:specific-distinction")–#secref("sec:motif-field-folding") and indexed in #tabref("tab:cc-active-naming-index").


=== Trion / tetrion / tetron / tetratrion / tetrad <app:cc-tetrion-tetron-tetratrion>


#math.equation(block: true, numbering: none, $ upright("tetrion") = "bare four-cycle / four-pivot return closure", $)


#math.equation(block: true, numbering: none, $ upright("tetron") "is the "E_4 " enclosure of "#secref("subsec:e4-tetron"), $)


#math.equation(block: true, numbering: none, $ upright("tetratrion") = 4 times upright("trion") = 3:4. $)

Standalone trion is the threefold core unit. A tetrad is the seated tetron closure. Admission of each named entry resolves its scope, lineage and certificate through #eqref("eq:motif-admission").


== Curling curls <app:cc-families>



#figure(
  kind: table, [
#{
  set text(size: 9.5pt)
  set par(justify: false)
  table(
    columns: (16.00fr, 23.00fr, 18.00fr, 25.00fr),
    align: (left, left, left, left),
    table.header(
      toprule,
      [Numeric form], [Family name], [Stem], [Meaning],
      midrule,
    ),
    [$1:2$], [$upright("Dimonon")$], [$upright("Dimon")$], [$2 times upright("monon")$],
    [$3:1$], [$upright("Trio")$], [$upright("Trio")$], [$1 times upright("trion")$],
    [$3:2$], [$upright("Ditrion")$], [$upright("Ditrio")$], [$2 times upright("trion")$],
    [$3:3$], [$upright("Tritrion")$], [$upright("Tritrio")$], [$3 times upright("trion")$],
    [$3:4$], [$upright("Tetratrion")$], [$upright("Tetratrio")$], [$4 times upright("trion")$],
    bottomrule,
  )
}
  ],
  caption: [Curling-curl family names.],
) <tab:cc-families>




== Support-enclosure names <app:cc-support-enclosure-names>



#figure(
  kind: table, [
#{
  set text(size: 9.5pt)
  set par(justify: false)
  table(
    columns: (auto, auto, auto),
    align: (left, left, left),
    table.header(
      toprule,
      [Order], [Name], [Role],
      midrule,
    ),
    [$sans("C")_6$], [hexon], [first outer enclosure],
    [$sans("C")_8$], [octon], [lifted outer enclosure],
    [$sans("C")_(10)$], [decon], [higher lifted outer enclosure],
    bottomrule,
  )
}
  ],
  caption: [Outer enclosure names.],
) <tab:cc-support-enclosure-names>



== Count compression <app:cc-count-compression>



=== Count basis <app:cc-count-basis>


#math.equation(block: true, numbering: none, $ cal(B)_(upright("curl")) = (3:3, 3:4, 1:2) = (upright("Tritrio"), upright("Tetratrio"), upright("Dimon")). $)

A count form $a:b:c::L$ means

#math.equation(block: true, numbering: none, $ upright("Tritrio")^a ::upright("Tetratrio")^b ::upright("Dimon")^c ::op("out")(L). $)



#aod-anchor(<app:cc-compact-shorthand>)
#aod-paragraph[Compact count shorthand.]
Write `a;b;c:L` for the ordered multiplicities in the count basis with outer enclosure $L$.
Semicolons separate counts. The colon introduces the enclosure.
For $a > 0$, let $L_(upright("def"))(a) = 2 m$ where $Gamma_(m-1) < a lt.eq Gamma_m$
as in #secref("subsec:coord-zero-support-enclosure-grouping").
In a neutral ground enclosure with $c = a$ and $L = L_(upright("def"))(a)$, write `a;b`.
It expands uniquely to `a;b;a:L` with that default $L$. If also $b = 0$, write `a`.
Keep all three counts and the enclosure explicit for $a = 0$, $c eq.not a$, a non-default
enclosure or an odd window. Retain the `yro` suffix on the odd window.

=== Basic shared hexon <app:cc-basic-shared-hexon>


#math.equation(block: true, numbering: none, $ 1:1:0::6 = upright("Tritrio")::upright("Tetratrio")::upright("hexon"). $)


=== Filled shared enclosures <app:cc-filled-shared-enclosures>


Filled shared enclosures have count form $m:m:0::2 m$, $m gt.eq 3$, under
#secref("subsec:filled-shared-enclosures") and the count basis above.



== Active naming set <app:cc-active-naming-set>
#aod-anchor(<app:cc-standalone-enclosed-names>)



#figure(
  kind: table, [
#{
  set text(size: 9.5pt)
  set par(justify: false)
  table(
    columns: (22.00fr, 48.00fr, 20.00fr),
    align: (left, left, left),
    table.header(
      toprule,
      [Category], [Entries], [Anchor],
      midrule,
    ),
    [Hinge/closure], [$sans("H")_3$, Monon], [#eqref("eq:hinge-grammar")],
    [Branch pattern], [Dion $D_(alpha) ,D_(Omega)$], [#secref("subsec:dion")],
    [Composite closure], [Dimonon $= 2 thin upright("Monon")$], [#eqref("eq:motif-grammar")],
    [Returned-current support], [Duon $D_i mu_M D_j$, with bound pivot], [#eqref("eq:duon-current")],
    [Realized current], [Carried crossings on admitted Duon support and a declared window], [#eqref("eq:window-current")],
    [Seated current state], [Duad], [#secref("subsec:duad")],
    [Recurring current wave], [Running Duon wave, certified recurrence and orientation], [#eqref("eq:wave-identity")],
    [Standing organization], [Bound opposite recurring lineages with declared balance], [Native running and standing classifications, #secref("eq:native-running-standing")],
    [Four-cycle / four-enclosure terms], [tetrion, tetron $E_4$, tetratrion $3:4$, tetrad], [#appref("app:cc-tetrion-tetron-tetratrion")],
    [Curling curls], [Dimonon, Trio, Ditrion, Tritrion, Tetratrion], [#appref("app:cc-families")],
    [Outer enclosures], [hexon, octon, decon], [#appref("app:cc-support-enclosure-names")],
    [Count forms], [$1:1:0::6$, filled shared enclosures], [#appref("app:cc-count-compression")],
    bottomrule,
  )
}
  ],
  caption: [Active naming index.],
) <tab:cc-active-naming-index>
