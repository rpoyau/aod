// Native Typst authority for Manual §4: pen-and-paper AFC raw execution, D.E.C. ledger, and RC-025/026/045.
#import "../preamble.typ": *

= Pen-and-Paper AFC Raw Execution and D.E.C. Ledger <manual:dec-ledger>


#aod-paragraph[Setup and calculation card.]
Declared $Q_4$ edge slots, integer weights, admissibility masks, and boundary/window
declarations serve as exact inputs under #secref("manual:calculation-spine").
Exact rational normalization, window clipping, and oriented flux evaluation produce
all inline fractions and ledger rows, audited directly against kernel, reversal, and
boundary-closure identities. This is a conditional D0 fixture with no measured target
or physical uncertainty model.

#aod-noteblock("Scope")[This section establishes the hand-calculation spine from one declared AFC edge computation to the A$Omega$D motif names used across the manual. It is a manual value ledger: it records exact edge weights, kernel fractions, route status, and boundary audits without introducing external postulates.]

#aod-provenance[#mainsection("main:sec:afc-stokes-seed")\;
#mainsection("main:subsec:q4-four-edge-implementation")\;
#mainsection("main:subsec:hinge-slide")\;
#mainsection("main:subsec:sadar")\;
#secref("manual:exact-arithmetic-presentation")\;
#secref("manual:cross-return-short-window").]

AFC runs raw. The trace records the run. A$Omega$D names detected motifs.
Detectors read the committed trace and name cross-return, yro route, duration-clipping,
sheddic route, terminal split, Tau-ring support, orbital retention, and
collision-support trace status. A fixture first declares the AFC scope $B$,
boundary/region data, admissible channels, and update rule before any normalization or
motif detection occurs. D.E.C. means Declared Edge Computation ledger (always written in
dotted form), the manual ledger format used to expose one declared AFC edge computation
step by step:

#math.equation(block: true, numbering: none, $ "AFC raw node" & arrow.r "D.E.C. ledger" arrow.r "exact kernel" arrow.r "blocked hinge" arrow.r "hinge slide", \ & arrow.r "oriented ADAR component" arrow.r "SADAR value" arrow.r "boundary audit". $)

Fixture-comparator rows form exact $delta_3$ tallies.


== D.E.C. row format <manual:dec-ledger:row-format>

#aod-paragraph[Setup.]
Each D.E.C. row records nine exact coordinates:

#math.equation(block: true, numbering: none, $ B, quad v, quad e, quad v_e , quad sigma (e), quad op("adm")(e;B), quad w(e;B), quad P(e;B), quad op("route")(e;B). $)

Here $B$ is the declared boundary/window, $v$ is the active node, $e$ is an
admissible edge slot, $v_e$ is the Hamming–1 neighbor reached by $e$,
$sigma (e) in brace.l - 1,0, + 1 brace.r$ is the local signed ternary state,
$op("adm")(e;B)$ records admissibility on $B$, $w(e;B)$ is the declared integer
weight, $P(e;B)$ is the exact normalized kernel fraction, and $op("route")(e;B)$
records returned, outgoing, blocked, slide, hinge, or pending route status.

At the register level, the reference engine verifies the exact 2-bit ternary lane
encoding via vector #raw("RC-045") (#raw("ternary_swar_and_trit_ratio")):
#raw("00") encodes optional dwell $0_D$, #raw("01") encodes $+1$ ($alpha$),
#raw("10") encodes $-1$ ($Omega$), and #raw("11") is preserved as the mandatory
structural hinge / carry barrier $0_H$. Both #raw("00") and #raw("11") read out as
signed value $0$, so preserving #raw("11") keeps removable dwell strictly separated
from the structural hinge under SWAR negation and dwell compaction.

#aod-paragraph[Signed channel views.]
An oriented ledger channel fixes one signed value; its reverse bookkeeping view has
equal magnitude and opposite sign, instantiating
#mainequation("main:eq:b-scoped-flux-antisymmetry"). A separately constructed
reverse channel retains its own directional RCD and must be evaluated independently.
Component-valued rows apply sign reversal and finite Stokes checks componentwise,
with #mainequation("main:eq:b-scoped-stokes") supplying the boundary sum.


== One-node D.E.C. ledger <manual:dec-ledger:one-node>

#aod-paragraph[Specialization.]
Declare one $Q_4$ vertex and its four Hamming–1 edge slots:

#math.equation(block: true, numbering: none, $ v = (0,0,0,0), wide brace.l e_1 ,e_2 ,e_3 ,e_4 brace.r . $)

