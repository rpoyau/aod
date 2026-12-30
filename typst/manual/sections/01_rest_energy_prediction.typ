// Native Typst authority for Manual §9: field rest-energy records, five-boundary Tau/debris SADAR (RC-027/028/029, SD-007), and Tritrioseptyro Higgs fixture (RC-011, SD-004/005).
#import "../preamble.typ": *

= Field Rest-Energy Records <manual:rest-energy-prediction>


#aod-paragraph[Setup and calculation card.]
Exact support/window declarations and zero-float #raw("TritWord")/#raw("TritRatio")
SADAR evaluations (vectors #raw("RC-027"), #raw("RC-028"), #raw("RC-029"), and
#raw("RC-011")) produce the A$Omega$ accessor, collision-shedding debris, and internal
Higgs-selection records; measured masses remain quarantined external targets at
$B_(upright("ext")) = sans("Q")_(upright("ext"))$ (#raw("SD-007"), #raw("SD-004"),
#raw("SD-005")) with the quoted uncertainties. A general rest-energy prediction still
requires this application's shared-history producer, history-to-rate map, relational
reference clock, and calibrated energy map. The Higgs table evaluates a separate
declared candidate/map diagnostic; its target-only pulls exclude model uncertainty.
Common comparison and source roles follow #secref("manual:calculation-spine").


== 0$bar.v -$ scope <manual:rest:scope>

#aod-paragraph[Setup.]
Rest-energy records separate exact internal A$Omega$ field-map records (support,
carried cycle, and accessor values) from quarantined measured-sector target rows:

#math.equation(block: true, numbering: none, $ bold(upright(a)) tack.r (F,R, partial_T R, omega ), wide B = ( partial_T F, omega ). $)

The calculation spine is

#math.equation(block: true, numbering: none, $ C_f [M]_(AO) arrow.r.long sans("AO")_(mu) (C) arrow.r.long SADARop_B (C) arrow.r.long nu_(x, AO) arrow.r.long E_(x,upright("ext")) . $)

#aod-noteblock("Data-support class")[Rest-energy records are exact internal A$Omega$ field records (class D0) or O0 external-map comparisons, depending on the declared measured-sector target rows. Target uncertainties are supplied; input, reduction, and value-map contributions remain unresolved where no justified model is supplied.]

#aod-provenance[#mainappendix("main:app:ao-field-fractal-properties").]



== Support notation used by the calculation records <manual:rest:support-notation>

The manual uses compact support notation only where the calculation needs it:

#math.equation(block: true, numbering: none, $ D_i square.stroked D_j = "open-seat duon support", $)


#math.equation(block: true, numbering: none, $ D_i mu D_j , wide mu in brace.l - 1,0, + 1 brace.r , wide = "resolved duon support", $)


#math.equation(block: true, numbering: none, $ E_2^0 = "open-seat duon support", wide E_2^(plus.minus) = "duad / seated duon support". $)

The compact field supports are

#math.equation(block: true, numbering: none, $ 1":"2":"L = "Dimonon support", wide 3":"q":"L = "Trion support". $)

Odd lengths are carried as odd-window route status between adjacent even support enclosures:

#math.equation(block: true, numbering: none, $ L = 2 k + 1 quad arrow.r.double quad C_(2 k) arrow.r.squiggly L arrow.r.squiggly C_(2 k + 2) . $)

When this odd-window instability is retained as a route-status suffix, write $K_(upright("yro"))$. Support-enclosure names remain the even-enclosure names.


#aod-provenance[#mainappendix("main:app:ao-field-fractal-properties").]




#aod-paragraph[Proposed supports and enclosure notation.]
Examples of proposed specifications are

#math.equation(block: true, numbering: none, $ 1":"2":"6 = "Dimonhexon" = "Dimonon curling-curl support form carried on "C_6 , $)

and

#math.equation(block: true, numbering: none, $ 3":"3":"6 = "Tritriohexon", wide 3":"4":"6 = "Tetratriohexon", $)

on $C_6$. SADAR couples their retained beats after admission.

The shared hexon of #mainappendix("main:app:cc-basic-shared-hexon") expands as

#math.equation(block: true, numbering: none, $ (3:3)^1 ::(3:4)^1 ::(1:2)^0 ::6. $)



The separator rule in #mainsection("main:subsec:fractal-tesseract-cycle-range")
gives the following support parse:

$ 3":"4::3":"3::6 equiv (3":"4, 3":"3; C_6 ). $ <eq:double-colon-parse-example>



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
      [Compact form], [Name], [Outer enclosure],
      midrule,
    ),
    [$3:3:0::6$], [$upright("Tritrio")^3 ::upright("Tetratrio")^3 ::upright("hexon")$], [hexon],
    [$4:4:0::8$], [$upright("Tritrio")^4 ::upright("Tetratrio")^4 ::upright("octon")$], [octon],
    [$5:5:0::10$], [$upright("Tritrio")^5 ::upright("Tetratrio")^5 ::upright("decon")$], [decon],
    bottomrule,
  )
}
  ],
  caption: [Filled shared enclosure forms.],
) <tab:cc-filled-shared-enclosures>



=== Shared shell-path declaration <subsec:shared-shell-path-declaration>

The shared shell-path declaration may be written

#math.equation(block: true, numbering: none, $ 0 mid(|) - ::Z:A:0:6 angle.l 1:1:0::6 angle.r . $)

Named:

#math.equation(block: true, numbering: none, $ 0 mid(|) - ::Z:A:0:upright("hexon") angle.l upright("Tritrio")::upright("Tetratrio")::upright("hexon") angle.r . $)

For the filled hexon field, write

#math.equation(block: true, numbering: none, $ 0 mid(|) - ::Z:A:0:6 angle.l 3:3:0::6 angle.r . $)

Named:

#math.equation(block: true, numbering: none, $ 0 mid(|) - ::Z:A:0:upright("hexon") angle.l upright("Tritrio")^3 ::upright("Tetratrio")^3 ::upright("hexon") angle.r . $)



=== Nested shell-stack pattern <subsec:nested-shell-stack-pattern>

The same curling-curl pattern iterates upward through shared enclosures and filled enclosures:

#math.equation(block: true, numbering: none, $ upright("Tritrio")^3 ::upright("Tetratrio")^3 ::upright("hexon") arrow.r upright("Tritrio")^4 ::upright("Tetratrio")^4 ::upright("octon") arrow.r upright("Tritrio")^5 ::upright("Tetratrio")^5 ::upright("decon"). $)



== Field-property accessor calculations <app:ao-field-fractal-properties:accessors-table>

