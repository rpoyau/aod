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

== Framed spellings <app:cc-framed-spellings>

#aod-paragraph[Setup.]
Give a serial frame a profile, a format, an exact site count $n$ per bank, a triple alignment and a bank order before delivery. Its independent declaration binds scope, extent, presence, bank identities, orientation, origin, delivery boundary, ordered occurrences, incidence and lineage. Compare the entire received declaration with that binding before decoding or mirroring. Require two strings of the declared lengths. A missing field, a nested value in place of a string or a reordered occurrence invalidates the frame even when the values coincide. A clear presence bit denotes absence, a set bit at $0_D$ denotes dwell and fill lies beyond the extent.

One-dimensional curling letters spell individual sites. A denotes $+$, T denotes $-$, G denotes $0_D$ and C denotes $0_H$. Sign exchange interchanges A and T and fixes G and C. A sign mirror preserves the order of positions and of frame parts of lengths 27, 18 and 9. A reverse-complement would put the parts in order 9, 18 and 27.

#aod-paragraph[Derivation.]
Choose one representation for the entire pair. Short octal is available only for a prepared, aligned frame with $n=3 k$ in which every triple of each bank belongs to the following list. In these triples 0 denotes dwell.

#math.equation(block: true, numbering: none, $ 0= "000", quad 1="0−+", quad 2="+0−", quad 3="−+0", quad 4="+−0", quad 5="−0+", quad 6="0+−". $)

The six nonzero triples form the $S_3$ orbit of 0−+ and permute the same three entries. Their distinct positions give a unique inverse on this domain, with exactly $k$ digits per bank. Sign exchange fixes digit 0 and sends $d$ to $7-d$ for $1 lt.eq d lt.eq 6$. Digit 7 invalidates the entire octal frame. The globally balanced word #raw("++0 | −−0") fails both local tests.

Use dual-rail hex throughout every other frame, including any unrestricted live stream, unknown future, hinge or partial triple. A format is never inferred from the payload or switched during delivery. Failed octal has no fallback interpretation. Assign 00 to $0_D$, 01 to $+$, 10 to $-$ and 11 to $0_H$. Pack the earlier position into the high pair of a digit and retain leading zeros. Require $ceil.l n/2 ceil.r$ digits per bank. When $n$ is odd the unused low pair must be 00. The digit 4 can spell either $+$ or $+ 0_D$ depending on extent. Four sites occupy one byte per bank and two bytes for the pair. A vertex name in $Q_4$ has a different domain.

On a payload byte $b$ the sign mirror is #raw("((b & 0x55) << 1) | ((b & 0xAA) >> 1)"). Each mask selects one rail at every position. Exchanging the two bits twice restores the byte and, as a coordinate permutation, commutes with XOR. Both 00 and 11 are fixed. Thus $+ 0_D - 0_H$ gives 4B and its mirror gives 87. If the first position occupies the low pair instead, reversing the order of the four pairs converts E1 to 4B before any sign exchange.

One short digit replaces three printed site symbols. Four possible states need two raw bits per site before framing, masks and alignment. On six sites twelve bits take four ordinary octal characters or three hex characters. The saving of 25% is in text length. Five ternary positions fit in a byte since $3^5=243$, but five four-state positions require ten bits. Base-three carries couple positions under arithmetic, and five-site groups cut across triples.

#aod-paragraph[Specialization.]
For the proposed 1:2:6 support, the octal spelling #raw("211311614 124134 165") mirrors to #raw("566466163 653643 612"). Spaces mark the three parts. The same 54 sites give #raw("4892642491896094982646091A1") and #raw("846198186246906864198906252") in hex. A masked body 124000 mirrors to 653000.

With opening 211311614 and ending 165 fixed, denote the bodies of 3:3, 3:4 and 1:2 by $P,N,D$. The two spellings of $P$ are 123241323412324 and 122241333412224. Those of $N$ are 12324132341232413234 and 12224133341222413334. The body $D$ is 124134. Thus $P,N,P N$ and the three-body words have 81, 96, 141 and 159 sites including the frame. They take 27, 32, 47 and 53 short digits or 41, 48, 71 and 80 hex digits per bank. Using one common frame gives $141+54-36=159$.

#aod-paragraph[Falsification.]
In each spelling take $P N D$, $N P D$, $P D N$ and $D P N$. The eight inputs differ. The neutral default-shell abbreviation #raw("1;1") restores the inventory #raw("1;1;1:6") but loses the choice of word. Counts, #raw(".scope") and #raw(":L") are observer names.

On a guarded line of 239 sites indexed from zero, compare the first two words. At fixed positions take the XOR of four currents from the full word, the pair alone, $D$ alone and the frame alone. The hinge at 131 on cut two opens the same directed contact from 130 to 132. The two source values are $-$ and $0_D$. All other terms there combine to $0_H$. Thus on cut three the respective quadruples at 132 are $(+,+,-,0)$ and $(H,+,-,0)$ with $H=0_H$. Their XORs are $-$ and 0, the first difference. With neighbour-only linear incidence the four inputs cancel in pairs and the response stays zero through cut 640.

== C₆ projection and signed winding <app:cc-c6-winding>

#aod-paragraph[Setup.]
Read the six nonzero triples around an oriented ring. In order, digits 1, 4, 2, 6, 3, 5 carry C, D, E, F♯, A♭, B♭. A right rotation moves two positions and sign exchange moves three. Indeed 0−+ rotates to +0− and mirrors to 0+−. Applying the same operations to each triple pairs C with F♯, D with A♭ and E with B♭. Octal 0 remains fixed outside the ring. Relative to 0−+, the 1:2:6 word has twelve cyclic and six mirrored triples. The mirror exchanges these counts.

#aod-paragraph[Derivation.]
Start two walkers at C on cut zero and advance each by one position per cut. Mark a low attack every fifth cut and a high attack every seventh. At attack ordinal $m$, reduction modulo six gives $5 m equiv -m$ and $7 m equiv m$ because $5=6-1$ and $7=6+1$. A pair moving only at attacks by one step backward in the low lane and one forward in the high lane therefore gives the same score.

Over cuts 1 through 210 the respective lanes have 42 and 30 attacks. Multiples of 35 give six joint cuts, so 72 attacks occupy 66 cuts and leave 144 quiet. At cuts 35, 70, 105, 140, 175 and 210 the common classes are B♭, A♭, F♯, E, D and C. Each pair of lanes covers two successive spans of 35 cuts. Within each span a dot denotes a quiet position in that lane. A cross marks one attack. The lane and cut identify it uniquely.

#block[
#raw("001–070  L  ····×····×····×····×····×····×····×  ····×····×····×····×····×····×····×") \
#raw("001–070  H  ······×······×······×······×······×  ······×······×······×······×······×") \
#raw("071–140  L  ····×····×····×····×····×····×····×  ····×····×····×····×····×····×····×") \
#raw("071–140  H  ······×······×······×······×······×  ······×······×······×······×······×") \
#raw("141–210  L  ····×····×····×····×····×····×····×  ····×····×····×····×····×····×····×") \
#raw("141–210  H  ······×······×······×······×······×  ······×······×······×······×······×")
]

#aod-paragraph[Falsification.]
The walkers each advance 210 positions. The attack-only paths advance $-42$ and $+30$. Division by six gives the respective signed windings $(+35,+35)$ and $(-7,+5)$. A score that agrees at every attack cannot decide between them. Playback and tempo require a downstream choice.