Assign ternary edge states $sigma (e_i ) in brace.l - 1,0, + 1 brace.r$ and
anisotropic integer weights as recorded in the one-node D.E.C. ledger below.

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/dec_one_node_kernel_live.csv",
  columns: (auto, auto, auto, auto, auto, auto, auto),
  align: (left, center, center, center, right, center, center),
  size: 8.5pt,
  headers: (
    [edge], [neighbor], [$sigma (e)$], [admissible], [weight], [probability], [route],
  ),
  cells: (
    "edge",
    "neighbor",
    (kind: "signed", col: "sigma"),
    "admissible",
    "weight",
    (kind: "rat", col: "probability_exact"),
    "route",
  ),
)
  ],
  caption: [One-node D.E.C. ledger (live from #raw("dec_one_node_kernel_live.csv")).],
) <tab:manual-dec-one-node-ledger>


== Exact kernel normalization <manual:dec-ledger:kernel>

#aod-paragraph[Derivation.]
For isotropic admissible branching over four successors,

#math.equation(block: true, numbering: none, $ P^(upright("iso")) (e_i ;B) = frac(1, 4). $)

For the declared anisotropic integer weights above,

#math.equation(block: true, numbering: none, $ w = (1,1,4,2), wide Z = 1 + 1 + 4 + 2 = 8, $)

yielding the exact normalized rational kernel

#math.equation(block: true, numbering: none, $ P^(upright("ani")) = (1 slash 8,1 slash 8,1 slash 2,1 slash 4). $)

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/dec_one_node_kernel_live.csv",
  columns: (auto, auto, auto),
  align: (left, right, center),
  size: 8.5pt,
  headers: (
    [edge], [weight], [probability],
  ),
  cells: (
    "edge",
    "weight",
    (kind: "rat", col: "probability_exact"),
  ),
)
  ],
  caption: [Exact anisotropic kernel fractions (live from #raw("dec_one_node_kernel_live.csv")).],
) <tab:manual-dec-kernel-fractions>

#aod-literature-note[Markov kernels and random walks: Norris #aod-cite("norrisMarkov"), Levin–Peres–Wilmer #aod-cite("levinPeresWilmer"), Lawler–Limic #aod-cite("lawlerLimic").]


== Blocking rule <manual:dec-ledger:blocking-rule>

#aod-paragraph[Setup and falsification boundary.]
Blocking is zero admissibility. Once same-resolution optional dwell is blocked on
the declared scope, the dwell row is removed structurally from the successor pool and
the kernel is renormalized over branch-oriented continuations,
instantiating #mainequation("main:eq:hinge-saturation"). An admitted dwell assigned
weight zero instead stays inside the structural family and satisfies only the
positive-support statement #mainequation("main:eq:hinge-saturation-weighted"): for
example, a weight-zero dwell alongside two branches of weights $1$ and $2$ satisfies
the weighted condition while leaving the admitted dwell family nonempty. The blocking
fixture below uses structural zero admissibility, not weight zero.

#figure(
  kind: table, [
#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (auto, auto),
    align: (left, left),
    table.header(
      toprule,
      [rule], [meaning],
      midrule,
    ),
    [isotropic], [equal probability over admissible successors],
    [anisotropic], [unequal declared weights over admissible successors],
    [blocked], [zero admissibility on the declared scope],
    [hinge slide], [renormalization after same-resolution dwell is removed],
    [continuation trace], [repeated admitted node updates after hinge slide],
    bottomrule,
  )
}
  ],
  caption: [D.E.C. blocking and slide rules.],
) <tab:manual-dec-blocking-rules>


== Blocked hinge and hinge slide <manual:dec-ledger:hinge-slide>