Under the single-hinge neutral-reflection hypotheses of
#mainappendix("main:app:ao-field-fractal-properties:accessor"), the following
compatible native count windows give these nine accessor rows.
In the declared free-seat fixtures, $1":"2 arrow.r.double s = 2$ and
$H_(mu)^([2]) = 1$, while $3":"3 arrow.r.double s = 1$ and
$H_(mu)^([1]) = 1$. A full-seated single-hinge cycle uses
$H_(mu) = H_(mu)^(upright("cyc")) = 1$ unless free-seat provenance is declared.

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/rest_energy_fractal_accessors_live.csv",
  filter-col: "table_id",
  filter-values: ("rest_accessors",),
  columns: (auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto),
  align: (center, left, left, center, left, center, center, center, center, center, center),
  size: 8.0pt,
  inset: (x: 2.5pt, y: 3.0pt),
  headers: (
    [$cal(F)_(AO)$], [$M$], [$C_f [M]_(AO)$], [$Pi_(alpha)$], [$H_(mu)$], [$R D_(AO)$], [$bar.v omega bar.v$], [$rho^D_(omega)$], [$P^D$], [$Q^D$], [$X_(upright("shedding"))$],
  ),
  cells: (
    (kind: "raw-wrap", col: "field_id"),
    (kind: "raw-wrap", col: "M"),
    (kind: "raw-wrap", col: "C_f"),
    "Pi_alpha",
    (kind: "raw-wrap", col: "H_mu"),
    "RD_AO",
    "window_len",
    "rho_omega",
    "P_D",
    "Q_D",
    "X_shedding",
  ),
)
  ],
  caption: [A$Omega$ field fractal properties (live from #raw("rest_energy_fractal_accessors_live.csv")).],
) <tab:ao-field-fractal-properties>


For $3":"4$, the single-hinge reduction of
#mainappendix("main:app:rd-tests:corollaries") gives

$ Pi (3":"4) = 4^3 + 4 = 68, wide R D(3":"4) = 2 dot.op 68 + 1 = 137. $ <app:rd:eq:three-four-rd>

The added $4$ is retained edge-shell support; the cycle object remains distinct from
this scalar accessor.

#aod-paragraph[Derivation: support-multiplicity atlas and common span (#raw("RC-029")).]
In #tabref("tab:ao-field-fractal-properties"), support-multiplicity pressure uses
$C_(upright("sup")) (p":"q) = p + q in brace.l 3, 5, 6, 7 brace.r$, giving
$P^D_(upright("sup")) = (p + q) rho^D_(omega)$ and
$Q^D_(upright("sup")) = (p + q) max (0, R D - bar.v omega bar.v )$, whereas
single-channel collision-pocket audits use scoped ternary continuation capacity
$C_3 = 3$ ($P^D_(upright("chan")) = 3 rho^D_(omega)$). Verified in exact zero-float
arithmetic by vector #raw("RC-029") (#raw("sadar_rest_energy_atlas"),
#raw("rest_energy_sadar_debris_atlas.csv")), the seven non-null recurring support
half-cycle step periods $2 Pi in brace.l 2, 4, 6, 8, 20, 60, 136 brace.r$ (with $1":"1$
doubled to $8$) fix the common four-phase bit-window span

#math.equation(block: true, numbering: none, $ L_(upright("common")) = 4 dot.op op("lcm")(2, 4, 6, 8, 20, 60, 136) = 8160, $)

strictly distinct from the summed eight-lineage closure tally (those seven non-null
lineages plus the open/null lineage $0$)
$0 + 60 + 136 + 408 + 1020 + 1360 + 2040 + 4080 = 9104$ over that common span, while
preserving exact native reflection-duration ratios
$R D(3":"3) slash R D(1":"2) = 61 slash 9$,
$R D(3":"4) slash R D(3":"3) = 137 slash 61$, and
$R D(3":"2) slash R D(1":"2) = 21 slash 9 = 7 slash 3$.

#figure(
  kind: image, [
#include "../../lib/figures/manual/rest_energy_stability_debris_atlas.typ"
  ],
  caption: [Exact support window pressure $P^D_(upright("sup"))$, pending overhang $Q^D_(upright("sup"))$, and closure counts per $8160$ common bit-window span across all ten rest-energy and collision-shedding debris carriers (#raw("RC-029"), #raw("rest_energy_sadar_debris_atlas.csv")).],
) <fig:manual-rest-energy-debris-atlas>


== A$Omega$ field-map table <manual:rest:ao-field-value-table>

The A$Omega$ field-map table lists the manual mapping from measured-sector names to A$Omega$ field supports. The numerical field-support properties are calculated in
#tabref("tab:ao-field-fractal-properties").


#figure(
  kind: table, [
#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (auto, auto, auto, auto, auto),
    align: (left, left, left, left, left),
    table.header(
      toprule,
      [$x_(upright("ext"))$], [external map], [$M_x$], [$C_f [M_x ]_(AO)$], [$nu_(x, AO)$],
      midrule,
    ),
    [$e^(-)$], [$00 bar.v -$ Dimonhexon], [$1":"2":"6$], [$C_f [1":"2]_(AO)$], [$nu_(e, AO)$],
    [$mu^(-)$], [$00 bar.v -$ Dimonocton], [$1":"2":"8$], [$C_f [1":"2]_(AO)$], [$nu_(mu , AO)$],
    [$tau^(-)$], [$00 bar.v -$ Dimonnanyro], [$1":"2":"9_(upright("yro"))$], [$C_f [1":"2]_(AO)$], [$nu_(tau , AO)$],
    [$B^(plus.minus)$], [Ditrion debris map], [$3":"2":"6$], [$C_f [3":"2]_(AO)$], [$nu_(B, AO)$],
    [$B^0$], [Ditrion debris map], [$3":"2":"6$], [$C_f [3":"2]_(AO)$], [$nu_(B, AO)$],
    [$B_s^0$], [lifted Ditrion map], [$3":"2":"8$], [$C_f [3":"2]_(AO)$], [$nu_(B_s , AO)$],
    [$B_c^(plus.minus)$], [lifted Ditrion map], [$3":"2":"10$], [$C_f [3":"2]_(AO)$], [$nu_(B_c , AO)$],
    [$p^(+)$], [Tritriohexon map], [$3":"3":"6$], [$C_f [3":"3]_(AO)$], [$nu_(p, AO)$],
    [$n^0$], [Tetratriohexon map], [$3":"4":"6$], [$C_f [3":"4]_(AO)$], [$nu_(n, AO)$],
    bottomrule,
  )
}
  ],
  caption: [A$Omega$ field-map table.],
) <tab:manual-ao-field-value-table>



#aod-provenance[#mainappendix("main:app:ao-field-fractal-properties")\; #mainsection("main:subsec:curling-curl-support-forms").]


#aod-remark[The manual declares measured-sector maps such as $e^(-) arrow.r.bar 00 bar.v -$ Dimonhexon. These maps are carried by manual comparison records; #tabref("tab:ao-field-fractal-properties") lists the A$Omega$ field-property calculations.]

#aod-paragraph[Falsification: support degeneracy and held-out discipline.]
The displayed $B^(plus.minus)$ and $B^0$ rows share the same retained support $3":"2":"6$.
Any mass map using support scalar $R D = 21$ alone cannot distinguish those two targets;
a rest-energy application must bind additional shell-seat state with a matched
nondegeneracy witness (supplied below via #raw("RC-028")) or declare limited resolution.
A target is held out only when its exclusion from construction, selection, and
calibration is explicitly bound.


== Boundary-full SADAR rest-energy closures and collision-shedding debris <manual:rest:boundary-sadar-debris>

#aod-paragraph[Setup and fixture check.]
All ten rest-energy and collision-shedding debris carriers in
#tabref("tab:manual-ao-field-value-table") and
#secref("manual:tritrioseptyro-higgs-support-fixture") execute in pure zero-float
#raw("TritWord")/#raw("TritRatio") arithmetic without hardcoded winners or asserted
slot literals on the #raw("boundary_sadar") vectors #raw("RC-027")
(#raw("sadar_pp_tau_five_boundary")), #raw("RC-028")
(#raw("sadar_hadron_debris_and_higgs_saddle")), #raw("RC-029")
(#raw("sadar_rest_energy_atlas")), and quarantined external target-rate verification
#raw("SD-007") (#raw("sadar_rest_energy_qext")). Their topological regimes partition
into four boundary classes (Figure #bare-ref("fig:manual-collision-debris-feynman")):

1. *Seated inner even closures ($X_(upright("shedding")) = 0$, #raw("RC-029")):* On even support enclosures $sans("C")_6$ and $sans("C")_8$, Dimonhexon ($e^(-)$, $1":"2":"6$, $R D = 9$), Dimonocton ($mu^(-)$, $1":"2":"8$, $R D = 9$), Tritriohexon ($p^(+)$, $3":"3":"6$, $R D = 61$), and Tetratriohexon ($n^0$, $3":"4":"6$, $R D = 137$) close internally without shedding surplus, preserving exact native reflection-duration ratios $R D(3":"3) slash R D(1":"2) = 61 slash 9$ and $R D(3":"4) slash R D(3":"3) = 137 slash 61$.

2. *Five-boundary SADAR collision-shedding stack for Tau ($1":"2":"9_(upright("yro"))$ Dimonnanyro, #raw("RC-027")):* Declare the ordered boundary stack $B_(upright("hard")) arrow.r B_(tau) arrow.r B_(upright("shed")) arrow.r B_(upright("sensor")) arrow.r B_(upright("ext"))$ (Figure #bare-ref("fig:manual-tau-five-boundary-sadar"), #tabref("tab:manual-tau-five-boundary-trace")).
   - *Hard cavity ($B_(upright("hard"))$):* Opposing #raw("pp") $3":"3":"6 + 3":"3":"6$ baryon streams couple across #raw("BETWEEN") $E_2$ duon chiral flips (#raw("window_duons = 3"), #raw("lead_lag = 8")), achieving early coupling at cut $1$ with exact raw cut accounting #raw("raw_cuts = 28 = 11 + 17"): live #raw("TritWord.burn_contiguous_dwell(keep_single_dwell=False)") burns $17$ optional $0_D$ (#raw("00")) dwell lanes while preserving structural $0_H$ (#raw("11")) hinges, leaving $11$ symmetry-quotient cuts ($17$ chiral flips, total attention $24 slash 5$, and moving-boundary Stokes tally $18 - 22 + 3 = - 1$). Removing #raw("BETWEEN") duon coupling (#raw("duons = 0")) yields the sterile negative control, remaining uncoupled through cut $58$ ($48$ H1 moves, $16$ structural $0_H$ hinges, zero chiral flips, $X_(upright("shedding")) = 0$).
   - *Lepton pocket competition ($B_(tau)$):* Evaluating the full $1":"2":"L$ family ($R D = 9$, $C_3 = 3$) across $L in brace.l 2, 6, 7, 8, 9, 10 brace.r$, even windows $1":"2":"2$, $1":"2":"6$, and $1":"2":"8$ close internally ($X_(upright("shedding")) = 0$); short odd window $1":"2":"7$ retains incomplete overhang $Q^D = 6$ with $sans("C")_8$ deficit $Delta^(upright("close")) = - 3$; window $1":"2":"10$ clips at $rho^D_(omega) = min (9, 10) = 9$ and closes on $sans("C")_(10) = 27$ ($X_(upright("shedding")) = 0$); and $1":"2":"9_(upright("yro"))$ uniquely exhausts full Dimonon duration ($Q^D = 0$) while exceeding $sans("C")_8 = 24$ with positive shedding surplus $X_(upright("shedding")) = 27 - 24 = 3$.
   - *Derived $50$-microslot $Q_4 times mu$ impedance rotor ($B_(upright("shed")) arrow.r B_(upright("sensor"))$):* Instead of asserting slot literals, the deterministic $50$-microslot $Q_4 times mu$ impedance rotor (4D capacity $4 times 50 = 200$) steps across the native reflection-duration ladder $R D = 9 arrow.r 61 arrow.r 137$. Stage 1 at $B_(upright("shed"))$ ($1":"2 arrow.r 3":"3$, $Delta R D = 61 - 9 = 52$) dynamically produces exact $(13 slash 50, 37 slash 50)$ for inner endoshedding versus outward exoshedding (#raw("_Exo")). Stage 2 at the passive #raw("ReadOnly") $3":"4":"6$ sensor wall $B_(upright("sensor"))$ ($3":"3 arrow.r 3":"4$, $Delta R D = 137 - 61 = 76$, zero observer back-reaction onto the cavity) dynamically produces conditional #raw("_Exo") fractions $(19 slash 50, 31 slash 50)$ for visible #raw("seated_duad") ($E_2^(plus.minus)$) seating versus unseated #raw("open_duon") ($E_2^0$, neutrino-channel) traversal (exact missing burden $op("miss")_(tau) = 31 slash 50$), instantiating Main's two-channel shed-packet law (#mainequation("main:eq:duon-wavelet-packet"), #mainequation("main:eq:packet-recipient-three-outcomes")) identically to the $3":"4 arrow.r 3":"3$ Tetratrion-to-Tritrion decay partition audited in #secref("manual:hydrogen:tetratrion-decay-hdt-stability") (#raw("RC-050")). Their two-stage product gives exact $2500$-slot conservation $(650 slash 2500, 1850 slash 2500)$ for endoshedding versus #raw("_Exo") and $(703 slash 2500, 1147 slash 2500)$ for visible versus unseated traversal ($650 + 703 + 1147 = 2500$, conditional #raw("_Exo") ratios $703 slash 1850 = 19 slash 50$ and $1147 slash 1850 = 31 slash 50$) along the witness-ordered recipient lattice #raw("emitted -> delivered -> accepted -> seated -> closed_origin") ($Delta op("bip") = 0$) #raw("-> reclosed") ($Delta op("bip") = + 1$). Quarantined target comparison enters only at $B_(upright("ext")) = sans("Q")_(upright("ext"))$ (#raw("SD-007")).

3. *Core-starvation $3":"3 arrow.r 3":"2$ Ditrion collision-shedding debris ($R D = 21$, #raw("RC-028") and #raw("RC-029")):* When a hard baryon collision pocket sheds one inner branch role from $3":"3$ ($Pi = 30$, $R D = 61$) into $3":"2$ Ditrion support ($Pi = 2^3 + 2 = 10$, $R D = 21$), the debris enters even enclosures as transient meson remnants (#raw("rest_energy_sadar_debris_atlas.csv"), vectors #raw("RC-028") and #raw("RC-029")). On $3":"2":"6$, support scalar $R D = 21$ alone is degenerate between $B^(plus.minus)$ and $B^0$; shell-dressing seat occupancy in #raw("ChiralPair4") preserves the mandatory structural hinge $0_H$ in both states while resolving $B^(plus.minus)$ as seated duad $E_2^(plus.minus)$ (seated polar lane $alpha$ with $0_H$, $chi_(upright("shell")) = plus.minus 1$) and $B^0$ as open-seat duon $E_2^0$ (unseated dwell lane $0_D$ with $0_H$, $chi_(upright("shell")) = 0$). Under higher collision-pocket pressure, exoshedding lifts the $3":"2$ Ditrion core across adjacent even enclosures $3":"2":"6 arrow.r 3":"2":"8$ ($B_s^0$, $P^D_(upright("sup")) = 40$, $Q^D_(upright("sup")) = 65$) $arrow.r 3":"2":"10$ ($B_c^(plus.minus)$, $P^D_(upright("sup")) = 50$, $Q^D_(upright("sup")) = 55$).

4. *Symmetric $sans("C")_6 slash sans("C")_8$ baryon-overlap saddle ($3":"3":"7_(upright("yro"))$, #raw("RC-028")):* Two-baryon $3":"3 + 3":"3$ overlap midpoint selection is audited in the Tritrioseptyro Higgs-support diagnostic below.


#figure(
  kind: image, [
#include "../../lib/figures/manual/tau_five_boundary_sadar_setup.typ"
  ],
  caption: [Five-boundary A$Omega$D SADAR stack $B_(upright("hard")) arrow.r B_(tau) arrow.r B_(upright("shed")) arrow.r B_(upright("sensor")) arrow.r B_(upright("ext"))$ for $1":"2":"9_(upright("yro"))$ Dimonnanyro (#raw("RC-027"), #raw("tau_five_boundary_sadar_trace.csv")).],
) <fig:manual-tau-five-boundary-sadar>


#figure(
  kind: image, [
#include "../../lib/figures/manual/collision_shedding_debris_feynman.typ"
  ],
  caption: [Boundary-Feynman branching of inner even closures (#raw("RC-029")), $3":"3":"7_(upright("yro"))$ overlap-saddle selection and $3":"2$ Ditrion core-starvation debris (#raw("RC-028")), and $1":"2":"9_(upright("yro"))$ odd-window lepton shedding (#raw("RC-027")) into the witness-ordered recipient event lattice.],
) <fig:manual-collision-debris-feynman>


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/tau_five_boundary_sadar_trace.csv",
  columns: (1.10fr, 0.38fr, 0.45fr, 0.42fr, 0.42fr, 0.58fr, 0.58fr, 1.15fr, 1.42fr, 3.50fr),
  align: (left, right, right, right, right, right, right, right, right, left),
  size: 7.5pt,
  inset: (x: 2.8pt, y: 2.9pt),
  headers: (
    [Candidate], [$L$], [$rho^D_(omega)$], [$P^D$], [$Q^D$], [$C_(upright("close"))$], [$X_(upright("shed"))$], [Endo / Exo], [Vis / Miss $|_(upright("Exo"))$], [Boundary stack & SADAR verdict],
  ),
  cells: (
    (kind: "raw-wrap", col: "candidate"),
    "window_L",
    "rhoD_omega",
    "PD",
    "QD",
    "C_close",
    "X_shedding",
    (kind: "stack", top: "endo_retained_frac", bottom: "exo_outward_frac"),
    (kind: "stack", top: "sensor_visible_cond_exo", bottom: "sensor_missing_cond_exo"),
    (kind: "stack", top: "boundary_chain", bottom: "sadar_verdict", style: "raw-wrap"),
  ),
)
  ],
  caption: [Retained five-boundary SADAR competition table (#raw("RC-027"), live from #raw("manual/data/boundary_sadar/tau_five_boundary_sadar_trace.csv")).],
) <tab:manual-tau-five-boundary-trace>



#aod-paragraph[Setup. Two proton streams and the $tau$ channel.]
Repeat RC-027 in forward order under #mainsection("main:subsec:ao-transcription"). The earlier calculation record supplies its lag. Here fix a positional comparison before taking any readings. Compare the first coincident end contacts with their first recurrence in the same orientation, retaining the two banks at the seam. Subtract the intervening $0_D$ positions from the raw separation. Test the effect of forgetting which bulk face met the seam. Neither reading can change a flip.

#let rd(p,q) = 2*(calc.pow(q,p)+q)+1
#let rat(n,d) = {
  if d==0 {return "unbound"}
  let g=calc.gcd(n,d)
  str(calc.quo(n,g))+if g==d {""} else {"/"+str(calc.quo(d,g))}
}
#let bit(v,i) = calc.rem(calc.quo(v,calc.pow(2,i)),2)
#let near(a,b) = range(4).filter(i=>bit(a,i)!=bit(b,i)).len() <= 1
#let move(v,i) = v+(1 - 2*bit(v,i))*calc.pow(2,i)
#let axes(e,x) = range(4).map(i=>bit(x,i) - bit(e,i))
#let lift(t) = t.enumerate().map(((i,d))=>d*calc.pow(2,i)).sum()
#let binary(v) = ("0000"+str(v,base:2)).slice(-4)
#let flip(bank,hand,phase,admit,last,joined) = {
  let here=bank.slice(2)
  let signs=hand.zip(admit).map(((s,f))=>if f {-s} else {s})
  let touch=here.enumerate().position(((i,v))=>admit.at(i) and near(v,bank.first()) and near(v,bank.at(1)))
  let first=not joined and touch!=none
  let tips=last.enumerate().map(((j,a))=>{
    let u=calc.rem(phase+j,4)
    if u==a {calc.rem(u+1,4)} else {u}
  })
  let next=bank.slice(0,2).zip(tips).map(((v,u))=>move(v,u))
  for (v,s) in here.zip(signs) {
    let h=if s>0 {1} else {2}
    next.push(move(v,calc.rem(v+phase+h,4)))
  }
  let holds=admit.enumerate().filter(((j,f))=>f and not (first and j==touch)).map(r=>r.first())
  (e:bank,x:next, earlier:hand, sign:signs, phase:calc.rem(phase+1,4), admit:admit.map(f=>not f),
    last:tips, joined:joined or first, first:first, dwells:holds)
}
#assert(not flip((0,3),(),1,(),(3,3),false).joined)
#let trace = {
  let bank=(0,3,1,2,1)
  let sign=(1,-1,1)
  let phase=1
  let odds=(true,false,true)
  let last=(3,3)
  let joined=false
  let rem=rd(3,2)
  let raw=()
  let rows=()
  let acc=bank.map(v=>(0,0,0,0))
  let flips=0
  while rem>0 {
    let r=flip(bank,sign,phase,odds,last,joined)
    assert(r.joined)
    let start=raw.len()+1
    raw.push("contact")
    for d in r.dwells {raw.push("D"+str(d))}
    let flow=calc.min(2,rem)
    rem -= flow
    if flow==1 {raw.push("D*")}
    let trits=r.e.zip(r.x).map(((e,x))=>axes(e,x))
    acc=acc.zip(trits).map(((a,b))=>a.zip(b).map(((u,v))=>u+v))
    let replay=if rows.len()==0 {r.e} else {rows.first().e}
    assert(replay.zip(acc).map(((e,t))=>e+lift(t))==r.x)
    flips+=odds.filter(f=>f).len()
    rows.push(r+(start:start,end:raw.len(),left:rem,flips:flips,trits:trits,ordinal:rows.len()+1))
    bank=r.x
    sign=r.sign
    phase=r.phase
    odds=r.admit
    last=r.last
    joined=r.joined
  }
  (rows:rows,raw:raw)
}
#let steps=trace.rows
#let meets=steps.filter(r=>r.x.first()==r.x.at(1))
#let lag(whole) = {
  let key(r)=(r.e.slice(if whole {0} else {2}),r.x.slice(if whole {0} else {2}),r.earlier,r.sign,r.dwells)
  let a=meets.first()
  let b=meets.slice(1).find(r=>key(r)==key(a))
  if b==none {return none}
  let span=trace.raw.slice(a.start - 1,b.start - 1)
  let waits=span.filter(v=>v!="contact").len()
  (first:a.ordinal, next:b.ordinal, raw:span.len(),held:waits,delta:span.len() - waits)
}
#let mark=lag(true)
#let reduced=lag(false)
#let hard=3*calc.min(rd(1,2),6)
#let bias(l)=rat(2*l,6*(l+2))
#let attention(l)=rat(hard*2*l,6*(l+2))
#let tracks=steps.map(r=>r.trits.len()).sum()
#let sweep=steps.map(r=>r.trits.slice(0,2).filter(t=>t.map(calc.abs).sum()==1).len()).sum()
#let waits=trace.raw.len() - steps.len()
*Bulk and contact.* In $Sigma_4$ start the end lanes at 0000 and 0011 with preceding axes both three. On the active $Gamma_3$ patch place three BETWEEN duons at 0001, 0010, 0001 with signs $+,-,+$. Under #mainsection("main:subsec:duon-tick-click") all five lanes read one frozen bank. Number bits from the low end. Start a local four-position contact ring at one. Advance it one place on each completed click. Start the two outside duons enabled and the middle one held. Complement these permissions after each click.

At an enabled site flip the sign. The first such site within one bit of both ends opens the contact. Each other flip writes a present $0_D$. Without intervening duons the opening predicate has no witness. At position $u$ the end lane $j=0,1$ toggles axis $u+j$ modulo four, advancing once if it repeats the incoming axis. A duon at $v$ toggles $v+u+h$ modulo four, with $h=1$ after a positive sign and two otherwise. The structural $0_H$ separates branches throughout. Keep the old bank. This local rule takes no species, momentum, route or clock. Only the d|c reader names the supports below.

*Frame.* On the coupled record, read off two units at a time from the declared finite support $R D(3:2)=$ #rd(3,2). A final singleton adds one terminal dwell. This exhaustion rule ends the reading. Under #mainsection("main:subsec:ao-flux-folding") both 3:3:6 parents have $R D=$ #rd(3,3) and $Q^D=$ #(6*(rd(3,3) - 6)) each. The passive 3:4:6 wall gives $R D=$ #rd(3,4) and $Q^D=$ #(7*(rd(3,4) - 6)). Its return sends no input to the cavity.

#align(center)[
  #set text(size:8.5pt)
  #table(columns:(auto,auto,auto,auto,auto,auto,auto,auto),stroke:none,inset:(x:5pt,y:2.5pt),align:center,
    table.hline(),table.header([Click],[Raw],[End pair],[BETWEEN vertices],[Signs],[Flips],[$0_D$],[Left]),table.hline(stroke:0.4pt),
    ..steps.map(r=>([#r.ordinal],[#r.start–#r.end],raw(r.x.slice(0,2).map(binary).join(" ")),raw(r.x.slice(2).map(binary).join(" ")),
      raw(r.sign.map(s=>if s==1 {"+"} else {"−"}).join()),[#r.flips],[#(r.end - r.ordinal)],[#r.left])).flatten(),table.hline())
]
#aod-paragraph[Derivation. Ribbon and stagger.]
Each line shows the committed current. The preceding line gives its earlier bank. Flip and dwell counts accumulate. Contact opens at position #steps.find(r=>r.first).start. On the first click the two outside transitions $1 arrow.r 0$ sum to $-2$, aliasing $+1$ modulo three. The middle transition opposes the first end on the same edge. Keep four signed bit differences per lane per click on $C_1^("fr")$. Cumulative addition from the known start restores all #tracks ordered movements. Store phase, hinges, dwell identities, signs and return marks separately. The #steps.len() clicks and #waits dwells occupy #trace.raw.len() raw positions.

Under #mainappendix("main:app:dc-algebra") hold the first coincident tick as earlier reference. Match the incoming and outgoing positions, duon signs and local dwell pattern, leaving the terminal drain outside that comparison. The first match runs from click #mark.first to #mark.next. There are #mark.raw raw places between the leading edges, including #mark.held holds. The advancing side gains #mark.delta positions relative to the retained mark. Reversing the comparison reverses the sign. The residual counts are #meets.first().left and #meets.last().left. Equality of these projected banks therefore fails to restore the full history.

At the hard boundary read pressure $3 min(9,6)=$ #hard. For positional lag $ell$ the declared bias $2ell/(6(ell+2))$ gives #bias(mark.delta), hence attention #attention(mark.delta). Forgetting the two bulk lanes in the match gives lag #reduced.delta and attention #attention(reduced.delta) on the very same ribbon. This is an orientation-sensitive comparison of positions. It supplies neither a unique momentum from the endpoints nor a certified beat ratio.

#let evaluate(l,change:false) = {
  let span=if (l==7 or l==9) and not (change and l==9) {8} else {l}
  let c=3*calc.min(rd(1,2),span)
  let w=calc.min(rd(1,2),l)
  let p=3*w
  (l:l,c:c,p:p,q:3*(rd(1,2) - w),x:calc.max(0,p - c))
}
#let widths=(2,)+range(6,11)
#let qualifies(r)=r.q==0 and r.x>0
#let candidates=widths.map(l=>evaluate(l))
#let chosen=candidates.filter(qualifies)
#let changed=widths.map(l=>evaluate(l,change:true)).filter(qualifies)
#assert(chosen.len()==1 and changed.len()==0)
#let hit=chosen.first()
*Seam.* At $P_2$ discard the reported choice, names and surplus. In the unit-response specialization of #mainequation("main:eq:temporal-sadar-burden") form $P=3 min(9,L)$ independently. Use the supplied even enclosure costs, three times the admitted span capped at nine. Both odd candidates compare against the octon. Compute $X=max(0,P-C)$ before testing $Q^D=0$ and $X>0$ together.

#align(center)[
  #set text(size:8.5pt)
  #table(columns:(4em,4em,4em,4em,4em,4em),align:center,stroke:none,inset:2.5pt,
    table.hline(),table.header([$L$],[$C$],[$P$],[$Q^D$],[$P-C$],[$X$]),table.hline(stroke:0.4pt),
    ..candidates.map(r=>([#r.l],[#r.c],[#r.p],[#r.q],[#(r.p - r.c)],[#r.x])).flatten(),table.hline())
]
Only $1:2:#hit.l _"yro"$ passes. The seam is matched and overdriven with $X_"shed"=$ #hit.x. Changing only that cost to #hit.p leaves #changed.len() selections. Each end movement contributes one to the sweep. Thus #mainequation("main:eq:moving-boundary") gives crossing minus sweep plus shedding, #hard $-$ #sweep $+$ #hit.x $=$ #(hard - sweep + hit.x).

#let slots=50
#let rotor(lo,hi) = {
  let v=0
  let a=0
  let h=1
  let n=0
  for k in range(slots) {
    v=move(v,calc.rem(k,4))
    a+=hi - lo
    if a>=4*slots {
      a -= 4*slots
      h= -h
      n+=1
    }
  }
  assert(a==slots*(hi - lo) - 4*slots*n)
  (wrap:n,pass:slots - n,vertex:v,sign:h,remainder:a)
}
#let inside=rotor(rd(1,2),rd(3,3))
#let wall=rotor(rd(3,3),rd(3,4))
#let retained=inside.wrap*slots
#let outward=inside.pass*slots
#let seated=inside.pass*wall.wrap
#let missing=inside.pass*wall.pass
#assert(retained+seated+missing==slots*slots)
#let crossing=(1,-1)
#let signed=crossing+(crossing.sum(),)
#metadata((task10:"cascade", trace:trace, mark:mark, reduced:reduced, pressure:hard, attention:attention(mark.delta), alternate:attention(reduced.delta), tracks:tracks, sweep:sweep, scan:candidates, selected:chosen, modified:changed, rotors:(inside,wall), weights:(retained,seated,missing), balance:signed, cadence:none))
#aod-paragraph[Specialization. Folded debris.]
For #mainequation("main:eq:shedding-route-partition") start two independent accumulators at zero. Cycle the four axes from the low bit for #slots slots each. Add the next duration difference on each slot. On crossing capacity #(4*slots), subtract that capacity, reverse handedness and count one capture. The two increments are #(rd(3,3) - rd(1,2)) and #(rd(3,4) - rd(3,3)). Send the first escapes alone to the wall. The #retained retained, #seated seated and #missing open weights exhaust #(slots*slots). Read the four axes at $V_r$ as follows.

*Flux.* The internal remnant $X_"endo"/X_"shed"$ is #rat(retained,slots*slots). Among #outward outward weights, seated $X_"exo"+X_"redir"$ accounts for #rat(seated,outward). A net-oriented daughter and an opposed seated pair differ even if their pressures agree. For a neutral cancelling pair each removal changes the next signed read, with at least two operative channels. The rotor leaves the individual exo and redirected shares unresolved.

*Beat.* Unseated $X_"open"$ gives #missing/#outward = #rat(missing,outward) outward and #rat(missing,slots*slots) overall. Local $Delta op("bip")_"local"=0$. Delivery, acceptance, seating and first closure each fall short of reclosure. These weights alone identify no packet path.

*Lead–Lag.* Keep zero-lag standing rest cadence apart from nonzero-lag recoil in #mainequation("main:eq:packet-standing-propagating-split"). Give a single crossing unit weight. Read its oriented lag on the open branch across $Gamma_3$ in #mainsection("main:subsec:ao-chain-fusion"). Outward on the source, inward on the opposite side and summed on their union the signed witness is (+#signed.first(), #signed.at(1), #signed.last()). Omitting the open branch leaves an uncompensated unit in the local momentum balance. Missing burden supplies its share. A measured recoil would additionally require the paired crossing record.

*Octave.* Internal change retains the root. A seated daughter needs an independent admitted outer return to lift. The open share has no local octave certificate.

#aod-paragraph[Falsification.]
For #mainequation("main:eq:cadence-ratio") require repeated reference contacts and distinct certified reclosures of both the emitting parent and the same identified recipient within one common window. Pair the ancestry at emission through seating and later return. Only then, with positive denominator, take $op("biz")_(tau bar.v p)^(T F)(omega)=Delta op("bip")_tau / Delta op("bip")_p$. The #trace.raw.len()-position cascade leaves this forward rest cadence unbound. Neither the support comparison nor a separate reference run can complete that window. No external target enters any of these operations.

#aod-paragraph[Rotational coordinate of the debris.]
Keep the same RC-027 denominator at each cut. The internal $13/50$ carries its handedness at the parent. Within the escaping $37/50$, the seated $19/50$ can carry a new circuit only on a witnessed shell return. For the open $31/50$ record a tangential crossing on $Gamma_3$ with signed unit $u$. Its outward recoil on $A,B,A union B$ is $(u,-u,0)$. Given a common unit for all escaping slots in that branch, the missing partner contributes $-(37/50)(31/50)u$ on the original normalization. This conditional angular balance retains the missing burden with $X_"open"$ and $Delta op("bip")_"local"=0$.

Test axial stagger of $0_D$ and $(E,X)$ on an open recoil track with $B_1 J(k) eq.not 0$ and $J(omega) eq.not 0$. To assign orbital moment require a closed tangential chain, positive cycle rank, signed turns and nonzero cross-return excess on that very shell. The 28 positions alone leave both this assignment and $op("biz")_(tau bar.v p)^(T F)$ unbound. Reversing the seam reverses the signed reading at fixed rotor weights.

== Electron external map <manual:rest:electron-external-map>

#aod-paragraph[Specialization.]
The electron comparison record is a manual map from the measured-sector electron to the A$Omega$ Dimonhexon support:

#math.equation(block: true, numbering: none, $ e^(-) arrow.r.long.bar 00 bar.v - med upright("Dimonhexon") equiv 00 bar.v - med (1":"2":"6), wide C_f [1":"2]_(AO) . $)

The charge-orientation tag is

#math.equation(block: true, numbering: none, $ q_(upright("ext")) (e^(-) ) = - 1, wide Q_(upright("ext")) (e^(-) ) = - e. $)

The rest-energy comparison target remains quarantined at $B_(upright("ext")) = sans("Q")_(upright("ext"))$ (#raw("SD-007")):

#math.equation(block: true, numbering: none, $ E^(upright("tar"))_e = 0.51099895069 upright("MeV"), wide sigma_(E,e) = 1.6 times 10^(- 10) upright("MeV"). $)

#aod-literature-note[Electron mass-energy: NIST CODATA #aod-cite("nist-electron-mass-energy"), SI defining constants: BIPM #aod-cite("bipm-si-defining-constants").]

#aod-remark[The $00 bar.v -$ tag is a manual measured-sector charge/orientation map carried by the manual comparison record.]


== Measured rest-energy target records <manual:rest:measured-comparison-analysis>

#aod-paragraph[Quarantined external comparison (#raw("SD-007")).]
External comparison enters strictly at $B_(upright("ext")) = sans("Q")_(upright("ext"))$.
For records with declared targets,

#math.equation(block: true, numbering: none, $ E_(x,upright("ext")) = K_(upright("ext")) nu_(x, AO) , wide Delta E_x = E_(x,upright("ext")) - E_x^(upright("tar")) , $)

#math.equation(block: true, numbering: none, $ epsilon_x^(upright("sgn")) = 100 frac(Delta E_x, E_x^(upright("tar"))), wide bar.v epsilon_x bar.v = bar.v epsilon_x^(upright("sgn")) bar.v , wide z_(x,upright("target")) = frac(Delta E_x, sigma_(E,x)). $)

Vector #raw("SD-007") (#raw("sadar_rest_energy_qext")) verifies exact BIPM 2019 SI
rational $K_(upright("ext"))$ target-rate inversion and zero round-trip
$eta_(upright("ext"))$ residual across all nine measured target rows below (tabulated
alongside native invariants in #raw("rest_energy_sadar_debris_atlas.csv")).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/rest_energy_sadar_debris_atlas.csv",
  filter-col: "carrier",
  filter-values: ("e_minus", "mu_minus", "tau_minus", "B_pm", "B_0", "B_s0", "B_c_pm", "proton", "neutron"),
  columns: (auto, auto, auto, auto, auto),
  align: (left, left, right, right, right),
  size: 8.5pt,
  headers: (
    [Carrier], [Support $M_x$], [Target [MeV]], [$sigma_E$ [MeV]], [$nu_(x,upright("tar"))$ [$10^(21) thin upright("s")^(-1)$]],
  ),
  cells: (
    (kind: "raw-wrap", col: "carrier"),
    (kind: "raw-wrap", col: "support"),
    "Qext_target_MeV",
    "Qext_sigma_MeV",
    "Qext_rate_1e21_s_inv_or_map",
  ),
)
  ],
  caption: [Measured rest-energy target records and quarantined external target rates (#raw("SD-007"), live from #raw("rest_energy_sadar_debris_atlas.csv")).],
) <tab:manual-measured-comparison-analysis>

#aod-provenance[#mainappendix("main:app:ao-field-fractal-properties")\;
#appref("manual:external-comparison").]

#aod-literature-note[Lepton/baryon targets: NIST CODATA #aod-cite("nist-electron-mass-energy,nist-muon-mass-energy,nist-tau-mass-energy,nist-proton-mass-energy,nist-neutron-mass-energy"), meson targets: PDG 2025 #aod-cite("pdg-bmeson-2025").]



== Tritrioseptyro Higgs-support diagnostic fixture <manual:tritrioseptyro-higgs-support-fixture>

#aod-paragraph[Setup and falsification boundary.]
The supplied candidate rows and scoring formula reproduce the internal ranking; they do
not supply the originating history producer, detector thresholds, or exposure history of
the scale/exponent choice. Recovering those artifacts remains this application's next
step before an independent prediction claim, and the freeze order below states the
declared evaluation order rather than a historical pre-exposure freeze.

Tritrioseptyro is the $3":"3":"7_(upright("yro"))$ Higgs-support prediction candidate selected by the internal AFC trace.
The AFC run produces the read-only trace rows;
A$Omega$ detectors read the trace and name the retained route status before joining to
the frozen external mass map $E_H = R D thin 2^(L + 4)$ MeV. Production-channel and
decay-channel residual tables carry the next comparison layer.

#math.equation(block: true, numbering: none, $ "AFC run" arrow.r.long "read-only trace" arrow.r.long #[A$Omega$ route-status naming]. $)

The trace is read-only for this record; feedback experiments require separately declared
write-back maps.

#aod-paragraph[Derivation.]
Declare the odd-window trion candidate set

#math.equation(block: true, numbering: none, $ cal(K)_H = brace.l 3":"1":"7,3":"1":"9,3":"2":"7,3":"2":"9, 3":"3":"7,3":"3":"9,3":"4":"7,3":"4":"9 brace.r . $)

For each candidate $K = (p,q,L)$, compute

#math.equation(block: true, numbering: none, $ Pi = q^p + q, wide R D = 2 Pi + 1, wide rho^D_(omega) = min (R D,L), $)

with scoped collision capacity

#math.equation(block: true, numbering: none, $ C_(3,H) = 3, $)

giving active window pressure and pending overhang

#math.equation(block: true, numbering: none, $ P^D_H & = C_(3,H) rho^D_(omega) , \ Q^D_H & = C_(3,H) max (0,R D - L). $)

#aod-paragraph[Specialization (#raw("RC-011") and #raw("RC-028")).]
The retained candidate is

#math.equation(block: true, numbering: none, $ K_H^(star) = 3":"3":"7_(upright("yro")) = upright("Tritrioseptyro"). $)

For Tritrioseptyro,

#math.equation(block: true, numbering: none, $ Pi = 30, wide R D = 61, wide rho^D_(omega) = 7, wide P^D_H = 21, wide Q^D_H = 162, $)

with symmetric residuals against adjacent even support-enclosure closures:

#math.equation(block: true, numbering: none, $ P^D_H - C_6 = + 3, wide P^D_H - C_8 = - 3. $)

The trace places Tritrioseptyro on the $C_6 slash C_8$ saddle with pressure residuals $+ 3$ and $- 3$ and pending overhang $Q^D_H = 162$.

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/higgs_internal_candidates_live.csv",
  columns: (auto, auto, auto, auto, auto, auto, auto),
  align: (left, right, right, right, right, right, right),
  size: 8.5pt,
  headers: (
    [Candidate], [$R D$], [$P^D_H$], [$Delta_(upright("low"))$], [$Delta_(upright("up"))$], [$Q^D_H$], [score],
  ),
  cells: (
    (kind: "raw-wrap", col: "candidate_K"),
    "RD",
    "PD",
    (kind: "signed", col: "delta_lower"),
    (kind: "signed", col: "delta_upper"),
    "QD",
    "score_S_H",
  ),
)
  ],
  caption: [Higgs-support candidate ranking. This table carries the active trace coordinates used by the internal selection rule (#raw("RC-011"), live from #raw("higgs_internal_candidates_live.csv")).],
) <tab:manual-higgs-internal-candidates>

The trace score is verified in exact zero-float rational arithmetic by vector
#raw("RC-011") (#raw("higgs_trace_score_and_freeze"), yielding $S_H (3":"3":"7) = 0$
versus runner-up $S_H (3":"2":"7) = 79 slash 50 = 1.58$) under the internal selection rule:

#math.equation(block: true, numbering: none, $ S_H (K) = frac(d_(upright("saddle")), 12) + frac(d_Q, 100) + frac(d_L, 2) + d_(upright("route")) , wide arg min_(K in cal(K)_H) S_H (K) = 3":"3":"7_(upright("yro")) . $)

#aod-noteblock("Source artifacts")[The score-component definitions and candidate rows are supplied under #raw("manual/data/higgs") as #raw("higgs_trace_score_formula.md") and #raw("higgs_trace_internal_candidates_selection.csv"), respectively.]

Alongside the legacy ranking formula $S_H (K)$, vector #raw("RC-028")
(#raw("sadar_hadron_debris_and_higgs_saddle"),
#raw("manual/data/boundary_sadar/higgs_baryon_overlap_saddle_scan.csv")) evaluates the
full $20$-candidate trion grid $3":"q":"L$ ($q in brace.l 1, 2, 3, 4 brace.r$,
$L in brace.l 6, 7, 8, 9, 10 brace.r$) without empirical overhang-band thresholds: exact
symmetric $sans("C")_6 slash sans("C")_8$ midpoint balance
$(P^D_H - sans("C")_6 ) + (P^D_H - sans("C")_8 ) = 0$ ($P^D_H = 21$) holds only on
$brace.l 3":"2":"7, 3":"3":"7, 3":"4":"7 brace.r$, and two-baryon $3":"3 + 3":"3$ parent
lineage conservation ($q = 3$) isolates $3":"3":"7_(upright("yro"))$ uniquely prior to
external map freeze.



#figure(
  kind: image, [
#include "../../lib/figures/manual/higgs_yro_saddle_signature.typ"
  ],
  caption: [Tritrioseptyro yro saddle signature. The internal AFC trace gives $P^D_H = 21$, placing the selected $3":"3":"7_(upright("yro"))$ candidate between $C_6 = 18$ and $C_8 = 24$ with residuals $+ 3$ and $- 3$.],
) <fig:manual-higgs-yro-saddle>



#figure(
  kind: image, [
#include "../../lib/figures/manual/higgs_tritrioseptyro_trace_flow.typ"
  ],
  caption: [Tritrioseptyro trace flow. The AFC run produces $Pi = 30$, $R D = 61$, $rho^D_(omega) = 7$, $P^D_H = 21$, and $Q^D_H = 162$. A$Omega$ names the detected $3":"3":"7_(upright("yro"))$ route status as Tritrioseptyro.],
) <fig:manual-higgs-trace-flow>



=== External mass map after candidate freeze <manual:higgs-external-map-after-freeze>

#aod-paragraph[Specialization (#raw("RC-011"), #raw("SD-004"), #raw("SD-005")).]
The external mass map is frozen strictly after the internal candidate is selected:

#math.equation(block: true, numbering: none, $ E_H^(lr((0))) [upright("MeV")] = R D_H thin 2^(L + 4) . $)

For Tritrioseptyro (verified in exact rational arithmetic by #raw("RC-011") as
$15616 slash 125 thin upright("GeV")$),

#math.equation(block: true, numbering: none, $ E_H^(lr((0))) = 61 dot.op 2^(11) upright("MeV") = 124928 upright("MeV") = 124.928 upright("GeV"). $)

Declared LHC Higgs mass targets enter strictly after candidate and map freeze. Each
comparison row reports $Delta E$, absolute percent error $bar.v epsilon bar.v$, and
target-only pull $z_(upright("target")) = Delta E slash sigma_(upright("target"))$,
with exact rational half-even $6$-decimal display rounding audited by #raw("SD-004")
(CMS $H arrow.r 4 ell$: $Delta E = - 14 slash 125 thin upright("GeV")$,
$z = - 14 slash 15 approx - 0.933333$) and #raw("SD-005") (ATLAS
$H arrow.r gamma gamma$: $Delta E = - 73 slash 250 thin upright("GeV")$,
$z = - 73 slash 35 approx - 2.085714$).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/dec_field_tunnelling_live.csv",
  filter-col: "table_id",
  filter-values: ("higgs_freeze_map",),
  columns: (auto, auto, auto),
  align: (left, left, left),
  size: 8.5pt,
  headers: (
    [Quantity], [Value], [Record],
  ),
  cells: (
    (kind: "raw-wrap", col: "col1"),
    "col2",
    "col3",
  ),
)
  ],
  caption: [Frozen external map for Tritrioseptyro (live from #raw("dec_field_tunnelling_live.csv")).],
) <tab:manual-higgs-external-map>


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/higgs_external_comparison_live.csv",
  columns: (2.3fr, 0.9fr, 0.8fr, 0.9fr, 1.0fr, 1.0fr),
  align: (left, right, right, right, right, right),
  size: 8.5pt,
  inset: (x: 3.0pt, y: 3.0pt),
  headers: (
    [Target], [Mass [GeV]], [$sigma$ [GeV]], [$Delta E$ [GeV]], [$bar.v epsilon bar.v$ [%]], [$z_(upright("target"))$],
  ),
  cells: (
    "source_note",
    "target_GeV",
    "sigma_GeV",
    (kind: "minus", col: "delta_GeV"),
    "abs_pct_error_6dp",
    (kind: "minus", col: "z_score_6dp"),
  ),
)
  ],
  caption: [LHC mass comparison after frozen external map (rounded display verified by #raw("SD-004") and #raw("SD-005"), live from #raw("higgs_external_comparison_live.csv")).],
) <tab:manual-higgs-lhc-comparison>


#figure(
  kind: image, [
#include "../../lib/figures/manual/higgs_mass_comparison.typ"
  ],
  caption: [Tritrioseptyro mass comparison. The frozen external map $E_H = R D thin 2^(L + 4)$ MeV sends the selected candidate to $124.928 thin upright("GeV")$. Target records enter as declared external comparison rows.],
) <fig:manual-higgs-mass-comparison>


#aod-paragraph[Falsification and external data-comparison record.]
The four target rows overlap in experiment, run, or channel, so their pulls are not four
independent tests; a joint test requires shared covariance and explicit model/map
uncertainty. The internal trace selects $K^(star)_H = 3":"3":"7_(upright("yro"))$ with
frozen map

#math.equation(block: true, numbering: none, $ E_H^(lr((0))) = R D_H 2^(L + 4) = 61 dot.op 2^(11) thin upright("MeV") = 124.928 thin upright("GeV"). $)

Table #bare-ref("tab:manual-higgs-lhc-comparison") records the declared Higgs mass-input rows, their quoted uncertainties, and the resulting $Delta E$, $bar.v epsilon bar.v$, and $z_(upright("target"))$ coordinates. The mapped value $124.928 thin upright("GeV")$ lies within $1 sigma$ of the ATLAS+CMS Run-1 combined mass record and the CMS Run-2 $H arrow.r 4 ell$ mass record while remaining a target-only diagnostic. Production-channel and decay-channel residual tables carry the next comparison layer.

#aod-provenance[#mainsection("main:subsec:yro-odd-window-route-status")\; #mainappendix("main:app:ao-field-fractal-properties")\; #tabref("tab:manual-higgs-internal-candidates")\; #tabref("tab:manual-higgs-external-map").]

#aod-literature-note[ATLAS+CMS Run-1 combined mass #aod-cite("atlas-cms-higgs-run1"). CMS $H arrow.r 4 ell$ mass #aod-cite("cms-hig-21-019"). ATLAS combined Run-1+Run-2 mass #aod-cite("atlas-higgs-mass-combined-2023"). ATLAS diphoton mass #aod-cite("atlas-higgs-diphoton-2023").]