#aod-paragraph[Derivation.]
When the prior hinge-state row $(e_3 ,0)$ attempts same-resolution dwell,
the declared scope sets $op("adm")(e_3 ,0;B) = 0$. Only the optional-dwell row
$(e_3 ,0_D )$ (#raw("00") in the preserved 2-bit encoding of #raw("RC-045"),
#raw("ternary_swar_and_trit_ratio")), not the edge slot $e_3$ itself, is removed
before renormalization; the mandatory structural hinge $0_H$ (#raw("11")) remains
intact, and edge slot $e_3$ may re-enter only as an admitted branch state (#raw("01")
or #raw("10")). Declare the post-block slide pool

#math.equation(block: true, numbering: none, $ brace.l (e_1 , - 1),(e_2 , - 1),(e_3 , + 1) brace.r $)

with integer weights

#math.equation(block: true, numbering: none, $ w'((e_1 , - 1),(e_2 , - 1),(e_3 , + 1)) = (3,3,1), wide Z' = 3 + 3 + 1 = 7, $)

giving exact slide probabilities

#math.equation(block: true, numbering: none, $ P(e_1 , - 1) = 3 slash 7, wide P(e_2 , - 1) = 3 slash 7, wide P(e_3 , + 1) = 1 slash 7, $)

and returned versus outgoing projections

#math.equation(block: true, numbering: none, $ P_(upright("returned")) = 3 slash 7 + 3 slash 7 = 6 slash 7, wide P_(upright("outgoing")) = 1 slash 7. $)

#aod-paragraph[Falsification: three roles, two branch roles, and capacity counterexample.]
The four-channel kernel in #secref("manual:dec-ledger:kernel"),
#tabref("tab:manual-dec-kernel-fractions"), has role probabilities
$(P_(-) ,P_0 ,P_(+) ) = (1 slash 8,1 slash 2,3 slash 8)$. After blocking optional
dwell, three channel rows remain while their two-role projection is
$(P_(-) ,P_(+) ) = (6 slash 7,1 slash 7)$ and the structural hinge remains. Its
conditional binary role entropy
$- (6 slash 7) log_3 (6 slash 7) - (1 slash 7) log_3 (1 slash 7)$ lies below the
uniform maximum $log_3 2$ stated in
#mainsection("main:subsec:q4-hamming-ternary-kernel"). This conditional role entropy
is distinct from channel cardinality, $C_3 (k) = k$, and channel mutual information:
declaring the deterministic ternary permutation channel
$P_(01) = P_(12) = P_(20) = 1$ (all other entries zero) with uniform input gives
degree one per row while preserving the input bijectively, so
$I(X;Y) = H(X) = 1$ trit, exceeding $log_3 2$. No row-degree bound alone establishes
a universal channel-capacity bound.


== Field tunnelling: hinge-slide window clip <manual:dec-ledger:field-tunnelling>

#aod-noteblock("Data-support class")[Field tunnelling is a D0 exact internal fixture. It combines declared hinge-slide admissibility, exact slide-kernel fractions, window-clipped duration participation, and scalar tunnel contribution.]

#aod-paragraph[Setup.]
Field tunnelling is the retained passage of a field route through a blocked dwell
by slide-compatible successor support inside a declared boundary/window
$B = ( partial F, omega )$:

#math.equation(block: true, numbering: none, $ "blocked direct hinge" & arrow.r "declared slide pool" arrow.r "exact slide kernel" arrow.r "window clip", \ & arrow.r "tunnel contribution" arrow.r "boundary audit". $)

Fix the declared boundary/window

#math.equation(block: true, numbering: none, $ B = ( partial F, omega ). $)

The short-window examples declare neutral reflection, the native count duration
interface, and a same-domain window, clipping only
$rho^D = op("dur")(R D bowtie_B R^(upright("asym")) )$ while leaving $R D$ and
$upright("RCD")$ intact. Declare a discrete cut index $t in bb(Z)_(gt.eq 0)$.
At cut $B bar.v t$, declare a blocked direct dwell route
$e_0$ with

#math.equation(block: true, numbering: none, $ op("adm")(e_0 ;B bar.v t) = 0, $)

and declare the slide pool

#math.equation(block: true, numbering: none, $ op("Slide")_(mu) (B bar.v t) = brace.l s_1 , dots.h ,s_n brace.r . $)

#aod-paragraph[Derivation.]
Normalize strictly after the slide pool is declared:

#math.equation(block: true, numbering: none, $ Z_(upright("slide")) (B bar.v t) = sum_(s_i in op("Slide")_(mu) (B bar.v t)) w(s_i ;B bar.v t), wide P_(upright("slide")) (s_i ;B bar.v t) = frac(w(s_i ;B bar.v t), Z_(upright("slide")) (B bar.v t)). $)

For each slide-compatible successor $s_i$, clip duration participation and form pressure:

#math.equation(block: true, numbering: none, $ rho^D_(omega ,s_i) (B) = min (R D_(s_i) (B), bar.v omega bar.v_(s_i) ), wide p^D_(s_i) (B) = C_(3,s_i) rho^D_(omega ,s_i) (B). $)

Let $op("Out")_(mu) (B bar.v t) subset.eq op("Slide")_(mu) (B bar.v t)$ contain the
declared outgoing successors. Their scalar tunnel projection is

#math.equation(block: true, numbering: none, $ T^D_(upright("tunnel")) (B bar.v t) = sum_(s_i in op("Out")_(mu) (B bar.v t)) P_(upright("slide")) (s_i ;B bar.v t) thin p^D_(s_i) (B), $)

and with oriented attention declared, the oriented tunnel flux is

#math.equation(block: true, numbering: none, $ Phi^D_(upright("tunnel")) (B bar.v t) = sum_(s_i in op("Out")_(mu) (B bar.v t)) P_(upright("slide")) (s_i ;B bar.v t) thin p^D_(s_i) (B) thin A_(s_i) (B). $)

#aod-paragraph[Specialization.]
Using the hinge-slide pool from #secref("manual:dec-ledger:hinge-slide"), declare
the outgoing tunnel branch

#math.equation(block: true, numbering: none, $ s_(upright("tunnel")) = (e_3 , + 1), wide P_(upright("tunnel")) = 1 slash 7, $)

with support, window, and channel factor

#math.equation(block: true, numbering: none, $ R D_(s_(upright("tunnel"))) = 5, wide bar.v omega bar.v_(s_(upright("tunnel"))) = 2, wide C_(3,s) = 3. $)

Then

#math.equation(block: true, numbering: none, $ rho^D_(omega ,s_(upright("tunnel"))) = min (5,2) = 2, wide p^D_(s_(upright("tunnel"))) = 3 dot.op 2 = 6, $)

yielding

#math.equation(block: true, numbering: none, $ T^D_(upright("tunnel")) = (1 slash 7) dot.op 6 = 6 slash 7. $)

The tunnel contribution is the window-clipped pressure carried by the slide-compatible outgoing successor.
If all three slide successors carry pressure $6$, total expected pressure across the
normalized pool is $(3 slash 7 + 3 slash 7 + 1 slash 7) dot.op 6 = 6$, while the
outgoing projection remains $6 slash 7$ under the same kernel.

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/dec_field_tunnelling_live.csv",
  filter-col: "table_id",
  filter-values: ("field_tunnelling",),
  columns: (auto, auto),
  align: (left, left),
  size: 8.5pt,
  headers: (
    [row], [value],
  ),
  cells: (
    "col1",
    (kind: "raw-wrap", col: "col2"),
  ),
)
  ],
  caption: [Field tunnelling hinge-slide window-clip fixture (live from #raw("dec_field_tunnelling_live.csv")).],
) <tab:manual-field-tunnelling-fixture>


== D.E.C. row-pair to ADAR and SADAR <manual:dec-ledger:adar-sadar>

#aod-paragraph[Specialization.]
A routed D.E.C. row-pair supplies the declared returned-current pair promoted to an
oriented ADAR component on $B$. Declaring

#math.equation(block: true, numbering: none, $ A_(12) = 1 slash 3, wide rho^D_(omega) = 4, wide C_3 = 3 $)

produces

#math.equation(block: true, numbering: none, $ p^D = C_3 rho^D_(omega) = 12, wide SADARop_B = p^D A_(12) = 12(1 slash 3) = 4, $)

and reversing orientation yields exact antisymmetry:

#math.equation(block: true, numbering: none, $ A_(21) = - 1 slash 3, wide SADARop_B = - 4. $)


== Multi-cut $Q_4$ chiral-flip walk and Disoma Stokes balance <manual:dec-ledger:chiral-flips>

#aod-paragraph[Setup and engine verification.]
The reference engine (#raw("dec-engine --sector boundary_sadar --verify-vectors --check-zero-float")) executes the
single-carrier boundary chiral flip via vector #raw("RC-025")
(#raw("dec_chiral_flip_walk"), cuts $1$–$2$: #raw("B_flip|1"), #raw("B_flip|2"))
and the two-carrier Disoma Stokes encounter via vector #raw("RC-026")
(#raw("dec_two_carrier_chiral_stokes"), cut $3$: #raw("B_disoma|3")), cross-referenced
with the preserved 2-bit ternary lane codec of #raw("RC-045")
(#raw("ternary_swar_and_trit_ratio")). Both walks reside together in the single
deterministic CSV ledger
#raw("manual/data/boundary_sadar/dec_chiral_flip_continuous_walk.csv") without
hidden state mutation.

#aod-paragraph[Single-carrier $Q_4$ boundary walk (#raw("RC-025")).]
Declare interior region $R_(upright("core")) = brace.l 0000, 0001, 0010, 0011 brace.r subset V(Q_4)$,
typed boundary $partial_T R_(upright("core"))$, active vertex $v_0 = 0000$, and
committed incoming ancestor leg $e_3$ carrying $D_(alpha) = ( + 1, - 1)$.
At cut $1$ (#raw("B_flip|1")), the four candidate rows across the three fresh
Hamming–1 slots carry integer weights $(3, 3, 4, 1)$ on $(e_0 , - 1)$, $(e_1 , - 1)$,
optional dwell $(e_2 , 0_D)$, and boundary-crossing branch $(e_2 , + 1)$, giving
$Z = 11$ and exact fractions $(3 slash 11, 3 slash 11, 4 slash 11, 1 slash 11)$.
At cut $2$ (#raw("B_flip|2")), active #raw("xxxxx... is x") sameness reduction blocks
optional dwell—$op("adm")(e_2 , 0_D ; B_(upright("flip")) bar.v 2) = 0$ removes
lane #raw("00") ($m = 0$) while preserving the mandatory structural hinge $0_H$
(#raw("11") in #raw("RC-045")) and keeping pre-block integer weights $(3, 3, 1)$
intact with $Z' = 7$. Traversing the boundary-crossing slide branch $(e_2 , + 1)$
across $partial_T R_(upright("core"))$ into exterior vertex $0100$ flips chirality
across $0_H$ from $D_(alpha) = ( + 1, - 1)$ to $D_(Omega) = ( - 1, + 1)$ with
$P_(upright("tunnel")) = 1 slash 7$ and $T^D_(upright("tunnel")) = 6 slash 7$; the
prior interior trace on cuts $1$–$2$ remains committed without retroactive overwrite.

#figure(
  kind: image, [
#include "../../lib/figures/manual/dec_hinge_slide_chiral_vertex.typ"
  ],
  caption: [Boundary-Feynman $Q_4$ D.E.C. walk across $partial_T R_(upright("core"))$ (#raw("RC-025")): live #raw("xxxxx... is x") dwell block ($m = 0$, structural $0_H$ preserved), exact slide renormalization ($Z' = 7$), and post-hinge chiral flip $D_(alpha) arrow.r D_(Omega)$ into vertex $0100$.],
) <fig:manual-dec-chiral-flip-walk>

#aod-paragraph[Two-carrier Disoma Stokes encounter (#raw("RC-026")).]
At cut $3$ (#raw("B_disoma|3")), declare enclosing scope
$cal(B)_(12) = ( partial F_(12) , omega_(12) )$ with $bar.v omega_(12) bar.v = 4$,
$upright("RCD")_(12) = 5 arrow.r.double rho^D_(omega) = 4$,
$C_3 = 3 arrow.r.double p^D_(12) = 12$, and six shared interface seats
($i_(12) = 1 slash 6$). Opposing chiralities $chi_1 = + 1$ ($D_(alpha)$ in $R_1$)
and $chi_2 = - 1$ ($D_(Omega)$ in $R_2$) yield $Delta chi^(upright("lag"))_(12) = + 2$,
$A_(12) = + 1 slash 3$, $phi.alt_(12) = + 4$, and $phi.alt_(21) = - 4$. Finite
Stokes cancels opposite oriented interface contributions in the enclosing sum,

#math.equation(block: true, numbering: none, $ S_(upright("int")) (R_1 union R_2 ; cal(B)_(12) ) = phi.alt_(12) + phi.alt_(21) = + 4 + ( - 4) = 0, $)

while both channel histories remain causally operative at cut $k + 1$: with both
channels present, $(S_(1,k + 1) , S_(2,k + 1) ) = ( - 4, + 4)$, whereas structural
removal of $phi.alt_(21)$ changes Carrier 1's realized next state to $0$.
Zero enclosing sum does not erase operative history.

#figure(
  kind: image, [
#include "../../lib/figures/manual/chiral_flip_boundary_stokes.typ"
  ],
  caption: [Two-carrier Disoma chiral exchange across $partial R_1 inter partial R_2$ (#raw("RC-026")). Opposite oriented interface fluxes cancel in $cal(B)_(12)$ ($+ 4 - 4 = 0$) while both bound channel histories remain operative at cut $k + 1$.],
) <fig:manual-chiral-stokes-feynman>


== Boundary closure and sheddic route audit <manual:dec-ledger:boundary-audit>

#aod-paragraph[Specialization.]
Declare total active pressure and closure threshold

#math.equation(block: true, numbering: none, $ P^D = 27, wide C_(upright("close")) = 24. $)

Then exact signed closure residual and nonnegative shedding surplus are

#math.equation(block: true, numbering: none, $ Delta_(upright("close")) = P^D - C_(upright("close")) = 3, wide X_(upright("shedding")) = max (0, Delta_(upright("close")) ) = 3. $)

This positive surplus matches the Dimonnanyro row, while explicit route identity and
retained-form witnesses remain separate audit obligations:

#math.equation(block: true, numbering: none, $ 1":"2":"9_(upright("yro")) = upright("Dimonnanyro"). $)

Fixture-comparator rows record exact $delta_3$ residuals. Boundary-route rows record boundary values and route audits.


#aod-paragraph[Setup. Exact relational information accounting.]
Hold the history family, boundary, horizon and question fixed. At #mainappendix("main:app:dc-algebra") the d|c reader distinguishes four measures. Compute each on committed occurrences. Give every occurrence a parent and retain its position even when two values agree.

#let ratio(n,d) = {
  if d==0 {return "unbound"}
  let g=calc.gcd(calc.abs(n),d)
  str(calc.quo(n,g))+if d==g {""} else {"/"+str(calc.quo(d,g))}
}
#let remove-test(w) = {
  let y=w.sum(default:0)
  w.map(x=>int(y - x != y and y - x + x == y)).sum(default:0)
}
#let pair=(1,-1)
#let words=range(2).map(i=>pair.slice(i)+pair.slice(0,i))
#let fold(w) = w.enumerate().filter(((j,s))=>j==0 or w.at(j - 1)!=s).map(r=>r.last()).join()
#let boundary=("xxxxx","xxyy").map(w=>fold(w.clusters()))
#let k=2
First count the carrier. For #k aligned triples in each bank the raw pair takes #(2*2*3*k) bits. Of #calc.pow(64,2*k) pairs, #calc.pow(7,2*k) admit short octal. Add the costs of extent, masks and frame to both spellings before comparing lengths.

Second form a self-framing boundary packet. Bind the birth and closing comparisons, orientations, aperture, support, routes, gate identities, ancestry and the validity of each entry. Retain together
#math.equation(block:true,numbering:none,$ (V_r,op("biz")^(T F)_(i bar.v j),Lambda_(i bar.v j),bar.v omega bar.v,rho_omega^D,Q^D), quad (Phi^D / bar.v omega bar.v,J(omega),X_"shed",bold(chi)_"shed",T_k^times - T_k^0,R^(arrow.t)). $)
For the projection onto unchanged dwell values, xxxxx is #boundary.first() with extent five and the return positions kept. Across an admitted opposed pair with shared interior gates, xxyy is #boundary.last() on the exposed boundary. Preserve $0_H$, start, both parents and the return certificate. Adjacent letters alone cannot authorize fusion. A later outer closure must stand on its own.

Third test #mainequation("main:eq:awareness-operative-set"). For the next signed sum take #pair.first() and $-1$ on distinct channels. Removing either changes the sum and restoration recovers it. Thus $op("Op")_e=1$ on each. The net is #pair.sum() with #remove-test(pair) operative channels. The empty case gives the same sum with #remove-test(()) operative. Two present zeros also fail the removal test but retain two positions.

Fourth count a projection fibre. In the two orders of that opposed pair, $bar.v P^(-1)(0) bar.v=$ #words.filter(w=>w.sum()==0).len() for the signed sum. Keeping the first sign gives #words.filter(w=>w.first()==1).len() preimage for the positive start. To find a cheap irreducible trace, remove one coordinate at a time while the answer is constant on every remaining fibre. For this order question the first sign alone suffices in the bound family. Deleting it leaves distinct answers. With trace length positive compare full to retained length as an exact ratio in common units.

#let hinge(d,g) = {
  let w=(3,3)+(if d==none {()} else {(d,)})+(1,)
  let z=w.sum()
  (role:if d==none {"excluded"} else {str(d)}, rows:w.len(), z:z, mass:ratio(w.last(),z), amount:ratio(g*3*calc.min(5,2)*w.last(),z))
}
#let slides=(4,none,0).map(d=>hinge(d,1))
#aod-paragraph[Derivation. Eligibility and mass.]
In RC-025 retain the structural hinge with independent weight zero. Give the two interior alternatives weight three each and the exterior alternative one. Vary only the optional dwell. On width two, support five and multiplier three, the burden $3 min(5,2)$ weights the exterior share.

#align(center)[
  #table(columns:(7em,5em,4em,7em,7em),stroke:none,inset:3pt,align:center,
    table.hline(),table.header([Dwell],[Rows],[$Z$],[Exterior],[Weighted]),table.hline(stroke:0.4pt),
    ..slides.map(r=>([ #r.role ],[#r.rows],[#r.z],[#r.mass],[#r.amount])).flatten(),table.hline())
]
The slide removes a role. Admitted zero retains it. The three-to-two sign reduction still permits three weighted alternatives. With the gate shut the weighted read becomes #hinge(none,0).amount while the conditional mass persists. Opening the gate alone proves no crossing. Require parent, sign, route and destination. Removing the hinge invalidates the preparation.

#let families=(true,false).map(opening=>{
  let children=(-1,0,1).map(s=>(site:int(s!=0), tip:int(opening and s==-1)))
  let n=children.len()
  let y=children.filter(e=>e.site==1)
  let hits=y.map(e=>e.tip).sum()
  let blocks=range(4).map(j=>children.filter(e=>2*e.site+e.tip==j).len())
  assert(blocks.sum()==n)
  (n:n, counts:blocks, arrival:ratio(y.len(),n), joint:ratio(hits,n), fresh:ratio(hits,y.len()))
})
#let error-mass=families.first().counts.zip(families.last().counts).map(((a,b))=>calc.abs(a - b))
#let residual=ratio(calc.max(..error-mass),families.first().n)
#aod-paragraph[Specialization. R08.]
Apply #mainappendix("main:app:dc-markov") in one declared frame $omega$ with the same eligible cut and offer context. For each parent keep $(V_r,"ancestry","return mark")$. Join each child to exactly one parent before normalizing. A preserves an opening at cut three. B spends it. Both take the hinge at four. At five the two signed alternatives arrive at 0001 and the third at 0000. The negative arrival certifies only with the retained opening. Keep fresh return distinct from persistence.

#align(center)[
  #table(columns:(6em,7em,7em,9em),stroke:none,align:center,inset:3pt,
    table.hline(),table.header([Parent],[Arrival],[Joint fresh],[Fresh given arrival]),table.hline(stroke:0.4pt),
    ..families.enumerate().map(((i,f))=>([ #("AB".clusters().at(i)) ],[#f.arrival],[#f.joint],[#f.fresh])).flatten(),table.hline())
]
Sum joint mass separately at each destination and mark. The largest absolute row difference over these blocks and pairs in the merged class is $epsilon_omega(Q)=$ #residual. A common endpoint law loses the return. Divide by positive arrival mass only for the conditional question. A required zero-support row gives #ratio(0,0) even if other rows normalize. Distinguish a missing frame from a bound frame without a fresh mark. No later hit follows from these six children.

#let scale=100
#let samples=range(-1,2).map(u=>(w:2 - calc.abs(u), d:(scale+u)*(scale - u)))
#let common=samples.map(t=>t.d).dedup().fold(1,(u,v)=>u*v)
#let vals=samples.map(t=>calc.quo(common,t.d))
#let z=samples.map(t=>t.w).sum()
#let moment(n)=vals.zip(samples).map(((v,t))=>t.w*calc.pow(v,n)).sum()
#let mean=ratio(moment(1),z*calc.quo(common,scale*scale))
#let variance=ratio(z*moment(2) - calc.pow(moment(1),2),calc.pow(z*calc.quo(common,scale*scale),2))
#let stay=2
#let hit=1
#let total=stay+hit
#let m=calc.quo(total,hit)
#let s=calc.quo(total+2*stay*m,hit)
#let fourth=ratio(calc.pow(stay,3)*hit,calc.pow(total,4))
#let cumulative=ratio(calc.pow(total,4) - calc.pow(stay,4),calc.pow(total,4))
#metadata((task10:"accounting", folded:boundary, operative:remove-test(pair), fibre:words.len(), slides:slides, families:families, residual:residual, mean:mean, variance:variance, passage:(m,s,s - m*m,fourth,cumulative)))
#aod-paragraph[Falsification. Shared disturbance and first passage.]
In RC-024 apply the finite law to $delta=u/100$ for $u=-1,0,1$ with weight $2-abs(u)$. Use the same occurrence in both factors of $T=1/((1+delta)(1-delta))$. Sum the weighted values and their squares with common denominator $9999$ for the values. Subtract the square of the mean from the second moment. The mean is #mean and the variance is #variance. The derivative at zero vanishes. Linearization loses this spread and independently resampling either factor changes the law.

In a separate two-state law give open weights two to stay and one to close. Closed absorbs. From open, condition on survival after one eligible transition. The independent remainder gives $m=1+(2/3)m$ and $s=1+(2/3)(2m+s)$. Hence the mean is #m, second moment #s and variance #(s - m*m). First hit at four has mass #fourth and hit by four has mass #cumulative. From closed the waiting count is zero. Reject a reachable closed class outside the target for a finite mean. This law supplies no operative pacing. Conversion of cuts to relational time remains unavailable without the coupled returns of #mainequation("main:eq:relational-time").

== D.E.C. audit invariants <manual:dec-ledger:audit-hooks>

#aod-paragraph[Falsification invariants.]
Every valid D.E.C. ledger row carries the nine-tuple

#math.equation(block: true, numbering: none, $ B, quad v, quad e, quad v_e , quad sigma (e), quad op("adm")(e;B), quad w(e;B), quad P(e;B), quad op("route")(e;B), $)

and fails audit if any of the following four invariants is broken. Exact kernel
normalization holds over admissible rows:

#math.equation(block: true, numbering: none, $ sum_e P(e;B) = 1. $)

Zero admissibility gives zero probability:

#math.equation(block: true, numbering: none, $ op("adm")(e;B) = 0 arrow.r.double P(e;B) = 0. $)

Before hinge-slide renormalization, the admitted optional-dwell family is empty,

#math.equation(block: true, numbering: none, $ upright("Adm")^0_B (e, sigma ) = emptyset, $)

and oriented SADAR satisfies antisymmetry across reverse channel views,

#math.equation(block: true, numbering: none, $ SADARop_B (C_(macron(e)) ) = - SADARop_B (C_e ). $)

Fixture-comparator rows form exact $delta_3$ tallies, and every Tau missing-burden
row preserves integer numerator/denominator provenance

#math.equation(block: true, numbering: none, $ upright("miss")_(tau) (K) = M_(upright("miss")) (K) slash M_(upright("ref")) (K), $)

with any decimal shown only as a display coordinate.


== Tau missing-burden exact ratio <manual:dec-ledger:tau-ratio>

#aod-paragraph[Specialization.]
The Tau missing-burden diagnostic records exact rational provenance:

#math.equation(block: true, numbering: none, $ upright("miss")_(tau) (K) = frac(M_(upright("miss")) (K), M_(upright("ref")) (K)). $)

For the Dimonnanyro row ($1":"2":"9_(upright("yro"))$),

#math.equation(block: true, numbering: none, $ M_(upright("miss")) = 31, wide M_(upright("ref")) = 50, wide upright("miss")_(tau) (1":"2":"9_(upright("yro")) ) = frac(31, 50), $)

with decimal presentation coordinate

#math.equation(block: true, numbering: none, $ upright("missing_fraction_display") = 0.62. $)

#figure(
  kind: table, [
#{
  set text(size: 8.5pt)
  set par(justify: false)
  table(
    columns: (auto, auto),
    align: (left, left),
    table.header(
      toprule,
      [field], [meaning],
      midrule,
    ),
    [#raw("missing_num")], [numerator $M_(upright("miss"))$],
    [#raw("missing_den")], [denominator $M_(upright("ref"))$],
    [#raw("missing_frac_exact")], [exact ratio],
    [#raw("missing_fraction_display")], [decimal presentation field],
    bottomrule,
  )
}
  ],
  caption: [Tau missing-burden exact-ratio fields.],
) <tab:manual-dec-tau-missing-ratio-fields>


#aod-paragraph[Atomic leg and hinge role.]
Each D.E.C. row records the Hamming–1 base traversal separately from its ternary role.
Removing optional dwell sets $m = 0$ in $epsilon.alt 0_H (0_D )^m ( - epsilon.alt )$
while preserving the mandatory structural hinge $0_H$—verified in exact 2-bit
SWAR arithmetic by #raw("RC-045") (#raw("ternary_swar_and_trit_ratio")), where
live dwell compaction burns #raw("00") ($0_D$) while preserving #raw("11") ($0_H$)
and polar lanes #raw("01")/$+1$ and #raw("10")/$-1$. A slide pool is entered only
after that hinge, kernel normalization uses already admissible support, and repeated
updates remain continuation traces until actual closure and distinct-reclosure
witnesses establish wave admission.


== All-scale shed duon wavelet packets, boundary-crossing history, and 1:2 recipient shell-kick ledger <manual:dec-ledger:packet-kick-reflection>

#aod-noteblock("Data-support class")[All-scale two-channel shed duad/duon wavelet packets with ordered boundary-crossing & certified-return history (#raw("RC-047")) and the eleven-event outward-normal $1":"2$ recipient boundary ledger plus witnessed walk transitions (#raw("RC-048")) are D0 exact zero-float fixtures computed live by Tier-2 Sector 18 (#raw("cluster_sadar_live_tables")) and audited in self-hosted #raw("dec") (#raw("dec-engine --sector cluster_sadar_live_tables --verify-vectors --check-zero-float")).]

#aod-paragraph[Setup, two-channel seat typing, orthogonal $chi_(mu)$ versus observer normal, and evidence behind "trits per bip" (#raw("RC-047")).]
Instantiating #mainsection("main:subsec:all-scale-duon-wavelet-packets"),
#mainequation("main:eq:hinge-chirality-tag"),
#mainequation("main:eq:hinge-chirality-flip"),
#mainequation("main:eq:duon-wavelet-packet"),
#mainequation("main:eq:packet-standing-propagating-split"), and
#mainequation("main:eq:packet-rank-transport"), shed wavelet packets at fractal ranks
$r in brace.l 0, 1, 2, 3 brace.r$ partition into two boundary-seat channels while
requiring at least one structural $0_H$ hinge (#raw("11")), overlap-deduplicated
support ($11 arrow.r 9$ active ticks), an explicit #raw("normal_orientation")
(#raw("\"outward\"") default: $N_(upright("net")) = N_(upright("out")) - N_(upright("in"))$\;
#raw("\"inward\""): $N_(upright("in")) - N_(upright("out"))$) kept orthogonal to intrinsic
hinge branch-order chirality $chi_(mu) in brace.l + 1_(upright("AO")) , - 1_(upright("OA")) brace.r$,
and per-event crossing tuples $(k, upright("dir"), chi_(mu), sigma)$ plus #raw("certified_return_ids") scoped to the same boundary, deduplicated #raw("tick_intervals") window, and single #raw("lineage_id") as the active-trit numerator and verified 1-to-1 against in-window #raw("walk_steps") enforcing per-step #raw("was_inside") continuity and ordered outbound polar traversal, structural hinge #raw("0_H"), and opposite-sign reflected return leg (#raw("outbound -> 0_H -> reflected")) closing on a phase-bearing step (swapped inward/outward directions, out-of-window cuts, missing reflected legs, terminal hinges, or unbound certificate strings fail closed, while a disjoint window with zero in-window returns leaves #raw("trits_per_bip = null")). Each #raw("cert@k...") string is a fixture-local summary label unless path-bound via #raw("certified_return_paths") (#mainequation("main:eq:return-identity")), and single-window ratios (#raw("3/1"), #raw("9/1"), #raw("9/2")) equal Main's reclosure #raw("trits/bip") (#mainequation("main:eq:cumulative-closure-counts"), #mainequation("main:eq:closure-phase-window")) conditional on an established prior lineage origin (#raw("prior_origin_established = 1"), as supplied by #raw("W_parent") on shed packets)\; when #raw("prior_origin_established = 0"), the initial completion establishes the origin (#raw("max(N - 1, 0)") reclosure bips), leaving single-completion #raw("trits_per_bip = null"):
- *Seated duad channel (#raw("seated_duad"), $E_2^(plus.minus)$, ranks $r = 0, 2$):* paired opposite-handed branches close across $0_H$, burning all contiguous optional dwell (#raw("keep_single_dwell = False"), #raw("sensor_seated = 1")), certifying $1$ ($9 slash 1$ trits per bip) and $2$ ($9 slash 2$ trits per bip) walk-derived returns with net propagating current $0$ and standing pressure $36, 72$.
- *Open-seat duon channel (#raw("open_duon"), $E_2^0$, ranks $r = 1, 3$):* an unpaired chiral branch retains one irreducible open dwell lane $0_D$ alongside $0_H$ (#raw("keep_single_dwell = True"), #raw("sensor_seated = 0")), recording boundary crossings ($N_(upright("net")) = 0, - 1$ on $hat(n)_(upright("out"))$) while closing *zero* local bips (#raw("certified_bip_count = 0"), rate #raw("UNDEFINED_NO_BIP") / #raw("null")).
- *Five-window crossing, normal-convention, and hinge-chirality audit (#raw("boundary_window_audit"), permutation-invariant across window order):* #raw("W1") (interior hinge, $(N_(upright("in")), N_(upright("out")), N_(upright("cross"))) = (0, 0, 0)$) and #raw("W2") (entry and return, $(1, 1, 2)$) share burned trits #raw("+H-") and $N_(upright("net")) = 0$ while differing in crossing history\; for a single unclosed inward crossing, switching observer #raw("normal_orientation") from #raw("\"outward\"") (#raw("W3"), $N_(upright("net")) = - 1$, #raw("AO")) to #raw("\"inward\"") (#raw("W4"), $N_(upright("net")) = + 1$, #raw("AO")) flips the reported sign without altering branch order, whereas a physical $0_H$ hinge flip (#raw("W5"), #raw("\"outward\""), $N_(upright("net")) = - 1$, #raw("hinge_flip_count = 1"), #raw("OA")) reverses branch order in the history itself. Across all four packet ranks, $12^r$ leaves $P_(upright("pkt"), r) slash C_(upright("close"), r) = 9 slash 8$ invariant (residual $0 slash 1$).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/all_scale_duon_wavelet_packets.csv",
  columns: (0.34fr, 0.88fr, 0.56fr, 0.42fr, 0.48fr, 0.48fr, 0.44fr, 0.92fr, 0.72fr, 0.56fr, 0.58fr, 0.60fr),
  align: (right, left, center, right, right, right, right, center, right, right, right, right),
  size: 7.0pt,
  inset: (x: 1.7pt, y: 2.5pt),
  headers: (
    [$r$], [Channel], [Burned], [Seat], [In], [Out], [Bips], [Trits/bip], [$P_(upright("pkt"), r)$], [$P slash C$], [$J_(upright("net"))$], [$P_(upright("stand"))$],
  ),
  cells: (
    "rank",
    (kind: "raw-wrap", col: "seat_mode"),
    (kind: "raw-wrap", col: "burned_symbols"),
    "sensor_seated",
    "inward_count",
    "outward_count",
    "certified_bip_count",
    (kind: "raw-wrap", col: "trits_per_bip"),
    "P_packet_scaled",
    (kind: "rat", col: "dimensionless_ratio"),
    "net_prop_current",
    "standing_pressure",
  ),
)
  ],
  caption: [Scale-invariant two-channel shed duad (#raw("seated_duad"), $E_2^(plus.minus)$) and open-duon (#raw("open_duon"), $E_2^0$) packet ledger retaining outward-normal signed crossings, walk-certified bips, and defined versus undefined trits-per-bip rates across ranks $r = 0..3$ (#raw("RC-047"), live from #raw("all_scale_duon_wavelet_packets.csv")).],
) <tab:manual-all-scale-duon-packets>

#aod-paragraph[Derivation: fixed outward normal, eleven-event conditional branch menu, and witnessed walk transitions (#raw("RC-048")).]
Instantiating #mainsection("main:subsec:packet-shell-kick-reflection"),
#mainequation("main:eq:packet-shedding-conservation"), and
#mainequation("main:eq:packet-recipient-three-outcomes"), declare a single fixed outward
boundary normal $hat(n)_(upright("out"))$ on $partial_T R_(upright("shell"))$ together with
explicit #raw("shell_scale_mode") (#raw("normalized_hat") on #raw("E1")--#raw("E7"), #raw("E11")
versus #raw("core_dressed_B_plus") on #raw("E8")--#raw("E10")). Incident packets enter against
$hat(n)_(upright("out"))$ ($SADARop_(upright("in")) lt.eq 0$, and $SADARop_(upright("in")) = 0$
whenever #raw("packet_in = 0")), outgoing reflected or emitted packets exit along
$hat(n)_(upright("out"))$ ($SADARop_(upright("out")) gt.eq 0$), internal shell recoil
$Delta SADARop_(upright("shell"))$ satisfies computed balance
$SADARop_(upright("in")) + SADARop_(upright("out")) + Delta SADARop_(upright("shell")) = 0$
without ad-hoc zero masking, and reversed-edge viewpoint antisymmetry
$SADARop_B (C_e ) + SADARop_B (C_(overline(e)) ) = 0$ holds separately:

1. *Conditional branch proposals (#raw("record_role = \"proposed_conditional_branch\""), #raw("E1")--#raw("E11")):* #raw("E1")--#raw("E2") evaluate off-resonant ($1 slash 10$ at $S_2$) and seat-blocked ($3 slash 4$ at $S_1$, #raw("seat_open = 0")) reflection ($SADARop_(upright("in")) = - 4, - 6$, $SADARop_(upright("out")) = + 4, + 6$, $Delta SADARop_(upright("shell")) = 0$)\; #raw("E3")--#raw("E4") evaluate upward absorption ($S_1 arrow.r S_2$, $S_2 arrow.r S_3$, $SADARop_(upright("out")) = 0$, $Delta SADARop_(upright("shell")) = + 6, + 5$)\; #raw("E5")--#raw("E7") evaluate spontaneous ($SADARop_(upright("in")) = 0$, $SADARop_(upright("out")) = + 5, + 7$) and stimulated ($SADARop_(upright("in")) = - 5$, $SADARop_(upright("out")) = + 10$) downward emission\; #raw("E8")--#raw("E9") evaluate $S_1$ $0_H$ chiral-flip absorption ($- 4, 0, + 4$) and stimulated maser emission ($- 4, + 8, - 4$), while #raw("E10") evaluates spontaneous $0_H$ emission ($SADARop_(upright("in")) = 0$, $SADARop_(upright("out")) = + 4$, $Delta SADARop_(upright("shell")) = - 4$)\; and #raw("E11") evaluates #raw("open_duon") ($31 slash 50$) unseated pass ($0, 0, 0$). Calling unrestricted #raw("reflect") on resonant $(S_3 , 5 slash 36)$ fails closed unless #raw("branch_mode = \"partial_kernel_proposal\"") is declared.
2. *Conditional walk-summary verification versus unclosed continuation (#raw("witnessed_walk_transitions")):* #raw("RC-048") verifies supplied pre- and post-contact shell-period summaries (#raw("pre_contact_bips"), #raw("post_contact_bips")) rather than reducing shell periods from raw committed-edge histories, so #raw("observed_walk_transition") is conditional on those validated period records: it requires $gt.eq 2$ pre-contact returns at period $m^2 = 9$ before contact cut $k_c = 20$ and $gt.eq 2$ disjoint post-contact returns (#raw("pre_ids") $inter$ #raw("post_ids") $= emptyset$, $k in (20, 40]$, #mainequation("main:eq:wave-identity")) at period $p in brace.l n^2, m^2 brace.r$ satisfying minimum cut spacing $Delta k gt.eq max(p, L_(upright("legs")) + 1)$. Across matched #raw("intervention_group") #raw("G1_balmer_stim_S3_to_S2") (enforcing identical prehistory, packet, #raw("sadar_step"), $k_c = 20$, and horizon $k_h = 40$ independent of #raw("walk_id") strings), intact $S_k^(+)$ (#raw("W1")) and restored $S_k^(+ , upright("restored"))$ (#raw("W3")) reclose twice at period $4$ ($S_2$, cuts $24, 28$), whereas removed $S_k^(+ , - e)$ (#raw("W2")) reflects and recloses twice at period $9$ ($S_3$, cuts $29, 38$), certifying $op("Op")_e = 1$ (#mainequation("main:eq:operative-self"))\; a single unrepeated post-contact return (#raw("W4")) or zero post-contact returns (#raw("W5")) remains #raw("unclosed_walk_continuation") (#raw("shell_observed_after = null")).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/packet_shell_kick_reflection.csv",
  columns: (1.38fr, 0.72fr, 1.30fr, 0.62fr, 0.62fr, 0.66fr, 0.66fr, 0.66fr, 0.48fr, 0.48fr, 0.48fr),
  align: (left, left, left, center, center, right, right, right, right, right, right),
  size: 7.0pt,
  inset: (x: 1.6pt, y: 2.4pt),
  headers: (
    [Event], [Channel], [Outcome], [$S_(upright("in")) arrow.r S_(upright("out"))$], [$chi_(upright("in")) arrow.r chi_(upright("out"))$], [Pkt in], [$Delta S$], [Out], [$SADARop_(upright("in"))$], [$SADARop_(upright("out"))$], [$Delta SADARop$],
  ),
  cells: (
    (kind: "raw-wrap", col: "event_id"),
    (kind: "raw-wrap", col: "seat_mode"),
    (kind: "raw-wrap", col: "outcome"),
    (kind: "arrow", left: "shell_before", right: "shell_after"),
    (kind: "arrow", left: "chi_before", right: "chi_after"),
    (kind: "rat", col: "packet_in"),
    (kind: "rat", col: "delta_shell"),
    (kind: "rat", col: "total_emitted"),
    "sadar_in",
    "sadar_out",
    "sadar_shell_delta",
  ),
)
  ],
  caption: [Outward-normal eleven-event #raw("seated_duad") ($E_2^(plus.minus)$) and #raw("open_duon") ($E_2^0$) conditional branch D.E.C. ledger including spontaneous $0_H$ flip (#raw("E10")) and signed push--pull balance $SADARop_(upright("in")) + SADARop_(upright("out")) + Delta SADARop = 0$ (#raw("RC-048"), live from #raw("packet_shell_kick_reflection.csv")).],
) <tab:manual-packet-shell-kick-reflection>

#aod-provenance[#mainsection("main:subsec:all-scale-duon-wavelet-packets")\;
#mainequation("main:eq:hinge-chirality-tag")\;
#mainequation("main:eq:hinge-chirality-flip")\;
#mainequation("main:eq:duon-wavelet-packet")\;
#mainequation("main:eq:packet-rank-transport")\;
#mainsection("main:subsec:packet-shell-kick-reflection")\;
#mainequation("main:eq:packet-shedding-conservation")\;
#mainequation("main:eq:packet-recipient-three-outcomes")\;
#mainequation("main:eq:wave-identity")\;
#mainequation("main:eq:operative-self")\;
#mainequation("main:eq:awareness-active").]




